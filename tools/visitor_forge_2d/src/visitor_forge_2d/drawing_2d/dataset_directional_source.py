"""V7.1: project an exact supplied frontal body recipe, including learned wardrobe."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

from . import dataset_bridge as bridge
from . import dataset_character_rig as character
from . import dataset_character_appearance as outfit
from . import dataset_directional_review as review
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

RESULT="A7_DIRECTIONAL_SOURCE_HANDOFF_V1"
STYLE_FIELDS={"formula","color","ambient","specular","material"}
WORKER=r"""
import json,sys
import numpy as np
from PIL import Image
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.anatomy import assemble
from a7_dataset.anatomy_rig import extract_rig
from a7_dataset.character_appearance import appearance,OUTFIT
from a7_dataset.directional_projection import project,DIRECTIONS
from a7_dataset.directional_review import visibility,image_payload
from a7_dataset.directional_batch import image_keys,inspect_job,semantic_hash,JOB
from a7_dataset.batch import digest,json_bytes
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
body=json.load(sys.stdin)
assemble(body)
source=digest(json_bytes(body))
family,size=body["family"],body["size"]
cid="s-"+source[:32]
proposal={"schema":"A7_DIRECTIONAL_PROJECTION_V1","character_id":cid,
          "family":family,"size":size,"source_recipe_sha256":source,
          "status":"rejected","views":{},"reason":None,"job_sha256":None,
          "art_approved":False,"training_approved":False}
result={"schema":"A7_DIRECTIONAL_REVIEW_V1","proposal":proposal,"views":{},"job":None,
        "local_review_only":True,"art_approved":False,"training_approved":False,
        "asset_forge_validated":False}
views,images,keys={},{},set()
for d in DIRECTIONS:
    entry={"geometry":visibility(body,d)}
    result["views"][d]=entry
    try:
        recipe,rgba=project(body,d)
        k,m,bounds=image_keys(Image.fromarray(rgba))
        if k in keys or m in keys:
            raise ValueError("duplicate or mirrored projection")
        rig=extract_rig(recipe)
        views[d]={"rig":rig,"rigSha256":digest(json_bytes(rig)),
                  "pose":{"schema":"A7_ANATOMY_POSE_V1","rotations":{}},
                  "appearance":appearance(recipe),
                  "outfit":{"schema":OUTFIT,"wardrobe":{},"equipment":[]}}
        keys.update((k,m))
        images[d]=rgba
        state={"status":"review_required","bounds":bounds,
               "rgba_sha256":digest(rgba.tobytes()),"reason":None}
        entry["image"]=image_payload(rgba)
    except (ValueError,FloatingPointError,np.linalg.LinAlgError) as exc:
        state={"status":"rejected","reason":str(exc)}
    entry["result"]=state
    proposal["views"][d]=state
if len(views)!=4:
    proposal["reason"]="one_or_more_projections_rejected"
else:
    job={"contract":JOB,"characterId":cid,"canvas":size,
         "anchor":[size//2,round(.93*(size-1))],"views":views}
    try:
        inspect_job(job)
    except ValueError as exc:
        proposal["reason"]=str(exc)
    else:
        proposal.update(status="review_required",job_sha256=semantic_hash(job))
        result["job"]=job
        result["sheet"]=image_payload(np.concatenate([images[d] for d in DIRECTIONS],axis=0))
print(json.dumps(result,allow_nan=False))
"""


def prepare(recipe,expected):
    inference.check_sha(expected)
    if (not isinstance(recipe,dict) or set(recipe)!={"schema","family","size","view","light","parts","joints"}
            or recipe["schema"]!="A7_ANATOMY_RECIPE_V1" or recipe["view"]!="front"
            or outfit.sha(recipe)!=expected):
        raise ValueError("Exact frozen frontal source recipe required")
    review.request(recipe["family"],0,recipe["size"])
    if (not isinstance(recipe["parts"],list) or len(recipe["parts"])!=16
            or not isinstance(recipe["joints"],list) or len(recipe["joints"])!=15):
        raise ValueError("Complete body recipe required")
    for part,(role,parent) in zip(recipe["parts"],character.PARENTS.items(),strict=True):
        if (set(part)!={"id","parent","anchor","primitive"} or part["id"]!=role
                or part["parent"]!=parent or not isinstance(part["primitive"],dict)):
            raise ValueError("Source body identity changed")
    # Full recipe validation, including contact masks, is done by assemble
    # in the pinned subprocess. Never call generate_recipe or infer a seed.
    return {"family":recipe["family"],"size":recipe["size"],"source_recipe_sha256":expected}


def backend(checkout,recipe,expected):
    prepare(recipe,expected)
    root=bridge.checked_checkout(checkout,review.REVISION)
    done=subprocess.run([sys.executable,"-I","-B","-c",WORKER,str(root),review.VERSION],
        input=bridge.canonical(recipe),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,review.REVISION)
    if len(done.stdout)>12*bridge.MAX_PNG:
        raise ValueError("Directional response exceeds format budget")
    return bridge.strict_json(done.stdout)


def run(recipe,expected,project,runner):
    condition=prepare(recipe,expected)
    data=project(deepcopy(recipe),expected)
    job=data["job"]
    if job is not None:
        expected_appearance={"schema":character.STYLE,"light":recipe["light"],
            "parts":{p["id"]:{k:v for k,v in p["primitive"].items() if k in STYLE_FIELDS}
                     for p in recipe["parts"]}}
        for v in job["views"].values():
            if v["appearance"]!=expected_appearance or v["outfit"]["wardrobe"] or v["outfit"]["equipment"]:
                raise ValueError("Projection changed authored body appearance")
    result,assets=review.run(condition,data,runner)
    assets["source-recipe.json"]=deepcopy(recipe)
    assets["directional-review.json"]=result
    report={"contract":RESULT,"sourceRecipeSha256":expected,
            "sourceKind":"explicit_frontal_body_recipe","directionalReviewSha256":result["resultSha256"],
            "status":result["status"],"reason":result["reason"],
            "upstreamValidViews":result["upstreamValidViews"],"assetValidViews":result["assetValidViews"],
            "sheetSha256":result["sheetSha256"],"projection":"orthographic_authored_depth_prior",
            "externalEquipmentProjected":False,"neuralMultiView":False,"targetUsed":False,
            "trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("recipe","dataset-checkout","render-checkout","output"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--recipe-sha",required=True)
    a=p.parse_args()
    try:
        recipe=bridge.strict_json(native.read(a.recipe,bridge.MAX_JSON))
        def runner(v):
            return outfit.run(v["rig"],v["rigSha256"],v["pose"]["rotations"],v["appearance"],v["outfit"],
                lambda r,d,s:character.backend(a.render_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(a.render_checkout,r,i))
        report,assets=run(recipe,a.recipe_sha,lambda body,sha:backend(a.dataset_checkout,body,sha),runner)
        a.output.mkdir(parents=True,exist_ok=False)
        assets["source-projection.json"]=report
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps(report,allow_nan=False))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Source projection failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
