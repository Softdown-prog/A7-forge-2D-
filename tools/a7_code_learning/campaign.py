"""Resumable epoch checkpoints, private catalog and independent held-out evaluation."""
import math
import os
from pathlib import Path
import random
import resource
import tempfile
import time

from ..a7_execution_environment.workspace import canonical, digest, require
from ..a7_operator_engine.protocol import fields, positive
from .corpus import inputs, target, TASKS, SPLITS, decode
from .languages import PROFILES
from .network import Network, EOS, vector

SCHEMA = "A7_OPERATOR_CAMPAIGN_V1"


def config(task, languages, revision, seed=42, **kwargs):
    base = dict(schema=SCHEMA, architecture="hashed_tanh_v1", task=task, languages=languages,
                revision=revision, seed=seed, width=128, hidden=24, batch=8, lr=.12, momentum=.8,
                device="cpu", threshold=.5, max_tokens=128)
    fields({**base, **kwargs}, base)
    base.update(kwargs)
    validate(base)
    return base


def validate(c):
    fields(c, ("schema", "architecture", "task", "languages", "revision", "seed", "width",
               "hidden", "batch", "lr", "momentum", "device", "threshold", "max_tokens"))
    require(c["schema"] == SCHEMA and c["architecture"] == "hashed_tanh_v1"
            and c["task"] in TASKS and c["device"] in ("cpu", "cuda")
            and type(c["languages"]) is list and c["languages"]
            and len(set(c["languages"])) == len(c["languages"])
            and set(c["languages"]) <= PROFILES.keys(), "invalid campaign")
    require(isinstance(c["revision"], str) and len(c["revision"]) in (40, 64)
            and all(x in "0123456789abcdef" for x in c["revision"]), "invalid revision")
    require(type(c["seed"]) is int, "bad seed")
    for k in ("width", "hidden", "batch", "max_tokens"):
        positive(c[k])
    for k in ("lr", "momentum", "threshold"):
        require(type(c[k]) in (float, int) and math.isfinite(c[k]), "invalid hyperparameter")
    require(c["lr"] > 0 and 0 <= c["momentum"] < 1 and 0 <= c["threshold"] <= 1, "bad rates")


