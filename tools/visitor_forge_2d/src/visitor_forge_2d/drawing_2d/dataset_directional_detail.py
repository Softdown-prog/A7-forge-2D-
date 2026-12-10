"""V7.3: authored surface details constrained by V7.2 visible role labels."""
import argparse
import base64
from collections import Counter
from copy import deepcopy
from io import BytesIO
import json
from pathlib import Path
import subprocess

from PIL import Image, ImageOps

from . import dataset_bridge as bridge
from . import dataset_character_appearance as outfit
from . import dataset_character_rig as character
from . import dataset_character_views as views
from . import dataset_directional_depth as depth
from . import dataset_directional_source as source
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

RESULT="A7_DIRECTIONAL_DETAIL_V1"
STYLE="A7_DIRECTIONAL_DETAIL_STYLE_V1"
ROLES=tuple(character.PARENTS)
# Export the winner labels and full projected bounds from the same pass.
# The original depth output and geometry remain unchanged.
_MARK='        row.update(status="review_required",reason=None,'
_EXTRA='''        row["surfaceLabels"]=png(labels)
        row["supportBounds"]={p["id"]:[int(xs.min()),int(ys.min()),int(xs.max())+1,int(ys.max())+1]
            for p,mask,_,_ in projected for ys,xs in [np.nonzero(mask)]}
'''
if depth.WORKER.count(_MARK)!=1:
    raise RuntimeError("Depth worker contract changed")
WORKER=depth.WORKER.replace(_MARK,_EXTRA+_MARK)


def style():
    return {"schema":STYLE,"hair":[62,38,25],"eyes":[30,28,25],
            "belt":[65,43,27],"trim":[145,111,62]}


def validate_style(spec):
    if (not isinstance(spec,dict) or set(spec)!={"schema","hair","eyes","belt","trim"}
            or spec["schema"]!=STYLE):
        raise ValueError("Explicit detail style required")
    for k in ("hair","eyes","belt","trim"):
        rgb=spec[k]
        if (not isinstance(rgb,list) or len(rgb)!=3 or
                any(type(v) is not int or not 0<=v<=255 for v in rgb)):
            raise ValueError("Invalid detail RGB")


def decode_labels(payload,size):
    if not isinstance(payload,dict) or set(payload)!={"sha256","png_base64"}:
        raise ValueError("Invalid surface labels payload")
    raw=base64.b64decode(payload["png_base64"],validate=True)
    if len(raw)>bridge.MAX_PNG or bridge.digest(raw)!=payload["sha256"]:
        raise ValueError("Surface labels hash mismatch")
    with Image.open(BytesIO(raw)) as im:
        if im.format!="PNG" or im.mode!="L" or im.size!=(size,size):
            raise ValueError("Invalid surface label raster")
        return raw,im.copy()


def validate_labels(row,im,labels):
    size=im.width
    if labels.mode!="L" or labels.size!=im.size:
        raise ValueError("Invalid surface label raster")
    bounds=row["supportBounds"]
    if not isinstance(bounds,dict) or set(bounds)!=set(ROLES):
        raise ValueError("Incomplete projected bounds")
    for role,b in bounds.items():
        if (not isinstance(b,list) or len(b)!=4 or any(type(v) is not int for v in b)
                or not (0<=b[0]<b[2]<=size and 0<=b[1]<b[3]<=size)):
            raise ValueError("Invalid projected bounds")
        if row["parts"][role]["supportPixels"]>(b[2]-b[0])*(b[3]-b[1]):
            raise ValueError("Support exceeds projected bounds")
    counts=Counter()
    for i,(a,label) in enumerate(zip(im.getchannel("A").getdata(),labels.getdata(),strict=True)):
        if not 0<=label<=len(ROLES) or (a==255)!=(label!=0):
            raise ValueError("Labels do not match silhouette")
        if label:
            role=ROLES[label-1]
            x,y=i%size,i//size
            x0,y0,x1,y1=bounds[role]
            if not (x0<=x<x1 and y0<=y<y1):
                raise ValueError("Visible pixel outside role support bounds")
            counts[role]+=1
    if any(counts[role]!=row["parts"][role]["visiblePixels"] for role in ROLES):
        raise ValueError("Visible role counts mismatch")


def detail_at(role,u,v,d,w,h):
    """Fixed, authored local surface motifs; no image or target fitting."""
    if role=="head":
        # The rear view shows hair, never eyes. Camera east has frontal
        # +Z on image left; camera west has it on image right.
        if d=="north":
            return "hair" if v<.77 else None
        if v<.31 or (v<.65 and ((d=="east" and u>.76) or (d=="west" and u<.24)
                               or (d=="south" and (u<.15 or u>.85)))):
            return "hair"
        if w>=7 and h>=8 and .42<=v<=.57:
            eye_positions={"south":(.32,.68),"east":(.23,),"west":(.77,)}
            if any(abs(u-c)<=max(.055,.5/w) for c in eye_positions[d]):
                return "eyes"
    elif role=="torso":
        if .72<=v<.83:
            return "trim" if d=="south" and abs(u-.5)<.09 else "belt"
        if d=="south" and .12<=v<.36 and abs(u-.5)<.055+.12*(.36-v):
            return "trim"
        if d=="north" and .20<=v<.67 and abs(u-.5)<.045:
            return "trim"
    elif role.endswith("_upper_arm") and .68<=v<.80:
        return "trim"
    return None


