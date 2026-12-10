"""V7.4: bounded surface contrast and authored material microtexture."""
import argparse
import base64
from collections import defaultdict, Counter
from copy import deepcopy
import json
from math import cos, pi
from pathlib import Path
import subprocess

from PIL import Image, ImageOps

from . import dataset_bridge as bridge
from . import dataset_character_appearance as outfit
from . import dataset_character_views as views
from . import dataset_directional_depth as depth
from . import dataset_directional_detail as detail
from . import dataset_directional_source as source
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

RESULT="A7_DIRECTIONAL_FINISH_V1"
POLICY={"maxChannelDelta":12,"contrastStrength":.14,"textureAmplitude":3,
        "minimumSurfacePixels":16,"minimumLocalExtent":6}


def luminance(rgb):
    return sum(c*k for c,k in zip(rgb[:3],(.2126,.7152,.0722),strict=True))


def material(role,motif,materials):
    if motif in ("hair","belt","trim","eyes"):
        return motif
    return materials.get(role,"plain")


def texture(kind,u,v):
    # Low frequency local motifs, not random speckle. Surface coordinates
    # are projected bounds, not a shared 3D UV map.
    if kind=="hair":
        return cos(2*pi*(4*u+.35*v))
    if kind=="fabric":
        return cos(2*pi*(2*u+3*v))*.65+cos(2*pi*(3*u-v))*.35
    if kind in ("leather","belt"):
        return cos(2*pi*(2*u+v))*.5
    return 0.


def enhance(im,labels,bounds,d,materials):
    if (im.mode!="RGBA" or labels.mode!="L" or labels.size!=im.size
            or d not in views.DIRECTIONS or set(bounds)!=set(detail.ROLES)):
        raise ValueError("Invalid finish surface")
    groups=defaultdict(list)
    for y in range(im.height):
        for x in range(im.width):
            rgb=im.getpixel((x,y))
            label=labels.getpixel((x,y))
            if not 0<=label<=len(detail.ROLES) or (rgb[3]==255)!=(label!=0):
                raise ValueError("Finish label/alpha mismatch")
            if not label:
                continue
            role=detail.ROLES[label-1]
            x0,y0,x1,y1=bounds[role]
            if not (0<=x0<=x<x1<=im.width and 0<=y0<=y<y1<=im.height):
                raise ValueError("Finish pixel outside support")
            w,h=x1-x0,y1-y0
            u,v=(x+.5-x0)/w,(y+.5-y0)/h
            motif=detail.detail_at(role,u,v,d,w,h)
            kind=material(role,motif,materials)
            groups[role,kind].append((x,y,rgb,u,v,w,h))
    result=im.copy()
    changed=Counter()
    maximum=0
    for (role,kind),pixels in groups.items():
        if (kind=="eyes" or len(pixels)<POLICY["minimumSurfacePixels"]
                or min(pixels[0][-2:])<POLICY["minimumLocalExtent"]):
            continue
        mean=sum(luminance(p[2]) for p in pixels)/len(pixels)
        for x,y,rgb,u,v,w,h in pixels:
            # Equal RGB offset preserves channel differences. Avoid clipping
            # rather than introducing hue shifts or washing out highlights.
            delta=round((luminance(rgb)-mean)*POLICY["contrastStrength"]+
                        POLICY["textureAmplitude"]*texture(kind,u,v))
            cap=POLICY["maxChannelDelta"]
            delta=max(-cap,-min(rgb[:3]),min(cap,255-max(rgb[:3]),delta))
            if delta:
                result.putpixel((x,y),tuple(c+delta for c in rgb[:3])+(rgb[3],))
                changed[kind]+=1
                maximum=max(maximum,abs(delta))
    if result.getchannel("A").tobytes()!=im.getchannel("A").tobytes():
        raise ValueError("Finish changed alpha")
    actual=sum(a!=b for a,b in zip(im.getdata(),result.getdata(),strict=True))
    if actual!=sum(changed.values()):
        raise ValueError("Finish pixel accounting mismatch")
    return result,{"changedPixels":actual,"changedByMaterial":dict(sorted(changed.items())),
                   "maxChannelDelta":maximum}


def run(recipe,expected,spec,project):
    source.prepare(recipe,expected)
    detail.validate_style(spec)
    prior,outputs=detail.run(recipe,expected,spec,project)
    materials={}
    for part in recipe["parts"]:
        m=part["primitive"].get("material")
        materials[part["id"]]=m.get("name","plain") if isinstance(m,dict) else "plain"
    assets={"source-recipe.json":deepcopy(recipe),"detail-style.json":deepcopy(spec),
            "detail-review.json":prior}
    rows={}
    images={}
    size=recipe["size"]
    for d in views.DIRECTIONS:
        old=prior["views"][d]
        row={"sourceStatus":old["status"],"changedPixels":0,"changedByMaterial":{},
             "maxChannelDelta":0,"finishSha256":None}
        rows[d]=row
        if old["status"]!="review_required":
            continue
        raw=outputs[d+"/detail.png"]
        label_raw=outputs[d+"/surface-labels.png"]
        if (bridge.digest(raw)!=old["detailSha256"] or bridge.digest(label_raw)!=old["labelsSha256"]):
            raise ValueError("Detail evidence identity mismatch")
        im=bridge.rgba(raw,size)
        _,labels=detail.decode_labels({"sha256":old["labelsSha256"],
            "png_base64":base64.b64encode(label_raw).decode("ascii")},size)
        refined,metrics=enhance(im,labels,old["supportBounds"],d,materials)
        final=outfit.encode(refined)
        images[d]=refined
        assets[d+"/detail.png"]=raw
        assets[d+"/surface-labels.png"]=label_raw
        assets[d+"/finish.png"]=final
        row.update(metrics,finishSha256=bridge.digest(final))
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
    report={"contract":RESULT,"sourceRecipeSha256":expected,"detailResultSha256":prior["resultSha256"],
            "policy":deepcopy(POLICY),"views":rows,"validViews":len(images),"collisions":collisions,
            "status":"blocked","sheetSha256":None,"geometryChanged":False,"neuralFinish":False,
            "sharedWorldTextureCoordinates":False,"qualityImprovementProven":False,
            "targetUsed":False,"trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    if prior["status"]=="review_required" and len(images)==4 and not collisions:
        sheet=Image.new("RGBA",(size,4*size))
        for i,d in enumerate(views.DIRECTIONS):
            sheet.paste(images[d],(0,i*size))
        raw=outfit.encode(sheet)
        if len(raw)<=1048576:
            assets["experimental-finish-sheet.png"]=raw
            report.update(status="review_required",sheetSha256=bridge.digest(raw))
    return {**report,"resultSha256":sem.digest(report)},assets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for key in ("recipe","dataset-checkout","output"):
        p.add_argument("--"+key,type=Path,required=True)
    p.add_argument("--recipe-sha",required=True)
    p.add_argument("--style",type=Path)
    a=p.parse_args()
    try:
        read=lambda path:bridge.strict_json(native.read(path,bridge.MAX_JSON))
        recipe=read(a.recipe)
        spec=read(a.style) if a.style else detail.style()
        report,assets=run(recipe,a.recipe_sha,spec,
            lambda r,h:depth.backend(a.dataset_checkout,r,h,_worker=detail.WORKER))
        a.output.mkdir(parents=True,exist_ok=False)
        assets["finish-review.json"]=report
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
                          "resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="review_required" else 3
    except (ValueError,TypeError,KeyError,OSError,subprocess.SubprocessError) as exc:
        p.exit(2,"Directional finish failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
