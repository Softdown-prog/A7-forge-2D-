"""V6.1: frozen checkpoint-pair comparison, no targets or automatic promotion."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from . import dataset_bridge as bridge
from . import dataset_character_models as models
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_CHARACTER_CHECKPOINT_BENCHMARK_JOB_V1"
RESULT="A7_CHARACTER_CHECKPOINT_BENCHMARK_V1"
GROUPS=("baseline","candidate")
KINDS=("anatomy","appearance")
ID=re.compile(r"[A-Za-z0-9_-]{1,64}")
STATUSES=("review_required","rejected","rejected_pose","rejected_equipment","error")


def prepare(job,expected):
    inference.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","checkpoints","cases"}
            or job["contract"]!=JOB or sem.digest(job)!=expected):
        raise ValueError("Exact frozen benchmark required")
    checkpoints=job["checkpoints"]
    if not isinstance(checkpoints,dict) or set(checkpoints)!=set(GROUPS):
        raise ValueError("Baseline and candidate model pairs required")
    for pair in checkpoints.values():
        if not isinstance(pair,dict) or set(pair)!=set(KINDS):
            raise ValueError("Both model identities required")
        for identity in pair.values():
            if not isinstance(identity,dict) or set(identity)!={"reportSha256","weightsSha256"}:
                raise ValueError("Explicit checkpoint hashes required")
            for value in identity.values():
                inference.check_sha(value)
    if all(checkpoints["baseline"][k]["weightsSha256"]==
           checkpoints["candidate"][k]["weightsSha256"] for k in KINDS):
        raise ValueError("At least one model weight identity must differ")
    cases=job["cases"]
    if not isinstance(cases,list) or not 1<=len(cases)<=64:
        raise ValueError("Invalid benchmark case count")
    ids=set()
    conditions=set()
    for case in cases:
        if (not isinstance(case,dict) or set(case)!={"id","attributes","style","baseAppearance",
                "allowExtrapolation"} or not isinstance(case["id"],str)
                or not ID.fullmatch(case["id"]) or case["id"] in ids
                or case["style"] not in models.STYLES or type(case["allowExtrapolation"]) is not bool):
            raise ValueError("Invalid benchmark case")
        ids.add(case["id"])
        models.anatomy.validate_attributes(case["attributes"])
        # Validate the explicit base independently of any predicted body.
        app=case["baseAppearance"]
        if (not isinstance(app,dict) or set(app)!={"schema","light","parts"}
                or app["schema"]!=character.STYLE or not isinstance(app["parts"],dict)
                or set(app["parts"])!=set(character.PARENTS)):
            raise ValueError("Complete explicit base appearance required")
        key=outfit.sha({k:v for k,v in case.items() if k!="id"})
        if key in conditions:
            raise ValueError("Duplicate benchmark condition")
        conditions.add(key)
    return cases


def inspect(receipt,outputs,case,identities):
    if (not isinstance(receipt,dict) or receipt.get("contract")!=models.RESULT
            or receipt.get("resultSha256")!=sem.digest({k:v for k,v in receipt.items() if k!="resultSha256"})
            or receipt.get("input")!=case["attributes"] or receipt.get("style")!=case["style"]
            or receipt.get("models")!=identities
            or receipt.get("upstream")!={"repository":bridge.UPSTREAM_REPO,"commit":models.REVISION,"version":models.VERSION}
            or receipt.get("renderBackend")!={"commit":character.REVISION,"version":character.VERSION}
            or receipt.get("baseAppearanceSha256")!=outfit.sha(case["baseAppearance"])
            or receipt.get("extrapolationAllowed") is not case["allowExtrapolation"]
            or any(receipt.get(k) is not False for k in
                   ("targetUsed","trainingEligible","artApproved","runtimePromotion"))):
        raise ValueError("Benchmark receipt identity mismatch")
    if not isinstance(outputs,dict) or receipt["status"] not in STATUSES[:-1]:
        raise ValueError("Unexpected model handoff status")
    for kind in KINDS:
        key=kind+"-inference.json"
        digest=receipt[kind+"PredictionSha256"]
        if digest is None:
            if key in outputs:
                raise ValueError("Unexpected inference evidence")
            continue
        if outfit.sha(outputs[key])!=digest:
            raise ValueError("Inference evidence identity mismatch")
        pred=outputs[key]
        ident=identities[kind]
        attrs=case["attributes"] if kind=="anatomy" else {**case["attributes"],"style":case["style"]}
        models.validate_prediction(pred,attrs,models.anatomy.MODEL if kind=="anatomy" else models.APPEARANCE_MODEL,
            ident["reportSha256"],ident["weightsSha256"],case["allowExtrapolation"],
            outputs.get("rig.json") if kind=="appearance" else None)
    if receipt["rigSha256"] is not None:
        if outfit.sha(outputs["rig.json"])!=receipt["rigSha256"]:
            raise ValueError("Rig identity mismatch")
        if outputs["anatomy-inference.json"]["rig"]!=outputs["rig.json"]:
            raise ValueError("Rendered rig changed prediction")
    if receipt["outfitHandoffSha256"] is not None:
        o=outputs["outfit-handoff.json"]
        if (o.get("contract")!=outfit.RESULT or o.get("resultSha256")!=receipt["outfitHandoffSha256"]
                or o["resultSha256"]!=sem.digest({k:v for k,v in o.items() if k!="resultSha256"})
                or o.get("status")!=receipt["status"] or o.get("rigSha256")!=receipt["rigSha256"]
                or o.get("outfitSha256")!=outfit.sha(outputs["appearance-inference.json"]["outfit"])
                or o.get("candidatePngSha256")!=receipt["candidatePngSha256"]
                or any(o.get(k) is not False for k in
                       ("targetUsed","trainingEligible","artApproved","runtimePromotion"))):
            raise ValueError("Outfit evidence identity mismatch")
    if receipt["status"]=="review_required":
        if (receipt["outfitHandoffSha256"] is None or receipt["anatomyPredictionSha256"] is None
                or receipt["appearancePredictionSha256"] is None or receipt["rigSha256"] is None
                or receipt["reason"] is not None):
            raise ValueError("Incomplete candidate receipt")
        raw=outputs["candidate.png"]
        if bridge.digest(raw)!=receipt["candidatePngSha256"]:
            raise ValueError("Candidate image identity mismatch")
        image=bridge.rgba(raw,case["attributes"]["canvas"])
        return {"rgbaSha256":bridge.digest(image.tobytes()),"bounds":list(image.getchannel("A").getbbox()),
                "pngBytes":len(raw)}
    if "candidate.png" in outputs or receipt["candidatePngSha256"] is not None:
        raise ValueError("Rejected case contains candidate")
    return None


def run(job,expected,runner):
    cases=prepare(job,expected)
    rows=[]
    assets={"benchmark-job.json":deepcopy(job)}
    for case in cases:
        row={"id":case["id"],"conditionSha256":outfit.sha({k:v for k,v in case.items() if k!="id"}),
             "category":case["attributes"]["category"],"style":case["style"],
             "canvas":case["attributes"]["canvas"],"allowExtrapolation":case["allowExtrapolation"],"runs":{}}
        rows.append(row)
        for group in GROUPS:
            prefix=group+"/"+case["id"]+"/"
            result={"status":"error","reason":None,"receiptSha256":None,"raster":None,
                    "anatomyDomain":None,"appearanceDomain":None}
            row["runs"][group]=result
            try:
                ids=job["checkpoints"][group]
                receipt,outputs=runner(group,deepcopy(case),deepcopy(ids))
                raster=inspect(receipt,outputs,case,ids)
                # Validate paths before storing any evidence.
                if any(not isinstance(name,str) or Path(name).name!=name or name in
                       ("",".","..","character-models.json") for name in outputs):
                    raise ValueError("Unexpected benchmark evidence path")
                for name,value in outputs.items():
                    assets[prefix+name]=value
                assets[prefix+"character-models.json"]=receipt
                result.update(status=receipt["status"],reason=receipt["reason"],
                              receiptSha256=receipt["resultSha256"],raster=raster)
                for kind in KINDS:
                    pred=outputs.get(kind+"-inference.json")
                    if pred is not None:
                        result[kind+"Domain"]=pred["family_domain"]
            except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
                # No omission or fallback: failures stay in the denominator.
                result["reason"]=type(exc).__name__
    summary={}
    for group in GROUPS:
        counts={s:sum(row["runs"][group]["status"]==s for row in rows) for s in STATUSES}
        summary[group]={"counts":counts,"coverage":counts["review_required"]/len(rows),
                        "caseCount":len(rows)}
    recovered=regressed=both=neither=0
    for row in rows:
        a,b=(row["runs"][g]["status"]=="review_required" for g in GROUPS)
        outcome="both_valid" if a and b else "recovered" if b else "regressed" if a else "neither_valid"
        row["outcome"]=outcome
        if outcome=="both_valid":
            both+=1
            row["sameRgba"]=row["runs"]["baseline"]["raster"]["rgbaSha256"]==row["runs"]["candidate"]["raster"]["rgbaSha256"]
        elif outcome=="recovered":
            recovered+=1
        elif outcome=="regressed":
            regressed+=1
        else:
            neither+=1
    report={"contract":RESULT,"jobSha256":expected,"checkpoints":deepcopy(job["checkpoints"]),
            "cases":rows,"summary":summary,"paired":{"recovered":recovered,"regressed":regressed,
            "bothValid":both,"neitherValid":neither},
            "coverageDelta":summary["candidate"]["coverage"]-summary["baseline"]["coverage"],
            "status":"review_required","qualityImprovementProven":False,
            "independentTestEvaluated":False,"targetUsed":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("job","dataset-checkout","render-checkout","output"):
        p.add_argument("--"+key,type=Path,required=True)
    for group in GROUPS:
        for kind in KINDS:
            p.add_argument(f"--{group}-{kind}-run",type=Path,required=True)
    p.add_argument("--job-sha",required=True)
    a=p.parse_args()
    try:
        job=bridge.strict_json(native.read(a.job,bridge.MAX_JSON))
        def runner(group,case,ids):
            def predict(kind,attrs,allow,rig=None):
                ident=ids[kind]
                return models.model_backend(a.dataset_checkout,kind,attrs,getattr(a,group+"_"+kind+"_run"),
                    ident["reportSha256"],ident["weightsSha256"],allow,rig)
            return models.run(case["attributes"],case["style"],case["baseAppearance"],ids,
                case["allowExtrapolation"],lambda attrs,allow:predict("anatomy",attrs,allow),
                lambda attrs,rig,allow:predict("appearance",attrs,allow,rig),
                lambda r,d,s:character.backend(a.render_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(a.render_checkout,r,i))
        report,assets=run(job,a.job_sha,runner)
        a.output.mkdir(parents=True,exist_ok=False)
        assets["benchmark.json"]=report
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"summary":report["summary"],"paired":report["paired"],
                          "resultSha256":report["resultSha256"]}))
        return 3 if any(v["counts"]["error"] for v in report["summary"].values()) else 0
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Character benchmark failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
