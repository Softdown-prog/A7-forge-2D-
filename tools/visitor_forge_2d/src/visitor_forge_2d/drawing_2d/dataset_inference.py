"""V4.1: explicit offline inference and rendering of Dataset Forge primitives.

The pinned upstream implements the network and strict decoder. The bridge
retains identity, abstentions and full recipes. No training, target access,
fallback or promotion is authorized by this experimental command.
"""
import argparse
from copy import deepcopy
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile

from . import dataset_bridge as bridge
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

RESULT="A7_DATASET_INFERENCE_HANDOFF_V1"
UPSTREAM_RESULT="A7_PRIMITIVE_INFERENCE_V1"
MODEL="A7_PRIMITIVE_MLP_V1"
MAX_MODEL_FILE=4*1024*1024  # Existing upstream file-format budget.
FIELDS=("rx","ry","depth","angle","light_azimuth","light_elevation",
        "ambient","specular","phase","frequency","strength")
SHA=re.compile(r"[0-9a-f]{64}")

WORKER=r"""
import json
import sys
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.inference import PrimitiveModel
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
attrs=json.load(sys.stdin)
model=PrimitiveModel(sys.argv[3])
if model.report_sha256!=sys.argv[4] or model.weights_sha256!=sys.argv[5]:
    raise ValueError("model identity mismatch")
print(json.dumps(model.predict(attrs),allow_nan=False))
"""


def check_sha(value):
    if not isinstance(value,str) or not SHA.fullmatch(value):
        raise ValueError("Expected exact SHA-256")
    return value


def model_snapshot(model_run,report_sha,weights_sha,*,schema=MODEL,evaluation="seed_group_in_domain"):
    check_sha(report_sha)
    check_sha(weights_sha)
    root=Path(model_run).resolve(strict=True)
    snapshots={}
    for name,expected in (("report.json",report_sha),("weights.npz",weights_sha)):
        path=(root/name).resolve(strict=True)
        if not path.is_relative_to(root) or not path.is_file():
            raise ValueError("Model file outside run")
        raw=native.read(path,MAX_MODEL_FILE)
        if bridge.digest(raw)!=expected:
            raise ValueError("Model file hash mismatch: "+name)
        snapshots[name]=raw
    report=bridge.strict_json(snapshots["report.json"])
    if (not isinstance(report,dict) or report.get("schema")!=schema
            or report.get("evaluation")!=evaluation
            or report.get("weights_sha256")!=weights_sha):
        raise ValueError("Unsupported model report")
    return snapshots


def validate_input(attrs):
    required={"kind","category","canvas","aspect","relief","color"}
    if (not isinstance(attrs,dict) or set(attrs) not in (required,required|{"material"})
            or attrs["kind"]!="primitive" or type(attrs["canvas"]) is not int
            or not 32<=attrs["canvas"]<=256):
        raise ValueError("Expected structured primitive condition")
    if len(bridge.canonical(attrs))>bridge.MAX_JSON:
        raise ValueError("Input exceeds format budget")
    # Full category, material, aspect and color validation is upstream.
    return attrs


def infer_backend(checkout,attrs,model_run,report_sha,weights_sha):
    root=bridge.checked_checkout(checkout)
    validate_input(attrs)
    snapshots=model_snapshot(model_run,report_sha,weights_sha)
    # Use the exact verified bytes, not mutable training output paths.
    # The temporary snapshot is deleted after the read-only subprocess.
    with tempfile.TemporaryDirectory(prefix="a7-inference-") as tmp:
        for name,raw in snapshots.items():
            with (Path(tmp)/name).open("xb") as stream:
                stream.write(raw)
        done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),
                             bridge.UPSTREAM_VERSION,tmp,report_sha,weights_sha],
                            input=bridge.canonical(attrs),stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root)
    if len(done.stdout)>bridge.MAX_JSON:
        raise ValueError("Inference response exceeds format budget")
    return bridge.strict_json(done.stdout)


