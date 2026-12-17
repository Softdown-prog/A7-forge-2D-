"""Opt-in, disk-indexed next-token training from pinned, reviewed Forge batches."""
import argparse
from copy import deepcopy
from hashlib import sha256
from .family_validation import heldout as family_heldout
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
import time

import numpy as np

from ..a7_execution_environment.workspace import canonical, require
from . import campaign, corpus, tokenizer
from .forge_training import load_batches
from .languages import PROFILES
from .tensor_optimizers import Adam
from .learning_health import GradientHealth
from .transformer import CausalLanguageModel, TransformerConfig

SCHEMA = "A7_FORGE_LM_TRAINING_V1"
POLICY = "clean-input-files-deduplicated-per-language-v1"
ORDER = "sha256-affine-permutation-v1"


def positive(n):
    require(type(n) is int and n > 0, "positive integer required")
    return n


def _metrics(tokens, loss_sum, windows):
    require(tokens > 0, "empty evaluation")
    mean = loss_sum/tokens
    require(math.isfinite(mean) and mean >= 0, "invalid mean loss")
    return dict(tokens=tokens, windows=windows, loss=mean,
                perplexity=math.exp(mean) if mean < 709 else None)


class SequenceIndex:
    """Private SQLite window index; no full-corpus token arrays or permutation."""
    def __init__(self, db, pins, *, languages, context, batch_size, seed,
                 max_doc_bytes=1_048_576, max_index_mib=512, max_windows=10_000_000):
        require(languages and len(set(languages)) == len(languages)
                and set(languages) <= PROFILES.keys(), "unknown languages")
        require(type(seed) is int and seed >= 0, "invalid seed")
        for n in (context,batch_size,max_doc_bytes,max_index_mib,max_windows):
            positive(n)
        # Keep a single batch's index arrays bounded independently of model limits.
        require(context*batch_size <= 1_048_576, "token batch budget exceeded")
        self.context, self.batch_size, self.seed = context, batch_size, seed
        self.languages = sorted(languages)
        self.counts = {s:{lang:dict(documents=0,windows=0,tokens=0)
                          for lang in self.languages} for s in corpus.SPLITS}
        self._db = sqlite3.connect("")
        try:
            self._db.execute("PRAGMA temp_store=FILE")
            self._db.execute("PRAGMA cache_size=-4096")
            page = self._db.execute("PRAGMA page_size").fetchone()[0]
            pages = max_index_mib*2**20//page
            self._db.execute(f"PRAGMA max_page_count={pages}")
            self._db.executescript("""
                CREATE TABLE windows(split TEXT, ordinal INTEGER, lang TEXT, ids BLOB, family TEXT,
                                     PRIMARY KEY(split,ordinal)) WITHOUT ROWID;
                CREATE INDEX window_language ON windows(split,lang,ordinal);
                CREATE TABLE documents(split TEXT,lang TEXT,hash TEXT,
                                       PRIMARY KEY(split,lang,hash)) WITHOUT ROWID;
            """)
            hashes = {}
            total_windows = 0
            for split in corpus.SPLITS:
                h, ordinal = sha256(), 0
                for row in db.rows(split):
                    lang = row["language"]
                    if (lang not in self.languages or row["category"] != "clean"
                            or "classification" not in row["targets"]
                            or corpus.target(row,"classification") != "valid"):
                        continue
                    for _, text in corpus.inputs(row):
                        # Bound one document before constructing its byte/token list.
                        require(len(text) <= max_doc_bytes, "document byte budget exceeded")
                        raw = text.encode("utf-8")
                        require(len(raw) <= max_doc_bytes, "document byte budget exceeded")
                        key = sha256(raw).hexdigest()
                        inserted = self._db.execute(
                            "INSERT OR IGNORE INTO documents VALUES(?,?,?)",
                            (split,lang,key)).rowcount
                        if not inserted:
                            continue
                        item = self.counts[split][lang]
                        item["documents"] += 1
                        for x,y in tokenizer.windows(text,context=context):
                            require(total_windows < max_windows, "window budget exceeded")
                            blob = np.asarray(x+[y[-1]],dtype="<u2").tobytes()
                            self._db.execute("INSERT INTO windows VALUES(?,?,?,?,?)",
                                             (split,ordinal,lang,blob,row["project_family"]))
                            h.update(canonical([ordinal,lang,key,len(blob)]))
                            h.update(blob)
                            ordinal += 1
                            total_windows += 1
                            item["windows"] += 1
                            item["tokens"] += len(y)
                hashes[split] = h.hexdigest()
                self._db.commit()
            require(all(item["windows"] for split in self.counts.values()
                        for item in split.values()), "missing clean selected language in a split")
            self._metadata = dict(policy=POLICY, tokenizer=tokenizer.SCHEMA,
                order=ORDER, batches=sorted(pins), corpus=db.manifest(),
                excluded_families=deepcopy(getattr(db,"forge_omitted",{})),
                languages=list(self.languages), context=context, batch_size=batch_size,
                seed=seed, numpy=np.__version__, hashes=hashes, counts=deepcopy(self.counts),
                max_doc_bytes=max_doc_bytes,max_index_mib=max_index_mib,max_windows=max_windows)
            self._n = sum(item["windows"] for item in self.counts["train"].values())
            self._batches = (self._n+batch_size-1)//batch_size
            self._db.execute("PRAGMA query_only=ON")
        except BaseException:
            self.close()
            raise

    def close(self):
        self._db.close()

    def metadata(self):
        return deepcopy(self._metadata)

    def position(self, step):
        require(type(step) is int and step >= 0, "invalid training step")
        epoch, batch = divmod(step,self._batches)
        return dict(epoch=epoch,offset=batch*self.batch_size)

    def _permutation(self, epoch):
        # Affine permutation modulo n: each window once per epoch, O(1) state.
        # Not a uniform permutation of all possible orders.
        d = sha256(canonical([ORDER,self.seed,epoch])).digest()
        a = int.from_bytes(d[:16],"big") % self._n
        while math.gcd(a,self._n) != 1:
            a = (a+1) % self._n
        b = int.from_bytes(d[16:],"big") % self._n
        return a,b

    @staticmethod
    def _pair(blob):
        ids = np.frombuffer(blob,dtype="<u2").astype(np.int64)
        return ids[:-1],ids[1:]

    def _pad(self, blobs):
        return tokenizer.padded_batch((self._pair(blob) for blob in blobs),
                            context=self.context,max_examples=self.batch_size)

    def batch(self, step):
        pos = self.position(step)
        a,b = self._permutation(pos["epoch"])
        ix = ((a*i+b)%self._n for i in range(pos["offset"],
                                          min(pos["offset"]+self.batch_size,self._n)))
        blobs = [self._db.execute("SELECT ids FROM windows WHERE split='train' AND ordinal=?",
                                  (i,)).fetchone()[0] for i in ix]
        return self._pad(blobs)

    def heldout(self, split, language, *, limit=None, coverage=None):
        return family_heldout(self,split,language,instruction=False,limit=limit,coverage=coverage)


