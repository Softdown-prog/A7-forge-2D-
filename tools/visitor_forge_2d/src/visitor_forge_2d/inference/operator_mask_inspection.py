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



CRITIQUE_REQUEST = "A7_OPERATOR_MASK_CRITIQUE_REQUEST_V1"
CRITIQUE = "A7_OPERATOR_MASK_CRITIQUE_V1"
CRITIQUE_EVALUATION = "A7_OPERATOR_MASK_CRITIQUE_EVALUATION_V1"
METRICS = ("iou", "a_inside_b_fraction", "b_inside_a_fraction", "adjacency_fraction")
EPS = 1e-9


def _critique_request(raw, artifacts, request):
    audit = op.audit_trajectory(raw, artifacts)
    op.require(audit["artifacts_verified"], "verified source required")
    op.fields(request, ("schema", "source_journal_sha256", "threshold",
                        "moving_layer", "step_pixels", "radius_steps", "criteria"))
    op.require(request["schema"] == CRITIQUE_REQUEST
               and request["source_journal_sha256"] == audit["journal_sha256"],
               "critique source mismatch")
    plan = op.strict_json(raw.splitlines()[0])["data"]["plan"]
    ids = {layer["id"] for layer in plan["layers"]}
    moving = request["moving_layer"]
    op.require(isinstance(moving, str) and moving in ids, "unknown moving layer")
    op.require(type(request["threshold"]) is int and 1 <= request["threshold"] <= 255,
               "invalid alpha threshold")
    op.require(type(request["step_pixels"]) is int and 1 <= request["step_pixels"] <= 8
               and type(request["radius_steps"]) is int and 1 <= request["radius_steps"] <= 4,
               "invalid translation search budget")
    rules = request["criteria"]
    op.require(isinstance(rules, list) and 1 <= len(rules) <= 12, "invalid criteria budget")
    pairs, seen = {}, set()
    for rule in rules:
        op.fields(rule, ("a", "b", "metric", "minimum", "maximum"))
        a,b,metric = rule["a"],rule["b"],rule["metric"]
        op.require(isinstance(a,str) and isinstance(b,str) and a in ids and b in ids
                   and a != b and moving in (a,b), "criteria must involve moving layer")
        op.require(metric in METRICS and all(type(rule[k]) in (float,int)
                   and 0 <= rule[k] <= 1 for k in ("minimum","maximum"))
                   and rule["minimum"] <= rule["maximum"], "invalid criterion interval")
        key = tuple(sorted((a,b)))
        op.require(key not in pairs or pairs[key] == {"a":a,"b":b},
                   "use consistent pair orientation")
        op.require((a,b,metric) not in seen, "duplicate criterion")
        seen.add((a,b,metric))
        pairs[key] = {"a":a,"b":b}
    op.require(len({i for pair in pairs for i in pair}) <= MAX_LAYERS,
               "isolated layer budget exceeded")
    mask_request = {"schema":REQUEST,"source_journal_sha256":audit["journal_sha256"],
                    "threshold":request["threshold"],"pairs":list(pairs.values())}
    return plan, mask_request


def _occupancies(report, files):
    from PIL import Image
    result = {}
    for layer in report["layers"]:
        raw = files[layer["alpha_file"]]
        op.require(sha(raw) == layer["alpha_sha256"], "alpha digest mismatch")
        with Image.open(io.BytesIO(raw)) as alpha:
            op.require(alpha.mode == "L" and alpha.size == (report["size"],)*2,
                       "invalid alpha image")
            result[layer["layer_id"]] = {i for i,v in enumerate(alpha.tobytes())
                                         if v >= report["threshold"]}
    return result


def _scores(occupancies, size, rules):
    pairs = {}
    scores = []
    for rule in rules:
        a,b = rule["a"],rule["b"]
        if (a,b) not in pairs:
            p = measure_pair(occupancies[a],occupancies[b],size)
            p["adjacency_fraction"] = p["a_nonoverlap_pixels_adjacent_to_b"]/p["a_pixels"]
            pairs[a,b] = p
        value = pairs[a,b][rule["metric"]]
        error = max(0.,rule["minimum"]-value,value-rule["maximum"])
        scores.append({**rule,"value":value,"error":error})
    return scores


def _improves(before, after):
    return (all(a["error"] <= b["error"]+EPS for b,a in zip(before,after))
            and any(a["error"] < b["error"]-EPS for b,a in zip(before,after)))


