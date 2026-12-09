"""Reviewed original-raster part annotations and conservative CPU recognition."""
import argparse
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import re

from PIL import Image, ImageChops
from . import native_visual_review as native
from . import visual_observation_v2 as pilot
from . import reference_recognition as rec
from . import semantic_knowledge as sem

FORM = "A7_SOURCE_PART_FORM_V1"
RECEIPT = "A7_SOURCE_PART_RECEIPT_V1"
MANIFEST = "A7_SOURCE_PART_MANIFEST_V1"
CORPUS = "A7_SOURCE_PART_CORPUS_V1"
ORIGIN = "reviewed-original-part-mask-v1"
SPLITS = ("train","validation","test")
MAX_SAMPLES = 512


def identifier(value):
    if not isinstance(value,str) or not re.fullmatch("[a-z][a-z0-9_-]{0,79}",value):
        raise ValueError("Expected explicit identifier")
    return value


def prepare(form, raw, annotation):
    """Measure an authored semantic mask, never infer ownership from source alpha."""
    required={"contract","projectId","sourceSha256","sourceSize","box","partId","category","role"}
    if not isinstance(form,dict) or set(form)!=required or form["contract"]!=FORM:
        raise ValueError("Invalid part annotation form")
    for key in ("projectId","partId","role"):
        identifier(form[key])
    if form["category"] not in sem.CATEGORIES:
        raise ValueError("Unknown category")
    if not 0<len(raw)<=pilot.MAX_BYTES or sha256(raw).hexdigest()!=form["sourceSha256"]:
        raise ValueError("Source identity mismatch")
    with Image.open(BytesIO(raw),formats=sorted(pilot.v1.FORMATS)) as probe:
        w,h=probe.size
        if w*h>pilot.MAX_SHEET_PIXELS or max(w,h)>pilot.MAX_SIDE:
            raise ValueError("Source pixel budget")
        if getattr(probe,"n_frames",1)!=1 or [w,h]!=form["sourceSize"]:
            raise ValueError("Source size or frame mismatch")
        probe.verify()
    box=form["box"]
    if (not isinstance(box,list) or len(box)!=4 or any(type(v) is not int for v in box)
            or not 0<=box[0]<box[2]<=w or not 0<=box[1]<box[3]<=h):
        raise ValueError("Invalid native part box")
    size=[box[2]-box[0],box[3]-box[1]]
    if size[0]*size[1]>pilot.MAX_CELL_PIXELS:
        raise ValueError("Part pixel budget")
    mask=native.binary(annotation,size)
    with Image.open(BytesIO(raw),formats=sorted(pilot.v1.FORMATS)) as source:
        crop=source.convert("RGBA").crop(tuple(box))
    alpha=crop.getchannel("A").point(lambda v:255 if v>=128 else 0)
    if ImageChops.subtract(mask,alpha).getbbox():
        raise ValueError("Part mask includes transparent source pixels")
    signature=pilot.signature(mask)
    descriptor=rec.descriptor(signature) if signature else None
    if not descriptor:
        raise ValueError("Part lost at descriptor resolution")
    receipt={"contract":RECEIPT,"formSha256":sem.digest(form),"sourceSha256":form["sourceSha256"],
             "annotationSha256":sha256(annotation).hexdigest(),"cropRgbaSha256":sha256(crop.tobytes()).hexdigest(),
             "projectId":form["projectId"],"partId":form["partId"],"category":form["category"],
             "role":form["role"],"box":box,"sourceSize":[w,h],"occupiedPixels":native.count(mask),
             "mask24Hex":signature,"vector":descriptor["vector"],"descriptorModel":rec.MODEL,
             "featureOrigin":ORIGIN,"sourceSegmentationInferred":False,"artApproved":False}
    # Preview is an overlay, not an edited source or a generated training mask.
    overlay=Image.composite(Image.new("RGBA",crop.size,(255,75,30,125)),
                            Image.new("RGBA",crop.size),mask)
    return receipt,Image.alpha_composite(crop,overlay)


