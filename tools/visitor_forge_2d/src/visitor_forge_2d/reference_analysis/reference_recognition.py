"""Deterministic 2D visual descriptors and review-only exemplar recognition.

Shape vectors are not lexical embeddings, anatomical labels or art approval.
No inference from sheet filenames, no GPU or external service is required.
"""
import argparse
from collections import Counter
from dataclasses import dataclass
from functools import lru_cache
import hashlib
import json
import math
from pathlib import Path
import re

from . import reference_shape as shape
from . import reference_regions as regions
from . import reference_detail as detail
from . import semantic_knowledge as semantic
from . import knowledge_services as svc
from . import reference_knowledge as knowledge

MODEL = "a7-shape-grid-v1"
DIM = 36
SIZE = shape.SIZE
CONTRACT = "A7_VISUAL_RECOGNITION_V1"
EXEMPLARS = "A7_REVIEWED_SHAPE_EXEMPLARS_V1"
LABEL = re.compile(r"[a-z][a-z0-9_-]{0,79}")
# Gate is a conservative initial policy, not calibrated probability.
MIN_SIMILARITY = .92
MIN_MARGIN = .035


def descriptor(signature):
    points = shape.decode(signature)
    if not points:
        return None
    x0 = min(x for x,y in points)
    y0 = min(y for x,y in points)
    w = max(x for x,y in points)-x0+1
    h = max(y for x,y in points)-y0+1
    # Preserve aspect ratio, center the bounding rectangle in a 24x24 grid.
    scale = min(SIZE/w,SIZE/h)
    # Area coverage of each normalized cell, not nearest-neighbor duplication.
    grid = [0.0]*(SIZE*SIZE)
    ox,oy = (SIZE-w*scale)/2,(SIZE-h*scale)/2
    for x,y in points:
        a,b = ox+(x-x0)*scale,oy+(y-y0)*scale
        c,d = a+scale,b+scale
        for j in range(max(0,math.floor(b)),min(SIZE,math.ceil(d))):
            for i in range(max(0,math.floor(a)),min(SIZE,math.ceil(c))):
                grid[j*SIZE+i] += max(0,min(c,i+1)-max(a,i))*max(0,min(d,j+1)-max(b,j))
    tiles = [sum(grid[y*SIZE+x] for y in range(by*6,by*6+6)
                 for x in range(bx*6,bx*6+6))/36
             for by in range(4) for bx in range(4)]
    rows = [sum(grid[y*SIZE+x] for y in range(i*3,i*3+3) for x in range(SIZE))/72 for i in range(8)]
    cols = [sum(grid[y*SIZE+x] for x in range(i*3,i*3+3) for y in range(SIZE))/72 for i in range(8)]
    groups = list(regions.components(points))
    boundary = sum(any((x+dx,y+dy) not in points for dx,dy in regions.CARDINAL) for x,y in points)
    fill = len(points)/(w*h)
    # All features are unit-bounded and nonnegative; normalize for cosine.
    raw = tiles + rows + cols + [w/max(w,h),h/max(w,h),fill,len(max(groups,key=len))/len(points)]
    norm = math.sqrt(sum(v*v for v in raw))
    vector = [round(v/norm,10) for v in raw]
    return {"vector":vector, "features":{
        "bounds":[x0,y0,x0+w,y0+h],
        "occupiedCells":len(points),"aspectRatio":round(w/h,6),
        "boxFill":round(fill,6),"connectedComponents":len(groups),
        "boundaryFraction":round(boundary/len(points),6),
        "horizontalSymmetry":round(sum((2*x0+w-1-x,y) in points for x,y in points)/len(points),6),
        "largestComponentFraction":round(len(max(groups,key=len))/len(points),6)}}


def cosine(a,b):
    if len(a)!=DIM or len(b)!=DIM:
        raise ValueError("Incompatible shape vectors")
    return max(0.0,min(1.0,sum(x*y for x,y in zip(a,b,strict=True)) /
                       math.sqrt(sum(x*x for x in a)*sum(y*y for y in b))))