def decorate(im,labels,bounds,d,spec):
    validate_style(spec)
    if d not in views.DIRECTIONS or labels.mode!="L" or labels.size!=im.size or im.mode!="RGBA":
        raise ValueError("Invalid detail surface")
    result=im.copy()
    out=result.load()
    count=Counter()
    for y in range(im.height):
        for x in range(im.width):
            label=labels.getpixel((x,y))
            if not label:
                continue
            role=ROLES[label-1]
            x0,y0,x1,y1=bounds[role]
            w,h=x1-x0,y1-y0
            motif=detail_at(role,(x+.5-x0)/w,(y+.5-y0)/h,d,w,h)
            if motif is None:
                continue
            r,g,b,a=out[x,y]
            # Keep existing lighting variation; blend a muted authored tint
            # with the original surface color instead of flat overpainting.
            factor=.45+.55*(.2126*r+.7152*g+.0722*b)/255
            rgb=tuple(round(.22*old+.78*new*factor) for old,new in zip((r,g,b),spec[motif],strict=True))
            if rgb!=(r,g,b):
                out[x,y]=(*rgb,a)
                count[motif]+=1
    return result,dict(sorted(count.items()))


def run(recipe,expected,spec,project):
    source.prepare(recipe,expected)
    validate_style(spec)
    data=project(deepcopy(recipe),expected)
    if (not isinstance(data,dict) or set(data)!={"sourceRecipeSha256","views"}
            or data["sourceRecipeSha256"]!=expected or set(data["views"])!=set(views.DIRECTIONS)):
        raise ValueError("Detail source identity mismatch")
    assets={"source-recipe.json":deepcopy(recipe),"detail-style.json":deepcopy(spec)}
    images={}
    rows={}
    size=recipe["size"]
    for d in views.DIRECTIONS:
        row=data["views"][d]
        checked=depth.inspect(row,size)
        rows[d]={"status":row["status"],"reason":row["reason"],"changedPixels":0,"motifs":{}}
        if checked is None:
            continue
        raw,im,_=checked
        label_raw,labels=decode_labels(row["surfaceLabels"],size)
        validate_labels(row,im,labels)
        detailed,counts=decorate(im,labels,row["supportBounds"],d,spec)
        if detailed.getchannel("A").tobytes()!=im.getchannel("A").tobytes():
            raise ValueError("Detail changed alpha")
        changes=sum(a!=b for a,b in zip(im.getdata(),detailed.getdata(),strict=True))
        if changes!=sum(counts.values()):
            raise ValueError("Detail pixel accounting mismatch")
        if d=="north" and counts.get("eyes",0):
            raise ValueError("Eyes visible in rear view")
        final=outfit.encode(detailed)
        assets[d+"/depth.png"]=raw
        assets[d+"/surface-labels.png"]=label_raw
        assets[d+"/detail.png"]=final
        images[d]=detailed
        rows[d].update(changedPixels=changes,motifs=counts,depthSha256=bridge.digest(raw),
                       labelsSha256=bridge.digest(label_raw),detailSha256=bridge.digest(final),
                       supportBounds=deepcopy(row["supportBounds"]))
    collisions=[]
    for i,d in enumerate(views.DIRECTIONS):
        if d not in images:
            continue
        a=images[d].crop(images[d].getchannel("A").getbbox())
        for other in views.DIRECTIONS[i+1:]:
            if other in images:
                b=images[other].crop(images[other].getchannel("A").getbbox())
                if a.size==b.size and (a.tobytes()==b.tobytes() or ImageOps.mirror(a).tobytes()==b.tobytes()):
                    collisions.append([d,other])
    report={"contract":RESULT,"sourceRecipeSha256":expected,"styleSha256":sem.digest(spec),
            "views":rows,"validViews":len(images),"collisions":collisions,"status":"blocked",
            "sheetSha256":None,"authoredDetails":True,"neuralDetails":False,
            "geometryChanged":False,"externalEquipmentProjected":False,
            "targetUsed":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    if len(images)==4 and not collisions and all(v["changedPixels"]>0 for v in rows.values()):
        sheet=Image.new("RGBA",(size,4*size))
        for i,d in enumerate(views.DIRECTIONS):
            sheet.paste(images[d],(0,i*size))
        raw=outfit.encode(sheet)
        if len(raw)<=1048576:
            assets["experimental-detail-sheet.png"]=raw
            report.update(status="review_required",sheetSha256=bridge.digest(raw))
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("recipe","dataset-checkout","output"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--recipe-sha",required=True)
    p.add_argument("--style",type=Path,help="Explicit JSON override of authored palette")
    a=p.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        recipe=read(a.recipe)
        spec=read(a.style) if a.style else style()
        report,assets=run(recipe,a.recipe_sha,spec,
            lambda r,h:depth.backend(a.dataset_checkout,r,h,_worker=WORKER))
        a.output.mkdir(parents=True,exist_ok=False)
        assets["detail-review.json"]=report
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as f:
                    f.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"validViews":report["validViews"],
             "motifs":{d:v["motifs"] for d,v in report["views"].items()},
             "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Directional detail failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
