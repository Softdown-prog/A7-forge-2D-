"""V7.2: experimental per-pixel depth composition of analytic projected parts."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageOps

from . import dataset_bridge as bridge
from . import dataset_directional_review as review
from . import dataset_directional_source as source
from . import dataset_character_appearance as outfit
from . import dataset_character_rig as character
from . import dataset_character_views as views
from . import semantic_knowledge as sem
from . import native_visual_review as native
from . import source_semantic_parts as parts

RESULT="A7_DIRECTIONAL_DEPTH_V1"
# Run the original pinned projection and raster functions. No geometry
# substitution, no transformed source PNG, no changes to legacy assemble.
WORKER=r"""
import json,sys,base64
from io import BytesIO
import numpy as np
from PIL import Image
sys.path.insert(0,sys.argv[1])
from a7_dataset import __version__
from a7_dataset.anatomy import assemble,_contact,vector
from a7_dataset.commands import validate_primitive
from a7_dataset.directional_projection import world_parts,projected_primitive,camera,DIRECTIONS
from a7_dataset.render import fields,render
from a7_dataset.directional_batch import image_keys
from a7_dataset.batch import digest,json_bytes
if __version__!=sys.argv[2]:
    raise ValueError("unexpected Dataset Forge version")
body=json.load(sys.stdin)
assemble(body)
n=body["size"]
world=world_parts(body)
axis=(np.arange(n,dtype=np.float64)+.5)*2/n-1
x,y=np.meshgrid(axis,axis)
def png(a):
    f=BytesIO()
    Image.fromarray(a).save(f,format="PNG",compress_level=6)
    raw=f.getvalue()
    return {"sha256":digest(raw),"png_base64":base64.b64encode(raw).decode("ascii")}
result={}
for d in DIRECTIONS:
    row={"status":"rejected","reason":None,"parts":{},"joints":[],
         "changedPixels":None,"silhouettePreserved":False}
    result[d]=row
    try:
        cam=camera(d)
        projected=[]
        for original,c,pivot,cov in world:
            part=projected_primitive(original,c,pivot,cov,d)
            p=part["primitive"]
            anchor=part["anchor"]
            if not vector(p["center"],2,-.9,.9) or (part["parent"] and not vector(anchor,2,-.9,.9)):
                raise ValueError("projected center or anchor outside contract")
            validate_primitive({k:v for k,v in p.items() if k!="center"})
            h,mask,_=fields(p)
            if mask[[0,-1],:].any() or mask[:,[0,-1]].any():
                raise ValueError("clipped anatomy part")
            _,rgba=render(p)
            center=cam@c
            C=cam@cov@cam.T
            # Conditional depth plane of an ellipsoid. Use the fitted
            # projected silhouette and height field also for capsules.
            # This is an approximation, not exact ray/volume intersection.
            slope=np.linalg.solve(C[:2,:2],C[:2,2])
            residual=float(C[2,2]-C[2,:2]@slope)
            if residual<=0 or not np.isfinite(residual):
                raise ValueError("degenerate depth covariance")
            depth=center[2]+slope[0]*(x-center[0])+slope[1]*(y-center[1])+h*np.sqrt(residual)/p["depth"]
            if not np.isfinite(depth[mask]).all():
                raise ValueError("nonfinite surface depth")
            projected.append((part,mask,rgba,depth))
        masks={p["id"]:m for p,m,_,_ in projected}
        for p,mask,_,_ in projected:
            if p["parent"]:
                pixel=_contact(p["anchor"],masks[p["parent"]],mask)
                row["joints"].append({"parent":p["parent"],"child":p["id"],"pixel":pixel})
        legacy=np.zeros((n,n,4),np.uint8)
        modern=np.zeros_like(legacy)
        labels=np.zeros((n,n),np.uint8)
        old_labels=np.zeros_like(labels)
        z=np.full((n,n),-np.inf,np.float64)
        for i,(p,mask,rgba,depth) in enumerate(projected,1):
            legacy[mask]=rgba[mask]
            old_labels[mask]=i
            # Stable ties favor the earlier anatomical role.
            take=mask&(depth>z)
            z[take]=depth[take]
            labels[take]=i
            modern[take]=rgba[take]
        for i,(p,mask,_,_) in enumerate(projected,1):
            support=int(mask.sum())
            visible=int((labels==i).sum())
            old_visible=int((old_labels==i).sum())
            row["parts"][p["id"]]={"supportPixels":support,"visiblePixels":visible,
                "legacyVisiblePixels":old_visible,"occludedPixels":support-visible,
                "fullyOccluded":visible==0}
        # A torso completely hidden is not accepted. Other hidden parts
        # are legitimate only after all 15 geometric contacts pass.
        if row["parts"]["torso"]["fullyOccluded"]:
            raise ValueError("torso fully occluded")
        if not np.array_equal(labels>0,old_labels>0):
            raise ValueError("depth changed projected silhouette")
        image_keys(Image.fromarray(modern))
        row.update(status="review_required",reason=None,
            changedPixels=int(np.any(modern!=legacy,axis=-1).sum()),
            silhouettePreserved=True,legacy=png(legacy),candidate=png(modern))
    except (ValueError,FloatingPointError,np.linalg.LinAlgError) as exc:
        row["reason"]=str(exc)
