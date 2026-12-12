"""Experimental CPU trainer for audited Dataset Forge staff-edit examples."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import re
import shutil
import tempfile
import time

import numpy as np

ROW = "A7_STAFF_EDIT_EXAMPLE_V1"
FAMILY = dict(branch="fork", ivy="leaf", moss="leaf", willow="fork",
              apprentice="diamond", astral="star", breeze="leaf", ember="crown",
              frost="diamond", moon="fork", stone="diamond", storm="star",
              sun="crown", thorn="fork", tide="leaf")
TOPOLOGIES = {"train": {"diamond", "fork", "leaf"}, "validation": {"star"}}
ACTIONS = ("keep", "translate", "resize")
MAX_LINE = 16384
FEATURES = ("absolute_x_center_error_over_width", "absolute_y_center_error_over_height",
            "absolute_width_error_over_width", "absolute_height_error_over_height")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
                      allow_nan=False).encode("utf-8")


def read_json(path, max_bytes=1024*1024):
    require(path.is_file() and not path.is_symlink(), "invalid metadata file")
    with path.open("rb") as f:
        data = f.read(max_bytes+1)
    require(len(data) <= max_bytes, "metadata exceeds format budget")
    return json.loads(data), data


def staff_features(inp):
    """Only recipe and declared goal, never split, expected action, ID or provenance."""
    require(set(inp) == {"question", "grid", "recipe", "goal"}
            and inp["grid"] == 1000000 and isinstance(inp["question"], str),
            "unexpected staff input")
    goal = inp["goal"]; recipe = inp["recipe"]
    require(set(goal) == {"anchor", "half_extents_grid", "locked_parts"}
            and goal["anchor"] == "shaft_center_at_one_third"
            and goal["locked_parts"] == ["crown", "shaft"]
            and set(recipe) == {"crown_grid", "shaft_grid", "ornament_grid"},
            "unexpected editing brief")
    shaft, diamond = recipe["shaft_grid"], recipe["ornament_grid"]
    for points in (shaft, diamond):
        require(len(points)==4 and all(len(p)==2 and all(type(v) is int for v in p)
                                       for p in points), "invalid recipe vertices")
    left, top = shaft[0]; right, bottom = shaft[2]
    w, h = right-left, bottom-top
    require(w>0 and h>0 and shaft==[[left,top],[right,top],[right,bottom],[left,bottom]],
            "invalid shaft")
    x,y = diamond[0][0],diamond[1][1]
    rx,ry = diamond[1][0]-x,y-diamond[0][1]
    require(rx>0 and ry>0 and diamond==[[x,y-ry],[x+rx,y],[x,y+ry],[x-rx,y]],
            "invalid ornament geometry")
    want = goal["half_extents_grid"]
    require(len(want)==2 and all(type(v) is int and v>0 for v in want),
            "invalid requested ornament size")
    cx,cy = (left+right)//2,top+h//3
    delta = [cx-x,cy-y]
    move = any(delta); resize = [rx,ry]!=want
    action = None if move and resize else ("translate" if move else "resize" if resize else "keep")
    expected = {"part":"ornament","operation":action}
    if action=="translate":
        expected["delta_grid"]=delta
    if action=="resize":
        expected["half_extents_grid"]=want
    a,b=want
    target=[[cx,cy-b],[cx+a,cy],[cx,cy+b],[cx-a,cy]]
    v=(abs(delta[0])/w,abs(delta[1])/h,abs(want[0]-rx)/w,abs(want[1]-ry)/h)
    return v, action, expected, target


def load_corpus(root, report_path, expected_report):
    """Load and rehash TRAIN/VALIDATION only. Never open holdout data."""
    require(isinstance(expected_report,str) and re.fullmatch(r"[0-9a-f]{64}",expected_report),
            "expected audit report SHA-256 is required")
    report,raw = read_json(report_path)
    require(sha(raw) == expected_report, "audit report hash mismatch")
    audit=report["audit"]
    require(audit["schema"]=="A7_SHARD_AUDIT_V1" and audit["scope"]=="complete_plan"
            and audit["cross_split_duplicates_checked"] is True
            and report.get("no_training") is True and report.get("no_png") is True,
            "complete Dataset Forge geometry audit required")
    identity,_=read_json(root/"plan.json")
    spec=identity["plan"]; cfg=spec["request"]
    require(spec["schema"]=="A7_SHARD_PLAN_V1" and spec["generator"]=="staff_edits"
            and cfg["schema"]=="A7_STAFF_EDIT_REQUEST_V1"
            and identity["families"]==list(FAMILY)
            and sha(canonical(spec))==identity["plan_sha256"]==audit["plan_sha256"]
            and identity["package_sha256"]==audit["package_sha256"],
            "unexpected or different dataset plan")
    size=spec["shard_size"]; count=cfg["per_family_per_seed"]
    require(type(size) is int and type(count) is int and size>0 and count>0,
            "invalid count in shard plan")
    seed_sets=[set(cfg[key+"_seeds"]) for key in ("train","validation","test")]
    require(all(s and all(type(x) is int for x in s) for s in seed_sets)
            and all(not (a&b) for i,a in enumerate(seed_sets) for b in seed_sets[i+1:]),
            "invalid or overlapping seeds")
    collection={}
    for split, types in TOPOLOGIES.items():
        vectors=[]; labels=[]; baseline=[]
        for seed in cfg[split+"_seeds"]:
            for family in FAMILY:
                if FAMILY[family] not in types:
                    continue
                for start in range(0,count,size):
                    end=min(start+size,count)
                    desc=dict(split=split,seed_group=seed,family=family,start=start,stop=end)
                    desc["id"]=sha(canonical(desc))
                    folder=root/"shards"/desc["id"]
                    require(not folder.is_symlink() and not folder.parent.is_symlink(),
                            "unsafe shard directory")
                    receipt,_=read_json(folder/"receipt.json")
                    require(receipt["schema"]=="A7_SHARD_RECEIPT_V1"
                            and receipt["descriptor"]==desc
                            and receipt["plan_sha256"]==identity["plan_sha256"]
                            and receipt["package_sha256"]==identity["package_sha256"]
                            and receipt["count"]==end-start, "invalid shard receipt")
                    data=folder/"data.jsonl"
                    require(data.is_file() and not data.is_symlink(),"unsafe shard data")
                    h=hashlib.sha256(); length=0
                    with data.open("rb") as f:
                        for i in range(start,end):
                            line=f.readline(MAX_LINE+1)
                            require(line.endswith(b"\n") and len(line)<=MAX_LINE,
                                    "missing or oversized row")
                            h.update(line); length+=len(line)
                            row=json.loads(line); provenance=row["provenance"]
                            require(row["schema"]==ROW and row["split"]==split
                                    and provenance["family"]==family and provenance["seed_group"]==seed
                                    and provenance["index"]==i and provenance["crown_topology"]==FAMILY[family]
                                    and row["art_approved"] is False and row["training_approved"] is False,
                                    "invalid row provenance")
                            inp=row["input"]; target=row["target"]
                            # The generator audit is replayed upstream. Here the
                            # exact independent rule also verifies every action.
                            v, analytical, expected, points=staff_features(inp)
                            require(analytical in ACTIONS and target=={"edit":expected,"ornament_grid":points},
                                    "unexpected correction label or replay")
                            observed=target["edit"]["operation"]
                            vectors.append(v); labels.append(ACTIONS.index(observed))
                            baseline.append(analytical==observed)
                        require(not f.read(1),"unexpected trailing shard records")
                    require(h.hexdigest()==receipt["sha256"] and length==receipt["bytes"],
                            "shard content hash or length mismatch")
        require(len(vectors)==audit["counts"][split] and set(labels)==set(range(len(ACTIONS))),
                "missing examples or decision class")
        collection[split]=(np.asarray(vectors,dtype=np.float64),np.asarray(labels),float(np.mean(baseline)))
    return collection, {"report_sha256":expected_report,"plan_sha256":identity["plan_sha256"],
                        "generator_revision":report["revision"]}


def evaluate(x,y,w,b):
    logits=x@w+b
    logits-=logits.max(axis=1,keepdims=True)
    return {"accuracy":float(np.mean(logits.argmax(axis=1)==y)),
            "loss":float(np.mean(np.log(np.exp(logits).sum(axis=1))-logits[np.arange(len(y)),y]))}


def fit(data, steps, batch=128, seed=729):
    require(type(steps) is int and steps>0 and type(batch) is int and batch>0,
            "positive steps and batch required")
    xt,yt,bt=data["train"]; xv,yv,bv=data["validation"]
    center=xt.mean(axis=0); scale=xt.std(axis=0)
    scale=np.where(scale>1e-12,scale,1.0)
    xt=(xt-center)/scale; xv=(xv-center)/scale
    w=np.zeros((xt.shape[1],len(ACTIONS))); b=np.zeros(len(ACTIONS))
    initial=evaluate(xv,yv,w,b)
    rng=np.random.default_rng(seed)
    for _ in range(steps):
        ids=rng.choice(len(yt),size=min(batch,len(yt)),replace=False)
        x=xt[ids]; logits=x@w+b
        logits-=logits.max(axis=1,keepdims=True)
        p=np.exp(logits);p/=p.sum(axis=1,keepdims=True)
        p[np.arange(len(ids)),yt[ids]]-=1
        p/=len(ids)
        w-=.15*(x.T@p); b-=.15*p.sum(axis=0)
    val=evaluate(xv,yv,w,b)
    require(all(math.isfinite(v) for v in val.values()),"nonfinite training outcome")
    model=dict(schema="A7_STAFF_EDIT_CLASSIFIER_V1",method="cpu_numpy_softmax",
               classes=list(ACTIONS),features=list(FEATURES),center=center.tolist(),
               scale=scale.tolist(),weights=w.tolist(),bias=b.tolist())
    rpt=dict(schema="A7_STAFF_EDIT_TRAIN_REPORT_V1",steps=steps,
             sample_counts={"train":len(yt),"validation":len(yv)},validation_initial=initial,
             validation=val, train=evaluate(xt,yt,w,b), analytic_baseline={"train":bt,"validation":bv},
             meets_or_beats_rule=val["accuracy"]>=bv, test_accessed=False, test_evaluated=False,
             art_approved=False,training_approved=False,runtime_promotion=False)
    return model,rpt


def run(corpus, audit, digest, output, steps, batch, seed):
    require(not output.exists() and not output.is_symlink(),"output already exists")
    start=time.monotonic()
    data,idn=load_corpus(corpus,audit,digest)
    load_time=time.monotonic()-start
    model,report=fit(data,steps,batch,seed)
    model["dataset"]=idn
    model_bytes=canonical(model)+b"\n"
    report.update(dataset=idn,model_sha256=sha(model_bytes),numpy_version=np.__version__,
                  seed=seed,batch=batch,load_seconds=round(load_time,3),
                  train_seconds=round(time.monotonic()-start-load_time,3))
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".staff-train-",dir=output.parent))
    try:
        (stage/"model.json").write_bytes(model_bytes)
        (stage/"report.json").write_bytes(canonical(report)+b"\n")
        require(not output.exists() and not output.is_symlink(),"output already exists")
        stage.rename(output)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
    return report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("corpus","audit","output"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--report-sha256",required=True)
    p.add_argument("--steps",type=int,default=200)
    p.add_argument("--batch",type=int,default=128)
    p.add_argument("--seed",type=int,default=729)
    a=p.parse_args()
    try:
        r=run(a.corpus,a.audit,a.report_sha256,a.output,a.steps,a.batch,a.seed)
        print(json.dumps(r,sort_keys=True))
    except (ValueError, KeyError, OSError, TypeError) as exc:
        p.exit(2,"staff edit training rejected: "+str(exc)+"\n")


if __name__=="__main__":
    main()
