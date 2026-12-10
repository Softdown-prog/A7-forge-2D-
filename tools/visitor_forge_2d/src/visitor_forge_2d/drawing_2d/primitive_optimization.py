"""Compare compact procedural alternatives to a frozen V3.7 recovery.

The full-fidelity proposal stays immutable. All alternative geometries
are observed candidates, never approved records or training examples.
"""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image

from . import component_recovery as recovery
from . import correction_learning as memory
from . import knowledge_composition as comp
from . import knowledge_component_review as review
from . import native_visual_review as native
from . import primitive_authoring as author
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts
from . import visual_observation_v2 as pilot
from .core.shape_recipe import render_shape_recipe

CONTRACT="A7_PRIMITIVE_OPTIMIZATION_V1"
MAX_ALTERNATIVES=24
MAX_IOU_LOSS=.02
MAX_F1_LOSS=.01
EPS=1e-9


def complexity(shapes):
    # Explicit proxy for recipe complexity, not a learned artistic score.
    parameters=sum(len(s["box"]) if "box" in s else 2*len(s["points"]) for s in shapes)
    parameters+=sum(int("radius" in s)+int("width" in s) for s in shapes)
    return {"primitives":len(shapes),"numericParameters":parameters,
            "cost":parameters+4*len(shapes)}


def simplify(points,limit):
    """Bounded area-based simplification of an already convex ordered hull."""
    out=deepcopy(points)
    while len(out)>limit:
        i=min(range(len(out)),key=lambda i:(
            abs(author.cross(out[i-1],out[i],out[(i+1)%len(out)])),i))
        out.pop(i)
    return out


def corner_cut(points):
    """One Chaikin pass, represented using existing polygon primitives."""
    output=[]
    for a,b in zip(points,points[1:]+points[:1]):
        output.extend([[round(.75*a[i]+.25*b[i],6) for i in range(2)],
                       [round(.25*a[i]+.75*b[i],6) for i in range(2)]])
    return output


def proposals(mask):
    yield from author.proposals(mask)
    hull=author.hull(mask)
    if hull is None:
        return
    original=hull["points"]
    for n in (6,8,12,16,24):
        points=simplify(original,n)
        if len(points)<len(original):
            yield "simplified-hull-"+str(n),[{"type":"polygon","points":points}]
        # A polygonal approximation, not a new Bezier renderer.
        yield "rounded-hull-"+str(n),[{"type":"polygon","points":corner_cut(points)}]


