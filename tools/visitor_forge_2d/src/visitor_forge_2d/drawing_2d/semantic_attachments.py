"""Deterministic 2D socket alignment and raster checks for reviewed compositions."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path

from PIL import Image, ImageChops

from . import knowledge_composition as comp
from . import knowledge_correction as correction
from . import semantic_composition as composition
from . import native_visual_review as native
from . import source_semantic_parts as parts
from . import visual_observation_v2 as pilot
from . import semantic_knowledge as sem
from .core.shape_recipe import render_shape_recipe

CONTRACT = "A7_SEMANTIC_ATTACHMENTS_V1"
RESULT = "A7_SEMANTIC_ATTACHMENT_RESULT_V1"
MAX_EDGES = 23
MAX_PAIRS = 48
EPS = 1e-6


def bounded(value, low, high):
    value=comp.number(value)
    if not low<=value<=high:
        raise ValueError("Constraint outside allowed range")
    return value


def validate(spec, manifest, request, selected):
    comp.fields(spec,{"contract","manifestSha256","attachments","overlaps","visibility"})
    if spec["contract"]!=CONTRACT or spec["manifestSha256"]!=sem.digest(manifest):
        raise ValueError("Attachment specification must bind exact semantic manifest")
    ids={s["id"] for s in request["slots"]}
    edges=spec["attachments"]
    if not isinstance(edges,list) or not 1<=len(edges)<=MAX_EDGES:
        raise ValueError("Expected 1..23 attachments")
    parents={}
    def socket(value):
        comp.fields(value,{"slot","revision","point"})
        sid=value["slot"]
        if sid not in ids or selected[sid]["revision"]!=value["revision"]:
            raise ValueError("Socket revision mismatch")
        w,h=selected[sid]["geometry"]["canvas"]
        comp.point(value["point"],w,h)
        return sid
    for edge in edges:
        comp.fields(edge,{"parent","child","tolerance","maxTranslation","contactRadius"})
        parent,child=socket(edge["parent"]),socket(edge["child"])
        if parent==child or child in parents:
            raise ValueError("Each child requires one distinct parent")
        parents[child]=edge
        bounded(edge["tolerance"],0,8)
        bounded(edge["maxTranslation"],0,256)
        bounded(edge["contactRadius"],1,8)
    ordered=[]
    pending=dict(parents)
    while pending:
        ready=sorted(s for s,e in pending.items() if e["parent"]["slot"] not in pending)
        if not ready:
            raise ValueError("Attachment graph contains cycle")
        for sid in ready:
            ordered.append(pending.pop(sid))
    pairs=spec["overlaps"]
    if not isinstance(pairs,list) or len(pairs)>MAX_PAIRS:
        raise ValueError("Overlap constraint budget")
    seen=set()
    for pair in pairs:
        comp.fields(pair,{"a","b","minFraction","maxFraction"})
        a,b=pair["a"],pair["b"]
        if a==b or a not in ids or b not in ids or frozenset((a,b)) in seen:
            raise ValueError("Invalid or duplicate overlap pair")
        seen.add(frozenset((a,b)))
        low=bounded(pair["minFraction"],0,1)
        bounded(pair["maxFraction"],low,1)
    visibility=spec["visibility"]
    if not isinstance(visibility,list) or len(visibility)>len(ids):
        raise ValueError("Visibility constraint budget")
    seen=set()
    for row in visibility:
        comp.fields(row,{"slot","minFraction"})
        if row["slot"] not in ids or row["slot"] in seen:
            raise ValueError("Invalid visibility slot")
        seen.add(row["slot"])
        bounded(row["minFraction"],0,1)
    return ordered


def point_world(socket,slots,selected,palette):
    sid=socket["slot"]
    geom=selected[sid]["geometry"]
    # Match the proportional placement in the composition renderer.
    _,placement=comp.transform(geom,slots[sid],palette)
    scale=placement["scale"]
    x,y=placement["offset"]
    px,py=socket["point"]
    return [x+scale*px,y+scale*py]


def masks(request,selected):
    result={}
    for slot in request["slots"]:
        layers,_=comp.transform(selected[slot["id"]]["geometry"],slot,request["palette"])
        recipe={"contract":comp.RECIPE_CONTRACT,"id":"attachment-mask",
                "canvas":request["canvas"],"anchor":request["anchor"],"layers":layers}
        image,_=render_shape_recipe(recipe)
        mask=image.getchannel("A").point(lambda v:255 if v>=128 else 0)
        if not mask.getbbox():
            raise ValueError("Empty slot mask")
        result[slot["id"]]=mask
    return result


def occupied_near(mask,point,radius):
    x,y=point
    for j in range(max(0,math.floor(y-radius)),min(mask.height,math.ceil(y+radius)+1)):
        for i in range(max(0,math.floor(x-radius)),min(mask.width,math.ceil(x+radius)+1)):
            if (i+.5-x)**2+(j+.5-y)**2<=radius**2 and mask.getpixel((i,j)):
                return True
    return False


def measure(request,selected,spec,edges):
    slots={s["id"]:s for s in request["slots"]}
    raster=masks(request,selected)
    checks=[]
    for edge in edges:
        a,b=edge["parent"],edge["child"]
        p,q=(point_world(s,slots,selected,request["palette"]) for s in (a,b))
        distance=math.dist(p,q)
        contact=(occupied_near(raster[a["slot"]],p,edge["contactRadius"])
                 and occupied_near(raster[b["slot"]],q,edge["contactRadius"]))
        checks.append({"kind":"socket","parent":a["slot"],"child":b["slot"],
                       "parentPoint":p,"childPoint":q,"distance":distance,
                       "socketPixelsPresent":contact,
                       "passed":contact and distance<=edge["tolerance"]+EPS})
    for pair in spec["overlaps"]:
        a,b=raster[pair["a"]],raster[pair["b"]]
        fraction=native.count(ImageChops.darker(a,b))/min(native.count(a),native.count(b))
        checks.append({"kind":"overlap","a":pair["a"],"b":pair["b"],"fraction":fraction,
                       "passed":pair["minFraction"]-EPS<=fraction<=pair["maxFraction"]+EPS})
    # Actual layer order: later slots occlude earlier slots at the alpha threshold.
    covered=Image.new("L",tuple(request["canvas"]))
    visible={}
    for slot in reversed(request["slots"]):
        sid=slot["id"]
        mask=raster[sid]
        visible[sid]=native.count(ImageChops.subtract(mask,covered))/native.count(mask)
        covered=ImageChops.lighter(mask,covered)
    for row in spec["visibility"]:
        fraction=visible[row["slot"]]
        checks.append({"kind":"visibility","slot":row["slot"],"fraction":fraction,
                       "passed":fraction>=row["minFraction"]-EPS})
    return {"passed":all(c["passed"] for c in checks),"checks":checks}


def solve(request,selected,edges):
    trial=deepcopy(request)
    slots={s["id"]:s for s in trial["slots"]}
    w,h=trial["canvas"]
    translations=[]
    for edge in edges:
        a,b=edge["parent"],edge["child"]
        p,q=(point_world(s,slots,selected,trial["palette"]) for s in (a,b))
        dx,dy=p[0]-q[0],p[1]-q[1]
        if math.hypot(dx,dy)>edge["maxTranslation"]+EPS:
            return None,translations,"translation_budget"
        x,y,r,bottom=slots[b["slot"]]["box"]
        target=[round(v,6) for v in (x+dx,y+dy,r+dx,bottom+dy)]
        if not 0<=target[0]<target[2]<=w or not 0<=target[1]<target[3]<=h:
            return None,translations,"outside_canvas"
        slots[b["slot"]]["box"]=target
        translations.append({"slot":b["slot"],"dx":dx,"dy":dy})
    return trial,translations,None


def attach(manifest,corpus,load,spec):
    comp.dimensions(manifest["request"]["canvas"],256)
    base,request,selected=composition.build_with_context(manifest,corpus,load)
    if base["status"]!="ready":
        return {"contract":RESULT,"status":"blocked","reason":"unresolved_semantic_composition",
                "semanticPlanSha256":base["planSha256"],"artApproved":False,"runtimePromotion":False},{}
    edges=validate(spec,manifest,request,selected)
    request=correction.pinned(request,base["composition"])
    baseline=measure(request,selected,spec,edges)
    image,_=composition.render(base)
    recipe=base["composition"]["recipe"]
    artifacts={"baseline.png":image,"baseline-recipe.json":recipe,"semantic-plan.json":base}
    trial=request
    metrics=baseline
    translations=[]
    reason=None
    if not baseline["passed"]:
        trial,translations,reason=solve(request,selected,edges)
        metrics=measure(trial,selected,spec,edges) if trial is not None else None
        if metrics is not None and not metrics["passed"]:
            reason="constraints_unsatisfied"
    accepted=reason is None and metrics is not None and metrics["passed"]
    candidate_sha=None
    if accepted:
        plan=comp.plan(trial,lambda slot:[selected[slot["id"]]])
        if plan["status"]!="ready" or correction.revisions(plan)!=correction.revisions(base["composition"]):
            raise ValueError("Component identity changed")
        candidate,_=comp.render(plan)
        artifacts.update({"candidate.png":candidate,"candidate-recipe.json":plan["recipe"]})
        candidate_sha=sem.digest(plan["recipe"])
    result={"contract":RESULT,"status":("unchanged" if baseline["passed"] else "aligned_candidate") if accepted else "blocked",
            "reason":reason,"semanticPlanSha256":base["planSha256"],"specSha256":sem.digest(spec),
            "components":correction.revisions(base["composition"]),
            "baselineRecipeSha256":sem.digest(recipe),"candidateRecipeSha256":candidate_sha,
            "baseline":baseline,"candidate":metrics,"translations":translations,
            "candidateRequest":trial if accepted else None,
            "artApproved":False,"runtimePromotion":False,"sourcePixelsCopied":False}
    return {**result,"attachmentSha256":sem.digest(result)},artifacts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--corpus",type=Path,required=True)
    parser.add_argument("--constraints",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:
        root=args.manifest.resolve().parent
        def local(value):
            if not isinstance(value,str) or not value or Path(value).is_absolute():
                raise ValueError("Expected relative path")
            path=(root/value).resolve()
            if not path.is_relative_to(root):
                raise ValueError("Path escapes manifest")
            return path
        def load(row):
            return parts.read_json(local(row["form"])),native.read(local(row["source"]),pilot.MAX_BYTES)
        result,artifacts=attach(parts.read_json(args.manifest),parts.read_json(args.corpus),load,
                                parts.read_json(args.constraints))
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in artifacts.items():
            if name.endswith(".png"):
                value.save(args.output/name,format="PNG")
            else:
                parts.write_json(args.output/name,value)
        parts.write_json(args.output/"attachments.json",result)
        print(json.dumps({"status":result["status"],"reason":result["reason"]}))
        return 2 if result["status"]=="blocked" else 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Semantic attachment failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
