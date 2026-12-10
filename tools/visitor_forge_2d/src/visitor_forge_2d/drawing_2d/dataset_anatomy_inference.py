"""V5.0: offline NumPy inference of the published anatomy MLP, then V4.5 rig handoff."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_inference as inference
from . import dataset_planner as planner
from . import native_visual_review as native
from . import semantic_knowledge as sem

MODEL="A7_ANATOMY_MLP_V1"
PROTOCOL="held_out_proportion_families"
RESULT="A7_DATASET_ANATOMY_INFERENCE_V1"
FIELDS=("joint_x","joint_y","center_x","center_y","rotation","rx","ry","depth")
TRAIN_FAMILIES={"balanced","slender","sturdy"}
VALIDATION_FAMILIES={"compact"}
TEST_FAMILIES={"long_limbed"}
REVISION=character.REVISION
VERSION=character.VERSION

# The only new model operation is evaluation of the three published linear
# layers. Feature extraction, exact GELU, masks and rig decoding are upstream.
WORKER=r"""
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import sys
from zipfile import ZipFile
import numpy as np

sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.anatomy_vector import (contract,features,active_mask,reconstruct,
                                      INPUT_WIDTH,OUTPUT_WIDTH,ROLES,FIELDS)
from a7_dataset.inference import gelu
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
root=Path(sys.argv[3])
report_raw=(root/"report.json").read_bytes()
raw=(root/"weights.npz").read_bytes()
digest=lambda b:sha256(b).hexdigest()
if digest(report_raw)!=sys.argv[4] or digest(raw)!=sys.argv[5]:
    raise ValueError("model snapshot identity mismatch")
report=json.loads(report_raw)
if (report.get("schema")!="A7_ANATOMY_MLP_V1"
        or report.get("evaluation")!="held_out_proportion_families"
        or report.get("weights_sha256")!=sys.argv[5]
        or report.get("vector_contract")!=contract() or report.get("hidden")!=[128,128]
        or INPUT_WIDTH!=5 or OUTPUT_WIDTH!=128):
    raise ValueError("unsupported anatomy model contract")
shapes={"0.weight":(128,5),"0.bias":(128,),
        "2.weight":(128,128),"2.bias":(128,),
        "4.weight":(128,128),"4.bias":(128,)}
with ZipFile(BytesIO(raw)) as archive:
    entries=archive.infolist()
    if len(entries)!=len(shapes) or {e.filename for e in entries}!={k+".npy" for k in shapes}:
        raise ValueError("unexpected weight archive members")
    for e in entries:
        n=math.prod(shapes[e.filename[:-4]])*4
        if not n<=e.file_size<=n+1024:
            raise ValueError("unexpected weight archive size")
with np.load(BytesIO(raw),allow_pickle=False) as arrays:
    weights={}
    for k,shape in shapes.items():
        a=arrays[k]
        if a.shape!=shape or a.dtype!=np.dtype("float32") or not np.isfinite(a).all():
            raise ValueError("invalid anatomy weight tensor")
        a.setflags(write=False)
        weights[k]=a
attrs=json.load(sys.stdin)
result={"status":"rejected","reason":None,"values":None,"rig":None}
try:
    with np.errstate(over="raise",invalid="raise"):
        x=features(attrs)
        for layer in ("0","2","4"):
            x=weights[layer+".weight"]@x+weights[layer+".bias"]
            x=gelu(x) if layer!="4" else np.tanh(x)
        if not np.isfinite(x).all():
            raise ValueError("nonfinite anatomy prediction")
        x=np.where(active_mask(),x.reshape(len(ROLES),len(FIELDS)),np.float32(0))
    result["values"]=x.tolist()
    result["rig"]=reconstruct(attrs,x)
    result["status"]="predicted"
except (ValueError,FloatingPointError) as exc:
    result["reason"]=str(exc)
