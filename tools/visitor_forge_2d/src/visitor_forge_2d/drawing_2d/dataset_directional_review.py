"""V7.0: canonical Dataset Forge directional diagnostics and independent handoff."""
import argparse
import base64
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_character_views as views
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

RESULT="A7_DATASET_DIRECTIONAL_REVIEW_HANDOFF_V1"
REVISION=bridge.DIRECTIONAL_UPSTREAM_SHA
VERSION=bridge.DIRECTIONAL_UPSTREAM_VERSION
WORKER=r"""
import json,sys
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.directional_review import review
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
request=json.load(sys.stdin)
print(json.dumps(review(request["family"],request["seed"],request["size"]),allow_nan=False))
"""


def request(family,seed,size):
    if (family not in ("balanced","slender","sturdy","compact")
            or type(seed) is not int or not 0<=seed<2**64
            or type(size) is not int or not 64<=size<=256):
        raise ValueError("Explicit directional development condition required; reserved test family excluded")
    return {"family":family,"seed":seed,"size":size}


def backend(checkout,condition):
    root=bridge.checked_checkout(checkout,REVISION)
    done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),VERSION],
        input=bridge.canonical(condition),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,REVISION)
    if len(done.stdout)>12*bridge.MAX_PNG:
        raise ValueError("Directional response exceeds format budget")
    return bridge.strict_json(done.stdout)


def decode(payload,size):
    if not isinstance(payload,dict) or set(payload)!={"sha256","png_base64"}:
        raise ValueError("Invalid preview payload")
    raw=base64.b64decode(payload["png_base64"],validate=True)
    if len(raw)>bridge.MAX_PNG or bridge.digest(raw)!=payload["sha256"]:
        raise ValueError("Directional preview hash mismatch")
    return raw,bridge.rgba(raw,size)


def inspect_geometry(geometry,size):
    if (not isinstance(geometry,dict) or geometry.get("composition")!="legacy_fixed_order"
            or set(geometry.get("parts",{}))!=set(character.PARENTS)):
        raise ValueError("Incomplete directional geometry")
    for role,row in geometry["parts"].items():
        if "error" in row:
            if not isinstance(row["error"],str):
                raise ValueError("Invalid geometry error")
            continue
        total,visible=row["support_pixels"],row["visible_pixels"]
        if (type(total) is not int or type(visible) is not int or not 0<=visible<=total<=size*size
                or row["visibility_fraction"]!=(visible/total if total else 0.)
                or type(row["clipped"]) is not bool):
            raise ValueError("Invalid visibility counts")
        contact=row["contact_pixels"]
        error=row["anchor_error_px"]
        if contact is not None and (type(contact) is not int or not 0<=contact<=total):
            raise ValueError("Invalid contact counts")
        if error is not None and (contact is None or contact==0 or not character.number(error,0,4*size)):
            raise ValueError("Invalid anchor error")
    for key in ("fully_occluded","clipped","disconnected","contact_outside_tolerance"):
        if not isinstance(geometry[key],list) or not set(geometry[key])<=set(character.PARENTS):
            raise ValueError("Invalid directional diagnostic roles")


