"""Experimental CPU file-level repair localization; no patch generation or execution."""
import argparse
from contextlib import contextmanager
import hashlib
from itertools import zip_longest
import json
from pathlib import Path

from ..a7_execution_environment.workspace import canonical, digest, require
from ..a7_operator_engine.protocol import positive
from . import campaign, corpus
from .network import Network, vector

SCHEMA = "A7_FILE_LOCALIZER_V1"
LABELS = ["clean", "repair"]


def _observed(report, expected):
    require(report["passed"] is expected and report["reason"] == "completed"
            and report["removed"] is True, "inconclusive verification")


def supervision(row, proof):
    """Derive labels only from pinned evidence, not from names or module positions."""
    sources = dict(corpus.inputs(row))
    require(len(sources) == len(row["inputs"]) == 3, "expected three distinct files")
    require(row["language"] in ("python", "typescript") and row["category"] in ("clean", "multi_logic")
            and proof["schema"] == "A7_CODE_FORGE_CHAIN_EVIDENCE_V1"
            and row["validation"]["evidence"] == digest(canonical(proof))
            and proof["family"] == row["project_family"] and proof["category"] == row["category"]
            and type(proof["index"]) is int and proof["index"] >= 0
            and row["sample_id"] == f'{proof["family"]}-{proof["index"]}-{proof["category"]}'
            and proof["sources_sha256"] == digest(canonical(sources)), "unbound chain evidence")
    require(len(proof["reference"]) == len(proof["observed"]) == 2, "incomplete checks")
    for report in proof["reference"]:
        _observed(report, True)
    _observed(proof["observed"][0], True)
    _observed(proof["observed"][1], row["category"] == "clean")
    require("patch" not in row["targets"], "unexpected legacy patch")
    if row["category"] == "clean":
        require("repair" not in proof and "partial_repairs" not in proof
                and proof["observed"] == proof["reference"], "unexpected clean evidence")
        return [], digest(canonical(sources))
    bundle = proof["repair"]
    require(bundle["schema"] == "A7_CODE_FORGE_MULTI_REPAIR_V1" and len(bundle["edits"]) == 2,
            "invalid repair bundle")
    changed = {}
    for edit in bundle["edits"]:
        path, text = edit["path"], edit["text"]
        require(path in sources and path not in changed and text != sources[path]
                and edit["before_sha256"] == digest(sources[path].encode())
                and edit["after_sha256"] == digest(text.encode()), "unbound repair")
        changed[path] = text
    partials = proof["partial_repairs"]
    require(len(partials) == 2 and {p["repaired_path"] for p in partials} == set(changed),
            "missing partial repair evidence")
    for partial in partials:
        path = partial["repaired_path"]
        require(partial["sources_sha256"] == digest(canonical(dict(sources, **{path:changed[path]}))),
                "unbound partial repair")
        _observed(partial["observed"], False)
    return sorted(changed), digest(canonical(dict(sources, **changed)))


