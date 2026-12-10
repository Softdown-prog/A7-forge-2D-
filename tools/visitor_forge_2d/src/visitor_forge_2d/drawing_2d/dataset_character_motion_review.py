"""V5.4: bounded temporal repair without modifying authored poses or the rig."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_character_views as views
from . import dataset_character_animation as animation
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_CHARACTER_MOTION_REVIEW_JOB_V1"
RESULT="A7_CHARACTER_MOTION_REVIEW_V1"


def prepare(job,expected):
    inference.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","animationJob","animationJobSha256",
            "maxFrameCount","jointLimits"}
            or job["contract"]!=JOB or sem.digest(job)!=expected):
        raise ValueError("Exact frozen motion review job required")
    original=job["animationJob"]
    planned=animation.prepare(original,job["animationJobSha256"])
    if type(job["maxFrameCount"]) is not int or not len(planned)<=job["maxFrameCount"]<=16:
        raise ValueError("Invalid authorized frame count")
    limits=job["jointLimits"]
    if not isinstance(limits,dict) or set(limits)!=set(views.DIRECTIONS):
        raise ValueError("Explicit joint limits map for each direction required")
    for d,roles in limits.items():
        if not isinstance(roles,dict) or not set(roles)<=set(character.PARENTS):
            raise ValueError("Invalid anatomical limit roles")
        for pair in roles.values():
            if not character.vector(pair,2,-3.141592653589793,3.141592653589793) or pair[0]>pair[1]:
                raise ValueError("Invalid local rotation limit")
    return planned


def limit_violations(planned,limits):
    violations=[]
    for i,(frame,_) in enumerate(planned):
        for d in views.DIRECTIONS:
            for role,(lo,hi) in limits[d].items():
                value=frame["views"][d]["pose"]["rotations"][role]
                if not lo-1e-12<=value<=hi+1e-12:
                    violations.append({"frame":i,"direction":d,"joint":role,
                                       "rotation":value,"allowed":[lo,hi]})
    return violations


def subdivide(original,factor):
    if type(factor) is not int or factor<2 or not original["loop"]:
        raise ValueError("Only integer subdivision of closed clips is supported")
    n=original["frameCount"]*factor
    dt=original["frameDurationMs"]
    if n>16 or dt%factor or dt//factor<20:
        raise ValueError("Subdivision violates exact timing or frame contract")
    revised=deepcopy(original)
    revised["frameCount"]=n
    revised["frameDurationMs"]=dt//factor
    for track in revised["tracks"].values():
        for key in track:
            key["frame"]*=factor
    return revised


def measures(report):
    transitions=report["transitions"]
    values=[t["maxJointStepPx"] for t in transitions if t["maxJointStepPx"] is not None]
    return {"validFrames":report["validFrames"],"frameCount":report["frameCount"],
            "failedTransitions":sum(not t["passed"] for t in transitions),
            "maxJointStepPx":max(values) if values else None,
            "distinctFrames":deepcopy(report["distinctFrames"])}


def can_repair(report):
    # Never retry a raster, contact, equipment, integrity or static-motion
    # failure by changing the pose sequence.
    return (report["status"]=="blocked" and report["validFrames"]==report["frameCount"]
            and all(n>=2 for n in report["distinctFrames"].values())
            and all(t["maxJointStepPx"] is not None for t in report["transitions"])
            and any(not t["passed"] for t in report["transitions"]))


def retained(original,trial,old_assets,new_assets,factor):
    # The original key samples must remain pixel-identical, not merely close.
    for i in range(original["frameCount"]):
        for d in views.DIRECTIONS:
            name=f"frame-{i:02d}/{d}/view.png"
            other=f"frame-{i*factor:02d}/{d}/view.png"
            a=bridge.rgba(old_assets[name],original["canvas"])
            b=bridge.rgba(new_assets[other],original["canvas"])
            if a.tobytes()!=b.tobytes():
                return False
    return (original["durationMs"]==trial["durationMs"]
            and original["characterId"]==trial["characterId"]
            and original["anchor"]==trial["anchor"]
            and original["directionOrder"]==trial["directionOrder"]
            and all(trial["distinctFrames"][d]>=original["distinctFrames"][d] for d in views.DIRECTIONS))


def run(job,expected,runner):
    planned=prepare(job,expected)
    original=job["animationJob"]
    report={"contract":RESULT,"jobSha256":expected,"originalJobSha256":job["animationJobSha256"],
            "status":"blocked","reason":None,"jointLimitViolations":limit_violations(planned,job["jointLimits"]),
            "jointLimitsDeclared":sum(len(v) for v in job["jointLimits"].values()),
            "attempts":[],"selectedFactor":None,"selectedAnimationSha256":None,
            "sheetSha256":None,"originalSamplesRetained":False,
            "rigModified":False,"gatesRelaxed":False,"footContactSolved":False,
            "targetUsed":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    assets={"motion-review-job.json":deepcopy(job)}
    def finish():
        return {**report,"resultSha256":sem.digest(report)},assets
    def attempt(candidate,factor):
        key="original" if factor==1 else f"subdivision-{factor}"
        digest=sem.digest(candidate)
        receipt,outputs=animation.run(candidate,digest,runner)
        if receipt["jobSha256"]!=digest or receipt["resultSha256"]!=views.receipt_hash(receipt):
            raise ValueError("Invalid animation receipt")
        assets[key+"/animation.json"]=receipt
        for name,value in outputs.items():
            # All outputs remain diagnostic until final selection.
            assets[key+"/"+("diagnostic-sheet.png" if name=="spritesheet.png" else name)]=value
        row={"factor":factor,"jobSha256":digest,"animationSha256":receipt["resultSha256"],
             "status":receipt["status"],"metrics":measures(receipt),
             "originalSamplesRetained":None,"reason":None}
        report["attempts"].append(row)
        return receipt,outputs,row
    def choose(receipt,outputs,factor):
        raw=outputs["spritesheet.png"]
        if bridge.digest(raw)!=receipt["sheetSha256"]:
            raise ValueError("Selected sheet hash mismatch")
        assets["spritesheet.png"]=raw
        assets["selected-animation.json"]=receipt
        report.update(status="review_required",reason=None,selectedFactor=factor,
                      selectedAnimationSha256=receipt["resultSha256"],
                      sheetSha256=receipt["sheetSha256"],originalSamplesRetained=True)
    baseline,baseline_assets,base_row=attempt(original,1)
    if report["jointLimitViolations"]:
        report["reason"]="declared_joint_limit_violation"
        return finish()
    if baseline["status"]=="review_required":
        base_row["originalSamplesRetained"]=True
        choose(baseline,baseline_assets,1)
        return finish()
    if not can_repair(baseline):
        report["reason"]="non_temporal_failure"
        return finish()
    if not original["loop"]:
        report["reason"]="nonloop_retime_not_authorized"
        return finish()
    # Increasing sample count only. Preserve exact authored times and
    # total duration. Every attempt goes through the unmodified V5.3 gates.
    for factor in range(2,job["maxFrameCount"]//original["frameCount"]+1):
        if original["frameDurationMs"]%factor or original["frameDurationMs"]//factor<20:
            continue
        revised=subdivide(original,factor)
        sampled=animation.prepare(revised,sem.digest(revised))
        if limit_violations(sampled,job["jointLimits"]):
            continue
        trial,outputs,row=attempt(revised,factor)
        if trial["validFrames"]!=trial["frameCount"]:
            row["reason"]="new_frame_failure"
            continue
        kept=retained(baseline,trial,baseline_assets,outputs,factor)
        row["originalSamplesRetained"]=kept
        if not kept:
            row["reason"]="original_sample_regression"
            continue
        before=base_row["metrics"]["maxJointStepPx"]
        after=row["metrics"]["maxJointStepPx"]
        if trial["status"]=="review_required" and after is not None and after<before-1e-9:
            choose(trial,outputs,factor)
            return finish()
        row["reason"]="temporal_gate_not_recovered"
    report["reason"]="no_authorized_subdivision_passed"
    return finish()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("job","dataset-checkout","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--job-sha",required=True)
    args=parser.parse_args()
    try:
        job=bridge.strict_json(native.read(args.job,bridge.MAX_JSON))
        def runner(v):
            return outfit.run(v["rig"],v["rigSha256"],v["pose"]["rotations"],v["appearance"],v["outfit"],
                lambda r,d,s:character.backend(args.dataset_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(args.dataset_checkout,r,i))
        report,assets=run(job,args.job_sha,runner)
        args.output.mkdir(parents=True,exist_ok=False)
        assets["motion-review.json"]=report
        for name,value in assets.items():
            path=args.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "selectedFactor":report["selectedFactor"],"resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Motion review failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
