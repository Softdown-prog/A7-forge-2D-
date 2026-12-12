"""Inspect isolated layer masks through the existing Dataset Forge renderer."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path

from . import dataset_operator as op

REQUEST = "A7_OPERATOR_MASK_REQUEST_V1"
REPORT = "A7_OPERATOR_MASK_INSPECTION_V1"
MAX_LAYERS = 8
MAX_PAIRS = 12


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def measure_pair(a, b, size):
    """Thresholded occupancy on a shared pixel grid; not vector contact."""
    op.require(a and b, "empty occupancy")
    intersection = len(a & b)
    union = len(a | b)
    # Count A pixels with a four-neighbour in B, excluding already overlapping pixels.
    adjacent = 0
    for i in a-b:
        x,y = i % size,i // size
        if ((x > 0 and i-1 in b) or (x+1 < size and i+1 in b)
                or (y > 0 and i-size in b) or (y+1 < size and i+size in b)):
            adjacent += 1
    return {"a_pixels":len(a),"b_pixels":len(b),"intersection_pixels":intersection,
            "union_pixels":union,"iou":intersection/union,
            "a_inside_b_fraction":intersection/len(a),
            "b_inside_a_fraction":intersection/len(b),
            "a_nonoverlap_pixels_adjacent_to_b":adjacent,
            "sampled_relation":("overlap" if intersection else
                                "adjacent_4" if adjacent else "separate_4")}


def _preview(recipe, call):
    from PIL import Image
    expected = op.digest(recipe)
    response = call(op.RENDER,op.strict_json(op.canonical(recipe)))
    op.require(isinstance(response,dict) and len(op.canonical(response)) <= op.MAX_JSON,
               "invalid isolated response")
    op.require(response.get("schema") == op.PREVIEW
               and response.get("status") == "review_required"
               and all(response.get(k) is False for k in op.FLAGS)
               and response.get("recipe_sha256") == expected
               and op.canonical(response.get("recipe")) == op.canonical(recipe),
               "isolated recipe receipt mismatch")
    layer, = recipe["layers"]
    op.require(response.get("layers") == [{"id":layer["id"],"visible":layer["visible"],
                                         "program_sha256":op.digest(layer["program"])}],
               "isolated layer receipt mismatch")
    meta = response["image"]
    op.require(meta["media_type"] == "image/png","expected PNG")
    png = base64.b64decode(meta["png_base64"],validate=True)
    op.require(len(png) == meta["bytes"] and sha(png) == meta["sha256"],"PNG hash mismatch")
    size = recipe["size"]
    with Image.open(io.BytesIO(png)) as image:
        op.require(image.format == "PNG" and image.mode == "RGBA"
                   and image.size == (size,size),"invalid isolated image")
        image.load()
        alpha = image.getchannel("A")
        bbox = alpha.getbbox()
        op.require(bbox is not None and response.get("alpha_bbox") == list(bbox),
                   "empty mask or bbox receipt mismatch")
        buffer = io.BytesIO()
        alpha.save(buffer,format="PNG")
        return png,buffer.getvalue(),alpha.tobytes(),list(bbox),op.digest(response)


def inspect(raw, artifacts, request, call):
    """No source modification, no new geometry and no automatic correction."""
    audit = op.audit_trajectory(raw,artifacts)
    op.require(audit["artifacts_verified"],"verified source required")
    op.fields(request,("schema","source_journal_sha256","threshold","pairs"))
    op.require(request["schema"] == REQUEST
               and request["source_journal_sha256"] == audit["journal_sha256"],
               "mask request source mismatch")
    threshold = request["threshold"]
    op.require(type(threshold) is int and 1 <= threshold <= 255,"invalid alpha threshold")
    recipe = op.strict_json(op._read_bounded(Path(artifacts)/"recipe.json",op.MAX_JSON))
    receipt = op.strict_json(op._read_bounded(Path(artifacts)/"receipt.json",op.MAX_JSON))
    terminal = op.strict_json(raw.splitlines()[-1])["data"]
    op.require(op.digest(recipe) == terminal["recipe_sha256"]
               and receipt.get("trace") and receipt["trace"][0]["endpoint"] == op.CAPABILITIES,
               "source recipe/capability mismatch")
    # Reconstruct capability digest from the audited journal rather than
    # trusting a possibly replaced saved receipt.
    events = [op.strict_json(line) for line in raw.splitlines()]
    first = next(e["data"] for e in events if e["event"] == "tool_returned")
    op.require(first["endpoint"] == op.CAPABILITIES,"invalid capability event")
    expected_cap = first["response_sha256"]
    layers = {l["id"]:l for l in recipe["layers"]}
    pairs = request["pairs"]
    op.require(isinstance(pairs,list) and 1 <= len(pairs) <= MAX_PAIRS,"invalid pair budget")
    chosen,seen = set(),set()
    for pair in pairs:
        op.fields(pair,("a","b"))
        a,b = pair["a"],pair["b"]
        op.require(isinstance(a,str) and isinstance(b,str) and a in layers and b in layers
                   and a != b,"invalid pair")
        key = tuple(sorted((a,b)))
        op.require(key not in seen,"duplicate unordered pair")
        seen.add(key)
        chosen.update(key)
    op.require(len(chosen) <= MAX_LAYERS,"isolated layer budget exceeded")
    for ident in chosen:
        layer = layers[ident]
        op.require(layer["visible"] and layer["opacity"] > 0,"hidden or transparent layer")
    def check_capability():
        cap = call(op.CAPABILITIES,None)
        op.require(isinstance(cap,dict) and op.digest(cap) == expected_cap
                   and isinstance(cap.get("version"),str) and bool(cap["version"])
                   and cap["version"] == receipt["dataset_version"],
                   "renderer capabilities differ from original attempt")
        return cap["version"]
    version = check_capability()
    files,occupancies,records = {},{},[]
    for index,layer in enumerate(l for l in recipe["layers"] if l["id"] in chosen):
        ident = layer["id"]
        isolated = {**recipe,"layers":[layer]}
        png,mask,alpha,bbox,response_sha = _preview(isolated,call)
        occupied = {i for i,v in enumerate(alpha) if v >= threshold}
        op.require(occupied,"layer empty at declared threshold")
        occupancies[ident] = occupied
        # Use generated filenames, not layer IDs, for filesystem paths.
        name = "layer-%02d" % index
        files[name+".rgba.png"] = png
        files[name+".alpha.png"] = mask
        size = recipe["size"]
        records.append({"layer_id":ident,"recipe_sha256":op.digest(isolated),
                        "program_sha256":op.digest(layer["program"]),
                        "response_sha256":response_sha,
                        "rgba_file":name+".rgba.png","rgba_sha256":sha(png),
                        "alpha_file":name+".alpha.png","alpha_sha256":sha(mask),
                        "alpha_bbox":bbox,"occupied_pixels":len(occupied),
                        "alpha_touches_canvas_border":(bbox[0]==0 or bbox[1]==0
                                                      or bbox[2]==size or bbox[3]==size)})
    op.require(check_capability() == version,"renderer changed during inspection")
    report = {"schema":REPORT,"status":"review_required",
              "source_journal_sha256":audit["journal_sha256"],
              "source_plan_sha256":audit["plan_sha256"],
              "source_recipe_sha256":terminal["recipe_sha256"],
              "request_sha256":op.digest(request),"capabilities_sha256":expected_cap,
              "dataset_version":version,"size":recipe["size"],"supersample":recipe["supersample"],
              "threshold":threshold,"layers":records,
              "pairs":[{**pair,**measure_pair(occupancies[pair["a"]],occupancies[pair["b"]],recipe["size"])}
                       for pair in pairs],
              "measurement":"isolated_alpha_threshold_grid_v1",
              "renderer_identity_verified":False,"visible_occlusion_verified":False,
              "continuous_contact_verified":False,"artistic_improvement_verified":False,
              "training_eligible":False,"execution_authorized":False,"target_used":False,**op.FLAGS}
    return report,files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("journal","artifacts","request","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--origin",required=True)
    args = parser.parse_args()
    try:
        op.require(not args.output.exists(),"output already exists")
        raw = op._read_bounded(args.journal,op.MAX_TRAJECTORY)
        request = op.strict_json(op._read_bounded(args.request,65536))
        client = op.DatasetClient(args.origin,os.environ.get("A7_PANEL_TOKEN",""))
        report,files = inspect(raw,args.artifacts,request,client)
        args.output.mkdir(mode=0o700)
        files.update({"request.json":op.canonical(request)+b"\n",
                      "report.json":op.canonical(report)+b"\n"})
        for name,data in files.items():
            fd = os.open(args.output/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,"wb") as stream:
                stream.write(data)
        print(json.dumps({"status":report["status"],"layers":len(report["layers"]),
                          "pairs":len(report["pairs"]),"report_sha256":op.digest(report)}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,IndexError,AttributeError,
            ImportError,OverflowError,RecursionError,StopIteration) as exc:
        parser.exit(2,"Mask inspection blocked ("+type(exc).__name__+")\n")


if __name__ == "__main__":
    raise SystemExit(main())
