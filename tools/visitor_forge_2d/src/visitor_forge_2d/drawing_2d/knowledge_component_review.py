"""Source-bound 2D component candidates with explicit, hash-bound review."""
import argparse
from copy import deepcopy
import io
import json
from pathlib import Path

from PIL import Image

from . import knowledge_composition as comp
from . import knowledge_services as svc
from . import semantic_knowledge as sem
from .core.shape_recipe import render_shape_recipe

FORM = "A7_COMPONENT_REVIEW_FORM_V1"
RESULT = "A7_COMPONENT_REVIEW_RESULT_V1"
CANDIDATE_SCOPE = "candidate-2d-component"


def prepare(form, raw):
    """Validate authored geometry and source bytes; never infer or approve a part."""
    comp.fields(form, {"contract","projectId","knowledgeId","category","label","tags",
                       "sourceSha256","sourceSize","sourceRegion","sourceBox","geometry","palette"})
    if form["contract"] != FORM or svc.sha256(raw) != form["sourceSha256"]:
        raise ValueError("Source identity mismatch")
    comp.name(form["sourceRegion"])
    w,h = comp.dimensions(form["sourceSize"],4096)
    if w*h > 16_000_000:
        raise ValueError("Source pixel budget exceeded")
    bounds = form["sourceBox"]
    if (not isinstance(bounds,list) or len(bounds)!=4 or any(type(v) is not int for v in bounds)
            or not 0<=bounds[0]<bounds[2]<=w or not 0<=bounds[1]<bounds[3]<=h
            or max(bounds[2]-bounds[0],bounds[3]-bounds[1])>512):
        raise ValueError("Invalid explicit source crop")
    with Image.open(io.BytesIO(raw)) as source:
        if source.format not in ("PNG","JPEG","WEBP") or source.size!=(w,h) or getattr(source,"n_frames",1)!=1:
            raise ValueError("Expected matching single-frame reference")
        crop = source.crop(tuple(bounds)).convert("RGBA")
    payload = {k:deepcopy(form[k]) for k in ("projectId","knowledgeId","category","label","tags","sourceSha256","geometry")}
    payload.update(contract=sem.CONTRACT, reviewStatus="observed",
                   evidence={"reviewScope":CANDIDATE_SCOPE,"sourceRegion":form["sourceRegion"],
                             "sourceSize":[w,h],"sourceBox":bounds[:],
                             "geometryOrigin":"explicit-authored-2d-primitives",
                             "sourceCropRgbaSha256":svc.sha256(crop.tobytes()),
                             "sourceAlphaIsSegmentation":False,"artApproved":False})
    # Reuse exactly the composition validator; the temporary view is never persisted.
    prospective=deepcopy(payload)
    prospective["reviewStatus"]="reviewed"
    prospective["evidence"]["reviewScope"]=comp.SCOPE
    geometry=comp.component(prospective)
    cw,ch=geometry["canvas"]
    if sum(len(l["shapes"]) for l in geometry["layers"])>128:
        raise ValueError("Component primitive budget exceeded")
    request={"contract":comp.REQUEST,"id":"component-preview","projectId":form["projectId"],
             "canvas":[cw,ch],"anchor":[cw/2,ch],"palette":form["palette"],
             "slots":[{"id":"component","role":geometry["role"],"query":form["label"],
                       "category":form["category"],"box":[0,0,cw,ch]}]}
    comp.validate_request(request)
    layers,_=comp.transform(geometry,request["slots"][0],request["palette"])
    recipe={"contract":comp.RECIPE_CONTRACT,"id":"component-preview",
            "canvas":[cw,ch],"anchor":request["anchor"],"layers":layers}
    image,meta=render_shape_recipe(recipe)
    sem.record(payload)
    receipt={"contract":RESULT,"formSha256":sem.digest(form),"sourceSha256":form["sourceSha256"],
             "sourceRegion":form["sourceRegion"],"sourceBox":bounds[:],
             "candidateRevision":sem.record(payload)["revision"],
             "recipeSha256":sem.digest(recipe),"candidateRgbaSha256":svc.sha256(image.tobytes()),
             "sourceCropRgbaSha256":svc.sha256(crop.tobytes()),"candidateSize":[cw,ch],
             "candidateBounds":meta["bounds"],"reviewStatus":"observed",
             "artApproved":False,"runtimePromotion":False}
    return payload,receipt,recipe,crop,image


def review(form, raw, expected_hash):
    """Only accept the exact recomputed candidate after an operator's explicit decision."""
    payload,receipt,_,_,_=prepare(form,raw)
    if not isinstance(expected_hash,str) or sem.digest(receipt)!=expected_hash:
        raise ValueError("Review requires exact recomputed receipt hash")
    payload["reviewStatus"]="reviewed"
    payload["evidence"].update(reviewScope=comp.SCOPE, reviewedReceiptSha256=expected_hash,
                               reviewedCandidateRevision=receipt["candidateRevision"])
    comp.component(payload)
    sem.record(payload)
    return payload


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("form",type=Path)
    parser.add_argument("source",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--accept-hash")
    args=parser.parse_args()
    try:
        form=json.loads(svc.read_file(args.form))
        raw=svc.read_file(args.source)
        payload,receipt,recipe,crop,image=prepare(form,raw)
        if args.accept_hash:
            payload=review(form,raw,args.accept_hash)
        args.output.mkdir(parents=True,exist_ok=False)
        crop.save(args.output/"source-crop.png")
        image.save(args.output/"candidate.png")
        result={**receipt,"receiptSha256":sem.digest(receipt),
                "exportedRevision":sem.record(payload)["revision"],
                "exportedReviewStatus":payload["reviewStatus"]}
        for name,data in (("record.json",payload),("receipt.json",result),("recipe.json",recipe)):
            with (args.output/name).open("x",encoding="utf-8") as out:
                json.dump(data,out,ensure_ascii=False,indent=2,allow_nan=False)
                out.write("\n")
        print(json.dumps(result,ensure_ascii=False))
    except Exception as exc:
        parser.exit(2,"A7 component review failed ("+type(exc).__name__+"); check source, form and review hash.\n")


if __name__=="__main__":
    raise SystemExit(main())