def run(condition,upstream,runner):
    if set(condition)=={"family","size","source_recipe_sha256"}:
        from . import dataset_inference as inference
        inference.check_sha(condition["source_recipe_sha256"])
        request(condition["family"],0,condition["size"])
    else:
        request(**condition)
    if (not isinstance(upstream,dict) or upstream.get("schema")!="A7_DIRECTIONAL_REVIEW_V1"
            or upstream.get("local_review_only") is not True
            or any(upstream.get(k) is not False for k in ("art_approved","training_approved","asset_forge_validated"))
            or set(upstream.get("views",{}))!=set(views.DIRECTIONS)):
        raise ValueError("Invalid upstream review contract")
    proposal=upstream["proposal"]
    if (proposal.get("schema")!="A7_DIRECTIONAL_PROJECTION_V1"
            or any(proposal.get(k)!=v for k,v in condition.items())
            or proposal.get("status") not in ("rejected","review_required")
            or set(proposal.get("views",{}))!=set(views.DIRECTIONS)
            or any(proposal.get(k) is not False for k in ("art_approved","training_approved"))):
        raise ValueError("Upstream proposal identity mismatch")
    assets={"upstream-review.json":{k:deepcopy(v) for k,v in upstream.items() if k not in ("views","sheet")}}
    rows={}
    images={}
    for direction in views.DIRECTIONS:
        entry=upstream["views"][direction]
        state=entry["result"]
        if state!=proposal["views"][direction] or state["status"] not in ("rejected","review_required"):
            raise ValueError("Directional status mismatch")
        inspect_geometry(entry["geometry"],condition["size"])
        row={"status":state["status"],"reason":state["reason"],"geometry":deepcopy(entry["geometry"]),
             "upstreamRgbaSha256":None,"assetRgbaSha256":None,"pixelParity":None}
        rows[direction]=row
        if state["status"]=="rejected":
            if "image" in entry or not isinstance(state["reason"],str):
                raise ValueError("Rejected direction has image or no reason")
            continue
        raw,im=decode(entry["image"],condition["size"])
        if (bridge.digest(im.tobytes())!=state["rgba_sha256"]
                or list(im.getchannel("A").getbbox())!=state["bounds"] or state["reason"] is not None):
            raise ValueError("Upstream raster evidence mismatch")
        row["upstreamRgbaSha256"]=state["rgba_sha256"]
        images[direction]=im
        assets["upstream-"+direction+".png"]=raw
    job=upstream["job"]
    report={"contract":RESULT,"input":deepcopy(condition),
            "upstream":{"repository":bridge.UPSTREAM_REPO,"commit":REVISION,"version":VERSION},
            "projection":"orthographic_authored_depth_prior","proposalSha256":outfit.sha(proposal),
            "views":rows,"upstreamValidViews":len(images),"assetValidViews":None,
            "status":"blocked","reason":proposal["reason"],"assetResultSha256":None,
            "sheetSha256":None,"neuralMultiView":False,"targetUsed":False,
            "trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    if job is None:
        if proposal["status"]!="rejected" or "sheet" in upstream or proposal["job_sha256"] is not None:
            raise ValueError("Invalid rejected projection")
    else:
        digest=sem.digest(job)
        if (proposal["status"]!="review_required" or proposal["reason"] is not None
                or proposal["job_sha256"]!=digest or len(images)!=4
                or job["characterId"]!=proposal["character_id"] or job["canvas"]!=condition["size"]):
            raise ValueError("Invalid projected job identity")
        views.preflight(job,digest)
        if any(v["rig"]["condition"]["category"]!=condition["family"] or v["outfit"]["equipment"]
               for v in job["views"].values()):
            raise ValueError("Projected character identity mismatch")
        payload=upstream["sheet"]
        raw=base64.b64decode(payload["png_base64"],validate=True)
        n=condition["size"]
        if len(raw)>bridge.MAX_PNG or bridge.digest(raw)!=payload["sha256"]:
            raise ValueError("Upstream sheet identity mismatch")
        with Image.open(BytesIO(raw)) as sheet:
            if sheet.format!="PNG" or sheet.mode!="RGBA" or sheet.size!=(n,4*n):
                raise ValueError("Invalid upstream sheet")
            for i,d in enumerate(views.DIRECTIONS):
                if sheet.crop((0,i*n,n,(i+1)*n)).tobytes()!=images[d].tobytes():
                    raise ValueError("Upstream sheet/view mismatch")
        assets["upstream-sheet.png"]=raw
        assets["views-job.json"]=deepcopy(job)
        result,outputs=views.run(job,digest,runner)
        report.update(assetValidViews=result["validViews"],assetResultSha256=result["resultSha256"])
        assets["asset-views.json"]=result
        for name,value in outputs.items():
            assets["asset/"+("diagnostic-sheet.png" if name=="spritesheet.png" else name)]=value
        for d in views.DIRECTIONS:
            a=result["views"][d]["rgbaSha256"]
            rows[d]["assetRgbaSha256"]=a
            rows[d]["pixelParity"]=a==rows[d]["upstreamRgbaSha256"] if a is not None else False
        if result["status"]=="review_required" and all(v["pixelParity"] for v in rows.values()):
            raw=outputs["spritesheet.png"]
            if bridge.digest(raw)!=result["sheetSha256"]:
                raise ValueError("Asset sheet hash mismatch")
            assets["candidate-sheet.png"]=raw
            report.update(status="review_required",reason=None,sheetSha256=bridge.digest(raw))
        else:
            report["reason"]="asset_render_rejected_or_pixel_parity_failed"
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--family",required=True)
    p.add_argument("--seed",type=int,required=True)
    p.add_argument("--size",type=int,default=96)
    for key in ("dataset-checkout","render-checkout","output"):
        p.add_argument("--"+key,type=Path,required=True)
    a=p.parse_args()
    try:
        condition=request(a.family,a.seed,a.size)
        def runner(v):
            return outfit.run(v["rig"],v["rigSha256"],v["pose"]["rotations"],v["appearance"],v["outfit"],
                lambda r,d,s:character.backend(a.render_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(a.render_checkout,r,i))
        report,assets=run(condition,backend(a.dataset_checkout,condition),runner)
        a.output.mkdir(parents=True,exist_ok=False)
        assets["directional-review.json"]=report
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"reason":report["reason"],
                          "upstreamValidViews":report["upstreamValidViews"],
                          "assetValidViews":report["assetValidViews"],"resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Directional review failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