def build(manifest,load):
    if (not isinstance(manifest,dict) or set(manifest)!={"contract","projectId","examples"}
            or manifest["contract"]!=MANIFEST):
        raise ValueError("Invalid source part manifest")
    project=identifier(manifest["projectId"])
    rows=manifest["examples"]
    if not isinstance(rows,list) or not 1<=len(rows)<=MAX_SAMPLES:
        raise ValueError("Expected 1..512 part annotations")
    families,sources,parts,masks,vectors={},{},set(),set(),set()
    output=[]
    for row in rows:
        if not isinstance(row,dict) or set(row)!={"family","split","form","source","annotation","acceptedReceiptSha256"}:
            raise ValueError("Invalid manifest row")
        family,split=identifier(row["family"]),row["split"]
        if split not in SPLITS or families.setdefault(family,split)!=split:
            raise ValueError("Family crosses splits or invalid split")
        form,raw,annotation=load(row)
        receipt,_=prepare(form,raw,annotation)
        identity=sem.digest(receipt)
        if receipt["projectId"]!=project or identity!=row["acceptedReceiptSha256"]:
            raise ValueError("Exact project and accepted receipt required")
        source=receipt["sourceSha256"]
        if sources.setdefault(source,(family,split))!=(family,split):
            raise ValueError("Source crosses families or splits")
        part=(source,receipt["partId"])
        # A second name must not relabel the same crop/mask.
        mask=(source,tuple(receipt["box"]),receipt["annotationSha256"])
        vector=tuple(receipt["vector"])
        if part in parts or mask in masks or vector in vectors:
            raise ValueError("Duplicate part, annotation or descriptor")
        parts.add(part)
        masks.add(mask)
        vectors.add(vector)
        output.append({"family":family,"split":split,"reviewSha256":identity,"review":receipt})
    output.sort(key=lambda x:(x["split"],x["family"],x["review"]["sourceSha256"],x["review"]["partId"]))
    data={"contract":CORPUS,"projectId":project,"descriptorModel":rec.MODEL,"featureOrigin":ORIGIN,
          "examples":output,"artApproved":False,"runtimePromotion":False}
    return {**data,"corpusSha256":sem.digest(data)}


def validate(data, expected):
    if (not isinstance(data,dict) or data.get("contract")!=CORPUS or data.get("featureOrigin")!=ORIGIN
            or data.get("descriptorModel")!=rec.MODEL or data.get("artApproved") is not False
            or data.get("runtimePromotion") is not False or data.get("corpusSha256")!=expected
            or sem.digest({k:v for k,v in data.items() if k!="corpusSha256"})!=expected):
        raise ValueError("Corpus identity mismatch")
    rows=data["examples"]
    if not isinstance(rows,list) or not 1<=len(rows)<=MAX_SAMPLES:
        raise ValueError("Invalid corpus size")
    project=identifier(data["projectId"])
    families,sources,parts,vectors={},{},set(),set()
    for row in rows:
        r=row["review"]
        family,split=identifier(row["family"]),row["split"]
        if split not in SPLITS or families.setdefault(family,split)!=split:
            raise ValueError("Family leakage")
        if (sem.digest(r)!=row["reviewSha256"] or r.get("contract")!=RECEIPT
                or r.get("projectId")!=project or r.get("featureOrigin")!=ORIGIN
                or r.get("descriptorModel")!=rec.MODEL or r.get("artApproved") is not False
                or r.get("sourceSegmentationInferred") is not False or r["category"] not in sem.CATEGORIES):
            raise ValueError("Review identity mismatch")
        for key in ("sourceSha256","annotationSha256","cropRgbaSha256","formSha256"):
            if not isinstance(r.get(key),str) or not sem.SHA.fullmatch(r[key]):
                raise ValueError("Invalid review hash")
        source=r["sourceSha256"]
        if sources.setdefault(source,(family,split))!=(family,split):
            raise ValueError("Source leakage")
        part=(source,identifier(r["partId"]))
        identifier(r["role"])
        measured=rec.descriptor(r["mask24Hex"])
        if not measured or r["vector"]!=measured["vector"]:
            raise ValueError("Descriptor does not match mask signature")
        vector=tuple(r["vector"])
        if part in parts or vector in vectors:
            raise ValueError("Duplicate part or descriptor")
        parts.add(part)
        vectors.add(vector)
    return rows


def label(row):
    r=row["review"]
    return r["category"]+"/"+r["role"]


def fit(rows):
    """Only training examples contribute to class prototypes."""
    train=[r for r in rows if r["split"]=="train"]
    groups={}
    for row in train:
        groups.setdefault(label(row),[]).append(row["review"]["vector"])
    prototypes={key:[sum(v[i] for v in values)/len(values) for i in range(rec.DIM)]
                for key,values in groups.items()}
    return groups,prototypes


def recognize(vector, fitted, method="prototype"):
    groups,prototypes=fitted
    if method=="prototype":
        scores={k:rec.cosine(vector,v) for k,v in prototypes.items()}
    elif method=="nearest":
        scores={k:max(rec.cosine(vector,v) for v in values) for k,values in groups.items()}
    else:
        raise ValueError("Invalid recognition method")
    ranked=sorted(scores.items(),key=lambda pair:(-pair[1],pair[0]))
    accepted=(len(ranked)>=2 and ranked[0][1]>=rec.MIN_SIMILARITY and
              ranked[0][1]-ranked[1][1]>=rec.MIN_MARGIN)
    return {"label":ranked[0][0] if accepted else None,
            "status":"candidate" if accepted else "abstained",
            "scores":[{"label":k,"cosine":v} for k,v in ranked[:3]],
            "artApproved":False,"runtimePromotion":False}


