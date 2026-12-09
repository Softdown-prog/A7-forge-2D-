"""Compose new procedural 2D recipes using explicitly linked reviewed part evidence."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from . import knowledge_composition as comp
from . import knowledge_component_review as review
from . import source_semantic_parts as parts
from . import visual_observation_v2 as pilot
from . import reference_shape as shape
from . import reference_recognition as rec
from . import semantic_knowledge as sem
from . import native_visual_review as native

MANIFEST = "A7_SEMANTIC_COMPOSITION_V1"
RESULT = "A7_SEMANTIC_COMPOSITION_RESULT_V1"
MAX_COMPONENTS = 32
MIN_COSINE = .90
MIN_IOU = .65
MIN_MARGIN = .035


def compare(a,b):
    pa,pb=shape.decode(a),shape.decode(b)
    if not pa or not pb:
        raise ValueError("Empty component signature")
    va,vb=rec.descriptor(a)["vector"],rec.descriptor(b)["vector"]
    return {"cosine":rec.cosine(va,vb),"gridIoU":len(pa&pb)/len(pa|pb)}


def compatible(score):
    return score["cosine"]>=MIN_COSINE and score["gridIoU"]>=MIN_IOU


def catalog(entries,load,by_review,project):
    if not isinstance(entries,list) or not 1<=len(entries)<=MAX_COMPONENTS:
        raise ValueError("Expected 1..32 reviewed components")
    result=[]
    seen=set()
    for entry in entries:
        comp.fields(entry,{"form","source","partReviewSha256","acceptedComponentReceiptSha256"})
        row=by_review.get(entry["partReviewSha256"])
        if row is None or row["split"]!="train":
            raise ValueError("Component requires training-split semantic review")
        part=row["review"]
        form,raw=load(entry)
        if (form["projectId"]!=project or form["sourceSha256"]!=part["sourceSha256"]
                or form["sourceBox"]!=part["box"] or form["sourceSize"]!=part["sourceSize"]
                or form["category"]!=part["category"] or form["geometry"]["role"]!=part["role"]):
            raise ValueError("Authored geometry not linked to exact source part")
        # Recompute actual source, review receipt and candidate raster.
        payload,receipt,_,crop,image=review.prepare(form,raw)
        if (sem.digest(receipt)!=entry["acceptedComponentReceiptSha256"]
                or sha256(crop.tobytes()).hexdigest()!=part["cropRgbaSha256"]):
            raise ValueError("Component review or crop identity mismatch")
        approved=review.review(form,raw,entry["acceptedComponentReceiptSha256"])
        revision=sem.record(approved)["revision"]
        key=(approved["knowledgeId"],revision)
        if key in seen:
            raise ValueError("Duplicate component revision")
        seen.add(key)
        mask=image.getchannel("A").point(lambda v:255 if v>=128 else 0)
        signature=pilot.signature(mask)
        if not signature or not rec.descriptor(signature):
            raise ValueError("Component has no silhouette")
        quality=compare(signature,part["mask24Hex"])
        result.append({"record":approved,"revision":revision,"signature":signature,
                       "partReviewSha256":entry["partReviewSha256"],
                       "componentReceiptSha256":entry["acceptedComponentReceiptSha256"],
                       "sourceFit":quality,"eligible":compatible(quality)})
    return result


def build_with_context(manifest,corpus,load):
    comp.fields(manifest,{"contract","corpusSha256","request","components"})
    if manifest["contract"]!=MANIFEST:
        raise ValueError("Unsupported semantic composition manifest")
    rows=parts.validate(corpus,manifest["corpusSha256"])
    by_review={r["reviewSha256"]:r for r in rows}
    request=deepcopy(manifest["request"])
    slots=request.get("slots")
    if not isinstance(slots,list) or not 1<=len(slots)<=24:
        raise ValueError("Invalid composition slots")
    targets=[]
    for slot in slots:
        key=slot.pop("targetReviewSha256",None)
        if key not in by_review:
            raise ValueError("Unknown target part review")
        target=by_review[key]
        part=target["review"]
        if part["role"]!=slot["role"] or part["category"]!=slot["category"]:
            raise ValueError("Target semantic role mismatch")
        targets.append((key,target))
    comp.validate_request(request)
    if request["projectId"]!=corpus["projectId"]:
        raise ValueError("Cross-project composition")
    library=catalog(manifest["components"],load,by_review,request["projectId"])
    choices=[]
    selected={}
    for slot,(key,target) in zip(request["slots"],targets,strict=True):
        candidates=[]
        for item in library:
            record=item["record"]
            if not item["eligible"] or record["category"]!=slot["category"] or record["geometry"]["role"]!=slot["role"]:
                continue
            if "knowledgeId" in slot and (record["knowledgeId"]!=slot["knowledgeId"] or item["revision"]!=slot["revision"]):
                continue
            if {l["paletteSlot"] for l in record["geometry"]["layers"]}-request["palette"].keys():
                continue
            score=compare(item["signature"],target["review"]["mask24Hex"])
            if compatible(score):
                # Rank by equal-weight silhouette and descriptor similarity.
                rank=(score["cosine"]+score["gridIoU"])/2
                candidates.append((rank,record["knowledgeId"],item["revision"],item,score))
        candidates.sort(key=lambda x:(-x[0],x[1],x[2]))
        choice={"slot":slot["id"],"targetReviewSha256":key,"targetSplit":target["split"]}
        if not candidates:
            choice.update(status="blocked",reason="no_shape_compatible_reviewed_component")
        elif len(candidates)>1 and candidates[0][0]-candidates[1][0]<MIN_MARGIN:
            choice.update(status="blocked",reason="ambiguous_shape_candidates",
                          alternatives=[{"knowledgeId":x[1],"revision":x[2],"score":x[4]} for x in candidates[:5]])
        else:
            rank,ident,revision,item,score=candidates[0]
            slot.update(knowledgeId=ident,revision=revision)
            selected[slot["id"]]={**item["record"],"revision":revision,"score":1.0}
            choice.update(status="selected",knowledgeId=ident,revision=revision,
                          componentReceiptSha256=item["componentReceiptSha256"],
                          trainingPartReviewSha256=item["partReviewSha256"],
                          sourceFit=item["sourceFit"],targetFit=score)
        choices.append(choice)
    # No partial recipe for a blocked request.
    ready=all(c["status"]=="selected" for c in choices)
    composition=comp.plan(request,lambda slot:[selected[slot["id"]]]) if ready else None
    ready=ready and composition["status"]=="ready"
    result={"contract":RESULT,"manifestSha256":sem.digest(manifest),"corpusSha256":manifest["corpusSha256"],
            "status":"ready" if ready else "blocked","selections":choices,
            "library":[{"knowledgeId":x["record"]["knowledgeId"],"revision":x["revision"],
                        "sourceFit":x["sourceFit"],"eligible":x["eligible"]} for x in library],
            "composition":composition if ready else None,
            "artApproved":False,"runtimePromotion":False,"sourcePixelsCopied":False}
    return {**result,"planSha256":sem.digest(result)},request,selected


def build(manifest,corpus,load):
    return build_with_context(manifest,corpus,load)[0]


def render(result):
    if (result.get("contract")!=RESULT or result.get("status")!="ready"
            or result.get("planSha256")!=sem.digest({k:v for k,v in result.items() if k!="planSha256"})):
        raise ValueError("Ready intact semantic plan required")
    image,meta=comp.render(result["composition"])
    return image,{**meta,"semanticPlanSha256":result["planSha256"],
                  "candidateRgbaSha256":sha256(image.tobytes()).hexdigest(),
                  "sourcePixelsCopied":False,"artApproved":False,"runtimePromotion":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command",choices=("plan","render"))
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--corpus",type=Path,required=True)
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
        result=build(parts.read_json(args.manifest),parts.read_json(args.corpus),load)
        args.output.mkdir(parents=True,exist_ok=False)
        parts.write_json(args.output/"plan.json",result)
        if args.command=="render" and result["status"]=="ready":
            image,meta=render(result)
            image.save(args.output/"candidate.png")
            parts.write_json(args.output/"recipe.json",result["composition"]["recipe"])
            parts.write_json(args.output/"receipt.json",meta)
        print(json.dumps({"status":result["status"],"planSha256":result["planSha256"]}))
        return 0 if result["status"]=="ready" else 2
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Semantic composition failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
