"""Offline supervised part recognition; shape-only and explicitly bounded context."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import math
import random
from pathlib import Path

from . import neural_engine as eng
from . import native_neural as io
from visitor_forge_2d import source_semantic_parts as parts
from visitor_forge_2d import source_part_detector as detector
from visitor_forge_2d import reference_recognition as rec
from visitor_forge_2d import semantic_knowledge as sem

MODEL = "A7_SUPERVISED_PART_CLASSIFIER_V1"
CONTEXT = "A7_PART_PARENT_CONTEXT_V1"
SEED, BATCH, LR, L2 = 729, 16, .5, .001
MAX_STEPS, MAX_LABELS = 240, 32
MIN_SCORE, MIN_MARGIN, MIN_SHAPE = .60, .15, .90


def box(value, size):
    if (not isinstance(size,list) or len(size)!=2 or
            any(type(v) is not int or not 1<=v<=4096 for v in size)
            or not isinstance(value,list) or len(value)!=4
            or any(type(v) is not int for v in value)
            or not 0<=value[0]<value[2]<=size[0] or not 0<=value[1]<value[3]<=size[1]):
        raise ValueError("Invalid native context bounds")
    return value


def features(vector, bounds, size, parent=None):
    if len(vector)!=36 or any(not io.unit(v) for v in vector) or not .99<=sum(v*v for v in vector)<=1.01:
        raise ValueError("Invalid shape descriptor")
    x,y,r,b=box(bounds,size)
    if parent is None:
        return list(vector)
    px,py,pr,pb=box(parent,size)
    if not px<=x<r<=pr or not py<=y<b<=pb:
        raise ValueError("Part outside annotated parent")
    w,h=pr-px,pb-py
    return list(vector)+[(x+r-2*px)/(2*w),(y+b-2*py)/(2*h),
                         (r-x)/w,(b-y)/h,((r-x)*(b-y))/(w*h),w/max(w,h)]


def prepare(corpus, expected, context=None, context_sha=None):
    rows=parts.validate(corpus,expected)
    parents={}
    if context is not None:
        if (context.get("contract")!=CONTEXT or context.get("corpusSha256")!=expected
                or context.get("contextSha256")!=context_sha
                or sem.digest({k:v for k,v in context.items() if k!="contextSha256"})!=context_sha):
            raise ValueError("Context identity mismatch")
        entries=context["entries"]
        if not isinstance(entries,list) or len(entries)!=len(rows):
            raise ValueError("Context must cover every reviewed part")
        for entry in entries:
            if set(entry)!={"reviewSha256","parentBox"} or entry["reviewSha256"] in parents:
                raise ValueError("Duplicate or invalid parent context")
            parents[entry["reviewSha256"]]=entry["parentBox"]
        if set(parents)!={r["reviewSha256"] for r in rows}:
            raise ValueError("Context must match exact reviews")
    elif context_sha is not None:
        raise ValueError("Missing context")
    splits={s:[] for s in parts.SPLITS}
    for row in rows:
        r=row["review"]
        parent=parents[row["reviewSha256"]] if context is not None else None
        if context is not None and parent is None:
            raise ValueError("Explicit parent required")
        x=features(r["vector"],r["box"],r["sourceSize"],parent)
        splits[row["split"]].append((row,x))
    for s in splits:
        splits[s].sort(key=lambda pair:(parts.label(pair[0]),pair[0]["family"],pair[0]["reviewSha256"]))
    labels=sorted({parts.label(r) for r,_ in splits["train"]})
    if not 2<=len(labels)<=MAX_LABELS:
        raise ValueError("Expected 2..32 training labels")
    for label in labels:
        if len({r["family"] for r,_ in splits["train"] if parts.label(r)==label})<2:
            raise ValueError("Each training label needs two independent families")
    for s in ("validation","test"):
        if len(set(labels)&{parts.label(r) for r,_ in splits[s]})<2:
            raise ValueError("Held-out split needs two shared labels")
    return rows,splits,labels


def softmax(logits):
    peak=max(logits)
    exp=[math.exp(v-peak) for v in logits]
    total=sum(exp)
    return [v/total for v in exp]


def probabilities(weights, x):
    return softmax([sum(a*b for a,b in zip(w[:-1],x,strict=True))+w[-1] for w in weights])


def python_step(weights, batch):
    grads=[[0.0]*len(w) for w in weights]
    for x,y in batch:
        scores=probabilities(weights,x)
        for j,p in enumerate(scores):
            delta=(p-(j==y))/len(batch)
            for k,v in enumerate(x):
                grads[j][k]+=delta*v
            grads[j][-1]+=delta
    return [[v-LR*(g+(L2*v if k<len(w)-1 else 0)) for k,(v,g) in enumerate(zip(w,gw,strict=True))]
            for w,gw in zip(weights,grads,strict=True)]


def numpy_step(weights,batch):
    import numpy as np
    w=np.asarray(weights,dtype=np.float64)
    x=np.asarray([v+[1.] for v,_ in batch],dtype=np.float64)
    scores=x@w.T
    scores-=scores.max(axis=1,keepdims=True)
    delta=np.exp(scores)
    delta/=delta.sum(axis=1,keepdims=True)
    delta[np.arange(len(batch)),[y for _,y in batch]]-=1
    grad=delta.T@x/len(batch)
    grad[:,:-1]+=L2*w[:,:-1]
    return (w-LR*grad).tolist()


def fit_weights(train,labels,dimensions,steps,backend):
    if backend not in ("python","numpy") or type(steps) is not int or not 1<=steps<=MAX_STEPS:
        raise ValueError("Invalid CPU training budget")
    weights=[[0.0]*(dimensions+1) for _ in labels]
    samples=[(x[:dimensions],labels.index(parts.label(r))) for r,x in train]
    rng=random.Random(SEED)
    rng.shuffle(samples)
    step_fn=numpy_step if backend=="numpy" else python_step
    for step in range(steps):
        batch=[samples[(step*BATCH+i)%len(samples)] for i in range(min(BATCH,len(samples)))]
        weights=step_fn(weights,batch)
    if not valid_weights(weights,len(labels),dimensions):
        raise ValueError("Nonfinite classifier weights")
    return weights


def valid_weights(weights,classes,dimensions):
    return (isinstance(weights,list) and len(weights)==classes and all(
        isinstance(row,list) and len(row)==dimensions+1 and all(
            type(v) in (float,int) and math.isfinite(v) and abs(v)<=1000 for v in row)
        for row in weights))


def predict(weights,labels,x,train_groups):
    ranked=sorted(zip(labels,probabilities(weights,x)),key=lambda p:(-p[1],p[0]))
    label,score=ranked[0]
    margin=score-ranked[1][1]
    nearest=max(rec.cosine(x[:36],v) for v in train_groups[label])
    accepted=score>=MIN_SCORE and margin>=MIN_MARGIN and nearest>=MIN_SHAPE
    return {"label":label if accepted else None,"status":"candidate" if accepted else "abstained",
            "topScore":score,"margin":margin,"nearestTrainingShape":nearest,
            "scores":[{"label":k,"softmax":v} for k,v in ranked[:3]],
            "artApproved":False,"runtimePromotion":False}


def metrics(rows,predict_label,known):
    by_role=defaultdict(Counter)
    by_family=defaultdict(Counter)
    totals=Counter()
    unknown=Counter()
    for row,x in rows:
        actual=parts.label(row)
        guess=predict_label(row,x)
        key="abstained" if guess is None else "correct" if guess==actual else "wrong"
        totals[key]+=1
        by_role[actual][key]+=1
        by_family[row["family"]][key]+=1
        if actual not in known:
            unknown[key]+=1
    count=len(rows)
    decided=totals["correct"]+totals["wrong"]
    return {**{k:totals[k] for k in ("correct","wrong","abstained")},
            "samples":count,"families":len(by_family),"coverage":decided/count,
            "accuracyAll":totals["correct"]/count,
            "accuracyDecided":totals["correct"]/decided if decided else None,
            "familyMacroAccuracy":sum(v["correct"]/sum(v.values()) for v in by_family.values())/len(by_family),
            "unknownSamples":sum(unknown.values()),"unknownAbstained":unknown["abstained"],
            "perRole":{k:dict(v) for k,v in sorted(by_role.items())}}


def train(corpus,expected,steps=MAX_STEPS,context=None,context_sha=None,backend=None):
    rows,splits,labels=prepare(corpus,expected,context,context_sha)
    backend=backend or eng.select_backend()
    variants={"shape":fit_weights(splits["train"],labels,36,steps,backend)}
    if context is not None:
        variants["context"]=fit_weights(splits["train"],labels,42,steps,backend)
    return io.hashed({"contract":MODEL,"corpusSha256":expected,"contextSha256":context_sha,
                      "labels":labels,"backend":backend,"steps":steps,"seed":SEED,
                      "weights":variants,"artApproved":False,"runtimePromotion":False},"modelSha256")


def checked(model,model_sha,expected,context_sha,labels):
    io.check_hash(model,"modelSha256",model_sha)
    if (model.get("contract")!=MODEL or model.get("corpusSha256")!=expected
            or model.get("contextSha256")!=context_sha or model.get("labels")!=labels
            or model.get("backend") not in ("numpy","python") or model.get("seed")!=SEED
            or type(model.get("steps")) is not int or not 1<=model["steps"]<=MAX_STEPS
            or model.get("artApproved") is not False or model.get("runtimePromotion") is not False
            or set(model["weights"])!=({"shape","context"} if context_sha is not None else {"shape"})):
        raise ValueError("Incompatible classifier artifact")
    for name,w in model["weights"].items():
        if not valid_weights(w,len(labels),42 if name=="context" else 36):
            raise ValueError("Invalid classifier weights")


def evaluate(corpus,expected,model,model_sha,split="validation",context=None,context_sha=None):
    rows,splits,labels=prepare(corpus,expected,context,context_sha)
    checked(model,model_sha,expected,context_sha,labels)
    if split not in ("validation","test"):
        raise ValueError("Expected held-out split")
    fitted=parts.fit(rows)
    groups=fitted[0]
    results={name:metrics(splits[split],lambda r,x:parts.recognize(x[:36],fitted,name)["label"],labels)
             for name in ("nearest","prototype")}
    for name,w in model["weights"].items():
        dimensions=42 if name=="context" else 36
        results["supervised_"+name]=metrics(splits[split],
            lambda r,x:predict(w,labels,x[:dimensions],groups)["label"],labels)
    return {"modelSha256":model_sha,"corpusSha256":expected,"split":split,
            "methods":results,"artApproved":False,"runtimePromotion":False}


def classify_proposal(corpus,expected,model,model_sha,report,proposal_id,
                      context=None,context_sha=None,parent=None):
    rows,_,labels=prepare(corpus,expected,context,context_sha)
    checked(model,model_sha,expected,context_sha,labels)
    if report.get("contract")!=detector.CONTRACT or report.get("reportSha256")!=sem.digest(
            {k:v for k,v in report.items() if k!="reportSha256"}):
        raise ValueError("Proposal report integrity mismatch")
    matches=[r for r in report["proposals"] if r["id"]==proposal_id]
    if len(matches)!=1:
        raise ValueError("Unknown proposal")
    row=matches[0]
    measured=rec.descriptor(row["mask24Hex"])
    if not measured or measured["vector"]!=row["vector"]:
        raise ValueError("Proposal descriptor mismatch")
    name="context" if parent is not None else "shape"
    if name not in model["weights"]:
        raise ValueError("No contextual model")
    x=features(row["vector"],row["box"],report["sourceSize"],parent)
    return {"modelSha256":model_sha,"proposalReportSha256":report["reportSha256"],
            "proposalId":proposal_id,"variant":name,
            **predict(model["weights"][name],labels,x,parts.fit(rows)[0]),
            "trainingEligible":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ("train","evaluate","predict"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--corpus",type=Path,required=True)
        cmd.add_argument("--corpus-sha",required=True)
        cmd.add_argument("--context",type=Path)
        cmd.add_argument("--context-sha")
        cmd.add_argument("--output",type=Path,required=True)
        if name=="train":
            cmd.add_argument("--steps",type=int,default=MAX_STEPS)
        else:
            cmd.add_argument("--model",type=Path,required=True)
            cmd.add_argument("--model-sha",required=True)
            if name=="evaluate":
                cmd.add_argument("--split",choices=("validation","test"),default="validation")
            else:
                cmd.add_argument("--report",type=Path,required=True)
                cmd.add_argument("--proposal-id",required=True)
                cmd.add_argument("--parent-box",type=int,nargs=4)
    args=parser.parse_args()
    try:
        if bool(args.context)!=bool(args.context_sha):
            raise ValueError("Context and exact hash required together")
        corpus=io.read(args.corpus)
        context=io.read(args.context) if args.context else None
        if args.command=="train":
            result=train(corpus,args.corpus_sha,args.steps,context,args.context_sha)
        elif args.command=="evaluate":
            result=evaluate(corpus,args.corpus_sha,io.read(args.model),args.model_sha,
                            args.split,context,args.context_sha)
        else:
            result=classify_proposal(corpus,args.corpus_sha,io.read(args.model),args.model_sha,
                                     io.read(args.report),args.proposal_id,context,args.context_sha,args.parent_box)
        io.write(args.output,result)
        print(result.get("modelSha256"))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Part classifier failed ("+type(exc).__name__+"): "+str(exc)+"\n")


if __name__=="__main__":
    main()