print(json.dumps(result,allow_nan=False))
"""


def validate_attributes(attrs):
    if (not isinstance(attrs,dict) or set(attrs)!={"kind","category","canvas","view"}
            or attrs["kind"]!="anatomy" or attrs["category"] not in character.FAMILIES
            or attrs["view"]!="front" or type(attrs["canvas"]) is not int
            or not 64<=attrs["canvas"]<=256):
        raise ValueError("Expected explicit frontal anatomy attributes")
    return attrs


def provenance(meta,report_sha,weights_sha):
    inference.check_sha(report_sha)
    inference.check_sha(weights_sha)
    if (not isinstance(meta,dict) or meta.get("schema")!=MODEL
            or meta.get("evaluation")!=PROTOCOL or meta.get("hidden")!=[128,128]
            or meta.get("weights_sha256")!=weights_sha
            or any(meta.get(k) is not False for k in
                   ("test_evaluated","raster_evaluated","art_approved","promotion_approved"))):
        raise ValueError("Unsupported experimental anatomy report")
    train=meta.get("train_families")
    validation=meta.get("validation_families")
    for values,allowed in ((train,TRAIN_FAMILIES),(validation,VALIDATION_FAMILIES)):
        if (not isinstance(values,list) or not values or any(not isinstance(v,str) for v in values)
                or len(set(values))!=len(values) or not set(values)<=allowed):
            raise ValueError("Invalid anatomy family separation")
    sources=meta.get("source_sha256")
    if not isinstance(sources,dict) or set(sources)!={"train","validation"}:
        raise ValueError("Expected train and validation identities only")
    for value in sources.values():
        inference.check_sha(value)
    if sources["train"]==sources["validation"]:
        raise ValueError("Identical train and validation sources")
    return {"schema":MODEL,"reportSha256":report_sha,"weightsSha256":weights_sha,
            "evaluation":PROTOCOL,"trainFamilies":train[:],"validationFamilies":validation[:],
            "sourceSha256":deepcopy(sources)}


def infer_backend(checkout,attrs,snapshots,model):
    root=bridge.checked_checkout(checkout,REVISION)
    with tempfile.TemporaryDirectory(prefix="a7-anatomy-inference-") as tmp:
        for name,raw in snapshots.items():
            (Path(tmp)/name).write_bytes(raw)
        done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),VERSION,tmp,
                             model["reportSha256"],model["weightsSha256"]],
                            input=bridge.canonical(attrs),stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,REVISION)
    if len(done.stdout)>bridge.MAX_JSON:
        raise ValueError("Anatomy inference exceeds format budget")
    return bridge.strict_json(done.stdout)


def handoff(attrs,model,allow_extrapolation,predict,render,deltas=None,appearance=None):
    validate_attributes(attrs)
    if type(allow_extrapolation) is not bool:
        raise ValueError("Explicit extrapolation policy required")
    deltas={} if deltas is None else deltas
    category=attrs["category"]
    domain=("training_family" if category in model["trainFamilies"] else
            "held_out_validation_family" if category in model["validationFamilies"] else
            "held_out_test_family" if category in TEST_FAMILIES else "unseen_family")
    report={"contract":RESULT,"status":"rejected","reason":None,
            "input":deepcopy(attrs),"model":deepcopy(model),"familyDomain":domain,
            "extrapolationAllowed":allow_extrapolation,"predictionSha256":None,
            "rigSha256":None,"rigHandoffSha256":None,
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":REVISION,"version":VERSION},
            "outputFields":len(FIELDS)*len(character.PARENTS),"activeFields":126,
            "targetUsed":False,"testEvaluated":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    assets={}
    def finish():
        return {**report,"resultSha256":sem.digest(report)},assets
    if domain!="training_family" and not allow_extrapolation:
        report["reason"]="family_not_seen_in_training"
        return finish()
    pred=predict(deepcopy(attrs))
    if (not isinstance(pred,dict) or set(pred)!={"status","reason","values","rig"}
            or pred["status"] not in ("predicted","rejected")):
        raise ValueError("Invalid anatomy prediction")
    values=pred["values"]
    if values is not None:
        if (not isinstance(values,list) or len(values)!=len(character.PARENTS)
                or any(not character.vector(v,len(FIELDS),-1,1) for v in values)
                or values[0][2:4]!=[0.,0.]):
            raise ValueError("Invalid predicted anatomy vector")
    assets["inference.json"]=deepcopy(pred)
    report["predictionSha256"]=bridge.digest(bridge.canonical(pred))
    if pred["status"]=="rejected":
        if pred["rig"] is not None or not isinstance(pred["reason"],str) or not pred["reason"]:
            raise ValueError("Invalid rejected anatomy prediction")
        report["reason"]=pred["reason"]
        return finish()
    if values is None or pred["reason"] is not None:
        raise ValueError("Incomplete anatomy prediction")
    rig=pred["rig"]
    character.validate(rig,deltas,appearance)
    if rig["condition"]!=attrs:
        raise ValueError("Predicted rig condition mismatch")
    rig_sha=bridge.digest(bridge.canonical(rig))
    receipt,outputs=character.run(rig,rig_sha,deltas,appearance,render)
    report.update(status=receipt["status"],reason=receipt["reason"],
                  rigSha256=rig_sha,rigHandoffSha256=receipt["resultSha256"])
    if receipt["outsideCanvasFrames"] and receipt["status"]=="rig_only":
        report.update(status="rejected_pose",reason="rig_frames_outside_canvas")
    assets.update(outputs)
    assets["rig-handoff.json"]=receipt
    return finish()


def run(attrs,checkout,model_run,report_sha,weights_sha,allow_extrapolation=False,
        deltas=None,appearance=None):
    validate_attributes(attrs)
    snapshots=inference.model_snapshot(model_run,report_sha,weights_sha,
                                       schema=MODEL,evaluation=PROTOCOL)
    meta=bridge.strict_json(snapshots["report.json"])
    model=provenance(meta,report_sha,weights_sha)
    return handoff(attrs,model,allow_extrapolation,
                   lambda condition:infer_backend(checkout,condition,snapshots,model),
                   lambda rig,deltas,style:character.backend(checkout,rig,deltas,style),
                   deltas,appearance)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("attributes","dataset-checkout","model-run","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    for key in ("report-sha","weights-sha"):
        parser.add_argument("--"+key,required=True)
    parser.add_argument("--allow-extrapolation",action="store_true")
    parser.add_argument("--pose",type=Path)
    parser.add_argument("--appearance",type=Path)
    args=parser.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        pose=read(args.pose) if args.pose else {"schema":character.POSE,"rotations":{}}
        if not isinstance(pose,dict) or set(pose)!={"schema","rotations"} or pose["schema"]!=character.POSE:
            raise ValueError("Invalid pose contract")
        report,assets=run(read(args.attributes),args.dataset_checkout,args.model_run,
                          args.report_sha,args.weights_sha,args.allow_extrapolation,
                          pose["rotations"],read(args.appearance) if args.appearance else None)
        assets["anatomy-inference.json"]=report
        planner.save(args.output,assets)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"] in ("rig_only","review_required") else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Anatomy inference failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
