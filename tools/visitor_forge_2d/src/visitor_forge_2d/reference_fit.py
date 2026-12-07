"""Bounded static silhouette fitting. Proposals, never art approval."""
import argparse
from copy import deepcopy
import json
import math
import zlib
from pathlib import Path

from PIL import Image
from .project_contract import fingerprint
from .reference_shape import decode
from .reference_detail import keys, unpack, SIZE as DETAIL_SIZE
from .volume_game_scale import plan_scale, projected_bounds
from .volumetric import DIRECTIONS, mesh, render

CONTRACT = "A7_REFERENCE_FIT_V1"
HEIGHT = 64
MAX_GROUPS = 4
FACTORS = (.9, 1.1)


def reference_mask(report, action, index, *, detail=None):
    if report.get("contract") not in ("A7_REFERENCE_REPORT_V1", "A7_REFERENCE_SUMMARY_V1"):
        raise ValueError("Unsupported reference report")
    ids = keys(report["frames"])
    if (action, index) not in ids:
        raise ValueError("Reference frame not found")
    frame = report["frames"][ids.index((action, index))]
    x0, y0, x1, y1 = frame["box"]
    width, height = x1-x0, y1-y0
    if not (1 <= width <= 2048 and 1 <= height <= 2048):
        raise ValueError("Invalid reference cell size")
    if detail is None:
        grid = 24
        points = decode(frame["mask24Hex"])
    else:
        if detail.get("sourceSha256") != report["sourceSha256"]:
            raise ValueError("Detailed mask source mismatch")
        masks = unpack(detail)
        if not set(masks) <= set(ids) or (action,index) not in masks:
            raise ValueError("Detailed mask frame mismatch")
        grid = DETAIL_SIZE
        points = masks[action,index]
    small = Image.new("L", (grid, grid))
    small.putdata([255 if (x,y) in points else 0 for y in range(grid) for x in range(grid)])
    # Restore the aspect of the source cell before extracting its silhouette.
    return small.resize((width, height), Image.Resampling.NEAREST)


