"""Explicit bridge from pinned, reviewed Forge batches to the experimental CPU trainer."""
import argparse
from copy import deepcopy
from hashlib import sha256
from itertools import zip_longest
import json
from pathlib import Path
import re
import sys

import numpy as np

from ..a7_execution_environment.workspace import canonical, digest, require
from . import campaign, corpus, dataset_forge
from .languages import PROFILES
from .network import vector
from .tensor_layers import Dense, Sequential, Tanh
from .tensor_optimizers import Adam
from .tensor_training import ArrayLoader, Trainer

TASKS = ("classification", "diagnosis", "tool")
FEATURES = "a7-lexical-hash-v1"
EVIDENCE = {
    "code-forge-v1": "A7_CODE_FORGE_EVIDENCE_V1",
    "code-forge-project-v1": "A7_CODE_FORGE_PROJECT_EVIDENCE_V1",
    "code-forge-chain-v1": "A7_CODE_FORGE_CHAIN_EVIDENCE_V1",
}


def _manifest(directory, pin):
    require(isinstance(pin, str) and re.fullmatch("[0-9a-f]{64}", pin), "trusted manifest pin required")
    m = campaign.load(directory/"manifest.json", pin)
    require(m["schema"] == dataset_forge.SCHEMA and m["training_started"] is False
            and m["promoted"] is False and m.get("profile", "pilot") in dataset_forge.PROFILES_FORGE
            and set(m["splits"]) == set(corpus.SPLITS), "incompatible Forge manifest")
    return m


def _ingest(db, directory, pin, excluded, omitted):
    m = _manifest(directory, pin)
    hashes = [sha256(), sha256()]
    db.db.execute("CREATE TEMP TABLE IF NOT EXISTS batch_ids(id TEXT PRIMARY KEY, split TEXT, data TEXT)")
    db.db.execute("DELETE FROM batch_ids")

    def rows():
        with (directory/"samples.jsonl").open("rb") as samples, (directory/"evidence.jsonl").open("rb") as evidence:
            for raw, proof_raw in zip_longest(samples, evidence):
                require(raw is not None and proof_raw is not None, "unequal sample/evidence streams")
                hashes[0].update(raw)
                hashes[1].update(proof_raw)
                row, proof = corpus.decode(raw), corpus.decode(proof_raw)
                v = row["validation"]
                require(row["revision"] == m["revision"] and v["outcome"] == "observed"
                        and v["tool"] in EVIDENCE and proof["schema"] == EVIDENCE[v["tool"]]
                        and proof["family"] == row["project_family"] and proof["category"] == row["category"]
                        and v["evidence"] == digest(canonical(proof)), "unbound Forge evidence")
                corpus.validate(row, m["licenses"])
                db.db.execute("INSERT INTO batch_ids VALUES(?,?,?)",
                              (row["sample_id"],row["split"],canonical(row).decode()))
                if row["project_family"] in excluded:
                    omitted[row["project_family"]] += 1
                    continue
                yield row
        require([h.hexdigest() for h in hashes] == [m["samples_sha256"], m["evidence_sha256"]],
                "Forge content hash mismatch")

    # Reuse the corpus gate including cross-batch family and near-duplicate checks.
    db.ingest(rows(), m["licenses"])
    result = {}
    for split in corpus.SPLITS:
        h, count = sha256(), 0
        for (data,) in db.db.execute("SELECT data FROM batch_ids "
                                     "WHERE split=? ORDER BY id", (split,)):
            h.update(data.encode())
            count += 1
        result[split] = {"sha256": h.hexdigest(), "count": count}
    require(result == m["splits"], "Forge split manifest mismatch")


def load_batches(batches, *, exclude_families=()):
    """Private disk-backed corpus; discard the entire index on any rejected batch."""
    db = corpus.Corpus("")
    try:
        excluded = set(exclude_families)
        require(all(isinstance(x,str) and x for x in excluded), "invalid family exclusion")
        omitted = dict.fromkeys(sorted(excluded),0)
        pins = []
        for directory, pin in batches:
            require(pin not in pins, "duplicate batch pin")
            _ingest(db, Path(directory), pin, excluded, omitted)
            pins.append(pin)
        require(bool(pins), "at least one Forge batch required")
        require(all(omitted.values()), "excluded family absent from batches")
        db.forge_omitted = omitted
        return db, sorted(pins)
    except BaseException:
        db.db.close()
        raise


class ForgeLoader(ArrayLoader):
    def __init__(self, x, y, provenance, **kwargs):
        super().__init__(x, y, **kwargs)
        self._provenance = deepcopy(provenance)

    def metadata(self):
        return dict(**super().metadata(), forge=deepcopy(self._provenance))