@contextmanager
def batch(directory, pin):
    """Load one independently approved, pinned complete chains batch into temporary SQLite."""
    require(bool(pin), "independent manifest digest required")
    directory = Path(directory)
    manifest = campaign.load(directory/"manifest.json", pin)
    require(manifest["schema"] == "A7_CODE_FORGE_BATCH_V1" and manifest["profile"] == "chains"
            and manifest["training_started"] is False and manifest["promoted"] is False,
            "not a complete chains batch")
    db = corpus.Corpus("")
    try:
        db.db.execute("CREATE TABLE localization(id TEXT PRIMARY KEY, pair TEXT, category TEXT, "
                      "paths TEXT, clean_sha TEXT, proof_sha TEXT, UNIQUE(pair,category))")
        hashes = [hashlib.sha256(), hashlib.sha256()]
        with (directory/"samples.jsonl").open("rb") as a, (directory/"evidence.jsonl").open("rb") as b:
            for raw, evidence in zip_longest(a,b):
                require(raw is not None and evidence is not None, "missing paired record")
                row, proof = corpus.decode(raw), corpus.decode(evidence)
                require(row["revision"] == manifest["revision"], "revision mismatch")
                db.ingest([row], manifest["licenses"])
                paths, clean_sha = supervision(row, proof)
                pair = row["project_family"] + ":" + str(proof["index"])
                with db.db:
                    db.db.execute("INSERT INTO localization VALUES(?,?,?,?,?,?)",
                                  (row["sample_id"],pair,row["category"],json.dumps(paths),clean_sha,
                                   digest(canonical(dict(reference=proof["reference"],test=proof["test"])))) )
                hashes[0].update(raw)
                hashes[1].update(evidence)
        require(hashes[0].hexdigest() == manifest["samples_sha256"]
                and hashes[1].hexdigest() == manifest["evidence_sha256"]
                and db.manifest() == manifest["splits"], "batch digest mismatch")
        require(all(manifest["splits"][s]["count"] for s in corpus.SPLITS), "missing partition")
        mismatch = db.db.execute("SELECT pair FROM localization GROUP BY pair HAVING count(*)<>2 "
                                 "OR count(DISTINCT clean_sha)<>1 OR count(DISTINCT proof_sha)<>1 LIMIT 1").fetchone()
        require(mismatch is None, "unmatched clean reference")
        yield db
    finally:
        db.db.close()


def _items(db, split):
    for row in db.rows(split):
        (raw,) = db.db.execute("SELECT paths FROM localization WHERE id=?", (row["sample_id"],)).fetchone()
        yield row["language"], corpus.inputs(row), set(json.loads(raw))


def _features(language, sources, width):
    require(language in ("python", "typescript") and len(sources) >= 2
            and len({p for p,_ in sources}) == len(sources), "invalid project")
    for i,(path,text) in enumerate(sources):
        # No position or path-name feature. Other files provide separate context.
        own = vector(language,[(path,text)],width)
        context = vector(language,sources[:i]+sources[i+1:],width)
        yield path, own+context


