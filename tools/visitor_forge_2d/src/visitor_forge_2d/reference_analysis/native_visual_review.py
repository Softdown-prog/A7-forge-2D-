"""Explicit native-mask review and family-separated offline corpus."""
import argparse
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

from PIL import Image, ImageChops, ImageFilter
from . import visual_observation_v2 as pilot
from . import reference_recognition as rec
from . import semantic_knowledge as sem

REVIEW = "A7_NATIVE_MASK_REVIEW_V1"
MANIFEST = "A7_NATIVE_REVIEW_MANIFEST_V1"
CORPUS = "A7_NATIVE_REVIEWED_CORPUS_V1"
SPLITS = ("train", "validation", "test")
MIN_IOU = .90
MIN_BOUNDARY_F1 = .90


def binary(raw, size):
    if not 0<len(raw)<=pilot.MAX_BYTES:
        raise ValueError("Invalid annotation byte budget")
    with Image.open(BytesIO(raw), formats=["PNG"]) as source:
        if source.size!=tuple(size) or source.mode!="L" or getattr(source,"n_frames",1)!=1:
            raise ValueError("Expected native-size grayscale PNG")
        mask=source.copy()
    hist=mask.histogram()
    if sum(hist[1:255]) or not hist[255]:
        raise ValueError("Expected nonempty binary mask")
    return mask


def count(mask):
    return mask.histogram()[255]


def boundary(mask):
    # Zero padding preserves edges touching the crop boundary.
    padded=Image.new("L",(mask.width+2,mask.height+2))
    padded.paste(mask,(1,1))
    eroded=padded.filter(ImageFilter.MinFilter(3)).crop((1,1,mask.width+1,mask.height+1))
    return ImageChops.subtract(mask,eroded)


def metrics(candidate, target):
    intersection=count(ImageChops.darker(candidate,target))
    union=count(ImageChops.lighter(candidate,target))
    a,b=boundary(candidate),boundary(target)
    # Two-native-pixel tolerance; not a rescaled or smoothed mask.
    precision=count(ImageChops.darker(a,b.filter(ImageFilter.MaxFilter(5))))/count(a)
    recall=count(ImageChops.darker(b,a.filter(ImageFilter.MaxFilter(5))))/count(b)
    holes_a=pilot.enclosed_candidates(candidate)
    holes_b=pilot.enclosed_candidates(target)
    return {"iou":intersection/union,
            "boundaryF1":2*precision*recall/(precision+recall) if precision+recall else 0.,
            "falseForegroundPixels":count(ImageChops.subtract(candidate,target)),
            "missingForegroundPixels":count(ImageChops.subtract(target,candidate)),
            "enclosedDifferencePixels":count(ImageChops.difference(holes_a,holes_b))}


def prepare(raw, layout, region, annotation=None):
    report,assets=pilot.inspect(raw,layout)
    if type(region) is not int or not 0<=region<len(report["regions"]):
        raise ValueError("Unknown candidate region")
    row=report["regions"][region]
    if row["state"]!="candidate" or not row["descriptor"]:
        raise ValueError("Region has no candidate descriptor")
    candidate_raw=assets[f"mask-{region}.png"]
    candidate=binary(candidate_raw,row["size"])
    if annotation is None:
        if row["background"]!="alpha-threshold":
            raise ValueError("Opaque candidate needs manually annotated reference mask")
        # Recompute the source alpha independently; do not trust report metadata.
        with Image.open(BytesIO(raw)) as source:
            target=source.convert("RGBA").crop(tuple(row["box"])).getchannel("A").point(
                lambda v:255 if v>=128 else 0)
        annotation_hash=None
    else:
        target=binary(annotation,row["size"])
        annotation_hash=sha256(annotation).hexdigest()
    measured=metrics(candidate,target)
    # Alpha is an exact reference for its chosen threshold. Annotated masks
    # have experimental overlap/contour gates plus exact enclosed-pixel check.
    passed=(measured["iou"]==1.0 if annotation is None else
            measured["iou"]>=MIN_IOU and measured["boundaryF1"]>=MIN_BOUNDARY_F1
            and measured["enclosedDifferencePixels"]==0)
    receipt={"contract":REVIEW,"sourceSha256":report["sourceSha256"],
             "extractorVersion":pilot.VERSION,"descriptorOrigin":report["descriptorOrigin"],
             "reportSha256":sem.digest(report),"region":region,"box":row["box"],
             "maskSha256":sha256(candidate_raw).hexdigest(),"annotationSha256":annotation_hash,
             "metrics":measured,"passedMetrics":passed,"artApproved":False}
    return receipt,row["descriptor"]


