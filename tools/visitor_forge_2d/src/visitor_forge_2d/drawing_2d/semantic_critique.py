"""Bounded offline self-critique of reviewed semantic 2D compositions."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from . import knowledge_composition as comp
from . import knowledge_correction as correction
from . import semantic_composition as composition
from . import native_visual_review as native
from . import visual_observation_v2 as pilot
from . import source_semantic_parts as parts
from . import semantic_knowledge as sem

CONTRACT = "A7_SEMANTIC_CRITIQUE_V1"
MAX_RENDER = correction.MAX_RENDER
MIN_GAIN = correction.MIN_GAIN
EPS = 1e-12


def measure(image,target):
    mask=image.getchannel("A").point(lambda v:255 if v>=128 else 0)
    if not mask.getbbox():
        raise ValueError("Empty candidate silhouette")
    result=native.metrics(mask,target)
    return {**result,"candidateBounds":list(mask.getbbox()),
            "targetBounds":list(target.getbbox())}


def dominates(candidate,previous):
    # Do not trade contour fidelity or enclosed-mask agreement for IoU.
    return (candidate["iou"]>=previous["iou"]+MIN_GAIN-EPS
            and candidate["boundaryF1"]>=previous["boundaryF1"]-EPS
            and candidate["enclosedDifferencePixels"]<=previous["enclosedDifferencePixels"]
            and candidate["missingForegroundPixels"]+candidate["falseForegroundPixels"]
                <=previous["missingForegroundPixels"]+previous["falseForegroundPixels"])


def critique(manifest,corpus,load,target_raw,target_sha,budget=MAX_RENDER):
    if type(budget) is not int or not 2<=budget<=MAX_RENDER:
        raise ValueError("Invalid correction render budget")
    canvas=comp.dimensions(manifest["request"]["canvas"],256)
    w,h=canvas
    if not isinstance(target_sha,str) or sha256(target_raw).hexdigest()!=target_sha:
        raise ValueError("Exact target mask hash required")
    target=native.binary(target_raw,canvas)
    if native.count(target)==w*h:
        raise ValueError("Target needs foreground and background")
    base,request,selected=composition.build_with_context(manifest,corpus,load)
    if base["status"]!="ready":
        return {"contract":CONTRACT,"status":"blocked","reason":"unresolved_semantic_composition",
                "semanticPlanSha256":base["planSha256"],"targetSha256":target_sha,
                "artApproved":False,"runtimePromotion":False},{}
    retrieve=lambda slot:[selected[slot["id"]]]
    baseline_image,_=composition.render(base)
    baseline=measure(baseline_image,target)
    baseline_recipe=base["composition"]["recipe"]
    pinned=correction.pinned(request,base["composition"])
    expected=correction.revisions(base["composition"])
    best_request=deepcopy(pinned)
    best_plan=base["composition"]
    best_image=baseline_image
    best=baseline
    renders=1
    trace=[]
    step=max(1,round(min(w,h)*.03))
    # Bounded coordinate descent; only slot placement may change.
    # Each accepted move must individually improve the best so far.
    for index in range(len(pinned["slots"])):
        if renders>=budget:
            break
        start=deepcopy(best_request)
        for candidate_box in correction.proposals(start["slots"][index]["box"],step,w,h):
            if renders>=budget:
                break
            trial=deepcopy(start)
            trial["slots"][index]["box"]=candidate_box
            plan=comp.plan(trial,retrieve)
            if plan["status"]!="ready" or correction.revisions(plan)!=expected:
                raise ValueError("Correction changed component identity")
            image,_=comp.render(plan)
            renders+=1
            score=measure(image,target)
            accepted=dominates(score,best)
            trace.append({"slot":trial["slots"][index]["id"],"box":candidate_box,
                          "recipeSha256":sem.digest(plan["recipe"]),"metrics":score,
                          "accepted":accepted})
            if accepted:
                best_request,best_plan,best_image,best=trial,plan,image,score
    changed=best is not baseline
    # A later variant may have started before a previous accepted trial;
    # final metrics still must dominate the original.
    if changed and not dominates(best,baseline):
        raise ValueError("Correction failed retention gate")
    candidate_recipe=best_plan["recipe"]
    result={"contract":CONTRACT,"status":"improved_candidate" if changed else "unchanged",
            "semanticPlanSha256":base["planSha256"],"manifestSha256":sem.digest(manifest),
            "corpusSha256":manifest["corpusSha256"],"targetSha256":target_sha,
            "baselineRecipeSha256":sem.digest(baseline_recipe),
            "candidateRecipeSha256":sem.digest(candidate_recipe),
            "baselineRgbaSha256":sha256(baseline_image.tobytes()).hexdigest(),
            "candidateRgbaSha256":sha256(best_image.tobytes()).hexdigest(),
            "components":expected,"baseline":baseline,"candidate":best,
            "baselineRequest":pinned,"candidateRequest":best_request,
            "evaluations":renders,"maxEvaluations":budget,"trials":trace,
            "artApproved":False,"runtimePromotion":False,"sourcePixelsCopied":False}
    result["critiqueSha256"]=sem.digest(result)
    return result,{"baseline.png":baseline_image,"candidate.png":best_image,
                   "baseline-recipe.json":baseline_recipe,"candidate-recipe.json":candidate_recipe,
                   "semantic-plan.json":base}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--corpus",required=True,type=Path)
    parser.add_argument("--target",required=True,type=Path)
    parser.add_argument("--target-sha",required=True)
    parser.add_argument("--budget",type=int,default=MAX_RENDER)
    parser.add_argument("--output",required=True,type=Path)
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
        result,artifacts=critique(parts.read_json(args.manifest),parts.read_json(args.corpus),load,
                                  native.read(args.target,pilot.MAX_BYTES),args.target_sha,args.budget)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in artifacts.items():
            if name.endswith(".png"):
                value.save(args.output/name,format="PNG")
            else:
                parts.write_json(args.output/name,value)
        parts.write_json(args.output/"critique.json",result)
        print(json.dumps({"status":result["status"],"critiqueSha256":result.get("critiqueSha256")}))
        return 2 if result["status"]=="blocked" else 0
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,"Semantic critique failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