def benchmark(data, expected, split="validation"):
    if split not in ("validation","test"):
        raise ValueError("Expected held-out split")
    rows=validate(data,expected)
    fitted=fit(rows)
    hold=[r for r in rows if r["split"]==split]
    known=set(fitted[0])
    shared=known & {label(r) for r in hold}
    report={}
    for method in ("nearest","prototype"):
        counts=Counter()
        per_role={}
        for row in hold:
            actual=label(row)
            predicted=recognize(row["review"]["vector"],fitted,method)["label"]
            outcome=("abstained" if predicted is None else "correct" if predicted==actual else "wrong")
            counts[outcome]+=1
            tally=per_role.setdefault(actual,Counter())
            tally[outcome]+=1
        total=len(hold)
        decided=counts["correct"]+counts["wrong"]
        report[method]={"correct":counts["correct"],"wrong":counts["wrong"],"abstained":counts["abstained"],
                        "accuracyAll":counts["correct"]/total if total else None,
                        "coverage":decided/total if total else None,
                        "accuracyDecided":counts["correct"]/decided if decided else None,
                        "perRole":{k:dict(v) for k,v in sorted(per_role.items())}}
    return {"corpusSha256":expected,"split":split,"samples":len(hold),"sharedRoles":len(shared),
            "status":"measured" if len(shared)>=2 else "insufficient_role_coverage",
            "methods":report,"artApproved":False,"runtimePromotion":False}


def read_json(path):
    return json.loads(native.read(path,2*1024**2))


def write_json(path,value):
    with Path(path).open("x",encoding="utf-8") as stream:
        json.dump(value,stream,sort_keys=True,ensure_ascii=False,allow_nan=False,indent=2)
        stream.write("\n")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    review=sub.add_parser("review")
    for name in ("form","source","annotation","output"):
        review.add_argument("--"+name,type=Path,required=True)
    corpus=sub.add_parser("corpus")
    corpus.add_argument("manifest",type=Path)
    corpus.add_argument("--output",type=Path,required=True)
    for name in ("benchmark","predict"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--corpus",type=Path,required=True)
        cmd.add_argument("--corpus-sha",required=True)
        cmd.add_argument("--output",type=Path,required=True)
        if name=="benchmark":
            cmd.add_argument("--split",choices=("validation","test"),default="validation")
        else:
            cmd.add_argument("--mask",type=Path,required=True)
    args=parser.parse_args()
    try:
        if args.command=="review":
            receipt,preview=prepare(read_json(args.form),native.read(args.source,pilot.MAX_BYTES),
                                    native.read(args.annotation,pilot.MAX_BYTES))
            args.output.mkdir(parents=True,exist_ok=False)
            preview.save(args.output/"overlay.png")
            write_json(args.output/"receipt.json",{"receipt":receipt,"receiptSha256":sem.digest(receipt)})
            return
        if args.command=="corpus":
            root=args.manifest.resolve().parent
            def local(value):
                if not isinstance(value,str) or Path(value).is_absolute():
                    raise ValueError("Expected relative path")
                path=(root/value).resolve()
                if not path.is_relative_to(root):
                    raise ValueError("Path escapes manifest root")
                return path
            def load(row):
                return (read_json(local(row["form"])),native.read(local(row["source"]),pilot.MAX_BYTES),
                        native.read(local(row["annotation"]),pilot.MAX_BYTES))
            result=build(read_json(args.manifest),load)
        else:
            data=read_json(args.corpus)
            if args.command=="benchmark":
                result=benchmark(data,args.corpus_sha,args.split)
            else:
                rows=validate(data,args.corpus_sha)
                raw=native.read(args.mask,pilot.MAX_BYTES)
                with Image.open(BytesIO(raw),formats=["PNG"]) as probe:
                    size=probe.size
                    if size[0]*size[1]>pilot.MAX_CELL_PIXELS or max(size)>pilot.MAX_SIDE:
                        raise ValueError("Mask pixel budget")
                mask=native.binary(raw,size)
                sig=pilot.signature(mask)
                measured=rec.descriptor(sig) if sig else None
                if not measured:
                    raise ValueError("Empty descriptor")
                result={"corpusSha256":args.corpus_sha,**recognize(measured["vector"],fit(rows))}
        write_json(args.output,result)
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Source semantic parts failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    main()