def build(manifest, load):
    if not isinstance(manifest,dict) or set(manifest)!={"contract","examples"} or manifest["contract"]!=MANIFEST:
        raise ValueError("Unsupported review manifest")
    rows=manifest["examples"]
    if not isinstance(rows,list) or not 15<=len(rows)<=512:
        raise ValueError("Expected 15..512 reviewed sources")
    seen,vector_splits,families=set(),{},{}
    output=[]
    for row in rows:
        required={"source","layout","region","annotation","family","split","acceptedReceiptSha256"}
        if not isinstance(row,dict) or set(row)!=required:
            raise ValueError("Invalid review row")
        family,split=row["family"],row["split"]
        if not isinstance(family,str) or not re.fullmatch("[a-z][a-z0-9_-]{0,79}",family) or split not in SPLITS:
            raise ValueError("Explicit family and split required")
        if families.setdefault(family,split)!=split:
            raise ValueError("Family crosses splits")
        raw,layout,annotation=load(row)
        receipt,vector=prepare(raw,layout,row["region"],annotation)
        if not receipt["passedMetrics"] or sem.digest(receipt)!=row["acceptedReceiptSha256"]:
            raise ValueError("Candidate needs exact accepted receipt and passing metrics")
        source=receipt["sourceSha256"]
        if source in seen:
            raise ValueError("Duplicate source: select one representative region per sheet")
        seen.add(source)
        vector_hash=sem.digest(vector)
        if vector_hash in vector_splits:
            raise ValueError("Duplicate descriptor; curate distinct sources")
        vector_splits[vector_hash]=split
        output.append({"sourceSha256":source,"family":family,"split":split,
                       "reviewSha256":sem.digest(receipt),"review":receipt,"vector":vector})
    output.sort(key=lambda x:(x["split"],x["family"],x["sourceSha256"]))
    counts={s:sum(r["split"]==s for r in output) for s in SPLITS}
    if counts["train"]<9 or counts["validation"]<3 or counts["test"]<3:
        raise ValueError("Need at least 9 train, 3 validation, 3 test sources")
    payload={"contract":CORPUS,"extractorVersion":pilot.VERSION,
             "descriptorModel":rec.MODEL,"descriptorOrigin":"native-mask-centered-grid-v2",
             "examples":output,"counts":counts,"familyCount":len(families),
             "reviewedForOfflineExperiment":True,"runtimePromotion":False,"artApproved":False}
    return {**payload,"corpusSha256":sem.digest(payload)}


def read(path,limit):
    with Path(path).open("rb") as stream:
        raw=stream.read(limit+1)
    if not 0<len(raw)<=limit:
        raise ValueError("Input exceeds budget")
    return raw


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    review=sub.add_parser("review")
    review.add_argument("source",type=Path)
    review.add_argument("--layout",type=Path)
    review.add_argument("--region",type=int,required=True)
    review.add_argument("--annotation",type=Path)
    review.add_argument("--output",type=Path,required=True)
    corpus=sub.add_parser("corpus")
    corpus.add_argument("manifest",type=Path)
    corpus.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    try:
        if args.command=="review":
            receipt,_=prepare(read(args.source,pilot.MAX_BYTES),
                              json.loads(read(args.layout,65536)) if args.layout else None,
                              args.region,read(args.annotation,pilot.MAX_BYTES) if args.annotation else None)
            result={"receipt":receipt,"receiptSha256":sem.digest(receipt)}
        else:
            root=args.manifest.resolve().parent
            def local(value,limit):
                if not isinstance(value,str) or not value or Path(value).is_absolute():
                    raise ValueError("Expected relative input path")
                path=(root/value).resolve()
                if not path.is_relative_to(root):
                    raise ValueError("Input outside manifest directory")
                return read(path,limit)
            def load(row):
                return (local(row["source"],pilot.MAX_BYTES),
                        json.loads(local(row["layout"],65536)) if row["layout"] is not None else None,
                        local(row["annotation"],pilot.MAX_BYTES) if row["annotation"] is not None else None)
            result=build(json.loads(read(args.manifest,1024**2)),load)
        with args.output.open("x",encoding="utf-8") as stream:
            json.dump(result,stream,sort_keys=True,indent=2,allow_nan=False)
            stream.write("\n")
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Native review failed: "+str(exc)+"\n")


if __name__=="__main__":
    main()