def suggest(model, language, sources, threshold):
    require(.5 <= threshold <= 1, "invalid threshold")
    features = list(_features(language,list(sources),model.config["width"]//2))
    _, probs = model.forward(model.xp.asarray([x for _,x in features]))
    files = []
    for (path,_), p in zip(features,probs):
        score = float(p[model.ids["repair"]])
        confidence = max(score,1-score)
        files.append(dict(path=path,repair_score=score,
                          decision=None if confidence < threshold else "repair" if score >= .5 else "clean"))
    pending = any(x["decision"] is None for x in files)
    return dict(files=files, suggested_paths=None if pending else [x["path"] for x in files if x["decision"]=="repair"],
                decision_required=pending, execution_authorized=False, publication_authorized=False)


def evaluate(model, db, split, threshold):
    require(split in ("validation","test"), "held-out split required")
    result = dict(projects=0,exact=0,abstained=0,files=0,file_correct=0,file_abstained=0,
                  true_positive=0,false_positive=0,false_negative=0,baseline_clean_exact=0,
                  baseline_dependencies_exact=0)
    for lang,sources,truth in _items(db,split):
        output = suggest(model,lang,sources,threshold)
        predicted = output["suggested_paths"]
        result["projects"] += 1
        result["exact"] += predicted is not None and set(predicted)==truth
        result["abstained"] += predicted is None
        result["baseline_clean_exact"] += not truth
        result["baseline_dependencies_exact"] += {p for p,_ in sources[1:]}==truth
        for f in output["files"]:
            expected = f["path"] in truth
            decision = f["decision"]
            result["files"] += 1
            result["file_correct"] += decision == ("repair" if expected else "clean")
            result["file_abstained"] += decision is None
            result["true_positive"] += decision == "repair" and expected
            result["false_positive"] += decision == "repair" and not expected
            result["false_negative"] += decision != "repair" and expected
    require(result["projects"] > 0,"empty evaluation")
    return result


def train(directory, pin, output, epochs, *, resume=None, resume_pin=None, seed=42, threshold=.55):
    """Deterministic sequential minibatches; resume from a pinned epoch checkpoint."""
    positive(epochs)
    require(type(seed) is int and .5 <= threshold <= 1, "invalid configuration")
    config = dict(device="cpu", width=256, hidden=24, seed=seed, momentum=.8, lr=.12, task="file_localization")
    with batch(directory,pin) as db:
        manifest = db.manifest()
        state, history = None, []
        if resume is not None:
            require(bool(resume_pin), "independent checkpoint digest required")
            prior = campaign.load(resume,resume_pin)
            require(prior["schema"]==SCHEMA and prior["batch"]==pin and prior["dataset"]==manifest
                    and prior["config"]==config and prior["threshold"]==threshold
                    and prior["labels"]==LABELS and prior["promoted"] is False, "incompatible checkpoint")
            state, history = prior["state"],prior["history"]
        model = Network(config,LABELS,state)
        initial = digest(canonical(model.state(False)["weights"]))
        for epoch in range(len(history)+1,len(history)+epochs+1):
            n, loss, buf = 0, 0., []
            for lang,sources,truth in _items(db,"train"):
                for path,feature in _features(lang,sources,config["width"]//2):
                    buf.append((feature,"repair" if path in truth else "clean"))
                    if len(buf)==8:
                        loss += model.update(buf)*len(buf)
                        n += len(buf)
                        buf=[]
            if buf:
                loss += model.update(buf)*len(buf)
                n += len(buf)
            require(n>0,"empty training partition")
            history.append(dict(epoch=epoch,examples=n,loss=loss/n,validation=evaluate(model,db,"validation",threshold)))
            doc = dict(schema=SCHEMA, batch=pin,dataset=manifest,config=config,threshold=threshold,labels=LABELS,
                       state=model.state(),history=history,promoted=False,initial_sha256=initial,
                       weights_sha256=digest(canonical(model.state(False)["weights"])))
            path = Path(output)/f"localizer-{epoch:08}.json"
            sha = campaign.save(path,doc)
        return dict(path=str(path),sha256=sha,weights_changed=doc["weights_sha256"]!=initial,
                    steps=model.steps,validation=history[-1]["validation"],promoted=False)


def restore(path,pin):
    require(bool(pin),"independent checkpoint digest required")
    doc = campaign.load(path,pin)
    require(doc["schema"]==SCHEMA and doc["config"]["task"]=="file_localization" and doc["labels"]==LABELS
            and doc["weights_sha256"]==digest(canonical(doc["state"]["weights"])),"invalid localization checkpoint")
    return Network(doc["config"],LABELS,doc["state"]),doc


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="action",required=True)
    t=sub.add_parser("train")
    t.add_argument("batch",type=Path)
    t.add_argument("pin")
    t.add_argument("output",type=Path)
    t.add_argument("--epochs",type=int,required=True)
    t.add_argument("--resume",type=Path)
    t.add_argument("--resume-pin")
    e=sub.add_parser("evaluate")
    e.add_argument("batch",type=Path)
    e.add_argument("pin")
    e.add_argument("checkpoint",type=Path)
    e.add_argument("checkpoint_pin")
    a=parser.parse_args()
    if a.action=="train":
        result=train(a.batch,a.pin,a.output,a.epochs,resume=a.resume,resume_pin=a.resume_pin)
    else:
        model,doc=restore(a.checkpoint,a.checkpoint_pin)
        require(doc["batch"]==a.pin,"different batch")
        with batch(a.batch,a.pin) as db:
            result=evaluate(model,db,"test",doc["threshold"])
    print(json.dumps(result,allow_nan=False))


if __name__=="__main__":
    main()