def normalized(mask, factor):
    """Uniform scaling, horizontal bbox center and bottom alignment only."""
    bounds = mask.getbbox()
    if not bounds:
        raise ValueError("Empty silhouette")
    crop = mask.crop(bounds)
    width, height = (max(1, round(n*factor)) for n in crop.size)
    if max(width, height) > 512:
        raise ValueError("Silhouette comparison exceeds bounded grid")
    small = crop.resize((width,height), Image.Resampling.BOX)
    return {(x-width//2, y-height) for y in range(height) for x in range(width)
            if small.getpixel((x,y)) >= 64}


def metrics(target, candidate):
    if not target or not candidate:
        raise ValueError("Empty normalized silhouette")
    common = target & candidate
    union = target | candidate
    bands = []
    for i in range(4):
        lo, hi = -HEIGHT+i*16, -HEIGHT+(i+1)*16
        a = {p for p in target if lo <= p[1] < hi}
        b = {p for p in candidate if lo <= p[1] < hi}
        bands.append({"band": i, "missing": len(a-b), "excess": len(b-a)})
    return {"iou": len(common)/len(union),
            "missingPixels":len(target-candidate), "excessPixels":len(candidate-target),
            "bandsTopToBottom":bands}


def validate_groups(recipe, groups):
    if "rig" in recipe:
        raise ValueError("Static fitting cannot modify a rigged recipe")
    if not isinstance(groups,list) or not 1 <= len(groups) <= MAX_GROUPS:
        raise ValueError("Expected 1..4 explicit fit groups")
    ids = {p["id"] for p in recipe["parts"]}
    used, names = set(), set()
    for group in groups:
        if not isinstance(group,dict) or set(group) != {"name","parts","pivot"}:
            raise ValueError("Expected name, parts and pivot")
        name, parts, pivot = group["name"], group["parts"], group["pivot"]
        if (not isinstance(name,str) or not name.isascii() or not name.isidentifier()
                or name in names or not isinstance(parts,list) or not parts
                or any(not isinstance(p,str) or p not in ids for p in parts)
                or len(set(parts)) != len(parts) or used.intersection(parts)
                or not isinstance(pivot,list) or len(pivot)!=3
                or any(type(v) not in (int,float) or not math.isfinite(v) or abs(v)>20 for v in pivot)):
            raise ValueError("Invalid or overlapping fit group")
        used.update(parts)
        names.add(name)


def scaled(recipe, group, factor):
    """Uniform affine adjustment about an authored pivot; leave all other parts intact."""
    result = deepcopy(recipe)
    pivot = group["pivot"]
    def transform(point):
        return [round(p+(v-p)*factor,8) for p,v in zip(pivot,point)]
    for part in result["parts"]:
        if part["id"] not in group["parts"]:
            continue
        if part["kind"] == "tube":
            part["points"] = [transform(p) for p in part["points"]]
        else:
            part["center"] = transform(part["center"])
        part["radii"] = [round(v*factor,8) for v in part["radii"]]
    return result


def fit(recipe, report, action, index, direction, groups, height=96, *, detail=None):
    """One baseline + at most eight single-group trials on a fixed camera."""
    if direction not in DIRECTIONS or type(height) is not int or not 32 <= height <= 128:
        raise ValueError("Explicit direction and comparison height 32..128 required")
    validate_groups(recipe,groups)
    ref = reference_mask(report,action,index,detail=detail)
    bounds = ref.getbbox()
    if not bounds:
        raise ValueError("Empty reference silhouette")
    target = normalized(ref, HEIGHT/(bounds[3]-bounds[1]))
    triangles = mesh(recipe)
    plan = plan_scale(recipe["camera"],triangles,[],height,reference_direction=direction,
                      padding=12,max_size=256)
    size = plan["size"]
    camera = plan["camera"]
    def measure(candidate):
        posed = {**candidate,"camera":camera}
        triangles = mesh(posed)
        # Reject clipping in any canonical view, not just the scored direction.
        radius = max(abs(v) for b in projected_bounds(camera,triangles).values() for v in b)
        if radius*size/camera["span"] >= size/2-1:
            raise ValueError("Candidate exceeds fixed frame")
        with render(posed,triangles,direction,size) as image:
            alpha = image.getchannel("A")
            box = alpha.getbbox()
            if not box or min(box[0],box[1],size-box[2],size-box[3])<1:
                raise ValueError("Empty or clipped render")
            actual_height = box[3]-box[1]
            result = metrics(target,normalized(alpha,HEIGHT/height))
            result["visibleHeightPx"] = actual_height
            return result
    baseline = measure(recipe)
    best, best_score, best_change = recipe, baseline["iou"], None
    trials = []
    for group in groups:
        for factor in FACTORS:
            candidate = scaled(recipe,group,factor)
            change = {"group":group["name"],"factor":factor}
            try:
                score = measure(candidate)
            except ValueError as exc:
                trials.append({**change,"rejected":str(exc)})
                continue
            # Retain intended global reference height; do not win by enlarging
            # or shrinking the whole character. Require a measurable gain.
            eligible = abs(score["visibleHeightPx"]-height) <= max(2,round(height*.05))
            trials.append({**change,**score,"eligible":eligible})
            if eligible and score["iou"] > best_score:
                best,best_score,best_change = candidate,score["iou"],change
    if best_score-baseline["iou"] < .01:
        best,best_score,best_change = recipe,baseline["iou"],None
    return {"contract":CONTRACT,"sourceSha256":report["sourceSha256"],
            "referenceReportSha256":fingerprint(report),"inputRecipeSha256":fingerprint(recipe),
            "frame":{"action":action,"index":index,"direction":direction},
            "referenceResolution":"detail64" if detail is not None else "mask24Hex",
            "referenceDetailSha256":fingerprint(detail) if detail is not None else None,
            "comparisonHeightPx":height,
            "fixedCamera":camera,"frameSize":size,"groups":deepcopy(groups),
            "baseline":baseline,"trials":trials,"renderAttempts":1+len(trials),
            "bestChange":best_change,"bestIou":best_score,
            "proposedRecipe":deepcopy(best),"proposedRecipeSha256":fingerprint(best),
            "artApproved":False,"runtimePromotion":False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("recipe","report","groups","output"):
        parser.add_argument("--"+key,required=True,type=Path)
    parser.add_argument("--detail",type=Path,help="Optional verified A7_REFERENCE_DETAIL_V1 mask")
    parser.add_argument("--action",required=True)
    parser.add_argument("--index",required=True,type=int)
    parser.add_argument("--direction",required=True,choices=tuple(DIRECTIONS))
    parser.add_argument("--height",type=int,default=96)
    args = parser.parse_args()
    read = lambda path: json.loads(path.read_text(encoding="utf-8"))
    try:
        if args.output.exists():
            raise FileExistsError("Output already exists")
        result = fit(read(args.recipe),read(args.report),args.action,args.index,
                     args.direction,read(args.groups),args.height,
                     detail=read(args.detail) if args.detail else None)
        with args.output.open("x",encoding="utf-8") as stream:
            json.dump(result,stream,indent=2,allow_nan=False)
            stream.write("\n")
    except (ValueError,KeyError,TypeError,OSError,zlib.error) as exc:
        parser.exit(2,str(exc)+"\n")


if __name__ == "__main__":
    main()
