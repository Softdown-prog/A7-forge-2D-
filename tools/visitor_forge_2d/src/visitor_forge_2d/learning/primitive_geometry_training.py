"""CPU supervised learning of 2D primitive silhouettes from geometry-first V0.8.8."""
import argparse
from collections import Counter
from hashlib import sha256
import math
from pathlib import Path
import subprocess
import sys

import numpy as np

from . import dataset_bridge as bridge
from . import organic_surface_training as common
from . import organic_recipe_composition as files

REVISION = bridge.GEOMETRY_FIRST_UPSTREAM_SHA
VERSION = "0.8.8"
CORPUS = "A7_GEOMETRY_FIRST_CORPUS_V1"
ROW = "A7_GEOMETRY_FIRST_SAMPLE_V1"
PROGRAM = "A7_GEOMETRY_PROGRAM_V1"
PROTOCOL = "geometry_only_seed_group_in_domain"
MODEL = "A7_PRIMITIVE_GEOMETRY_MODEL_V1"
FAMILIES = ("ellipsoid","capsule","bevel","diamond","hexagon","cross")
SWAPPABLE = {"ellipsoid","bevel","diamond","cross"}
GRID = 12
DIM = GRID**2+5
RIDGE = .01
MAX_ROWS = 20000
MAX_MANIFEST = 64*1024*1024
require = common.require

VERIFY = r"""
import json,sys
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.geometry_first import verify
if __version__ != "0.8.8":
    raise ValueError("unexpected Dataset version")
print(json.dumps(verify(sys.argv[2],sys.argv[3])))
"""


def read(root,name,limit):
    return common.read(root,name,limit)


def split_rows(root,expected,checkout,split):
    require(split in ("train","validation"),"unsupported split")
    root=Path(root).resolve(strict=True)
    raw=read(root,"corpus.json",65536)
    require(common.digest(raw)==expected,"corpus identity mismatch")
    meta=bridge.strict_json(raw)
    require(meta["schema"]==CORPUS and meta["protocol"]==PROTOCOL
            and meta["generator"]==VERSION and meta["rgb_rendered"] is False
            and meta["official_test_accessed"] is False
            and meta["config"]["profiles"]==["extended"],"requires extended-only geometry-first corpus")
    cfg=meta["config"]; size=cfg["size"]
    groups=cfg["seeds"]
    require(set(groups)=={"train","validation"} and not set(groups["train"])&set(groups["validation"]),
            "seed leakage")
    require(type(size) is int and 64<=size<=256,"invalid canvas")
    info=meta["splits"][split]
    require(info["path"]==split+".jsonl" and 0<info["count"]<=MAX_ROWS,
            "split exceeds budget")
    backend=bridge.checked_checkout(checkout,REVISION)
    receipt=subprocess.run([sys.executable,"-I","-B","-c",VERIFY,str(backend),str(root),split],
                           stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=300,check=True)
    verified=bridge.strict_json(receipt.stdout)
    require(verified["count"]==info["count"] and verified["manifest_sha256"]==info["sha256"]
            and verified["other_manifest_read"] is False and verified["rgb_rendered"] is False,
            "upstream verification mismatch")
    bridge.checked_checkout(backend,REVISION)
    data=read(root,info["path"],MAX_MANIFEST)
    require(common.digest(data)==info["sha256"] and len(data.splitlines())==info["count"],
            "manifest identity mismatch")
    seen=set()
    for line in data.splitlines():
        row=bridge.strict_json(line); program=row["target"]; condition=row["input"]
        require(row["schema"]==ROW and row["protocol"]==PROTOCOL and row["split"]==split
                and row["art_approved"] is False and row["training_approved"] is False
                and row["sample_id"]==common.digest(common.canonical(program))
                and row["sample_id"] not in seen and row["replay"]["global_seed"] in groups[split]
                and condition["profile"]=="extended" and condition["family"] in FAMILIES
                and condition["canvas"]==size and program["schema"]==PROGRAM
                and len(program["commands"])==1 and program["commands"][0]["op"]=="surface",
                "invalid primitive program")
        seen.add(row["sample_id"])
        shape=program["commands"][0]["params"]
        require(set(shape)=={"formula","size","rx","ry","angle","depth"}
                and shape["formula"]==condition["family"] and shape["size"]==size,
                "invalid geometry parameters")
        # Depth is a valid supervised field, but unidentifiable from binary
        # silhouettes; explicitly exclude it from the regression target.
        yield row["sample_id"],row["replay"]["recipe_sha256"],shape


