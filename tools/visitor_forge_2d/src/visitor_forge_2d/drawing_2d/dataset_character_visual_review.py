"""V6.3: target-free visual diagnostics on frozen, verified V6.2 pilot outputs."""
import argparse
from collections import Counter
import json
from pathlib import Path

from . import dataset_bridge as bridge
from . import dataset_character_pilot as pilot
from . import dataset_character_benchmark as benchmark
from . import dataset_character_appearance as outfit
from . import dataset_inference as inference
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

RESULT="A7_CHARACTER_VISUAL_REVIEW_V1"
STYLE_EXPECTATIONS={"traveler":("fabric","none"),"guard":("metal","buckler"),
                    "mage":("fabric","staff")}


def components(mask):
    remaining=set(mask)
    sizes=[]
    while remaining:
        first=remaining.pop()
        stack=[first]
        n=1
        while stack:
            x,y=stack.pop()
            for dx,dy in ((-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)):
                point=(x+dx,y+dy)
                if point in remaining:
                    remaining.remove(point)
                    stack.append(point)
                    n+=1
        sizes.append(n)
    return sorted(sizes,reverse=True)


def raster_metrics(image):
    w,h=image.size
    mask=set()
    colors=Counter()
    luminance=[]
    for i,(r,g,b,a) in enumerate(image.getdata()):
        if a:
            mask.add((i%w,i//w))
            colors[(r,g,b)]+=1
            luminance.append(.2126*r+.7152*g+.0722*b)
    if not mask:
        raise ValueError("Empty candidate")
    groups=components(mask)
    bounds=image.getchannel("A").getbbox()
    reflected={(w-1-x,y) for x,y in mask}
    lum=sorted(luminance)
    return {"foregroundPixels":len(mask),"canvasCoverage":len(mask)/(w*h),
            "bounds":list(bounds),"widthPx":bounds[2]-bounds[0],"heightPx":bounds[3]-bounds[1],
            "marginPx":min(bounds[0],bounds[1],w-bounds[2],h-bounds[3]),
            "components8":len(groups),"largestComponentFraction":groups[0]/len(mask),
            "foregroundRgbCount":len(colors),"dominantRgbFraction":max(colors.values())/len(mask),
            "luminanceP90MinusP10":lum[int(.9*(len(lum)-1))]-lum[int(.1*(len(lum)-1))],
            "silhouetteMirrorIoU":len(mask&reflected)/len(mask|reflected)}


def semantic_metrics(style,pred):
    expected_material,expected_item=STYLE_EXPECTATIONS[style]
    spec=pred["outfit"]
    materials={role:p["material"]["name"] for role,p in spec["wardrobe"].items()}
    items=[item["id"] for item in spec["equipment"]]
    return {"expectedMaterial":expected_material,"expectedItem":expected_item,
            "materials":materials,"items":items,
            "materialMatches":sum(v==expected_material for v in materials.values()),
            "materialCount":len(materials),
            "equipmentMatches":items==([] if expected_item=="none" else [expected_item])}


def run(job,report,expected,load):
    """load(relative path) returns bytes. No model or dataset access."""
    inference.check_sha(expected)
    pilot.validate(job,report.get("jobSha256"))
    if (report.get("contract")!=pilot.RESULT or report.get("resultSha256")!=expected
            or sem.digest({k:v for k,v in report.items() if k!="resultSha256"})!=expected
            or report.get("suite")!=pilot.SUITE or report.get("models")!=job["models"]
            or report.get("conditionSetSha256")!=sem.digest(job["cases"])
            or any(report.get(k) is not False for k in ("targetUsed","artApproved","runtimePromotion",
                                                       "trainingEligible","independentTestEvaluated"))):
        raise ValueError("Invalid frozen pilot report")
    rows=report["cases"]
    if not isinstance(rows,list) or len(rows)!=len(job["cases"]) or report["caseCount"]!=len(rows):
        raise ValueError("Pilot denominator mismatch")
    counts={s:sum(row["status"]==s for row in rows) for s in benchmark.STATUSES}
    valid=counts["review_required"]
    if (sum(counts.values())!=len(rows) or counts!=report["counts"] or valid!=report["candidateCount"]
            or report["coverage"]!=valid/len(rows)
            or report["status"]!=("review_required" if valid else "no_valid_candidates")):
        raise ValueError("Pilot coverage mismatch")
    if bridge.digest(load("review-board.png"))!=report["reviewBoardSha256"]:
        raise ValueError("Review board identity mismatch")
    result=[]
    for case,row in zip(job["cases"],rows,strict=True):
        if (any(row[k]!=case[k] for k in ("id","attributes","style","allowExtrapolation"))):
            raise ValueError("Pilot case identity mismatch")
        out={"id":case["id"],"sourceStatus":row["status"],"sourceReason":row["reason"],
             "raster":None,"style":None,"flags":[]}
        result.append(out)
        if row["status"]=="error":
            if row["receiptSha256"] is not None or row["candidatePngSha256"] is not None:
                raise ValueError("Operational error has candidate evidence")
            out["flags"].append("source_operational_error")
            continue
        prefix=case["id"]+"/"
        def read(name):
            return bridge.strict_json(load(prefix+name))
        receipt=read("character-models.json")
        if (receipt["resultSha256"]!=row["receiptSha256"] or receipt["status"]!=row["status"]
                or receipt["reason"]!=row["reason"] or receipt["candidatePngSha256"]!=row["candidatePngSha256"]):
            raise ValueError("Pilot receipt mismatch")
        evidence={}
        for field,name in (("anatomyPredictionSha256","anatomy-inference.json"),
                           ("appearancePredictionSha256","appearance-inference.json"),
                           ("rigSha256","rig.json"),("outfitHandoffSha256","outfit-handoff.json")):
            if receipt[field] is not None:
                evidence[name]=read(name)
        if row["status"]=="review_required":
            evidence["candidate.png"]=load(prefix+"candidate.png")
        raster=benchmark.inspect(receipt,evidence,case,job["models"])
        if raster!=row["raster"]:
            raise ValueError("Pilot raster metrics mismatch")
        pred=evidence.get("appearance-inference.json")
        if pred is not None and pred["status"]=="predicted":
            out["style"]=semantic_metrics(case["style"],pred)
            if out["style"]["materialMatches"]!=out["style"]["materialCount"]:
                out["flags"].append("style_material_mismatch")
            if not out["style"]["equipmentMatches"]:
                out["flags"].append("style_equipment_mismatch")
        if raster is None:
            out["flags"].append("source_model_or_render_rejection")
            continue
        im=bridge.rgba(evidence["candidate.png"],pilot.SIZE)
        out["raster"]=raster_metrics(im)
        if out["raster"]["marginPx"]==0:
            out["flags"].append("canvas_edge_contact")
        if out["raster"]["components8"]>1:
            out["flags"].append("disconnected_silhouette")
        if out["raster"]["foregroundRgbCount"]==1:
            out["flags"].append("single_foreground_color")
    # Pairwise exact pixel collisions across distinct conditions, not similarity ranking.
    collisions=[]
    for i,row in enumerate(rows):
        if row["status"]!="review_required":
            continue
        for other in rows[i+1:]:
            if other["status"]=="review_required" and row["raster"]["rgbaSha256"]==other["raster"]["rgbaSha256"]:
                collisions.append([row["id"],other["id"]])
    styles=[row["style"] for row in result if row["style"] is not None]
    review={"contract":RESULT,"pilotResultSha256":expected,"conditionSetSha256":report["conditionSetSha256"],
            "models":job["models"],"caseCount":len(rows),"rasterEvaluated":valid,
            "styleEvaluated":len(styles),"materialMatches":sum(s["materialMatches"] for s in styles),
            "materialDecisions":sum(s["materialCount"] for s in styles),
            "equipmentMatches":sum(s["equipmentMatches"] for s in styles),
            "flagCounts":dict(sorted(Counter(f for row in result for f in row["flags"]).items())),
            "exactRgbaCollisions":collisions,"cases":result,"status":"review_required" if valid else "no_valid_candidates",
            "targetUsed":False,"independentTestEvaluated":False,"qualityImprovementProven":False,
            "artApproved":False,"trainingEligible":False,"runtimePromotion":False}
    return {**review,"resultSha256":sem.digest(review)}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pilot-dir",type=Path,required=True)
    p.add_argument("--pilot-sha",required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    try:
        root=a.pilot_dir.resolve(strict=True)
        def load(name):
            path=(root/name).resolve(strict=True)
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError("Evidence outside pilot directory")
            return native.read(path,bridge.MAX_PNG if name.endswith(".png") else bridge.MAX_JSON)
        report=run(bridge.strict_json(load("pilot-job.json")),bridge.strict_json(load("pilot.json")),a.pilot_sha,load)
        parts.write_json(a.output,report)
        print(json.dumps({k:report[k] for k in ("status","caseCount","rasterEvaluated","flagCounts","resultSha256")}))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        p.exit(2,"Visual review failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