def critique(raw, artifacts, request, call):
    """Search integer translations of isolated masks; require a fresh render to verify.

    Never render every trial or treat translated masks as final output. Fixed
    search domain and explicit intervals; preserve the source and all anchors.
    """
    plan, mask_request = _critique_request(raw,artifacts,request)
    report, files = inspect(raw,artifacts,mask_request,call)
    return _propose_from_inspection(plan,request,report,files)


def _propose_from_inspection(plan, request, report, files):
    """Pure replay of the existing search, after caller audits inspection evidence."""
    occ = _occupancies(report,files)
    size = report["size"]
    moving = request["moving_layer"]
    layer = next(l for l in plan["layers"] if l["id"] == moving)
    info = next(l for l in report["layers"] if l["layer_id"] == moving)
    op.require(not info["alpha_touches_canvas_border"],
               "moving layer may already be clipped")
    rules = request["criteria"]
    before = _scores(occ,size,rules)
    result = {"schema":CRITIQUE,"source_journal_sha256":report["source_journal_sha256"],
              "source_plan_sha256":report["source_plan_sha256"],
              "request_sha256":op.digest(request),"inspection_sha256":op.digest(report),
              "capabilities_sha256":report["capabilities_sha256"],"threshold":report["threshold"],
              "method":"bounded_integer_mask_translation_v1","source_scores":before,
              "trials_evaluated":0,"candidate_plan":None,"candidate_plan_sha256":None,
              "change":None,"predicted_scores":None,"translation_pixels":None,
              "learned_policy":False,"rerender_verified":False,
              "continuous_contact_verified":False,"execution_authorized":False,
              "training_eligible":False,"target_used":False,**op.FLAGS}
    if all(row["error"] <= EPS for row in before):
        return {**result,"status":"already_within_criteria"},report,files
    best = None
    x0,y0,x1,y1 = info["alpha_bbox"]
    step, radius = request["step_pixels"],request["radius_steps"]
    for dy in range(-radius*step,radius*step+1,step):
        for dx in range(-radius*step,radius*step+1,step):
            if dx == dy == 0:
                continue
            # Whole nonzero-alpha support must retain a one-pixel canvas margin.
            if not (1 <= x0+dx and x1+dx <= size-1
                    and 1 <= y0+dy and y1+dy <= size-1):
                continue
            if max(abs(dx),abs(dy))/size > .25:
                continue
            offset = [layer["offset"][0]+dx/size,layer["offset"][1]+dy/size]
            if not all(-1 <= v <= 1 for v in offset):
                continue
            shifted = {**occ,moving:{i+dy*size+dx for i in occ[moving]}}
            after = _scores(shifted,size,rules)
            result["trials_evaluated"] += 1
            if not _improves(before,after):
                continue
            rank = (sum(v["error"] for v in after),dx*dx+dy*dy,dy,dx)
            if best is None or rank < best[0]:
                best = (rank,dx,dy,offset,after)
    if best is None:
        return {**result,"status":"no_improving_translation_found"},report,files
    _,dx,dy,offset,after = best
    candidate = op.strict_json(op.canonical(plan))
    next(l for l in candidate["layers"] if l["id"] == moving)["offset"] = offset
    result.update(status="proposal_requires_render",
                  candidate_plan=candidate,candidate_plan_sha256=op.validate(candidate),
                  change={"layer_id":moving,"replace":{"offset":offset}},
                  predicted_scores=after,translation_pixels=[dx,dy])
    return result,report,files


def evaluate_critique(raw, artifacts, request, expected_proposal_sha,
                      retry_raw, retry_artifacts, call):
    """Reproduce pinned proposal, then inspect actual retry; no automatic approval."""
    proposal, _, _ = critique(raw,artifacts,request,call)
    op.require(op.digest(proposal) == op._hash(expected_proposal_sha)
               and proposal["status"] == "proposal_requires_render",
               "proposal changed or missing")
    retry = op.audit_trajectory(retry_raw,retry_artifacts)
    op.require(retry["artifacts_verified"] and retry["plan_sha256"] == proposal["candidate_plan_sha256"]
               and retry["journal_sha256"] != proposal["source_journal_sha256"],
               "retry does not match proposed plan")
    _, mask_request = _critique_request(raw,artifacts,request)
    mask_request["source_journal_sha256"] = retry["journal_sha256"]
    report,files = inspect(retry_raw,retry_artifacts,mask_request,call)
    op.require(report["capabilities_sha256"] == proposal["capabilities_sha256"],
               "retry renderer capabilities changed")
    return _evaluation_from_inspection(proposal,request,retry,report,files)


