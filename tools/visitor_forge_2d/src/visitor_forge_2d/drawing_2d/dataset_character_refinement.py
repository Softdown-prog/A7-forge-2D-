"""V6.4: bounded, explicit geometry repair; original rig and evidence retained."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_character_visual_review as visual
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_CHARACTER_REFINEMENT_JOB_V1"
RESULT="A7_CHARACTER_REFINEMENT_V1"
CLIP_REASONS={"clipped anatomy part","equipment_clipped","canvas_edge_contact"}
CONTACT_REASONS={"disconnected anatomy joint","joint too far from projected anchor",
                 "disconnected anatomy part","anatomy joint outside contact"}
DIRECTIONS=((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1))


def prepare(job,expected):
    inference.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","rig","rigSha256","appearance","outfit",
            "maxTranslationPx","maxRadiusGrowthPx","radiusRoles","maxTrials"}
            or job["contract"]!=JOB or sem.digest(job)!=expected
            or outfit.sha(job["rig"])!=job["rigSha256"]):
        raise ValueError("Exact frozen refinement job required")
    size=character.validate(job["rig"],{},job["appearance"])
    outfit.prepare(job["rig"],{},job["appearance"],job["outfit"])
    for key,maximum in (("maxTranslationPx",3),("maxRadiusGrowthPx",2),("maxTrials",24)):
        if type(job[key]) is not int or not 0<=job[key]<=maximum:
            raise ValueError("Invalid explicit refinement budget")
    roles=job["radiusRoles"]
    if (not isinstance(roles,list) or len(roles)>4
            or any(not isinstance(role,str) or role not in character.PARENTS for role in roles)
            or len(set(roles))!=len(roles)):
        raise ValueError("Explicit unique radius roles required")
    return size


def proposals(job,reason,size):
    if reason in CLIP_REASONS:
        for step in range(1,job["maxTranslationPx"]+1):
            # L-infinity pixel budget. Move whole character, not its parts.
            for dx,dy in DIRECTIONS:
                rig=deepcopy(job["rig"])
                root=rig["bones"][0]["joint_offset"]
                root[0]+=2*step*dx/size
                root[1]+=2*step*dy/size
                yield {"kind":"root_translation","deltaPx":[step*dx,step*dy]},rig
    elif reason in CONTACT_REASONS:
        # Single explicitly authorized part, symmetric radii growth only.
        # Neither bone offsets nor rotations nor depth are modified.
        for step in range(1,job["maxRadiusGrowthPx"]+1):
            for role in job["radiusRoles"]:
                rig=deepcopy(job["rig"])
                bone=next(b for b in rig["bones"] if b["id"]==role)
                bone["radii"]=[v+2*step/size for v in bone["radii"]]
                yield {"kind":"single_part_radius_growth","role":role,"deltaPx":step},rig


def inspect(receipt,assets,rig,job,size):
    if (not isinstance(receipt,dict) or receipt.get("contract")!=outfit.RESULT
            or receipt.get("resultSha256")!=sem.digest({k:v for k,v in receipt.items() if k!="resultSha256"})
            or receipt.get("rigSha256")!=outfit.sha(rig)
            or receipt.get("outfitSha256")!=outfit.sha(job["outfit"])
            or any(receipt.get(k) is not False for k in
                   ("targetUsed","trainingEligible","artApproved","runtimePromotion"))):
        raise ValueError("Invalid refinement receipt")
    status=receipt["status"]
    if status=="review_required":
        if (receipt.get("geometryPreserved") is not True or receipt.get("reason") is not None
                or sorted((x["id"],x["bone"]) for x in receipt["equipmentChecks"])!=
                   sorted((x["id"],x["bone"]) for x in job["outfit"]["equipment"])
                or any(x.get("passed") is not True for x in receipt["equipmentChecks"])):
            raise ValueError("Incomplete outfit validation")
        raw=assets["candidate.png"]
        if bridge.digest(raw)!=receipt["candidatePngSha256"]:
            raise ValueError("Candidate hash mismatch")
        metrics=visual.raster_metrics(bridge.rgba(raw,size))
        reason=("canvas_edge_contact" if metrics["marginPx"]==0 else
                "disconnected_silhouette" if metrics["components8"]>1 else None)
        return reason,metrics
    if status not in ("rejected_pose","rejected_equipment"):
        raise ValueError("Unexpected outfit status")
    if "candidate.png" in assets or receipt.get("candidatePngSha256") is not None:
        raise ValueError("Rejected receipt has candidate")
    reason=receipt["reason"]
    if status=="rejected_equipment":
        failed=[c.get("reason") for c in receipt["equipmentChecks"] if c.get("passed") is not True]
        if failed and all(x=="equipment_clipped" for x in failed):
            reason="equipment_clipped"
    return reason,None


def run(job,expected,runner):
    size=prepare(job,expected)
    assets={"refinement-job.json":deepcopy(job)}
    report={"contract":RESULT,"jobSha256":expected,"originalRigSha256":job["rigSha256"],
            "status":"blocked","reason":None,"attempts":[],"selectedAttempt":None,
            "selectedRigSha256":None,"candidatePngSha256":None,"geometryModified":False,
            "gatesRelaxed":False,"targetUsed":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    def attempt(rig,change):
        index=len(report["attempts"])
        prefix=f"attempt-{index:02d}/"
        row={"index":index,"change":change,"rigSha256":outfit.sha(rig),
             "receiptSha256":None,"status":"error","reason":None,"raster":None}
        report["attempts"].append(row)
        assets[prefix+"input-rig.json"]=deepcopy(rig)
        try:
            outfit.prepare(rig,{},job["appearance"],job["outfit"])
            receipt,outputs=runner(deepcopy(rig),deepcopy(job["appearance"]),deepcopy(job["outfit"]))
            reason,metrics=inspect(receipt,outputs,rig,job,size)
            if any(not isinstance(name,str) or Path(name).name!=name or name in
                   ("",".","..","input-rig.json","outfit-handoff.json") for name in outputs):
                raise ValueError("Unexpected refinement evidence path")
            assets[prefix+"outfit-handoff.json"]=receipt
            for name,value in outputs.items():
                assets[prefix+("review-image.png" if name=="candidate.png" else name)]=value
            row.update(status=receipt["status"],reason=reason,raster=metrics,
                       receiptSha256=receipt["resultSha256"])
            return row,outputs
        except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
            row["reason"]=type(exc).__name__
            return row,{}
    def choose(row,outputs,rig):
        raw=outputs["candidate.png"]
        assets["selected-rig.json"]=deepcopy(rig)
        assets["candidate.png"]=raw
        report.update(status="review_required",reason=None,selectedAttempt=row["index"],
                      selectedRigSha256=row["rigSha256"],candidatePngSha256=bridge.digest(raw),
                      geometryModified=row["index"]!=0)
    baseline,outputs=attempt(job["rig"],{"kind":"unchanged"})
    if baseline["status"]=="review_required" and baseline["reason"] is None:
        choose(baseline,outputs,job["rig"])
    elif baseline["status"]!="error" and baseline["reason"] in CLIP_REASONS|CONTACT_REASONS:
        for i,(change,rig) in enumerate(proposals(job,baseline["reason"],size)):
            if i>=job["maxTrials"]:
                break
            row,outputs=attempt(rig,change)
            if row["status"]!="review_required" or row["reason"] is not None:
                continue
            # When an intact but edge-touching raster exists, require exact
            # translated RGBA parity, not merely an improved margin.
            if baseline["raster"] is not None:
                from PIL import Image
                old=bridge.rgba(assets["attempt-00/review-image.png"],size)
                translated=Image.new("RGBA",old.size)
                translated.paste(old,tuple(change["deltaPx"]))
                new=bridge.rgba(outputs["candidate.png"],size)
                if translated.tobytes()!=new.tobytes() or baseline["raster"]["foregroundPixels"]!=row["raster"]["foregroundPixels"]:
                    row["reason"]="translation_changed_visible_pixels"
                    continue
            choose(row,outputs,rig)
            break
        if report["selectedAttempt"] is None:
            report["reason"]="no_authorized_repair_passed"
    else:
        report["reason"]="unsupported_or_operational_failure"
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("job","dataset-checkout","output"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--job-sha",required=True)
    a=p.parse_args()
    try:
        job=bridge.strict_json(native.read(a.job,bridge.MAX_JSON))
        def runner(rig,appearance,spec):
            return outfit.run(rig,outfit.sha(rig),{},appearance,spec,
                lambda r,d,s:character.backend(a.dataset_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(a.dataset_checkout,r,i))
        report,assets=run(job,a.job_sha,runner)
        a.output.mkdir(parents=True,exist_ok=False)
        assets["refinement.json"]=report
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "selectedAttempt":report["selectedAttempt"],"resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Geometry refinement failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