class LanguageTrainer:
    def __init__(self, index, config, *, seed, lr):
        require(isinstance(index,SequenceIndex) and isinstance(config,TransformerConfig)
                and config.context == index.context, "incompatible language index")
        config.check_batch(index.batch_size,index.context)
        self.index, self.seed, self.lr = index,seed,lr
        self.model = CausalLanguageModel(config,seed=seed)
        self.optimizer = Adam(self.model.named_parameters(),lr=lr,max_grad_norm=1.)

    def _contract(self):
        return dict(schema=SCHEMA,architecture=self.model.architecture(),
                    dataset=self.index.metadata(),model_seed=self.seed)

    def snapshot(self):
        step = self.optimizer.steps
        return dict(**self._contract(),step=step,cursor=self.index.position(step),
                    model=self.model.state_dict(),optimizer=self.optimizer.state_dict())

    def save(self, path):
        return campaign.save(path,self.snapshot())

    def restore(self, path, pin, *, max_checkpoint_mib=128):
        require(isinstance(pin,str) and re.fullmatch("[0-9a-f]{64}",pin),
                "trusted checkpoint pin required")
        from .forge_lm_inference import read_checkpoint
        doc = read_checkpoint(path,pin,max_mib=max_checkpoint_mib)
        c = self._contract()
        require(isinstance(doc,dict) and set(doc) == set(c)|{"step","cursor","model","optimizer"}
                and all(canonical(doc[k]) == canonical(v) for k,v in c.items())
                and canonical(doc["cursor"]) == canonical(self.index.position(doc["step"]))
                and isinstance(doc["optimizer"],dict)
                and doc["optimizer"].get("step") == doc["step"], "incompatible language checkpoint")
        fresh = LanguageTrainer(self.index,self.model.config,seed=self.seed,lr=self.lr)
        fresh.model.load_state_dict(doc["model"])
        fresh.optimizer.load_state_dict(doc["optimizer"])
        require(canonical(fresh.snapshot()) == canonical(doc), "noncanonical language checkpoint")
        return fresh

    def run(self, *, steps, directory, checkpoint_every, seconds=None, on_checkpoint=None, controller=None, weight_decay=0.):
        positive(steps)
        positive(checkpoint_every)
        require(seconds is None or (type(seconds) in (int,float) and math.isfinite(seconds)
                                    and seconds > 0), "invalid time budget")
        require(on_checkpoint is None or callable(on_checkpoint), "invalid checkpoint callback")
        start = self.optimizer.steps
        health = GradientHealth()
        tokens = windows = 0
        loss_sum = 0.
        deadline = None if seconds is None else time.monotonic()+seconds
        path = pin = None
        def publish():
            path = Path(directory)/f"step-{self.optimizer.steps:012d}.json"
            if controller is not None:
                controller.evaluate(self)
            pin = self.save(path)
            if controller is not None:
                controller.record(path,pin)
            if on_checkpoint is not None:
                on_checkpoint(path,pin)
            return path,pin
        for i in range(steps):
            if i and deadline is not None and time.monotonic() >= deadline:
                break
            x,y,lengths = self.index.batch(self.optimizer.steps)
            loss = self.model.loss(x,y,lengths=lengths)
            n = int(lengths.sum())
            value = float(loss.data)
            loss.backward()
            health.observe(self.optimizer.step(weight_decay=weight_decay,observe_layers=health.observe_layers))
            tokens += n
            windows += len(x)
            loss_sum += value*n
            del loss,x,y,lengths
            if (i+1)%checkpoint_every == 0:
                path,pin = publish()
                if controller is not None and controller.stopped:
                    break
        end = self.optimizer.steps
        if (end-start)%checkpoint_every:
            path,pin = publish()
        return dict(start_step=start,step=end,checkpoint=str(path),sha256=pin,gradient_health=health.report(),
                    **_metrics(tokens,loss_sum,windows))

    def evaluate(self, split, *, max_batches_per_language=None):
        require(split in ("validation","test"),"reserved evaluation split required")
        if max_batches_per_language is not None:
            positive(max_batches_per_language)
        groups = {}
        n_total = w_total = 0
        loss_total = 0.
        for language in self.index.languages:
            n = w = 0
            total = 0.
            families = {}
            for x,y,lengths in self.index.heldout(split,language,limit=max_batches_per_language,coverage=families):
                count = int(lengths.sum())
                value = float(self.model.loss(x,y,lengths=lengths,training=False).data)
                total += value*count
                n += count
                w += len(x)
            expected = self.index.counts[split][language]["tokens"]
            groups[language] = dict(**_metrics(n,total,w),families=families,available_tokens=expected,complete=n==expected)
            n_total += n
            w_total += w
            loss_total += total
        return dict(split=split,groups=groups,complete=all(g["complete"] for g in groups.values()),
                    **_metrics(n_total,loss_total,w_total))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--batch",nargs=2,action="append",required=True,metavar=("DIR","PIN"))
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--languages",nargs="+",choices=sorted(PROFILES),default=sorted(PROFILES))
    p.add_argument("--exclude-family",action="append",default=[])
    for name,default in (("context",64),("width",32),("heads",4),("hidden",64),
                         ("layers",2),("batch-size",2),("seed",42),
                         ("max-doc-bytes",1_048_576),("max-index-mib",512),
                         ("max-windows",10_000_000),("max-checkpoint-mib",128),("max-parameters",2_000_000),
                         ("max-score-elements",1_048_576),("max-work-elements",8_388_608)):
        p.add_argument("--"+name,type=int,default=default)
    p.add_argument("--lr",type=float,default=.001)
    p.add_argument("--steps",type=int,required=True)
    p.add_argument("--checkpoint-every",type=int,required=True)
    p.add_argument("--seconds",type=float)
    p.add_argument("--resume",nargs=2,metavar=("PATH","PIN"))
    p.add_argument("--evaluate-test",action="store_true")
    p.add_argument("--eval-batches-per-language",type=int)
    a = p.parse_args()
    cfg = TransformerConfig(context=a.context,width=a.width,heads=a.heads,hidden=a.hidden,
                            layers=a.layers,max_parameters=a.max_parameters,
                            max_score_elements=a.max_score_elements,max_work_elements=a.max_work_elements)
    cfg.check_batch(a.batch_size,a.context)
    positive(a.steps)
    positive(a.checkpoint_every)
    if a.eval_batches_per_language is not None:
        positive(a.eval_batches_per_language)
    db,pins = load_batches(a.batch,exclude_families=a.exclude_family)
    index = None
    try:
        index = SequenceIndex(db,pins,languages=a.languages,context=a.context,batch_size=a.batch_size,
                              seed=a.seed,max_doc_bytes=a.max_doc_bytes,max_index_mib=a.max_index_mib,
                              max_windows=a.max_windows)
    finally:
        db.db.close()
    try:
        trainer = LanguageTrainer(index,cfg,seed=a.seed,lr=a.lr)
        if a.resume:
            trainer = trainer.restore(*a.resume,max_checkpoint_mib=a.max_checkpoint_mib)
        a.output.mkdir(mode=0o700)
        report = trainer.run(steps=a.steps,directory=a.output,checkpoint_every=a.checkpoint_every,
            seconds=a.seconds,on_checkpoint=lambda path,pin:print(
                json.dumps({"checkpoint":str(path),"sha256":pin}),file=sys.stderr,flush=True))
        report.update(coverage=index.counts,validation=trainer.evaluate("validation",max_batches_per_language=a.eval_batches_per_language),promoted=False)
        if a.evaluate_test:
            report["test"] = trainer.evaluate("test",max_batches_per_language=a.eval_batches_per_language)
        print(json.dumps(report,allow_nan=False))
    finally:
        index.close()


if __name__ == "__main__":
    main()