def mask_for(family,size,rx,ry,angle):
    require(family in FAMILIES and type(size) is int and 64<=size<=256
            and all(math.isfinite(v) for v in (rx,ry,angle))
            and .025<=rx<=.85 and .025<=ry<=.85 and -math.pi<=angle<=math.pi,
            "invalid primitive geometry")
    axis=(np.arange(size,dtype=float)+.5)*2/size-1
    x,y=np.meshgrid(axis,axis)
    u=(x*np.cos(angle)+y*np.sin(angle))/rx
    v=(-x*np.sin(angle)+y*np.cos(angle))/ry
    if family=="ellipsoid":
        q=np.hypot(u,v)
    elif family=="capsule":
        q=np.hypot(u,np.maximum(np.abs(v)-.40,0)/.60)
    elif family=="bevel":
        q=np.maximum(np.abs(u),np.abs(v))
    elif family=="diamond":
        q=np.abs(u)+np.abs(v)
    elif family=="hexagon":
        q=np.maximum(np.abs(v),.8660254037844386*np.abs(u)+.5*np.abs(v))
    else:
        q=np.minimum(np.maximum(np.abs(u)/.38,np.abs(v)),
                     np.maximum(np.abs(u),np.abs(v)/.38))
    return q<=1


def descriptor(mask):
    require(mask.ndim==2 and mask.shape[0]==mask.shape[1]
            and 64<=mask.shape[0]<=256 and mask.dtype==np.bool_ and mask.any()
            and not mask[[0,-1],:].any() and not mask[:,[0,-1]].any(),
            "expected unclipped binary square mask")
    blocks=[b.mean() for row in np.array_split(mask,GRID,axis=0)
            for b in np.array_split(row,GRID,axis=1)]
    y,x=np.nonzero(mask); size=mask.shape[0]
    x=(x+.5)*2/size-1;y=(y+.5)*2/size-1
    # Center is deliberately not a learned target for the centered V1 corpus.
    require(abs(x.mean())<=2/size and abs(y.mean())<=2/size,"off-center input unsupported")
    return np.array([1.,*blocks,mask.mean(),(x*x).mean(),(y*y).mean(),(x*y).mean()])


def target(shape):
    rx,ry,a=shape["rx"],shape["ry"],shape["angle"]
    if shape["formula"] in SWAPPABLE and rx<ry:
        rx,ry=ry,rx
        a+=math.pi/2
    return np.array([rx,ry,math.cos(2*a),math.sin(2*a)])


def solve(a,b,n):
    penalty=np.eye(DIM)*RIDGE
    penalty[0,0]=0
    return np.linalg.solve(a/n+penalty,b/n)


def fit(root,expected,checkout):
    gram=np.zeros((DIM,DIM)); labels=np.zeros((DIM,len(FAMILIES)))
    stats={f:[0,np.zeros((DIM,DIM)),np.zeros((DIM,4)),np.zeros(2)] for f in FAMILIES}
    ids=[]; origins=[]
    for key,origin,shape in split_rows(root,expected,checkout,"train"):
        f=shape["formula"];m=mask_for(f,shape["size"],shape["rx"],shape["ry"],shape["angle"])
        x=descriptor(m);y=target(shape);a=np.outer(x,x)
        gram+=a; labels[:,FAMILIES.index(f)]+=x
        stat=stats[f];stat[0]+=1;stat[1]+=a;stat[2]+=np.outer(x,y);stat[3]+=y[:2]
        ids.append(key);origins.append(origin)
    require(len(ids)==len(set(ids))==len(set(origins)),"duplicate training sources")
    families={}
    for f,(n,a,b,mean) in stats.items():
        require(n>=8,"need at least eight train examples per family")
        families[f]={"count":n,"weights":solve(a,b,n).tolist(),"meanRadii":(mean/n).tolist()}
    return {"schema":MODEL,"datasetRevision":REVISION,"protocol":PROTOCOL,
            "corpusSha256":expected,"grid":GRID,"ridge":RIDGE,
            "familyOrder":list(FAMILIES),"classifier":solve(gram,labels,len(ids)).tolist(),
            "families":families,"trainingIds":ids,"trainingOrigins":origins,
            "artApproved":False,"runtimePromotion":False}


def model_arrays(model):
    require(model["schema"]==MODEL and model["datasetRevision"]==REVISION
            and model["protocol"]==PROTOCOL and model["grid"]==GRID and model["ridge"]==RIDGE
            and model["familyOrder"]==list(FAMILIES) and set(model["families"])==set(FAMILIES)
            and model["artApproved"] is False and model["runtimePromotion"] is False,
            "unsupported model")
    classifier=np.asarray(model["classifier"],dtype=float)
    require(classifier.shape==(DIM,len(FAMILIES)) and np.isfinite(classifier).all(),
            "invalid classifier")
    weights={}
    for f in FAMILIES:
        item=model["families"][f];w=np.asarray(item["weights"],dtype=float)
        mean=np.asarray(item["meanRadii"],dtype=float)
        require(w.shape==(DIM,4) and np.isfinite(w).all() and mean.shape==(2,)
                and np.all((mean>=.025)&(mean<=.85)) and type(item["count"]) is int
                and item["count"]>=8,"invalid regression model")
        weights[f]=(w,mean)
    return classifier,weights


