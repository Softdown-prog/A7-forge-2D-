"""Offline reviewed V2 shape experiment, separate from the permanent V1 campaign."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import re

from . import neural_engine as eng

CORPUS = "A7_NATIVE_REVIEWED_CORPUS_V1"
REVIEW = "A7_NATIVE_MASK_REVIEW_V1"
VERSION = "a7-drive-visual-v2-pilot"
ORIGIN = "native-mask-centered-grid-v2"
MODEL = "a7-shape-grid-v1"
CHECKPOINT = "A7_NATIVE_NEURAL_CHECKPOINT_V1"
REPORT = "A7_NATIVE_NEURAL_EVALUATION_V1"
SPLITS = ("train","validation","test")
SEED, LR, BATCH = 729, .05, 8
MAX_STEPS = 480
MAX_BYTES = 2*1024**2


def digest(value):
    # Same canonical JSON as native_visual_review.
    return sha256(json.dumps(value,sort_keys=True,ensure_ascii=False,
        separators=(",",":"),allow_nan=False).encode("utf-8")).hexdigest()


def hashed(body, field):
    return {**body,field:digest(body)}


def check_hash(obj, field, expected):
    if not isinstance(obj,dict) or obj.get(field)!=expected or digest(
            {k:v for k,v in obj.items() if k!=field})!=expected:
        raise ValueError("Artifact identity mismatch")


def is_sha(value):
    return isinstance(value,str) and re.fullmatch("[0-9a-f]{64}",value) is not None


def unit(value):
    return type(value) in (int,float) and math.isfinite(value) and 0<=value<=1


def validate(corpus, expected):
    check_hash(corpus,"corpusSha256",expected)
    if (corpus.get("contract")!=CORPUS or corpus.get("extractorVersion")!=VERSION
            or corpus.get("descriptorOrigin")!=ORIGIN or corpus.get("descriptorModel")!=MODEL
            or corpus.get("reviewedForOfflineExperiment") is not True
            or corpus.get("runtimePromotion") is not False or corpus.get("artApproved") is not False):
        raise ValueError("Expected reviewed native V2 corpus")
    rows=corpus["examples"]
    if not isinstance(rows,list) or not 15<=len(rows)<=512:
        raise ValueError("Invalid corpus size")
    splits={s:[] for s in SPLITS}
    families,sources,vectors={},set(),set()
    for row in rows:
        if set(row)!={"sourceSha256","family","split","reviewSha256","review","vector"}:
            raise ValueError("Unexpected corpus row fields")
        source,family,split=row["sourceSha256"],row["family"],row["split"]
        if not is_sha(source) or source in sources:
            raise ValueError("Duplicate or invalid source")
        if not isinstance(family,str) or not re.fullmatch("[a-z][a-z0-9_-]{0,79}",family) or split not in SPLITS:
            raise ValueError("Invalid family or split")
        if families.setdefault(family,split)!=split:
            raise ValueError("Family crosses splits")
        receipt=row["review"]
        if (not is_sha(row["reviewSha256"]) or digest(receipt)!=row["reviewSha256"]
                or receipt.get("contract")!=REVIEW or receipt.get("sourceSha256")!=source
                or receipt.get("extractorVersion")!=VERSION or receipt.get("descriptorOrigin")!=ORIGIN
                or receipt.get("passedMetrics") is not True or receipt.get("artApproved") is not False
                or not is_sha(receipt.get("reportSha256")) or not is_sha(receipt.get("maskSha256"))):
            raise ValueError("Invalid review receipt")
        metrics=receipt["metrics"]
        if not unit(metrics.get("iou")) or not unit(metrics.get("boundaryF1")):
            raise ValueError("Invalid review metrics")
        annotation=receipt.get("annotationSha256")
        if annotation is None:
            if metrics["iou"]!=1:
                raise ValueError("Alpha review failed")
        elif (not is_sha(annotation) or metrics["iou"]<.90 or metrics["boundaryF1"]<.90
                or metrics.get("enclosedDifferencePixels")!=0):
            raise ValueError("Annotation review failed")
        vector=row["vector"]
        if (not isinstance(vector,list) or len(vector)!=36 or not all(unit(v) for v in vector)
                or not .99<=sum(v*v for v in vector)<=1.01):
            raise ValueError("Invalid normalized descriptor")
        vector_id=tuple(vector)
        if vector_id in vectors:
            raise ValueError("Duplicate descriptor")
        vectors.add(vector_id)
        sources.add(source)
        splits[split].append(row)
    counts={s:len(splits[s]) for s in SPLITS}
    if (counts["train"]<9 or counts["validation"]<3 or counts["test"]<3
            or counts!=corpus.get("counts") or len(families)!=corpus.get("familyCount")):
        raise ValueError("Invalid split counts")
    return {s:sorted(rows,key=lambda r:(r["family"],r["sourceSha256"])) for s,rows in splits.items()}


def mean_vector(rows):
    return [sum(r["vector"][i] for r in rows)/len(rows) for i in range(36)]


def error(pred,target):
    return sum((a-b)**2 for a,b in zip(pred,target,strict=True))/36


def measure(rows,predict):
    by_family=defaultdict(list)
    for row in rows:
        value=error(predict(row["vector"]),row["vector"])
        if not math.isfinite(value):
            raise ValueError("Nonfinite MSE")
        by_family[row["family"]].append(value)
    values=[v for family in by_family.values() for v in family]
    return {"sources":len(values),"families":len(by_family),
            "mse":sum(values)/len(values),
            "familyMacroMSE":sum(sum(v)/len(v) for v in by_family.values())/len(by_family)}


def check_checkpoint(cp,corpus_sha):
    check_hash(cp,"checkpointSha256",cp.get("checkpointSha256"))
    if (cp.get("contract")!=CHECKPOINT or cp.get("corpusSha256")!=corpus_sha
            or cp.get("engine")!=eng.ENGINE or cp.get("backend") not in ("numpy","python")
            or cp.get("seed")!=SEED or cp.get("learningRate")!=LR or cp.get("batch")!=BATCH
            or cp.get("artApproved") is not False or cp.get("runtimePromotion") is not False
            or type(cp.get("limit")) is not int or type(cp.get("step")) is not int
            or not 1<=cp["step"]<=cp["limit"]<=MAX_STEPS or not eng.valid_weights(cp.get("weights"))):
        raise ValueError("Incompatible native experiment checkpoint")


def advance(corpus,expected,limit,steps=10,previous=None,backend=None):
    splits=validate(corpus,expected)
    if type(limit) is not int or not 1<=limit<=MAX_STEPS or type(steps) is not int or not 1<=steps<=10:
        raise ValueError("Invalid experiment budget")
    start=0
    weights=eng.initial_weights(SEED)
    if previous is not None:
        check_checkpoint(previous,expected)
        if previous["limit"]!=limit:
            raise ValueError("Fixed experiment budget changed")
        start,weights=previous["step"],previous["weights"]
    if start>=limit:
        raise ValueError("Experiment already complete")
    backend=backend or eng.select_backend()
    model=eng.make_engine(backend,weights)
    rows=[r["vector"] for r in splits["train"]]
    end=min(start+steps,limit)
    for step in range(start,end):
        model.step([rows[(step*BATCH+i)%len(rows)] for i in range(BATCH)],LR)
    weights=model.export()
    # Measure independently in pure Python, and never evaluate test here.
    evaluator=eng.PythonEngine(weights)
    mean=mean_vector(splits["train"])
    valid=measure(splits["validation"],lambda x:evaluator.forward(x)[-1])
    baseline=measure(splits["validation"],lambda _:mean)
    body={"contract":CHECKPOINT,"corpusSha256":expected,"engine":eng.ENGINE,"backend":backend,
          "seed":SEED,"learningRate":LR,"batch":BATCH,"step":end,"limit":limit,
          "parentCheckpointSha256":previous["checkpointSha256"] if previous else None,
          "weights":weights,"validation":valid,"validationMeanBaseline":baseline,
          "artApproved":False,"runtimePromotion":False}
    return hashed(body,"checkpointSha256")


def evaluate(corpus,expected,cp,expected_checkpoint):
    splits=validate(corpus,expected)
    check_checkpoint(cp,expected)
    if cp["checkpointSha256"]!=expected_checkpoint or cp["step"]!=cp["limit"]:
        raise ValueError("Evaluation requires exact completed experiment")
    mean=mean_vector(splits["train"])
    initial=eng.PythonEngine(eng.initial_weights(SEED))
    final=eng.PythonEngine(cp["weights"])
    metrics={}
    for split in ("validation","test"):
        rows=splits[split]
        metrics[split]={"meanBaseline":measure(rows,lambda _:mean),
                        "untrained":measure(rows,lambda x:initial.forward(x)[-1]),
                        "trained":measure(rows,lambda x:final.forward(x)[-1])}
    test=metrics["test"]
    wins=all(test["trained"][key]<test["meanBaseline"][key] and
             test["trained"][key]<test["untrained"][key] for key in ("mse","familyMacroMSE"))
    return hashed({"contract":REPORT,"corpusSha256":expected,"checkpointSha256":expected_checkpoint,
                   "steps":cp["step"],"metrics":metrics,"beatsBothBaselinesOnTest":wins,
                   "artApproved":False,"runtimePromotion":False},"reportSha256")


def read(path):
    with Path(path).open("rb") as stream:
        raw=stream.read(MAX_BYTES+1)
    if not 0<len(raw)<=MAX_BYTES:
        raise ValueError("Input exceeds budget")
    return json.loads(raw)


def write(path,value):
    raw=json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if len(raw)>MAX_BYTES:
        raise ValueError("Output exceeds budget")
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ("train","evaluate"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--corpus",required=True,type=Path)
        cmd.add_argument("--corpus-sha",required=True)
        cmd.add_argument("--output",required=True,type=Path)
        if name=="train":
            cmd.add_argument("--limit",required=True,type=int)
            cmd.add_argument("--steps",type=int,default=10)
            cmd.add_argument("--resume",type=Path)
        else:
            cmd.add_argument("--checkpoint",required=True,type=Path)
            cmd.add_argument("--checkpoint-sha",required=True)
    args=parser.parse_args()
    try:
        corpus=read(args.corpus)
        if args.command=="train":
            result=advance(corpus,args.corpus_sha,args.limit,args.steps,
                           read(args.resume) if args.resume else None)
            summary={k:result[k] for k in ("step","limit","backend","checkpointSha256","validation")}
        else:
            result=evaluate(corpus,args.corpus_sha,read(args.checkpoint),args.checkpoint_sha)
            summary=result
        write(args.output,result)
        print(json.dumps(summary,allow_nan=False))
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,"Native neural experiment failed ("+type(exc).__name__+"): "+str(exc)+"\n")


if __name__=="__main__":
    main()