def analyze(report):
    if report.get("contract") not in ("A7_REFERENCE_REPORT_V1","A7_REFERENCE_SUMMARY_V1"):
        raise ValueError("Unsupported report")
    sha=report["sourceSha256"]
    if not semantic.SHA.fullmatch(sha):
        raise ValueError("Invalid source identity")
    frames=report["frames"]
    ids=detail.keys(frames)
    result=[]
    for f,(action,index) in zip(frames,ids,strict=True):
        signature=f["mask24Hex"]
        measured=descriptor(signature)
        result.append({"action":action,"index":index,
                       "maskSha256":hashlib.sha256(bytes.fromhex(signature)).hexdigest(),
                       "status":"measured" if measured else "empty",
                       "descriptor":measured})
    return {"contract":CONTRACT,"sourceSha256":sha,"model":MODEL,"dimensions":DIM,
            "frames":result,"semanticPartsInferred":False,"artApproved":False}


@dataclass(frozen=True)
class Example:
    source: str
    family: str
    label: str
    signature: str
    split: str


def examples(manifest, reports):
    """Explicit human-reviewed whole-mask labels tied to an actual source frame.

    Family must identify related characters/variants; variants may not straddle
    train and validation. No inferred labels or claims of semantic segmentation.
    """
    if manifest.get("contract")!=EXEMPLARS or manifest.get("reviewed") is not True:
        raise ValueError("Explicit reviewed exemplars required")
    rows=manifest["examples"]
    if not isinstance(rows,list) or not 1<=len(rows)<=4096:
        raise ValueError("Invalid exemplar count")
    by_source={}
    for report in reports:
        measured=analyze(report)
        sha=measured["sourceSha256"]
        if sha in by_source:
            raise ValueError("Duplicate source report")
        by_source[sha]={(f["action"],f["index"]):f["mask24Hex"] for f in report["frames"]}
    seen=set()
    splits={}
    source_families={}
    result=[]
    for row in rows:
        sha,action,index,family,label,split=(row[k] for k in
            ("sourceSha256","action","index","family","label","split"))
        if not LABEL.fullmatch(family) or not LABEL.fullmatch(label) or split not in ("train","validation"):
            raise ValueError("Invalid exemplar label/family/split")
        if type(index) is not int or (sha,action,index) in seen:
            raise ValueError("Duplicate or invalid frame")
        seen.add((sha,action,index))
        if splits.setdefault(family,split)!=split or source_families.setdefault(sha,family)!=family:
            raise ValueError("Source/family leakage")
        signature=by_source[sha][action,index]
        if row["maskSha256"]!=hashlib.sha256(bytes.fromhex(signature)).hexdigest():
            raise ValueError("Reviewed mask hash mismatch")
        if descriptor(signature) is None:
            raise ValueError("Empty exemplar")
        result.append(Example(sha,family,label,signature,split))
    # Reject exact duplicates across split even when sources have different IDs.
    train={x.signature for x in result if x.split=="train"}
    hold={x.signature for x in result if x.split=="validation"}
    if train & hold:
        raise ValueError("Exact mask leakage across split")
    return result


@lru_cache(maxsize=8192)
def _vector(signature):
    measured=descriptor(signature)
    return tuple(measured['vector']) if measured is not None else None


def _rank(signature, training, excluded_source=None, excluded_family=None):
    query=_vector(signature)
    if query is None:
        return []
    scores={}
    for item in training:
        if item.split!="train" or item.source==excluded_source or item.family==excluded_family:
            continue
        vector=_vector(item.signature)
        if vector is None:
            continue
        score=cosine(query,vector)
        # Rank per label rather than rewarding labels with many similar frames.
        best=scores.get(item.label)
        evidence=(score,item.source,item.family)
        if best is None or evidence>best:
            scores[item.label]=evidence
    return sorted(({"label":label,"similarity":score,"sourceSha256":source,"family":family}
                   for label,(score,source,family) in scores.items()),
                  key=lambda x:(-x["similarity"],x["label"]))


def predict(signature,training,enabled,excluded_source=None,excluded_family=None):
    ranked=_rank(signature,training,excluded_source,excluded_family)
    if len(ranked)<2:
        return {"status":"unknown","reason":"insufficient_competing_labels"}
    best,other=ranked[:2]
    margin=best["similarity"]-other["similarity"]
    evidence={"similarity":round(best["similarity"],6),"margin":round(margin,6),
              "nearestSourceSha256":best["sourceSha256"],"nearestFamily":best["family"]}
    if best["similarity"]<MIN_SIMILARITY or margin<MIN_MARGIN:
        return {"status":"unknown","reason":"weak_or_ambiguous_shape",**evidence}
    if best["label"] not in enabled:
        return {"status":"unknown","reason":"label_not_validated",**evidence}
    return {"status":"candidate","label":best["label"],**evidence}


