"""V6.0: canonical anatomy and appearance inference from Dataset Forge V0.7.0."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_anatomy_inference as anatomy
from . import dataset_inference as inference
from . import dataset_planner as planner
from . import native_visual_review as native
from . import semantic_knowledge as sem

REVISION=bridge.CHARACTER_MODEL_SHA
VERSION=bridge.CHARACTER_MODEL_VERSION
RESULT="A7_CHARACTER_MODELS_HANDOFF_V1"
APPEARANCE_MODEL="A7_APPEARANCE_MLP_V1"
STYLES=("traveler","guard","mage")
ROLES=("torso","left_upper_arm","right_upper_arm")
MATERIALS=("fabric","metal")
ITEMS=("none","buckler","staff")
PROTOCOL=anatomy.PROTOCOL

WORKER=r"""
import json
import sys
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.anatomy_inference import AnatomyModel
from a7_dataset.appearance_inference import AppearanceModel
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
request=json.load(sys.stdin)
model=AnatomyModel if request["operation"]=="anatomy" else AppearanceModel
model=model(sys.argv[3],sys.argv[4],sys.argv[5])
if request["operation"]=="anatomy":
    result=model.predict(request["attributes"],request["allow_extrapolation"])
else:
    result=model.predict(request["attributes"],request["rig"],request["allow_extrapolation"])