def validate_prediction(result,attrs,report_sha,weights_sha):
    check_sha(report_sha)
    check_sha(weights_sha)
    validate_input(attrs)
    required={"schema","input","model","art_approved","promotion_approved","status"}
    if (not isinstance(result,dict) or not required<=set(result)
            or result["schema"]!=UPSTREAM_RESULT
            or bridge.canonical(result["input"])!=bridge.canonical(attrs)
            or result["art_approved"] is not False or result["promotion_approved"] is not False):
        raise ValueError("Invalid inference result or approval flags")
    model=result["model"]
    if (not isinstance(model,dict) or set(model)!={"schema","weights_sha256","report_sha256",
            "legacy_material_support_unverified"} or model["schema"]!=MODEL
            or model["weights_sha256"]!=weights_sha or model["report_sha256"]!=report_sha
            or type(model["legacy_material_support_unverified"]) is not bool):
        raise ValueError("Inference model identity mismatch")
    if result["status"]=="rejected":
        if (not required|{"reason"}<=set(result)<=required|{"reason","prediction"}
                or not isinstance(result["reason"],str) or not result["reason"]):
            raise ValueError("Invalid rejected inference")
    elif result["status"]=="candidate":
        if set(result)!=required|{"recipe","commands","prediction"}:
            raise ValueError("Invalid candidate inference")
        commands=result["commands"]
        if (bridge.validate_program(commands)!=attrs["canvas"]
                or len(commands["commands"])!=1
                or commands["commands"][0]["op"]!="surface"
                or bridge.canonical(commands["commands"][0]["params"])!=bridge.canonical(result["recipe"])):
            raise ValueError("Prediction recipe and commands mismatch")
    else:
        raise ValueError("Unknown inference status")
    if "prediction" in result:
        pred=result["prediction"]
        mask=[True]*8+["material" in attrs]*3
        if (not isinstance(pred,dict) or set(pred)!={"fields","values","active_mask"}
                or pred["fields"]!=list(FIELDS) or not isinstance(pred["active_mask"],list)
                or any(type(v) is not bool for v in pred["active_mask"]) or pred["active_mask"]!=mask
                or not isinstance(pred["values"],list) or len(pred["values"])!=len(FIELDS)
                or any(type(v) not in (int,float) or not math.isfinite(v) or not -1<=v<=1
                       or (not active and v!=0) for v,active in zip(pred["values"],mask,strict=True))):
            raise ValueError("Invalid numeric prediction")
    return result


def handoff(result,attrs,report_sha,weights_sha,render):
    validate_prediction(result,attrs,report_sha,weights_sha)
    report={"contract":RESULT,"status":"rejected","reason":result.get("reason"),
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":bridge.UPSTREAM_SHA,
                        "version":bridge.UPSTREAM_VERSION},
            "model":deepcopy(result["model"]),"input":deepcopy(attrs),
            "inputSha256":bridge.digest(bridge.canonical(attrs)),
            "inferenceSha256":bridge.digest(bridge.canonical(result)),
            "bridgeResultSha256":None,"candidateRgbaSha256":None,
            "targetUsed":False,"trainingEligible":False,"artApproved":False,
            "runtimePromotion":False}
    assets={"inference.json":deepcopy(result)}
    if result["status"]=="candidate":
        rendered,outputs=render(result["commands"])
        if (rendered["status"]!="review_required"
                or bridge.canonical(outputs["decoded-recipe.json"])!=bridge.canonical(result["recipe"])):
            raise ValueError("Bridge failed exact prediction replay")
        report.update(status="review_required",reason=None,
                      bridgeResultSha256=rendered["resultSha256"],
                      candidateRgbaSha256=rendered["renderedRgbaSha256"])
        assets.update(outputs)
        assets["bridge.json"]=rendered
    return {**report,"resultSha256":sem.digest(report)},assets


def run(attrs,checkout,model_run,report_sha,weights_sha):
    prediction=infer_backend(checkout,attrs,model_run,report_sha,weights_sha)
    return handoff(prediction,attrs,report_sha,weights_sha,
                   lambda commands:bridge.run(commands,checkout))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("attributes","dataset-checkout","model-run","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--report-sha",required=True)
    parser.add_argument("--weights-sha",required=True)
    args=parser.parse_args()
    try:
        attrs=bridge.strict_json(native.read(args.attributes,bridge.MAX_JSON))
        report,assets=run(attrs,args.dataset_checkout,args.model_run,args.report_sha,args.weights_sha)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in assets.items():
            path=args.output/name
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        parts.write_json(args.output/"handoff.json",report)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Dataset inference failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