def validate(training):
    """Hold out entire source families. Enable only labels with conservative evidence.

    Count wrong predictions against the predicted label as well as missed truth.
    Require at least two independent validation families per enabled label.
    """
    labels={x.label for x in training if x.split=="train"}
    rows=[x for x in training if x.split=="validation"]
    stats={label:Counter() for label in sorted(labels)}
    families={label:set() for label in labels}
    for row in rows:
        result=predict(row.signature,training,labels,row.source,row.family)
        if row.label in stats:
            stats[row.label]["tested"]+=1
            families[row.label].add(row.family)
        if result["status"]=="candidate":
            predicted=result["label"]
            stats[predicted]["predicted"]+=1
            if predicted==row.label:
                stats[predicted]["correct"]+=1
    enabled=[]
    for label,count in stats.items():
        if (len(families[label])>=2 and count["tested"]>=2
                and count["correct"]==count["predicted"]
                and count["correct"]*4>=count["tested"]*3):
            enabled.append(label)
    return {"model":MODEL,"enabledLabels":enabled,
            "validation":{label:{**dict(count),"families":len(families[label])}
                          for label,count in stats.items()},
            "thresholds":{"similarity":MIN_SIMILARITY,"margin":MIN_MARGIN},
            "artApproved":False}


def index_vectors(conn, report, revision=1):
    """Attach visual descriptors to existing geometry evidence only.

    Existing candidate/approved status is not changed. Search in
    reference_knowledge continues to return approved rows only.
    """
    analysis=analyze(report)
    sha=analysis["sourceSha256"]
    count=0
    for frame,measured in zip(report["frames"],analysis["frames"],strict=True):
        if measured["descriptor"] is None:
            continue
        region=f'{frame["action"]}:{frame["index"]}'
        with conn.cursor() as cur:
            cur.execute("""SELECT geometry->>'mask24Hex' FROM a7_knowledge.evidence
                           WHERE source_sha256=%s AND region_id=%s AND revision=%s""",
                        (sha,region,revision))
            if cur.fetchone()!=(frame["mask24Hex"],):
                raise ValueError("Import matching geometry before indexing")
        knowledge.put_embedding(conn,sha,region,revision,MODEL,measured["descriptor"]["vector"])
        count+=1
    return count


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    inspect=sub.add_parser("inspect")
    inspect.add_argument("report",type=Path)
    index=sub.add_parser("index")
    index.add_argument("report",type=Path)
    index.add_argument("--revision",type=int,default=1)
    recognize=sub.add_parser("recognize")
    recognize.add_argument("report",type=Path)
    recognize.add_argument("--exemplars",required=True,type=Path)
    recognize.add_argument("--training-reports",required=True,type=Path,nargs="+")
    args=parser.parse_args()
    read=lambda path:json.loads(svc.read_file(path))
    try:
        report=read(args.report)
        if args.command=="inspect":
            result=analyze(report)
        elif args.command=="index":
            if args.revision<1:
                raise ValueError("Invalid geometry revision")
            with svc.database() as conn:
                count=index_vectors(conn,report,args.revision)
            result={"indexed":count,"model":MODEL,"dimensions":DIM,"artApproved":False}
        else:
            training=examples(read(args.exemplars),[read(p) for p in args.training_reports])
            calibration=validate(training)
            result=analyze(report)
            sha=result["sourceSha256"]
            # Never match the query against its own source or known family.
            known={x.family for x in training if x.source==sha}
            family=next(iter(known),None)
            for frame,out in zip(report["frames"],result["frames"],strict=True):
                out["recognition"]=predict(frame["mask24Hex"],training,
                    set(calibration["enabledLabels"]),sha,family)
            result["calibration"]=calibration
            result["recognitionScope"]="whole-mask-candidates"
        print(json.dumps(result,ensure_ascii=False,allow_nan=False))
        return 0
    except Exception as exc:
        parser.exit(2,"A7 visual recognition failed ("+type(exc).__name__+"); verify report, labels or DB configuration.\n")


if __name__=="__main__":
    raise SystemExit(main())