print(json.dumps(result,allow_nan=False))
"""


def model_backend(checkout,operation,attrs,run,report_sha,weights_sha,allow,rig=None):
    if operation not in ("anatomy","appearance") or type(allow) is not bool:
        raise ValueError("Invalid model operation")
    root=bridge.checked_checkout(checkout,REVISION)
    schema=anatomy.MODEL if operation=="anatomy" else APPEARANCE_MODEL
    snapshots=inference.model_snapshot(run,report_sha,weights_sha,schema=schema,evaluation=PROTOCOL)
    with tempfile.TemporaryDirectory(prefix="a7-character-model-") as tmp:
        for name,raw in snapshots.items():
            (Path(tmp)/name).write_bytes(raw)
        data={"operation":operation,"attributes":attrs,"rig":rig,"allow_extrapolation":allow}
        done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),VERSION,tmp,report_sha,weights_sha],
            input=bridge.canonical(data),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,REVISION)
    if len(done.stdout)>bridge.MAX_JSON:
        raise ValueError("Model response exceeds format budget")
    return bridge.strict_json(done.stdout)


def validate_prediction(pred,attrs,model,report_sha,weights_sha,allow,rig=None):
    inference.check_sha(report_sha)
    inference.check_sha(weights_sha)
    common={"schema","input","status","reason","values","family_domain","extrapolation_allowed","model",
            "test_evaluated","raster_evaluated","training_eligible","art_approved","promotion_approved"}
    is_anatomy=model==anatomy.MODEL
    extra={"rig"} if is_anatomy else {"rig_sha256","categories","outfit"}
    schema="A7_ANATOMY_INFERENCE_V1" if is_anatomy else "A7_APPEARANCE_INFERENCE_V1"
    if (not isinstance(pred,dict) or set(pred)!=common|extra or pred["schema"]!=schema
            or bridge.canonical(pred["input"])!=bridge.canonical(attrs)
            or pred["extrapolation_allowed"] is not allow
            or pred["family_domain"] not in ("training_family","held_out_validation_family",
                                               "held_out_test_family","unseen_family")
            or any(pred[k] is not False for k in ("test_evaluated","raster_evaluated",
                                "training_eligible","art_approved","promotion_approved"))):
        raise ValueError("Invalid canonical model receipt")
    identity=pred["model"]
    if (not isinstance(identity,dict) or identity.get("schema")!=model
            or identity.get("report_sha256")!=report_sha or identity.get("weights_sha256")!=weights_sha
            or identity.get("evaluation")!=PROTOCOL):
        raise ValueError("Model identity mismatch")
    sources=identity.get("source_sha256")
    if not isinstance(sources,dict) or set(sources)!={"train","validation"} or sources["train"]==sources["validation"]:
        raise ValueError("Invalid model source identities")
    for v in sources.values():
        inference.check_sha(v)
    if not is_anatomy and pred["rig_sha256"]!=outfit.sha(rig):
        raise ValueError("Appearance rig identity mismatch")
    payload=pred["rig"] if is_anatomy else pred["outfit"]
    if pred["status"]=="rejected":
        if payload is not None or not isinstance(pred["reason"],str) or not pred["reason"]:
            raise ValueError("Invalid model rejection")
        return
    if (pred["status"]!="predicted" or pred["reason"] is not None or payload is None
            or (not allow and pred["family_domain"]!="training_family")):
        raise ValueError("Invalid predicted model result")
    values=pred["values"]
    if is_anatomy:
        if (not isinstance(values,list) or len(values)!=16
                or any(not character.vector(v,8,-1,1) for v in values) or values[0][2:4]!=[0.,0.]):
            raise ValueError("Invalid anatomy vector")
        character.validate(payload,{},None)
        if payload["condition"]!=attrs:
            raise ValueError("Anatomy condition mismatch")
    else:
        cats=pred["categories"]
        if (not character.vector(values,30,-1,1) or not isinstance(cats,list) or len(cats)!=4
                or any(type(v) is not int for v in cats) or any(v not in (0,1) for v in cats[:3])
                or cats[-1] not in (0,1,2) or (cats[-1]==0 and values[-9:]!=[0.]*9)):
            raise ValueError("Invalid appearance vector")
        if set(payload)!= {"schema","wardrobe","equipment"} or set(payload["wardrobe"])!=set(ROLES):
            raise ValueError("Invalid restricted outfit")
        if any(payload["wardrobe"][role]["material"]["name"]!=MATERIALS[cats[i]] for i,role in enumerate(ROLES)):
            raise ValueError("Wardrobe category mismatch")
        items=payload["equipment"]
        if cats[-1]==0:
            if items!=[]:
                raise ValueError("Unexpected equipment")
        else:
            contact=next(b["center_offset"] for b in rig["bones"] if b["id"]=="right_hand")
            if (not isinstance(items,list) or len(items)!=1 or items[0]["id"]!=ITEMS[cats[-1]]
                    or items[0]["bone"]!="right_hand" or items[0]["layer"]!="front"
                    or items[0]["contact"]!=contact or items[0]["minVisible"]!=.1
                    or len(items[0]["pieces"])!=1 or items[0]["pieces"][0]["center"]!=contact):
                raise ValueError("Equipment identity mismatch")


def run(attrs,style,appearance,identities,allow,predict_anatomy,predict_appearance,render_body,render_equipment):
    anatomy.validate_attributes(attrs)
    if style not in STYLES or type(allow) is not bool or appearance is None:
        raise ValueError("Explicit style, base appearance and extrapolation policy required")
    if not isinstance(identities,dict) or set(identities)!={"anatomy","appearance"}:
        raise ValueError("Both model identities required")
    for model in identities.values():
        if not isinstance(model,dict) or set(model)!={"reportSha256","weightsSha256"}:
            raise ValueError("Explicit model artifact identities required")
        for v in model.values():
            inference.check_sha(v)
    report={"contract":RESULT,"input":deepcopy(attrs),"style":style,"models":deepcopy(identities),
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":REVISION,"version":VERSION},
            "renderBackend":{"commit":character.REVISION,"version":character.VERSION},
            "baseAppearanceSha256":outfit.sha(appearance),"status":"rejected","reason":None,
            "anatomyPredictionSha256":None,"appearancePredictionSha256":None,"rigSha256":None,
            "outfitHandoffSha256":None,"candidatePngSha256":None,
            "extrapolationAllowed":allow,"targetUsed":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    assets={"base-appearance.json":deepcopy(appearance)}
    def finish():
        return {**report,"resultSha256":sem.digest(report)},assets
    pred=predict_anatomy(deepcopy(attrs),allow)
    model=identities["anatomy"]
    validate_prediction(pred,attrs,anatomy.MODEL,model["reportSha256"],model["weightsSha256"],allow)
    assets["anatomy-inference.json"]=deepcopy(pred)
    report["anatomyPredictionSha256"]=outfit.sha(pred)
    if pred["status"]=="rejected":
        report["reason"]="anatomy:"+pred["reason"]
        return finish()
    rig=pred["rig"]
    character.validate(rig,{},appearance)
    rig_sha=outfit.sha(rig)
    report["rigSha256"]=rig_sha
    assets["rig.json"]=deepcopy(rig)
    requested={**attrs,"style":style}
    pred=predict_appearance(deepcopy(requested),deepcopy(rig),allow)
    model=identities["appearance"]
    validate_prediction(pred,requested,APPEARANCE_MODEL,model["reportSha256"],model["weightsSha256"],allow,rig)
    assets["appearance-inference.json"]=deepcopy(pred)
    report["appearancePredictionSha256"]=outfit.sha(pred)
    if pred["status"]=="rejected":
        report["reason"]="appearance:"+pred["reason"]
        return finish()
    spec=pred["outfit"]
    receipt,outputs=outfit.run(rig,rig_sha,{},appearance,spec,render_body,render_equipment)
    assets.update(outputs)
    assets["outfit-handoff.json"]=receipt
    report.update(status=receipt["status"],reason=receipt["reason"],outfitHandoffSha256=receipt["resultSha256"],
                  candidatePngSha256=receipt["candidatePngSha256"])
    return finish()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("attributes","base-appearance","dataset-checkout","render-checkout","anatomy-run","appearance-run","output"):
        p.add_argument("--"+k,type=Path,required=True)
    for k in ("anatomy-report-sha","anatomy-weights-sha","appearance-report-sha","appearance-weights-sha"):
        p.add_argument("--"+k,required=True)
    p.add_argument("--style",choices=STYLES,required=True)
    p.add_argument("--allow-extrapolation",action="store_true")
    a=p.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        ids={kind:{"reportSha256":getattr(a,kind+"_report_sha"),"weightsSha256":getattr(a,kind+"_weights_sha")}
             for kind in ("anatomy","appearance")}
        def predict(kind,attrs,allow,rig=None):
            return model_backend(a.dataset_checkout,kind,attrs,getattr(a,kind+"_run"),
                ids[kind]["reportSha256"],ids[kind]["weightsSha256"],allow,rig)
        report,assets=run(read(a.attributes),a.style,read(a.base_appearance),ids,a.allow_extrapolation,
            lambda attrs,allow:predict("anatomy",attrs,allow),
            lambda attrs,rig,allow:predict("appearance",attrs,allow,rig),
            lambda r,d,s:character.backend(a.render_checkout,r,d,s),
            lambda r,i:outfit.equipment_backend(a.render_checkout,r,i))
        assets["character-models.json"]=report
        planner.save(a.output,assets)
        print(json.dumps({"status":report["status"],"reason":report["reason"],"resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Character model handoff failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
