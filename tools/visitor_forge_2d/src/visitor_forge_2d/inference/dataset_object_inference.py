"""V4.3: offline neural object graphs, with strict original contact validation."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import dataset_bridge as bridge
from . import dataset_inference as primitive
from . import dataset_planner as planner
from . import native_visual_review as native
from . import semantic_knowledge as sem

MODEL="A7_OBJECT_MLP_V1"
UPSTREAM_RESULT="A7_OBJECT_INFERENCE_V1"
RESULT="A7_DATASET_OBJECT_HANDOFF_V1"
PLAN="A7_DATASET_OBJECT_PLAN_V1"
REVISION=bridge.OBJECT_UPSTREAM_SHA
VERSION=bridge.OBJECT_UPSTREAM_VERSION
POLICIES=("raw","topology")

WORKER=r"""
import json
import sys
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.object_inference import ObjectModel
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
model=ObjectModel(sys.argv[3])
if model.report_sha256!=sys.argv[4] or model.weights_sha256!=sys.argv[5]:
    raise ValueError("model identity mismatch")
print(json.dumps(model.predict(json.load(sys.stdin),sys.argv[6]),allow_nan=False))
"""


def validate_input(attrs):
    if (not isinstance(attrs,dict) or set(attrs)!={"kind","category","canvas","variant","materials"}
            or attrs["kind"]!="composition" or attrs["category"] not in planner.OBJECTS.values()
            or type(attrs["canvas"]) is not int or not 64<=attrs["canvas"]<=256
            or attrs["variant"] not in ("standard","alternate")
            or not isinstance(attrs["materials"],list) or not attrs["materials"]
            or any(not isinstance(m,str) or m not in planner.MATERIALS.values() for m in attrs["materials"])
            or attrs["materials"]!=sorted(set(attrs["materials"]))):
        raise ValueError("Expected explicit V2 composition attributes")
    return attrs


def plan(text):
    # Keep V4.2's immutable plan and accept only its complete object grammar.
    source=planner.plan(text)
    intent=source["compositionIntent"]
    report={"contract":PLAN,"request":text,"sourcePlanSha256":source["planSha256"],
            "status":"blocked","reason":source["reason"],"attributes":None,
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":REVISION,"version":VERSION},
            "trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    if intent is not None and {"category","canvas","variant","materials"}==set(intent):
        attrs={"kind":"composition",**deepcopy(intent)}
        attrs["materials"]=sorted(attrs["materials"])
        validate_input(attrs)
        report.update(status="ready_for_inference",reason=None,attributes=attrs)
    return {**report,"planSha256":sem.digest(report)}


def infer_backend(checkout,attrs,model_run,report_sha,weights_sha,policy):
    validate_input(attrs)
    if policy not in POLICIES:
        raise ValueError("Unknown graph policy")
    root=bridge.checked_checkout(checkout,REVISION)
    snapshots=primitive.model_snapshot(model_run,report_sha,weights_sha,schema=MODEL)
    meta=bridge.strict_json(snapshots["report.json"])
    if not isinstance(meta.get("training_support"),list) or not meta["training_support"]:
        raise ValueError("Explicit object training support required; legacy corpus access disabled")
    with tempfile.TemporaryDirectory(prefix="a7-object-inference-") as tmp:
        for name,raw in snapshots.items():
            (Path(tmp)/name).write_bytes(raw)
        done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),VERSION,
                             tmp,report_sha,weights_sha,policy],input=bridge.canonical(attrs),
                            stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,REVISION)
    if len(done.stdout)>bridge.MAX_JSON:
        raise ValueError("Inference response exceeds format budget")
    return bridge.strict_json(done.stdout)


def validate_prediction(result,attrs,report_sha,weights_sha,policy):
    validate_input(attrs)
    primitive.check_sha(report_sha)
    primitive.check_sha(weights_sha)
    required={"schema","input","policy","model","art_approved","promotion_approved","status"}
    if (policy not in POLICIES or not isinstance(result,dict) or not required<=set(result)
            or result["schema"]!=UPSTREAM_RESULT or result["policy"]!=policy
            or bridge.canonical(result["input"])!=bridge.canonical(attrs)
            or result["art_approved"] is not False or result["promotion_approved"] is not False):
        raise ValueError("Invalid object prediction identity")
    expected={"schema":MODEL,"weights_sha256":weights_sha,"report_sha256":report_sha,
              "legacy_support_from_corpus":False}
    if bridge.canonical(result["model"])!=bridge.canonical(expected):
        raise ValueError("Object model identity mismatch")
    optional={"prediction","categorical_choices_changed"}
    if bool("prediction" in result)!=bool("categorical_choices_changed" in result):
        raise ValueError("Incomplete graph diagnostics")
    if "prediction" in result:
        graph=result["prediction"]
        changes=result["categorical_choices_changed"]
        if (not isinstance(graph,dict) or set(graph)!={"schema","light","parts"}
                or graph["schema"]!="A7_OBJECT_GRAPH_V1"
                or not isinstance(graph["parts"],list) or not 2<=len(graph["parts"])<=16
                or type(changes) is not int or changes<0 or (policy=="raw" and changes!=0)):
            raise ValueError("Invalid graph diagnostics")
        bridge.canonical(graph)  # Reject nonfinite values; full decoder is upstream.
    if result["status"]=="rejected":
        if (not required|{"reason"}<=set(result)<=required|{"reason"}|optional
                or not isinstance(result["reason"],str) or not result["reason"]):
            raise ValueError("Invalid rejected graph")
    elif result["status"]=="candidate":
        if set(result)!=required|optional|{"recipe","commands"}:
            raise ValueError("Incomplete candidate graph")
        recipe=result["recipe"]
        commands=result["commands"]
        if (not isinstance(recipe,dict) or recipe.get("version")!=2
                or recipe.get("formula")!=attrs["category"] or recipe.get("size")!=attrs["canvas"]
                or recipe.get("variant")!=attrs["variant"]
                or not isinstance(recipe.get("parts"),list) or not 2<=len(recipe["parts"])<=16
                or len(recipe["parts"])!=len(result["prediction"]["parts"])
                or not isinstance(recipe.get("sockets"),list) or len(recipe["sockets"])!=len(recipe["parts"])-1
                or sorted({r["primitive"]["material"]["name"] for r in recipe["parts"]})!=attrs["materials"]
                or bridge.validate_program(commands)!=attrs["canvas"]
                or commands["commands"][0]["op"]!="begin_object"):
            raise ValueError("Object recipe violates requested condition")
    else:
        raise ValueError("Unknown inference status")
    return result


def handoff(prediction,attrs,report_sha,weights_sha,policy,render):
    validate_prediction(prediction,attrs,report_sha,weights_sha,policy)
    report={"contract":RESULT,"status":"rejected","reason":prediction.get("reason"),
            "input":deepcopy(attrs),"policy":policy,"model":deepcopy(prediction["model"]),
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":REVISION,"version":VERSION},
            "predictionSha256":bridge.digest(bridge.canonical(prediction)),
            "categoricalChoicesChanged":prediction.get("categorical_choices_changed"),
            "bridgeResultSha256":None,"partCount":None,"contactCount":None,
            "targetUsed":False,"templateFallback":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    assets={"inference.json":deepcopy(prediction)}
    if prediction["status"]=="candidate":
        rendered,outputs=render(prediction["commands"])
        if (rendered["status"]!="review_required"
                or bridge.canonical(outputs["decoded-recipe.json"])!=bridge.canonical(prediction["recipe"])
                or outputs["bridge-recipe.json"]["upstream"]["commit"]!=REVISION):
            raise ValueError("Object bridge failed exact recipe replay")
        report.update(status="review_required",reason=None,
                      partCount=len(prediction["recipe"]["parts"]),
                      contactCount=len(prediction["recipe"]["sockets"]),
                      bridgeResultSha256=rendered["resultSha256"])
        assets.update(outputs)
        assets["bridge.json"]=rendered
    return {**report,"resultSha256":sem.digest(report)},assets


def run(attrs,checkout,model_run,report_sha,weights_sha,policy="raw"):
    prediction=infer_backend(checkout,attrs,model_run,report_sha,weights_sha,policy)
    return handoff(prediction,attrs,report_sha,weights_sha,policy,
        lambda commands:bridge.run(commands,checkout,revision=REVISION,version=VERSION))


def execute(prepared,expected_sha,run_inference):
    primitive.check_sha(expected_sha)
    rebuilt=plan(prepared["request"])
    if rebuilt!=prepared or rebuilt["planSha256"]!=expected_sha:
        raise ValueError("Exact recomputed object plan required")
    if rebuilt["status"]=="blocked":
        report={"contract":RESULT,"status":"blocked","reason":rebuilt["reason"],
                "planSha256":expected_sha,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
        return {**report,"resultSha256":sem.digest(report)},{"plan.json":rebuilt}
    report,assets=run_inference(rebuilt["attributes"])
    report={k:v for k,v in report.items() if k!="resultSha256"}
    report["planSha256"]=expected_sha
    assets["plan.json"]=rebuilt
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="operation",required=True)
    prepare=sub.add_parser("plan")
    prepare.add_argument("--text",required=True)
    prepare.add_argument("--output",type=Path,required=True)
    execute_cmd=sub.add_parser("execute")
    for key in ("plan","dataset-checkout","model-run","output"):
        execute_cmd.add_argument("--"+key,type=Path,required=True)
    for key in ("plan-sha","report-sha","weights-sha"):
        execute_cmd.add_argument("--"+key,required=True)
    execute_cmd.add_argument("--policy",choices=POLICIES,default="raw")
    args=parser.parse_args()
    try:
        if args.operation=="plan":
            report=plan(args.text)
            planner.save(args.output,{"plan.json":report})
            print(json.dumps({"status":report["status"],"reason":report["reason"],
                              "planSha256":report["planSha256"]}))
            return 0 if report["status"]=="ready_for_inference" else 3
        report,assets=execute(bridge.strict_json(native.read(args.plan,bridge.MAX_JSON)),
            args.plan_sha,lambda attrs:run(attrs,args.dataset_checkout,args.model_run,
                                          args.report_sha,args.weights_sha,args.policy))
        assets["handoff.json"]=report
        planner.save(args.output,assets)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Object inference failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