def _evaluation_from_inspection(proposal, request, retry, report, files):
    """Pure metric comparison after caller audits source and retry evidence."""
    expected_proposal_sha = op.digest(proposal)
    after = _scores(_occupancies(report,files),report["size"],request["criteria"])
    before = proposal["source_scores"]
    improved = _improves(before,after)
    result = {"schema":CRITIQUE_EVALUATION,"proposal_sha256":expected_proposal_sha,
              "retry_journal_sha256":retry["journal_sha256"],
              "retry_plan_sha256":retry["plan_sha256"],
              "retry_inspection_sha256":op.digest(report),
              "source_scores":before,"retry_scores":after,
              "status":"improved_without_regression" if improved else "improvement_not_demonstrated",
              "all_criteria_met":all(s["error"] <= EPS for s in after),
              "rerender_verified":True,"continuous_contact_verified":False,
              "artistic_improvement_verified":False,"training_eligible":False,
              "execution_authorized":False,"target_used":False,**op.FLAGS}
    return result,report,files



REFINEMENT_REQUEST = "A7_OPERATOR_REFINEMENT_REQUEST_V1"
REFINEMENT_REPORT = "A7_OPERATOR_REFINEMENT_REPORT_V1"


def _save_evidence(root, values, files=None):
    """Exclusive evidence directory; no overwrites or promotion."""
    root.mkdir(mode=0o700)
    payload = {name:op.canonical(value)+b"\n" for name,value in values.items()}
    for name,raw in (files or {}).items():
        op.require(name not in payload and Path(name).name == name, "invalid evidence filename")
        payload[name] = raw
    for name,raw in payload.items():
        fd = os.open(root/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,"wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())


def refine(raw, artifacts, request, expected_request_sha, call, root):
    """Explicitly authorized, bounded local refinement; keep last verified gain.

    All criteria remain fixed across rounds. Neither predicted improvement nor
    successful transport constitutes a verified gain or permission to promote.
    """
    from .operator_vps_campaign import attempt, save

    op.fields(request,("schema","critique","max_rounds","max_tool_calls"))
    op.require(request["schema"] == REFINEMENT_REQUEST
               and op.digest(request) == op._hash(expected_request_sha),
               "refinement request binding mismatch")
    rounds, budget = request["max_rounds"],request["max_tool_calls"]
    op.require(type(rounds) is int and 1 <= rounds <= 4
               and type(budget) is int and 1 <= budget <= 256,
               "invalid refinement budget")
    frozen = op.strict_json(op.canonical(request["critique"]))
    original, _ = _critique_request(raw,artifacts,frozen)
    initial_sha = op.validate(original)
    root = Path(root)
    root.mkdir(mode=0o700)
    save(root/"request.json",request)
    used = 0
    def counted(endpoint,payload=None):
        nonlocal used
        if used >= budget:
            raise RuntimeError("refinement tool budget exhausted")
        used += 1
        return call(endpoint,payload)
    current_raw,current_artifacts = raw,Path(artifacts)
    current_sha = initial_sha
    current_ref = None
    accepted = []
    history = []
    visited = {initial_sha}
    status = "round_limit_reached"
    phase = "initial"
    try:
        for index in range(1,rounds+1):
            folder = root/("round-%02d" % index)
            folder.mkdir(mode=0o700)
            active = {**frozen,"source_journal_sha256":sha(current_raw)}
            save(folder/"critique-request.json",active)
            phase = "propose"
            proposal, inspection, files = critique(current_raw,current_artifacts,active,counted)
            _save_evidence(folder/"before",{"proposal.json":proposal,"report.json":inspection},files)
            entry = {"round":index,"source_plan_sha256":current_sha,
                     "proposal_sha256":op.digest(proposal),"status":proposal["status"],
                     "candidate_plan_sha256":proposal["candidate_plan_sha256"]}
            history.append(entry)
            if proposal["status"] == "already_within_criteria":
                status = "criteria_met"
                break
            if proposal["status"] != "proposal_requires_render":
                status = "no_improving_translation_found"
                break
            candidate_sha = proposal["candidate_plan_sha256"]
            if candidate_sha in visited:
                status = "repeated_plan"
                entry["status"] = status
                break
            visited.add(candidate_sha)
            # Proposal and original evidence are already durable before execution.
            phase = "render"
            retry_dir = folder/"retry"
            retry = attempt(retry_dir,proposal["candidate_plan"],counted)
            phase = "verify"
            evaluation, measured, retry_files = evaluate_critique(
                current_raw,current_artifacts,active,entry["proposal_sha256"],
                retry,retry_dir,counted)
            _save_evidence(folder/"after",{"evaluation.json":evaluation,
                                            "report.json":measured},retry_files)
            entry.update(status=evaluation["status"],evaluation_sha256=op.digest(evaluation),
                         retry_journal_sha256=sha(retry))
            if evaluation["status"] != "improved_without_regression":
                status = "rejected_retry"
                break
            current_raw,current_artifacts = retry,retry_dir
            current_sha = candidate_sha
            current_ref = retry_dir.relative_to(root).as_posix()
            accepted.append(index)
            if evaluation["all_criteria_met"]:
                status = "criteria_met"
                break
    except Exception as exc:
        # Retain partial journals; never select the unfinished retry.
        report = {"schema":REFINEMENT_REPORT,"status":"blocked",
                  "failure_phase":phase,"failure_type":type(exc).__name__,
                  "request_sha256":expected_request_sha,"source_plan_sha256":initial_sha,
                  "last_verified_plan_sha256":current_sha,"last_verified_candidate":current_ref,
                  "last_verified_journal_sha256":sha(current_raw),
                  "accepted_rounds":accepted,"history":history,"tool_calls":used,
                  "training_eligible":False,"artistic_improvement_verified":False,
                  "runtime_promotion":False,"target_used":False,**op.FLAGS}
        save(root/"refinement.json",report)
        raise
    report = {"schema":REFINEMENT_REPORT,"status":status,
              "request_sha256":expected_request_sha,"source_plan_sha256":initial_sha,
              "last_verified_plan_sha256":current_sha,"last_verified_candidate":current_ref,
              "last_verified_journal_sha256":sha(current_raw),
              "accepted_rounds":accepted,"history":history,"tool_calls":used,
              "training_eligible":False,"artistic_improvement_verified":False,
              "target_used":False,**op.FLAGS}
    save(root/"refinement.json",report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("journal","artifacts","request","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--origin",required=True)
    parser.add_argument("--operation",choices=("inspect","critique","evaluate","refine"),default="inspect")
    parser.add_argument("--request-sha")
    parser.add_argument("--proposal-sha")
    parser.add_argument("--retry-journal",type=Path)
    parser.add_argument("--retry-artifacts",type=Path)
    args = parser.parse_args()
    try:
        op.require(not args.output.exists(),"output already exists")
        raw = op._read_bounded(args.journal,op.MAX_TRAJECTORY)
        request = op.strict_json(op._read_bounded(args.request,65536))
        client = op.DatasetClient(args.origin,os.environ.get("A7_PANEL_TOKEN",""))
        extra = {}
        retry_args = (args.proposal_sha,args.retry_journal,args.retry_artifacts)
        if args.operation == "refine":
            op.require(all(v is None for v in retry_args) and args.request_sha is not None,
                       "refinement requires pinned request and no retry arguments")
            result = refine(raw,args.artifacts,request,args.request_sha,client,args.output)
            print(json.dumps({"status":result["status"],"tool_calls":result["tool_calls"],
                              "accepted_rounds":len(result["accepted_rounds"]),
                              "result_sha256":op.digest(result)}))
            return 0
        op.require(args.request_sha is None,"unexpected refinement request hash")
        if args.operation == "evaluate":
            op.require(all(v is not None for v in retry_args),"retry and pinned proposal required")
            result,report,files = evaluate_critique(
                raw,args.artifacts,request,args.proposal_sha,
                op._read_bounded(args.retry_journal,op.MAX_TRAJECTORY),args.retry_artifacts,client)
            extra["evaluation.json"] = op.canonical(result)+b"\n"
        else:
            op.require(all(v is None for v in retry_args),"unexpected retry arguments")
            if args.operation == "critique":
                result,report,files = critique(raw,args.artifacts,request,client)
                extra["proposal.json"] = op.canonical(result)+b"\n"
            else:
                report,files = inspect(raw,args.artifacts,request,client)
                result = report
        args.output.mkdir(mode=0o700)
        files.update(extra)
        files.update({"request.json":op.canonical(request)+b"\n",
                      "report.json":op.canonical(report)+b"\n"})
        for name,data in files.items():
            fd = os.open(args.output/name,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,"wb") as stream:
                stream.write(data)
        print(json.dumps({"status":result["status"],"layers":len(report["layers"]),
                          "pairs":len(report["pairs"]),"report_sha256":op.digest(report),
                          "result_sha256":op.digest(result)}))
        return 0
    except (ValueError,TypeError,KeyError,OSError,IndexError,AttributeError,
            ImportError,OverflowError,RecursionError,StopIteration,RuntimeError) as exc:
        parser.exit(2,"Mask inspection blocked ("+type(exc).__name__+")\n")


if __name__ == "__main__":
    raise SystemExit(main())