def decode(f,size,y):
    rx,ry,c,s=map(float,y)
    if not all(math.isfinite(v) for v in (rx,ry,c,s)) or not (
            .025<=rx<=.85 and .025<=ry<=.85) or math.hypot(c,s)<.05:
        return None
    return {"formula":f,"size":size,"rx":rx,"ry":ry,"angle":.5*math.atan2(s,c)}


def predict(model,mask):
    classifier,weights=model_arrays(model)
    x=descriptor(mask)
    f=FAMILIES[int(np.argmax(x@classifier))]
    return f,decode(f,mask.shape[0],x@weights[f][0])


def iou(a,b):
    return float((a&b).sum()/(a|b).sum())


def rendered(shape):
    return mask_for(shape["formula"],shape["size"],shape["rx"],shape["ry"],shape["angle"])


def evaluate(root,expected,checkout,model):
    require(model["corpusSha256"]==expected,"model corpus mismatch")
    classifier,weights=model_arrays(model)
    ids=set(model["trainingIds"]);origins=set(model["trainingOrigins"])
    metrics={f:Counter() for f in FAMILIES}
    confusion={f:Counter() for f in FAMILIES}
    for key,origin,shape in split_rows(root,expected,checkout,"validation"):
        require(key not in ids and origin not in origins,"train/validation leakage")
        truth=rendered(shape);x=descriptor(truth);f=shape["formula"]
        guess=FAMILIES[int(np.argmax(x@classifier))]
        confusion[f][guess]+=1
        pred=decode(guess,shape["size"],x@weights[guess][0])
        base={"formula":f,"size":shape["size"],"rx":float(weights[f][1][0]),
              "ry":float(weights[f][1][1]),"angle":0.}
        m=metrics[f];m["count"]+=1;m["correct"]+=int(f==guess)
        m["baselineIoUSum"]+=iou(truth,rendered(base))
        if pred is not None:
            m["accepted"]+=1;m["iouSum"]+=iou(truth,rendered(pred))
    report={}
    for f,m in metrics.items():
        require(m["count"]>0,"missing validation family")
        n=m["count"]
        report[f]={"samples":n,"classificationAccuracy":m["correct"]/n,
                   "accepted":m["accepted"],"rejected":n-m["accepted"],
                   "maskIoUAll":m["iouSum"]/n,"oracleFamilyMeanIoU":m["baselineIoUSum"]/n,
                   "confusion":dict(confusion[f])}
    return {"schema":"A7_PRIMITIVE_GEOMETRY_EVALUATION_V1","corpusSha256":expected,
            "modelSha256":common.digest(common.canonical(model)),
            "families":report,"macroAccuracy":float(np.mean([x["classificationAccuracy"] for x in report.values()])),
            "macroIoUAll":float(np.mean([x["maskIoUAll"] for x in report.values()])),
            "macroOracleFamilyMeanIoU":float(np.mean([x["oracleFamilyMeanIoU"] for x in report.values()])),
            "officialTestAccessed":False,"artApproved":False,"runtimePromotion":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for name in ("fit","evaluate","predict"):
        p=sub.add_parser(name);p.add_argument("--output",type=Path,required=True)
        if name!="predict":
            p.add_argument("--corpus",type=Path,required=True)
            p.add_argument("--corpus-sha",required=True)
            p.add_argument("--dataset-checkout",type=Path,required=True)
        if name!="fit":
            p.add_argument("--model",type=Path,required=True);p.add_argument("--model-sha",required=True)
        if name=="predict":
            p.add_argument("--mask",type=Path,required=True);p.add_argument("--mask-sha",required=True)
            p.add_argument("--size",type=int,required=True)
    a=parser.parse_args()
    try:
        if a.command=="fit":
            result=fit(a.corpus,a.corpus_sha,a.dataset_checkout)
        else:
            model=bridge.strict_json(files.checked_file(a.model,a.model_sha))
            if a.command=="evaluate":
                result=evaluate(a.corpus,a.corpus_sha,a.dataset_checkout,model)
            else:
                raw=files.checked_file(a.mask,a.mask_sha,common.MAX_FILE)
                require(64<=a.size<=256,"invalid canvas")
                mask=common.png(raw,"L",a.size)
                require(np.all((mask==0)|(mask==255)),"mask must be binary")
                f,params=predict(model,mask==255)
                result={"schema":"A7_PRIMITIVE_GEOMETRY_PROPOSAL_V1","family":f,
                        "parameters":params,"maskSha256":a.mask_sha,"modelSha256":a.model_sha,
                        "status":"review_required" if params is not None else "rejected",
                        "completeRecipe":False,"artApproved":False,"runtimePromotion":False}
        with a.output.open("xb") as out:
            out.write(common.canonical(result)+b"\n")
    except (ValueError,OSError,KeyError,TypeError,OverflowError,subprocess.SubprocessError,
            np.linalg.LinAlgError) as exc:
        parser.exit(2,f"primitive geometry rejected: {exc}\n")


if __name__=="__main__":
    main()