class ForgeData:
    """Build vocabulary from train only; held-out rows never enter the loader."""
    def __init__(self, db, pins, *, task, languages, width, batch_size, seed, max_bytes):
        require(task in TASKS, "unsupported supervised task")
        require(languages and len(set(languages)) == len(languages)
                and set(languages) <= PROFILES.keys(), "unknown languages")
        for value in (width, batch_size, max_bytes):
            require(type(value) is int and value > 0, "positive integer required")
        self.db, self.task, self.languages = db, task, sorted(languages)
        self.width = width
        self.counts = {s: dict.fromkeys(self.languages, 0) for s in corpus.SPLITS}
        labels = set()
        for row in self.rows("train"):
            labels.add(corpus.target(row, task))
            self.counts["train"][row["language"]] += 1
        require(len(labels) >= 2, "insufficient training labels")
        self.labels = sorted(labels)
        self.ids = {label: i for i, label in enumerate(self.labels)}
        for split in ("validation", "test"):
            for row in self.rows(split):
                require(corpus.target(row, task) in self.ids, "held-out label absent from training")
                self.counts[split][row["language"]] += 1
        require(all(n for counts in self.counts.values() for n in counts.values()),
                "missing selected language in a split")
        n = sum(self.counts["train"].values())
        # Account for staging arrays plus ArrayLoader's copies, permutation and one batch.
        required = 8*((2*n+min(n,batch_size))*(width+1)+n)
        require(required <= max_bytes, "Forge training array budget exceeded")
        x, y = np.empty((n,width)), np.empty(n,dtype=np.int64)
        for i, row in enumerate(self.rows("train")):
            x[i], y[i] = self.encode(row), self.ids[corpus.target(row,task)]
        provenance = dict(batches=sorted(pins), corpus=db.manifest(), task=task,
                          languages=self.languages, labels=self.labels, features=FEATURES, width=width,
                          excluded_families=deepcopy(getattr(db,"forge_omitted",{})))
        self.loader = ForgeLoader(x,y,provenance,batch_size=batch_size,seed=seed,
                                  task="classification",max_bytes=max_bytes)

    def rows(self, split):
        for row in self.db.rows(split):
            if row["language"] in self.languages and self.task in row["targets"]:
                yield row

    def encode(self, row):
        # No parser subprocess, interpreter, compiler, evidence, target or metadata.
        return vector(row["language"], corpus.inputs(row), self.width, structural=False)

    def trainer(self, *, hidden, seed, lr):
        model = Sequential(Dense(self.width,hidden,seed=seed), Tanh(),
                           Dense(hidden,len(self.labels),seed=seed+1))
        optimizer = Adam(model.named_parameters(),lr=lr,max_grad_norm=1.)
        return Trainer(model,optimizer,self.loader)

    def evaluate(self, trainer, split):
        require(split in ("validation","test"), "reserved evaluation split required")
        require(trainer.loader.metadata() == self.loader.metadata(), "different evaluation corpus")
        groups = {lang: dict(total=0, correct=0) for lang in self.languages}
        for row in self.rows(split):
            logits = trainer.model([self.encode(row)],training=False).data
            hit = int(logits.argmax(axis=1)[0]) == self.ids[corpus.target(row,self.task)]
            item = groups[row["language"]]
            item["total"] += 1
            item["correct"] += int(hit)
        total = sum(g["total"] for g in groups.values())
        return dict(split=split,n=total,accuracy=sum(g["correct"] for g in groups.values())/total,
                    groups=groups)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--batch", nargs=2, action="append", required=True, metavar=("DIR","PIN"))
    p.add_argument("--output", type=Path, required=True)
    p.add_argument("--languages", nargs="+", choices=sorted(PROFILES), default=sorted(PROFILES))
    p.add_argument("--exclude-family", action="append", default=[],
                   help="explicit whole-family exclusion after a cross-batch conflict")
    p.add_argument("--task", choices=TASKS, default="classification")
    p.add_argument("--width", type=int, default=128)
    p.add_argument("--hidden", type=int, default=24)
    p.add_argument("--batch-size", type=int, default=8)
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--lr", type=float, default=.01)
    p.add_argument("--max-array-mib", type=int, required=True)
    p.add_argument("--steps", type=int, required=True)
    p.add_argument("--seconds", type=float)
    p.add_argument("--checkpoint-every", type=int, required=True)
    p.add_argument("--resume", nargs=2, metavar=("PATH","PIN"))
    p.add_argument("--evaluate-test", action="store_true")
    a = p.parse_args()
    db, pins = load_batches(a.batch,exclude_families=a.exclude_family)
    try:
        data = ForgeData(db,pins,task=a.task,languages=a.languages,width=a.width,
                         batch_size=a.batch_size,seed=a.seed,max_bytes=a.max_array_mib*2**20)
        trainer = data.trainer(hidden=a.hidden,seed=a.seed,lr=a.lr)
        if a.resume:
            trainer = trainer.restore(*a.resume)
        a.output.mkdir(mode=0o700)
        result = trainer.run(steps=a.steps,seconds=a.seconds,directory=a.output,
                             checkpoint_every=a.checkpoint_every,
                             on_checkpoint=lambda path,pin: print(json.dumps({"checkpoint":str(path),"sha256":pin}),
                                                                  file=sys.stderr,flush=True))
        report = dict(step=result.end_step, examples=result.examples, loss=result.mean_loss,
                      checkpoint=str(result.checkpoint), sha256=result.sha256,
                      coverage=data.counts, excluded_families=db.forge_omitted, validation=data.evaluate(trainer,"validation"), promoted=False)
        if a.evaluate_test:
            report["test"] = data.evaluate(trainer,"test")
        print(json.dumps(report,allow_nan=False))
    finally:
        db.db.close()


if __name__ == "__main__":
    main()