print(json.dumps({"sourceRecipeSha256":digest(json_bytes(body)),"views":result},allow_nan=False))
"""


def backend(checkout,recipe,expected,*,_worker=WORKER):
    source.prepare(recipe,expected)
    root=bridge.checked_checkout(checkout,review.REVISION)
    done=subprocess.run([sys.executable,"-I","-B","-c",_worker,str(root),review.VERSION],
        input=bridge.canonical(recipe),stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=root,check=True)
    bridge.checked_checkout(root,review.REVISION)
    if len(done.stdout)>24*bridge.MAX_PNG:
        raise ValueError("Depth response exceeds format budget")
    return bridge.strict_json(done.stdout)


def inspect(row,size):
    if row["status"]=="rejected":
        if not isinstance(row["reason"],str) or not row["reason"] or "candidate" in row or "legacy" in row:
            raise ValueError("Invalid depth rejection")
        return None
    if (row["status"]!="review_required" or row["reason"] is not None
            or row["silhouettePreserved"] is not True
            or set(row["parts"])!=set(character.PARENTS) or len(row["joints"])!=15):
        raise ValueError("Incomplete depth evidence")
    for joint,(role,parent) in zip(row["joints"],list(character.PARENTS.items())[1:],strict=True):
        if (set(joint)!={"parent","child","pixel"} or joint["parent"]!=parent or joint["child"]!=role
                or not isinstance(joint["pixel"],list) or len(joint["pixel"])!=2
                or any(type(v) is not int or not 0<=v<size for v in joint["pixel"])):
            raise ValueError("Invalid depth contact evidence")
    old_raw,old=review.decode(row["legacy"],size)
    raw,im=review.decode(row["candidate"],size)
    if im.getchannel("A").tobytes()!=old.getchannel("A").tobytes():
        raise ValueError("Depth changed silhouette")
    b=im.getchannel("A").getbbox()
    if b[0]==0 or b[1]==0 or b[2]==size or b[3]==size:
        raise ValueError("Clipped depth raster")
    foreground=sum(a==255 for a in im.getchannel("A").getdata())
    count=legacy_count=0
    for role,v in row["parts"].items():
        if set(v)!={"supportPixels","visiblePixels","legacyVisiblePixels","occludedPixels","fullyOccluded"}:
            raise ValueError("Invalid depth part evidence")
        s,n,o=v["supportPixels"],v["visiblePixels"],v["legacyVisiblePixels"]
        if (any(type(x) is not int for x in (s,n,o,v["occludedPixels"]))
                or not 0<s<=size*size or not 0<=n<=s or not 0<=o<=s
                or v["occludedPixels"]!=s-n or v["fullyOccluded"] is not (n==0)):
            raise ValueError("Invalid depth visibility")
        count+=n
        legacy_count+=o
    if count!=foreground or legacy_count!=foreground or row["parts"]["torso"]["fullyOccluded"]:
        raise ValueError("Depth labels do not partition foreground")
    changed=sum(a!=b for a,b in zip(im.getdata(),old.getdata(),strict=True))
    if type(row["changedPixels"]) is not int or changed!=row["changedPixels"]:
        raise ValueError("Depth pixel delta mismatch")
    return raw,im,old_raw


def run(recipe,expected,project):
    source.prepare(recipe,expected)
    data=project(deepcopy(recipe),expected)
    if (not isinstance(data,dict) or set(data)!={"sourceRecipeSha256","views"}
            or data["sourceRecipeSha256"]!=expected or set(data["views"])!=set(views.DIRECTIONS)):
        raise ValueError("Depth source identity mismatch")
    size=recipe["size"]
    assets={"source-recipe.json":deepcopy(recipe)}
    images={}
    rows={}
    for d in views.DIRECTIONS:
        v=data["views"][d]
        result=inspect(v,size)
        rows[d]={k:deepcopy(x) for k,x in v.items() if k not in ("candidate","legacy")}
        if result is not None:
            raw,im,old=result
            images[d]=im
            assets[d+"/depth.png"]=raw
            assets[d+"/legacy.png"]=old
            rows[d].update(depthPngSha256=bridge.digest(raw),legacyPngSha256=bridge.digest(old))
    collisions=[]
    for i,d in enumerate(views.DIRECTIONS):
        if d not in images:
            continue
        a=images[d].crop(images[d].getchannel("A").getbbox())
        for other in views.DIRECTIONS[i+1:]:
            if other not in images:
                continue
            b=images[other].crop(images[other].getchannel("A").getbbox())
            if a.size==b.size and (a.tobytes()==b.tobytes() or ImageOps.mirror(a).tobytes()==b.tobytes()):
                collisions.append([d,other])
    report={"contract":RESULT,"sourceRecipeSha256":expected,
            "upstreamRevision":review.REVISION,"composition":"projected_height_field_depth_test",
            "views":rows,"validViews":len(images),"collisions":collisions,
            "status":"blocked","sheetSha256":None,"directionOrder":list(views.DIRECTIONS),
            "geometryChanged":False,"externalEquipmentProjected":False,"neuralDepth":False,
            "legacyParityRequired":False,"targetUsed":False,"trainingEligible":False,
            "artApproved":False,"runtimePromotion":False}
    if len(images)==4 and not collisions:
        sheet=Image.new("RGBA",(size,4*size))
        for i,d in enumerate(views.DIRECTIONS):
            sheet.paste(images[d],(0,i*size))
        raw=outfit.encode(sheet)
        assets["experimental-depth-sheet.png"]=raw
        report.update(status="review_required",sheetSha256=bridge.digest(raw))
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("recipe","dataset-checkout","output"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--recipe-sha",required=True)
    a=p.parse_args()
    try:
        recipe=bridge.strict_json(native.read(a.recipe,bridge.MAX_JSON))
        report,assets=run(recipe,a.recipe_sha,lambda r,h:backend(a.dataset_checkout,r,h))
        a.output.mkdir(parents=True,exist_ok=False)
        assets["depth-review.json"]=report
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as f:
                    f.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"validViews":report["validViews"],
            "changedPixels":{d:v["changedPixels"] for d,v in report["views"].items()},
            "occluded":{d:[k for k,x in v["parts"].items() if x["fullyOccluded"]] for d,v in report["views"].items()},
            "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Depth composition failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