def resolutions(size):
    w,h=size
    # Exact aspect ratio: skip half-scale for odd or very small dimensions.
    return [[w//2,h//2]]*(w%2==0 and h%2==0 and min(w,h)>=16)+[[w,h],[w*2,h*2]]


def render(geometry,palette,size):
    w,h=size
    layers,_=comp.transform(geometry,{"id":"component","box":[0,0,w,h]},palette)
    recipe={"contract":comp.RECIPE_CONTRACT,"id":"component-preview",
            "canvas":[w,h],"anchor":[w/2,h],"layers":layers}
    return render_shape_recipe(recipe)[0]


def measure(geometry,palette,targets):
    result=[]
    for size,target in targets:
        image=render(geometry,palette,size)
        mask=image.getchannel("A").point(lambda v:255 if v>=128 else 0)
        if not mask.getbbox():
            result.append({"canvas":size,"metrics":None})
        else:
            result.append({"canvas":size,"metrics":native.metrics(mask,target)})
    return result


def gates(candidate,baseline):
    """Never trade topology or more than the declared overlap/contour margin."""
    if len(candidate)!=len(baseline):
        raise ValueError("Inconsistent resolution comparison")
    for c,b in zip(candidate,baseline,strict=True):
        if c["canvas"]!=b["canvas"]:
            raise ValueError("Inconsistent resolution")
        a,d=c["metrics"],b["metrics"]
        if (a is None or d is None or a["iou"]<author.MIN_IOU
                or a["boundaryF1"]<author.MIN_BOUNDARY
                or a["enclosedDifferencePixels"]!=0
                or a["iou"]+EPS<d["iou"]-MAX_IOU_LOSS
                or a["boundaryF1"]+EPS<d["boundaryF1"]-MAX_F1_LOSS):
            return False
    return True


def optimize_form(form,source,annotation,part_sha,part_form,receipt_sha):
    part,_=parts.prepare(part_form,source,annotation)
    if sem.digest(part)!=part_sha:
        raise ValueError("Exact native part receipt required")
    geom=form["geometry"]
    size=comp.dimensions(geom["canvas"],author.MAX_SIDE)
    if size!=[part["box"][2]-part["box"][0],part["box"][3]-part["box"][1]]:
        raise ValueError("Native canvas identity mismatch")
    if (form["projectId"]!=part["projectId"] or form["sourceBox"]!=part["box"]
            or form["sourceRegion"]!=part["partId"] or form["category"]!=part["category"]
            or geom["role"]!=part["role"] or len(geom["layers"])!=1):
        raise ValueError("Recovery part identity mismatch")
    _,receipt,recipe,_,image=review.prepare(form,source)
    if sem.digest(receipt)!=receipt_sha:
        raise ValueError("Exact baseline component receipt required")
    mask=native.binary(annotation,size)
    native_metrics=native.metrics(image.getchannel("A").point(lambda v:255 if v>=128 else 0),mask)
    if (native_metrics["iou"]<author.MIN_IOU or native_metrics["boundaryF1"]<author.MIN_BOUNDARY
            or native_metrics["enclosedDifferencePixels"]!=0):
        raise ValueError("Original proposal did not pass native gates")
    targets=[(s,mask.resize(tuple(s),Image.Resampling.NEAREST)) for s in resolutions(size)]
    # If downsampling erases the whole foreground, retain native and 2x.
    targets=[(s,t) for s,t in targets if t.getbbox()]
    baseline=measure(geom,form["palette"],targets)
    old_shapes=geom["layers"][0]["shapes"]
    old_cost=complexity(old_shapes)
    trials=[]
    seen={sem.digest(old_shapes)}
    best=None
    for method,shapes in proposals(mask):
        if len(trials)>=MAX_ALTERNATIVES:
            break
        key=sem.digest(shapes)
        if key in seen:
            continue
        seen.add(key)
        cost=complexity(shapes)
        row={"method":method,"complexity":cost,"status":"not_compact"}
        trials.append(row)
        if cost["primitives"]>=old_cost["primitives"] or cost["cost"]>=old_cost["cost"]:
            continue
        for shape in shapes:
            comp.primitive(shape,*size)
        candidate=deepcopy(form)
        candidate["geometry"]["layers"][0]["shapes"]=shapes
        scores=measure(candidate["geometry"],candidate["palette"],targets)
        row["scales"]=scores
        passed=gates(scores,baseline)
        row["status"]="eligible" if passed else "below_gate"
        if not passed:
            continue
        at_native=next(r["metrics"] for r in scores if r["canvas"]==size)
        rank=(cost["cost"],cost["primitives"],-at_native["iou"],-at_native["boundaryF1"],method)
        if best is None or rank<best[0]:
            best=(rank,method,candidate,scores,cost)
    report={"status":"unchanged","baselineReceiptSha256":receipt_sha,
            "baselineRecipeSha256":sem.digest(recipe),"baselineComplexity":old_cost,
            "baselineScales":baseline,"trials":trials,"selectedMethod":None,
            "candidateComplexity":None,"candidateScales":None,"candidateReceiptSha256":None,
            "trainingEligible":False,"artApproved":False,"runtimePromotion":False}
    assets={"baseline.png":image,"baseline-recipe.json":recipe}
    if best:
        _,method,candidate,scores,cost=best
        payload,new_receipt,new_recipe,_,new_image=review.prepare(candidate,source)
        final=native.metrics(new_image.getchannel("A").point(lambda v:255 if v>=128 else 0),mask)
        expected=next(r["metrics"] for r in scores if r["canvas"]==size)
        if final!=expected or payload["reviewStatus"]!="observed":
            raise ValueError("Final candidate verification mismatch")
        identity=sem.digest(new_receipt)
        report.update(status="review_required",selectedMethod=method,candidateComplexity=cost,
                      candidateScales=scores,candidateReceiptSha256=identity,
                      candidateRecipeSha256=sem.digest(new_recipe),
                      candidateRgbaSha256=sha256(new_image.tobytes()).hexdigest())
        assets.update({"compact.png":new_image,"compact-recipe.json":new_recipe,
                       "compact-form.json":candidate,"compact-receipt.json":{
                           "receipt":new_receipt,"receiptSha256":identity}})
        for s,_ in targets:
            if s!=size:
                assets["compact-"+str(s[0])+"x"+str(s[1])+".png"]=render(
                    candidate["geometry"],candidate["palette"],s)
                assets["baseline-"+str(s[0])+"x"+str(s[1])+".png"]=render(geom,form["palette"],s)
    return report,assets


def optimize(job,manifest,corpus,load_component,load_evidence,expected_recovery):
    result,original=recovery.recover(job,manifest,corpus,load_component,load_evidence)
    if result["resultSha256"]!=expected_recovery:
        raise ValueError("Exact frozen V3.7 recovery required")
    reviewed={r["reviewSha256"]:r for r in parts.validate(corpus,manifest["corpusSha256"])}
    rows=[]
    artifacts={"original-recovery.json":result}
    for row in result["proposals"]:
        sid=row["slot"]
        if row["status"]!="review_required":
            rows.append({"slot":sid,"status":"not_attempted","reason":row["status"]})
            continue
        form=original[sid+"/component-form.json"]
        raw,annotation=load_evidence(job["evidence"][sid])
        ref=reviewed[row["targetReviewSha256"]]["review"]
        item,assets=optimize_form(form,raw,annotation,row["targetReviewSha256"],
                                  recovery.source_form(ref),row["candidateReceiptSha256"])
        rows.append({"slot":sid,"sourceSplit":row["sourceSplit"],"sourceFamily":row["sourceFamily"],**item})
        for name,value in assets.items():
            artifacts[sid+"/"+name]=value
    report={"contract":CONTRACT,"recoverySha256":expected_recovery,
            "status":"review_required" if any(r["status"]=="review_required" for r in rows) else "unchanged",
            "proposals":rows,"maxAlternativesPerPart":MAX_ALTERNATIVES,
            "maxIouLoss":MAX_IOU_LOSS,"maxBoundaryF1Loss":MAX_F1_LOSS,
            "catalogModified":False,"benchmarkModified":False,"compositionStatus":"blocked",
            "trainingEligible":False,"sourcePixelsCopied":False,"artApproved":False,"runtimePromotion":False}
    return {**report,"resultSha256":sem.digest(report)},artifacts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("job","manifest","corpus","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--recovery-sha",required=True)
    args=parser.parse_args()
    try:
        root=args.job.resolve().parent
        def evidence(entry):
            return tuple(native.read(memory.local(root,entry[k]),pilot.MAX_BYTES)
                         for k in ("source","annotation"))
        result,artifacts=optimize(parts.read_json(args.job),parts.read_json(args.manifest),
            parts.read_json(args.corpus),memory.component_loader(args.manifest),evidence,args.recovery_sha)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in artifacts.items():
            path=args.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                value.save(path,format="PNG")
            else:
                parts.write_json(path,value)
        parts.write_json(args.output/"optimization.json",result)
        print(json.dumps({"status":result["status"],"resultSha256":result["resultSha256"]}))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Primitive optimization failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