def save(path, doc):
    """Publish a complete immutable artifact, refusing concurrent overwrite."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    raw = canonical(doc)
    sha = digest(raw)
    with tempfile.NamedTemporaryFile(dir=path.parent) as f:
        f.write(canonical(dict(payload=doc, sha256=sha)))
        f.flush()
        os.fsync(f.fileno())
        os.link(f.name, path)
    directory = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)
    return sha


def load(path, expected=None):
    data = decode(Path(path).read_bytes())
    sha = digest(canonical(data["payload"]))
    require(sha == data["sha256"] and (expected is None or expected == sha), "corrupt artifact")
    return data["payload"]


def selected(db, config, split):
    for row in db.rows(split):
        if row["language"] in config["languages"] and config["task"] in row["targets"]:
            yield row


def examples(row, c):
    lang, src = row["language"], inputs(row)
    value = target(row, c["task"])
    if c["task"] in ("code", "patch"):
        for n in range(len(value)+1):
            yield vector(lang, src, c["width"], value[:n]), value[n:n+1] or EOS
    else:
        yield vector(lang, src, c["width"]), value


def evaluate(model, db, split):
    require(split in ("validation", "test"), "reserved split required")
    groups = {}
    total = correct = skipped = 0
    c = model.config
    for row in selected(db, c, split):
        output, _ = model.predict(row["language"], inputs(row), c["threshold"], c["max_tokens"])
        hit = output == target(row, c["task"])
        item = groups.setdefault(row["language"] + "/" + row["category"],
                                 dict(total=0, correct=0, abstained=0))
        item["total"] += 1
        item["correct"] += hit
        item["abstained"] += output is None
        correct += hit
        total += 1
        skipped += output is None
    require(total, "empty evaluation")
    return dict(split=split, n=total, accuracy=correct/total, abstained=skipped, groups=groups)


def train(db, directory, c, epochs, resume=None, expected=None):
    """Bounded-memory shuffle in batches. Stop/resume at the last committed epoch."""
    validate(c)
    positive(epochs)
    manifest = db.manifest()
    require(all(manifest[s]["count"] for s in SPLITS), "missing split")
    rng = random.Random(c["seed"])
    state = None
    history = []
    if resume is not None:
        require(bool(expected), "trusted resume digest required")
        prev = load(resume, expected)
        require(prev["config"] == c and prev["dataset"] == manifest
                and prev["kind"] == "checkpoint", "incompatible resume")
        history, state, labels = prev["history"], prev["state"], prev["labels"]
        version, values, gaussian = prev["rng"]
        rng.setstate((version, tuple(values), gaussian))
    else:
        labels = set()
        for row in selected(db, c, "train"):
            y = target(row, c["task"])
            if c["task"] in ("code", "patch"):
                labels.update(y)
                labels.add(EOS)
            else:
                labels.add(y)
        require(len(labels) >= 2, "insufficient training vocabulary")
        labels = sorted(labels)
    model = Network(c, labels, state)
    initial = digest(canonical(model.state(False)["weights"]))
    for epoch in range(len(history)+1, len(history)+epochs+1):
        start, cpu = time.monotonic(), time.process_time()
        count, loss = 0, 0.
        buf = []
        def batches():
            for row in selected(db, c, "train"):
                for pair in examples(row, c):
                    buf.append(pair)
                    if len(buf) >= c["batch"] * 4:
                        rng.shuffle(buf)
                        while buf:
                            yield [buf.pop() for _ in range(c["batch"])]
            rng.shuffle(buf)
            while buf:
                yield [buf.pop() for _ in range(min(len(buf), c["batch"]))]
        for batch in batches():
            loss += model.update(batch)*len(batch)
            count += len(batch)
        validation = evaluate(model, db, "validation")
        overfit = bool(history and validation["accuracy"] < history[-1]["validation"]["accuracy"]
                       and loss/count < history[-1]["loss"])
        history.append(dict(epoch=epoch, loss=loss/count, validation=validation,
                            possible_overfit=overfit, examples=count))
        state = model.state()
        doc = dict(kind="checkpoint", config=c, dataset=manifest, labels=labels, state=state,
                   rng=rng.getstate(), history=history, promoted=False,
                   weights_sha256=digest(canonical(state["weights"])), initial_sha256=initial,
                   resources=dict(seconds=time.monotonic()-start, cpu_seconds=time.process_time()-cpu,
                                  peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
        path = Path(directory) / f"epoch-{epoch:08}.json"
        sha = save(path, doc)
    return path, sha


def restore(path, expected):
    doc = load(path, expected)
    validate(doc["config"])
    require(doc["weights_sha256"] == digest(canonical(doc["state"]["weights"])), "bad weights")
    return Network(doc["config"], doc["labels"], doc["state"])


def export(path, expected, output):
    doc = load(path, expected)
    model = restore(path, expected)
    return save(output, dict(kind="inference", config=model.config, labels=model.labels,
                             state=model.state(False), weights_sha256=doc["weights_sha256"],
                             checkpoint=expected, promoted=False))


def catalog(directory):
    for path in sorted(Path(directory).glob("epoch-*.json")):
        d = load(path)
        yield dict(path=path.name, config=d["config"], dataset=d["dataset"],
                   sha256=digest(canonical(d)), weights_sha256=d["weights_sha256"],
                   latest=d["history"][-1], resources=d["resources"], promoted=False)


def compare(left, right):
    require(left["dataset"] == right["dataset"] and
            all(left["config"][k] == right["config"][k] for k in ("languages", "task", "threshold")),
            "different evaluation")
    return right["latest"]["validation"]["accuracy"] - left["latest"]["validation"]["accuracy"]
