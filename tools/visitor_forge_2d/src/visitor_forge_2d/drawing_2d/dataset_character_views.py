"""V5.2: four independently authored 2D character projections, no image mirroring."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import re
import subprocess

from PIL import Image, ImageOps

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

JOB="A7_CHARACTER_VIEWS_JOB_V1"
RESULT="A7_CHARACTER_VIEWS_V1"
DIRECTIONS=("south","east","north","west")
ID=re.compile(r"[a-zA-Z0-9_-]{1,64}")


def equipment_identity(spec):
    return sorted((i["id"],i["bone"]) for i in spec["equipment"])


def preflight(job,expected):
    inference.check_sha(expected)
    if (not isinstance(job,dict) or set(job)!={"contract","characterId","canvas","anchor","views"}
            or job["contract"]!=JOB or sem.digest(job)!=expected
            or not isinstance(job["characterId"],str) or not ID.fullmatch(job["characterId"])):
        raise ValueError("Exact directional job required")
    size=job["canvas"]
    if (type(size) is not int or not 64<=size<=256
            or not isinstance(job["anchor"],list) or len(job["anchor"])!=2
            or any(type(v) is not int or not 0<=v<size for v in job["anchor"])):
        raise ValueError("Invalid common canvas or anchor")
    views=job["views"]
    if not isinstance(views,dict) or set(views)!=set(DIRECTIONS):
        raise ValueError("Exactly four explicit directional projections required")
    family=None
    identity=None
    authored=set()
    for direction in DIRECTIONS:
        v=views[direction]
        if (not isinstance(v,dict) or set(v)!={"rig","rigSha256","pose","appearance","outfit"}
                or outfit.sha(v["rig"])!=v["rigSha256"]
                or not isinstance(v["pose"],dict) or set(v["pose"])!={"schema","rotations"}
                or v["pose"]["schema"]!=character.POSE):
            raise ValueError("Invalid directional rig or pose identity")
        # V0.6.2 labels its 2D local-coordinate contract 'front'. Here it
        # carries a separately authored screen-space projection, NOT a
        # learned change of view. Direction identity belongs to this job.
        outfit.prepare(v["rig"],v["pose"]["rotations"],v["appearance"],v["outfit"])
        attrs=v["rig"]["condition"]
        if attrs["canvas"]!=size:
            raise ValueError("Directional canvas mismatch")
        eq=equipment_identity(v["outfit"])
        if family is None:
            family=attrs["category"]
            identity=eq
        elif attrs["category"]!=family or identity!=eq:
            raise ValueError("Character family or equipment identity changed")
        key=outfit.sha(v)
        if key in authored:
            raise ValueError("Repeated directional authoring")
        authored.add(key)
    return views


def receipt_hash(report):
    return sem.digest({k:v for k,v in report.items() if k!="resultSha256"})


def inspect(report,assets,view,size):
    if (not isinstance(report,dict) or report.get("contract")!=outfit.RESULT
            or report.get("resultSha256")!=receipt_hash(report)
            or report.get("rigSha256")!=view["rigSha256"]
            or report.get("outfitSha256")!=outfit.sha(view["outfit"])
            or report.get("artApproved") is not False
            or report.get("runtimePromotion") is not False
            or report.get("targetUsed") is not False
            or report.get("trainingEligible") is not False):
        raise ValueError("Invalid directional outfit receipt")
    status=report["status"]
    if status in ("rejected_pose","rejected_equipment"):
        if "candidate.png" in assets:
            raise ValueError("Rejected direction contains candidate")
        return None,report["reason"]
    if (status!="review_required" or report.get("geometryPreserved") is not True
            or report.get("reason") is not None):
        raise ValueError("Missing validated directional outfit")
    expected=equipment_identity(view["outfit"])
    checks=report["equipmentChecks"]
    if (not isinstance(checks,list) or sorted((c["id"],c["bone"]) for c in checks)!=expected
            or any(c.get("passed") is not True for c in checks)):
        raise ValueError("Incomplete directional equipment validation")
    raw=assets["candidate.png"]
    if bridge.digest(raw)!=report["candidatePngSha256"]:
        raise ValueError("Directional image hash mismatch")
    image=bridge.rgba(raw,size)
    bounds=image.getchannel("A").getbbox()
    if bounds[0]==0 or bounds[1]==0 or bounds[2]==size or bounds[3]==size:
        return None,"direction_clipped"
    return image,None


def run(job,expected,runner):
    views=preflight(job,expected)
    size=job["canvas"]
    rows={}
    images={}
    assets={"job.json":deepcopy(job)}
    for direction in DIRECTIONS:
        v=views[direction]
        row={"status":"error","reason":None,"authoringSha256":outfit.sha(v),
             "outfitHandoffSha256":None,"rgbaSha256":None,"bounds":None}
        rows[direction]=row
        try:
            receipt,outputs=runner(deepcopy(v))
            image,reason=inspect(receipt,outputs,v,size)
            row["outfitHandoffSha256"]=receipt["resultSha256"]
            assets[direction+"/outfit-handoff.json"]=receipt
            # A per-view successful render is still only diagnostic until
            # every view passes and the full sheet is emitted.
            for name,value in outputs.items():
                if not isinstance(name,str) or Path(name).name!=name or name in ("",".","..","outfit-handoff.json"):
                    raise ValueError("Unexpected directional artifact path")
                assets[direction+"/"+("view.png" if name=="candidate.png" else name)]=value
            if image is None:
                row.update(status="rejected",reason=reason)
                continue
            images[direction]=image
            row.update(status="review_required",rgbaSha256=bridge.digest(image.tobytes()),
                       bounds=list(image.getchannel("A").getbbox()))
        except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
            row.update(status="error",reason=type(exc).__name__)
    collisions=[]
    for i,d in enumerate(DIRECTIONS):
        if d not in images:
            continue
        a=images[d]
        for e in DIRECTIONS[i+1:]:
            if e not in images:
                continue
            b=images[e]
            # Compare both full canvases and cropped content. A shifted
            # copy/mirror must not pass merely because its anchor differs.
            ac=a.crop(a.getchannel("A").getbbox())
            bc=b.crop(b.getchannel("A").getbbox())
            def same(x,y):
                return x.size==y.size and x.tobytes()==y.tobytes()
            if same(a,b) or same(ac,bc):
                collisions.append({"directions":[d,e],"reason":"duplicate_render"})
            elif same(ImageOps.mirror(a),b) or same(ImageOps.mirror(ac),bc):
                collisions.append({"directions":[d,e],"reason":"mirrored_render"})
    complete=len(images)==4 and not collisions and all(r["status"]=="review_required" for r in rows.values())
    report={"contract":RESULT,"jobSha256":expected,"characterId":job["characterId"],
            "canvas":size,"anchor":deepcopy(job["anchor"]),"directionOrder":list(DIRECTIONS),
            "views":rows,"validViews":len(images),"collisions":collisions,
            "status":"review_required" if complete else "blocked",
            "sheetSha256":None,"sheetLayout":None,
            "projectionMode":"independently_authored_2d","neuralMultiView":False,
            "mirroringUsedForGeneration":False,"targetUsed":False,
            "trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    if complete:
        sheet=Image.new("RGBA",(size,4*size))
        layout=[]
        for i,d in enumerate(DIRECTIONS):
            sheet.paste(images[d],(0,i*size))
            layout.append({"direction":d,"frame":[0,i*size,size,size],"anchor":deepcopy(job["anchor"])})
        raw=outfit.encode(sheet)
        assets["spritesheet.png"]=raw
        report.update(sheetSha256=bridge.digest(raw),sheetLayout=layout)
    return {**report,"resultSha256":sem.digest(report)},assets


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
        assets["views.json"]=report
        for name,value in assets.items():
            path=args.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"validViews":report["validViews"],
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        parser.exit(2,"Directional character failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
