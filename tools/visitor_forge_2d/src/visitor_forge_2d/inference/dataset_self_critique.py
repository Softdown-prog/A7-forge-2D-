"""V4.4: auditable target-free topology correction and separate mask evaluation."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from . import dataset_bridge as bridge
from . import dataset_inference as primitive
from . import dataset_object_inference as obj
from . import native_visual_review as native
from . import semantic_critique as critique
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_DATASET_CRITIQUE_JOB_V1"
RESULT="A7_DATASET_CRITIQUE_V1"
EVALUATION="A7_DATASET_CRITIQUE_EVALUATION_V1"
CASE_ID=re.compile(r"[a-zA-Z0-9_-]{1,64}")
CATEGORIES=("role","parent","material")
FIXED=("shape","values","contact")


def hash_report(report):
    return sem.digest({k:v for k,v in report.items() if k!="resultSha256"})


def preflight(job,expected):
    primitive.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","reportSha256","weightsSha256","cases"}
            or job["contract"]!=JOB or sem.digest(job)!=expected):
        raise ValueError("Exact frozen critique job required")
    for field in ("reportSha256","weightsSha256"):
        primitive.check_sha(job[field])
    cases=job["cases"]
    if not isinstance(cases,list) or not cases:
        raise ValueError("Expected nonempty case list")
    ids=set()
    conditions=set()
    for case in cases:
        if (not isinstance(case,dict) or set(case)!={"id","attributes"}
                or not isinstance(case["id"],str) or not CASE_ID.fullmatch(case["id"])
                or case["id"] in ids):
            raise ValueError("Invalid or duplicate case id")
        obj.validate_input(case["attributes"])
        key=bridge.canonical(case["attributes"])
        if key in conditions:
            raise ValueError("Duplicate deterministic condition")
        ids.add(case["id"])
        conditions.add(key)
    return cases


def inspect_attempt(report,assets,attrs,report_sha,weights_sha,policy):
    pred=assets["inference.json"]
    obj.validate_prediction(pred,attrs,report_sha,weights_sha,policy)
    if (report.get("contract")!=obj.RESULT or report.get("policy")!=policy
            or report.get("input")!=attrs or report.get("model")!=pred["model"]
            or report.get("predictionSha256")!=bridge.digest(bridge.canonical(pred))
            or report.get("resultSha256")!=hash_report(report)
            or report.get("artApproved") is not False or report.get("runtimePromotion") is not False):
        raise ValueError("Invalid inference receipt")
    if pred["status"]=="rejected":
        if report["status"]!="rejected" or report["reason"]!=pred["reason"] or "candidate.png" in assets:
            raise ValueError("Invalid rejected attempt")
    else:
        if report["status"]!="review_required" or "candidate.png" not in assets:
            raise ValueError("Missing validated candidate")
        raw=assets["candidate.png"]
        rendering=assets["bridge.json"]
        if (rendering["resultSha256"]!=hash_report(rendering)
                or rendering["resultSha256"]!=report["bridgeResultSha256"]
                or bridge.digest(raw)!=rendering["renderedPngSha256"]
                or bridge.digest(bridge.rgba(raw,attrs["canvas"]).tobytes())!=rendering["renderedRgbaSha256"]
                or bridge.canonical(assets["decoded-recipe.json"])!=bridge.canonical(pred["recipe"])):
            raise ValueError("Candidate integrity mismatch")
    return pred


def categorical_delta(raw,corrected):
    """Only topology choices may change; no hidden numerical correction."""
    a,b=raw["prediction"],corrected["prediction"]
    if a["light"]!=b["light"] or len(a["parts"])!=len(b["parts"]):
        raise ValueError("Correction changed light or part count")
    changes=[]
    for i,(old,new) in enumerate(zip(a["parts"],b["parts"],strict=True)):
        if set(old)!=set(CATEGORIES+FIXED) or set(new)!=set(CATEGORIES+FIXED):
            raise ValueError("Incomplete graph slot")
        if any(bridge.canonical(old[k])!=bridge.canonical(new[k]) for k in FIXED):
            raise ValueError("Correction changed numeric parameters, shape or contact")
        for key in CATEGORIES:
            if type(old[key]) is not int or type(new[key]) is not int:
                raise ValueError("Invalid categorical graph field")
            if old[key]!=new[key]:
                changes.append({"slot":i,"field":key,"before":old[key],"after":new[key]})
    if len(changes)!=corrected["categorical_choices_changed"]:
        raise ValueError("Categorical change count mismatch")
    return changes


def one(case,report_sha,weights_sha,run):
    attrs=case["attributes"]
    row={"id":case["id"],"attributes":deepcopy(attrs),"rawStatus":"error",
         "rawReason":None,"rawReceiptSha256":None,"correctionStatus":"not_attempted",
         "correctionReason":None,"correctionReceiptSha256":None,"changes":[],
         "selectedPolicy":None,"selectedPngSha256":None}
    artifacts={}
    def attempt(policy):
        report,assets=run(deepcopy(attrs),policy)
        # Keep immutable receipts before selection; never overwrite raw output.
        pred=inspect_attempt(report,assets,attrs,report_sha,weights_sha,policy)
        artifacts.update({policy+"/"+name:value for name,value in assets.items()})
        artifacts[policy+"/handoff.json"]=report
        return report,pred,assets
    def choose(policy,assets):
        row["selectedPolicy"]=policy
        row["selectedPngSha256"]=bridge.digest(assets["candidate.png"])
    try:
        report,raw,assets=attempt("raw")
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        row["rawReason"]=type(exc).__name__
        return row,artifacts
    row.update(rawStatus=report["status"],rawReason=report["reason"],
               rawReceiptSha256=report["resultSha256"])
    if report["status"]=="review_required":
        choose("raw",assets)
        return row,artifacts
    if "prediction" not in raw:
        row["correctionReason"]="no_decoded_graph"
        return row,artifacts
    try:
        report,corrected,assets=attempt("topology")
        row["correctionReceiptSha256"]=report["resultSha256"]
        if "prediction" in corrected:
            row["changes"]=categorical_delta(raw,corrected)
        row.update(correctionStatus=report["status"],correctionReason=report["reason"])
        if report["status"]=="review_required":
            if not row["changes"]:
                raise ValueError("No verified categorical correction")
            choose("topology",assets)
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        row.update(correctionStatus="error",correctionReason=type(exc).__name__,
                   selectedPolicy=None,selectedPngSha256=None)
    return row,artifacts


def run(job,expected,runner):
    cases=preflight(job,expected)
    rows=[]
    assets={}
    for case in cases:
        row,outputs=one(case,job["reportSha256"],job["weightsSha256"],runner)
        rows.append(row)
        assets.update({case["id"]+"/"+name:value for name,value in outputs.items()})
    n=len(rows)
    raw=sum(r["selectedPolicy"]=="raw" for r in rows)
    fixed=sum(r["selectedPolicy"]=="topology" for r in rows)
    report={"contract":RESULT,"jobSha256":expected,"model":{"schema":obj.MODEL,
             "reportSha256":job["reportSha256"],"weightsSha256":job["weightsSha256"]},
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":obj.REVISION,"version":obj.VERSION},
            "cases":rows,"total":n,"rawValid":raw,"correctedValid":fixed,
            "rawCoverage":raw/n,"selectedCoverage":(raw+fixed)/n,
            "rawRejected":sum(r["rawStatus"]=="rejected" for r in rows),
            "rawErrors":sum(r["rawStatus"]=="error" for r in rows),
            "correctionErrors":sum(r["correctionStatus"]=="error" for r in rows),
            "unresolved":n-raw-fixed,"targetUsed":False,"templateFallback":False,
            "trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    return {**report,"resultSha256":sem.digest(report)},assets


def evaluate(report,expected,targets,load_png):
    """Score already frozen selections, never call the model or choose by target.

    targets maps each case ID to (native binary mask bytes, SHA-256).
    """
    primitive.check_sha(expected)
    if (report.get("contract")!=RESULT or report.get("resultSha256")!=expected
            or hash_report(report)!=expected or report.get("targetUsed") is not False):
        raise ValueError("Exact frozen critique result required")
    rows=report["cases"]
    if not rows or len(rows)!=report["total"] or set(targets)!={r["id"] for r in rows}:
        raise ValueError("Targets must cover every frozen case")
    scores=[]
    for row in rows:
        size=row["attributes"]["canvas"]
        raw,checksum=targets[row["id"]]
        primitive.check_sha(checksum)
        if bridge.digest(raw)!=checksum:
            raise ValueError("Target mask hash mismatch")
        mask=native.binary(raw,(size,size))
        if native.count(mask)==size*size:
            raise ValueError("Target needs background")
        score=None
        if row["selectedPolicy"] is not None:
            if row["selectedPolicy"] not in ("raw","topology"):
                raise ValueError("Unknown selected policy")
            png=load_png(row["id"],row["selectedPolicy"])
            if bridge.digest(png)!=row["selectedPngSha256"]:
                raise ValueError("Selected render hash mismatch")
            score=critique.measure(bridge.rgba(png,size),mask)
        passed=bool(score and score["iou"]>=native.MIN_IOU
                    and score["boundaryF1"]>=native.MIN_BOUNDARY_F1
                    and score["enclosedDifferencePixels"]==0)
        scores.append({"id":row["id"],"selectedPolicy":row["selectedPolicy"],
                       "targetSha256":checksum,"metrics":score,"geometryGatePassed":passed})
    n=len(scores)
    result={"contract":EVALUATION,"critiqueSha256":expected,"cases":scores,"total":n,
            "geometryPassRate":sum(s["geometryGatePassed"] for s in scores)/n,
            "meanIouAllCases":sum(s["metrics"]["iou"] if s["metrics"] else 0 for s in scores)/n,
            "meanBoundaryF1AllCases":sum(s["metrics"]["boundaryF1"] if s["metrics"] else 0 for s in scores)/n,
            "selectionChanged":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    return {**result,"resultSha256":sem.digest(result)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="operation",required=True)
    execute=sub.add_parser("run")
    for key in ("job","dataset-checkout","model-run","output"):
        execute.add_argument("--"+key,type=Path,required=True)
    execute.add_argument("--job-sha",required=True)
    assess=sub.add_parser("evaluate")
    for key in ("result","targets","output"):
        assess.add_argument("--"+key,type=Path,required=True)
    assess.add_argument("--result-sha",required=True)
    args=parser.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        if args.operation=="run":
            job=read(args.job)
            preflight(job,args.job_sha)
            report,assets=run(job,args.job_sha,lambda attrs,policy:obj.run(
                attrs,args.dataset_checkout,args.model_run,job["reportSha256"],job["weightsSha256"],policy))
            args.output.mkdir(parents=True,exist_ok=False)
            for name,value in assets.items():
                path=args.output/name
                path.parent.mkdir(parents=True,exist_ok=True)
                if name.endswith(".png"):
                    with path.open("xb") as stream:
                        stream.write(value)
                else:
                    parts.write_json(path,value)
            parts.write_json(args.output/"critique.json",report)
            print(json.dumps({"resultSha256":report["resultSha256"],"total":report["total"],
                              "rawCoverage":report["rawCoverage"],"selectedCoverage":report["selectedCoverage"]}))
            return 0 if not report["unresolved"] else 3
        report=read(args.result)
        targets=read(args.targets)
        if not isinstance(targets,dict):
            raise ValueError("Expected target manifest")
        root=args.targets.resolve().parent
        def mask(row):
            if not isinstance(row,dict) or set(row)!={"path","sha256"}:
                raise ValueError("Invalid mask record")
            relative=Path(row["path"])
            path=(root/relative).resolve()
            if relative.is_absolute() or not path.is_relative_to(root):
                raise ValueError("Target path escapes manifest")
            return native.read(path,bridge.MAX_PNG),row["sha256"]
        def load(case,policy):
            if not isinstance(case,str) or not CASE_ID.fullmatch(case):
                raise ValueError("Invalid case id")
            return native.read(args.result.parent/case/policy/"candidate.png",bridge.MAX_PNG)
        result=evaluate(report,args.result_sha,{k:mask(v) for k,v in targets.items()},load)
        parts.write_json(args.output,result)
        print(json.dumps({"resultSha256":result["resultSha256"],"geometryPassRate":result["geometryPassRate"]}))
        return 0 if result["geometryPassRate"]==1 else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Dataset critique failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
