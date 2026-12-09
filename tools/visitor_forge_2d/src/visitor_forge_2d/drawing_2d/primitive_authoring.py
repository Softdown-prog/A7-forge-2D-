"""Fit bounded, editable 2D primitives to an explicitly reviewed source-part mask."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from . import knowledge_composition as comp
from . import knowledge_component_review as review
from . import native_visual_review as native
from . import source_semantic_parts as parts
from . import visual_observation_v2 as pilot
from . import semantic_knowledge as sem
from .core.shape_recipe import render_shape_recipe

CONTRACT = "A7_PRIMITIVE_AUTHORING_V1"
MAX_SIDE = 256
MAX_SHAPES = 32
MAX_RUN_BOXES = 24
MIN_IOU = .90
MIN_BOUNDARY = .90


def rectangle(box, operation="paint", radius=0):
    x,y,r,b=box
    return {"type":"rounded_rect","box":[x,y,r-.25,b-.25],
            "radius":radius,"operation":operation}


def run_boxes(mask,limit=MAX_RUN_BOXES):
    """Merge identical horizontal spans over consecutive rows, never emit a pixel list."""
    w,h=mask.size
    raw=mask.tobytes()
    active={}
    result=[]
    for y in range(h):
        runs=[]
        x=0
        while x<w:
            if not raw[y*w+x]:
                x+=1
                continue
            start=x
            while x<w and raw[y*w+x]:
                x+=1
            runs.append((start,x))
        current=set(runs)
        for key,start in list(active.items()):
            if key not in current:
                result.append((key[0],start,key[1],y))
                del active[key]
        for key in runs:
            active.setdefault(key,y)
        if len(result)+len(active)>limit:
            return None
    result.extend((x,start,r,h) for (x,r),start in active.items())
    # No single-pixel primitives masquerading as a vector recipe.
    if any((r-x)*(b-y)<4 for x,y,r,b in result):
        return None
    return sorted(result)


def cross(a,b,c):
    return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])


def hull(mask):
    # Row extrema of the occupied mask suffice for its convex hull.
    points=set()
    for y in range(mask.height):
        bounds=mask.crop((0,y,mask.width,y+1)).getbbox()
        if bounds:
            x,r=bounds[0],bounds[2]
            points.update(((x,y),(r-.25,y),(x,y+.75),(r-.25,y+.75)))
    points=sorted(points)
    def half(seq):
        out=[]
        for pt in seq:
            while len(out)>=2 and cross(out[-2],out[-1],pt)<=0:
                out.pop()
            out.append(pt)
        return out
    polygon=half(points)[:-1]+half(reversed(points))[:-1]
    while len(polygon)>64:
        index=min(range(len(polygon)),key=lambda i:(
            abs(cross(polygon[i-1],polygon[i],polygon[(i+1)%len(polygon)])),i))
        polygon.pop(index)
    return {"type":"polygon","points":[list(pt) for pt in polygon]} if len(polygon)>=3 else None


def proposals(mask):
    x,y,r,b=mask.getbbox()
    bounds=(x,y,r,b)
    width,height=r-x,b-y
    small=min(width-.25,height-.25)
    base=[("rectangle",[rectangle(bounds)]),
          ("ellipse",[{"type":"ellipse","box":[x,y,r-.25,b-.25]}])]
    for fraction in (.125,.25,.5):
        base.append(("rounded-"+str(fraction),[rectangle(bounds,radius=small*fraction)]))
    polygon=hull(mask)
    if polygon is not None:
        base.append(("convex-outline",[polygon]))
    runs=run_boxes(mask)
    holes=run_boxes(pilot.enclosed_candidates(mask),limit=8)
    for name,shapes in base:
        yield name,shapes
        if holes and len(shapes)+len(holes)<=MAX_SHAPES:
            yield name+"-cutouts",shapes+[rectangle(box,"erase") for box in holes]
    if runs:
        yield "merged-regions",[rectangle(box) for box in runs]


def render_candidate(geometry,palette):
    w,h=geometry["canvas"]
    layers,_=comp.transform(geometry,{"id":"component","box":[0,0,w,h]},palette)
    recipe={"contract":comp.RECIPE_CONTRACT,"id":"component-preview",
            "canvas":[w,h],"anchor":[w/2,h],"layers":layers}
    image,_=render_shape_recipe(recipe)
    return image,recipe


def author(form,source,annotation,expected_receipt,style):
    comp.fields(style,{"knowledgeId","label","tags","paletteSlot","palette"})
    slot=comp.name(style["paletteSlot"])
    palette=style["palette"]
    if not isinstance(palette,dict) or set(palette)!={slot}:
        raise ValueError("Explicit single-surface palette required")
    # Recompute reviewed native mask evidence against actual source bytes.
    receipt,_=parts.prepare(form,source,annotation)
    if sem.digest(receipt)!=expected_receipt:
        raise ValueError("Exact accepted source-part receipt required")
    x,y,r,b=receipt["box"]
    size=[r-x,b-y]
    comp.dimensions(size,MAX_SIDE)
    target=native.binary(annotation,size)
    if native.count(target)<4:
        raise ValueError("Too few pixels for primitive authoring")
    comp.validate_request({"contract":comp.REQUEST,"id":"component-preview",
        "projectId":form["projectId"],"canvas":size,"anchor":[size[0]/2,size[1]],
        "palette":palette,"slots":[{"id":"component","role":receipt["role"],
        "category":receipt["category"],"query":style["label"],"box":[0,0,*size]}]})
    evaluated=[]
    best=None
    for name,shapes in proposals(target):
        if len(shapes)>MAX_SHAPES:
            raise ValueError("Primitive budget")
        for primitive in shapes:
            comp.primitive(primitive,*size)
        geometry={"contract":comp.COMPONENT,"role":receipt["role"],"canvas":size,
                  "layers":[{"name":"surface","paletteSlot":slot,"shapes":shapes}]}
        image,recipe=render_candidate(geometry,palette)
        mask=image.getchannel("A").point(lambda v:255 if v>=128 else 0)
        if not mask.getbbox():
            evaluated.append({"method":name,"status":"empty","primitives":len(shapes)})
            continue
        measured=native.metrics(mask,target)
        passed=(measured["iou"]>=MIN_IOU and measured["boundaryF1"]>=MIN_BOUNDARY
                and measured["enclosedDifferencePixels"]==0)
        evaluated.append({"method":name,"status":"candidate" if passed else "below_gate",
                          "primitives":len(shapes),"metrics":measured,
                          "recipeSha256":sem.digest(recipe)})
        # Fidelity first, with deterministic simplicity tie-break. Never choose a failing recipe.
        rank=(measured["iou"],measured["boundaryF1"],-len(shapes))
        if passed and (best is None or rank>best[0]):
            best=(rank,name,geometry,measured)
    result={"contract":CONTRACT,"sourceSha256":receipt["sourceSha256"],
            "partReviewSha256":expected_receipt,"annotationSha256":receipt["annotationSha256"],
            "status":"candidate" if best else "blocked","trials":evaluated,
            "selectedMethod":None,"componentReceiptSha256":None,
            "sourcePixelsCopied":False,"artApproved":False,"runtimePromotion":False}
    artifacts={}
    if best:
        _,name,geometry,measured=best
        candidate_form={"contract":review.FORM,"projectId":form["projectId"],
            "knowledgeId":style["knowledgeId"],"category":receipt["category"],
            "label":style["label"],"tags":deepcopy(style["tags"]),
            "sourceSha256":receipt["sourceSha256"],"sourceSize":receipt["sourceSize"],
            "sourceRegion":receipt["partId"],"sourceBox":receipt["box"],
            "geometry":geometry,"palette":deepcopy(palette)}
        payload,component_receipt,recipe,_,image=review.prepare(candidate_form,source)
        # Final verification through the real reusable-component validator/renderer.
        final=native.metrics(image.getchannel("A").point(lambda v:255 if v>=128 else 0),target)
        if final!=measured or payload["reviewStatus"]!="observed":
            raise ValueError("Component preview mismatch")
        identity=sem.digest(component_receipt)
        result.update(selectedMethod=name,metrics=final,componentReceiptSha256=identity,
                      candidateRgbaSha256=sha256(image.tobytes()).hexdigest())
        artifacts={"component-form.json":candidate_form,"component-receipt.json":{
            "receipt":component_receipt,"receiptSha256":identity},
            "recipe.json":recipe,"candidate.png":image}
    return {**result,"authoringSha256":sem.digest(result)},artifacts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("form","source","annotation","style","output"):
        parser.add_argument("--"+name,required=True,type=Path)
    parser.add_argument("--receipt-sha",required=True)
    args=parser.parse_args()
    try:
        result,artifacts=author(parts.read_json(args.form),native.read(args.source,pilot.MAX_BYTES),
                                native.read(args.annotation,pilot.MAX_BYTES),args.receipt_sha,
                                parts.read_json(args.style))
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in artifacts.items():
            if name.endswith(".png"):
                value.save(args.output/name,format="PNG")
            else:
                parts.write_json(args.output/name,value)
        parts.write_json(args.output/"authoring.json",result)
        print(json.dumps({"status":result["status"],"authoringSha256":result["authoringSha256"]}))
        return 2 if result["status"]=="blocked" else 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Primitive authoring failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
