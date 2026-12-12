"""Offline replay and quarantine of refinement experiences, not training."""
import argparse
import base64
from pathlib import Path

from . import dataset_operator as op
from . import operator_mask_inspection as masks
from . import operator_experience_corpus as corpus
from .operator_vps_campaign import save

MEMORY = "A7_OPERATOR_REFINEMENT_MEMORY_V1"
SAMPLE = "A7_OPERATOR_REFINEMENT_EXPERIENCE_V1"


def _json(root, relative, limit=op.MAX_JSON):
    return op.strict_json(op._read_bounded(corpus._evidence_path(root,relative),limit))


def _inspection(raw, artifacts, request, folder):
    """Rebuild inspection from stored RGBA and alpha, not saved metric values.

    Reconstructed provider receipts check integrity, not remote authenticity.
    """
    plan, mask_request = masks._critique_request(raw,artifacts,request)
    audit = op.audit_trajectory(raw,artifacts)
    recipe = _json(artifacts,"recipe.json")
    receipt = _json(artifacts,"receipt.json")
    terminal = op.strict_json(raw.splitlines()[-1])["data"]
    op.require(op.digest(recipe) == terminal["recipe_sha256"],"recipe mismatch")
    events = [op.strict_json(line) for line in raw.splitlines()]
    first = next(e["data"] for e in events if e["event"] == "tool_returned")
    op.require(first["endpoint"] == op.CAPABILITIES,"capability event mismatch")
    chosen = {i for p in mask_request["pairs"] for i in (p["a"],p["b"])}
    records,files,occ = [],{},{}
    size = recipe["size"]
    from PIL import Image
    import io
    for index,layer in enumerate(l for l in recipe["layers"] if l["id"] in chosen):
        op.require(layer["visible"] and layer["opacity"] > 0,"invalid isolated layer")
        name = "layer-%02d" % index
        png_name,alpha_name = name+".rgba.png",name+".alpha.png"
        png = op._read_bounded(corpus._evidence_path(folder,png_name),op.MAX_JSON)
        stored_alpha = op._read_bounded(corpus._evidence_path(folder,alpha_name),op.MAX_JSON)
        isolated = {**recipe,"layers":[layer]}
        with Image.open(io.BytesIO(png)) as im:
            op.require(im.format == "PNG" and im.mode == "RGBA" and im.size == (size,size),
                       "invalid isolated PNG")
            im.load()
            bbox = im.getchannel("A").getbbox()
        op.require(bbox is not None,"empty isolated image")
        response = {"schema":op.PREVIEW,"status":"review_required",**op.FLAGS,
                    "recipe":isolated,"recipe_sha256":op.digest(isolated),
                    "layers":[{"id":layer["id"],"visible":layer["visible"],
                               "program_sha256":op.digest(layer["program"])}],
                    "alpha_bbox":list(bbox),
                    "image":{"media_type":"image/png","bytes":len(png),
                             "sha256":masks.sha(png),
                             "png_base64":base64.b64encode(png).decode("ascii")}}
        # Use the same receipt validator and alpha extraction as the live path.
        _,alpha,values,bbox,response_sha = masks._preview(isolated,lambda *_:response)
        op.require(alpha == stored_alpha,"isolated alpha differs from RGBA")
        occupied = {i for i,v in enumerate(values) if v >= request["threshold"]}
        op.require(occupied,"empty thresholded occupancy")
        occ[layer["id"]] = occupied
        files[png_name],files[alpha_name] = png,alpha
        records.append({"layer_id":layer["id"],"recipe_sha256":op.digest(isolated),
                        "program_sha256":op.digest(layer["program"]),
                        "response_sha256":response_sha,"rgba_file":png_name,
                        "rgba_sha256":masks.sha(png),"alpha_file":alpha_name,
                        "alpha_sha256":masks.sha(alpha),"alpha_bbox":bbox,
                        "occupied_pixels":len(occupied),
                        "alpha_touches_canvas_border":(bbox[0]==0 or bbox[1]==0
                                                      or bbox[2]==size or bbox[3]==size)})
    report = {"schema":masks.REPORT,"status":"review_required",
              "source_journal_sha256":audit["journal_sha256"],
              "source_plan_sha256":audit["plan_sha256"],
              "source_recipe_sha256":terminal["recipe_sha256"],
              "request_sha256":op.digest(mask_request),
              "capabilities_sha256":first["response_sha256"],
              "dataset_version":receipt["dataset_version"],
              "size":size,"supersample":recipe["supersample"],
              "threshold":request["threshold"],"layers":records,
              "pairs":[{**pair,**masks.measure_pair(occ[pair["a"]],occ[pair["b"]],size)}
                       for pair in mask_request["pairs"]],
              "measurement":"isolated_alpha_threshold_grid_v1",
              "renderer_identity_verified":False,"visible_occlusion_verified":False,
              "continuous_contact_verified":False,"artistic_improvement_verified":False,
              "training_eligible":False,"execution_authorized":False,"target_used":False,**op.FLAGS}
    op.require(op.canonical(report) == op.canonical(_json(folder,"report.json")),
               "saved inspection cannot be reconstructed")
    return plan,report,files


def archive(root, source, expected_report_sha, group_id, source_kind):
    """Replay a single run without tools; keep measured outcomes separate.

    All related runs still require curator grouping and near-duplicate review.
    Blocked rounds are diagnostics only, never a negative reward.
    """
    root,source = Path(root),Path(source)
    for path in (root,source):
        op.require(path.is_dir() and not path.is_symlink(),"invalid evidence directory")
    root,source = root.resolve(),source.resolve()
    op.require(source_kind in ("synthetic","live_claimed","unknown"),"invalid source claim")
    split = corpus.split_for(group_id)
    request = _json(root,"request.json",65536)
    summary = _json(root,"refinement.json")
    op.require(op.digest(summary) == op._hash(expected_report_sha)
               and summary["schema"] == masks.REFINEMENT_REPORT,
               "refinement report binding mismatch")
    op.fields(request,("schema","critique","max_rounds","max_tool_calls"))
    op.require(request["schema"] == masks.REFINEMENT_REQUEST
               and op.digest(request) == summary["request_sha256"],
               "frozen request mismatch")
    op.require(type(request["max_rounds"]) is int and 1 <= request["max_rounds"] <= 4
               and type(request["max_tool_calls"]) is int and 1 <= request["max_tool_calls"] <= 256
               and type(summary["tool_calls"]) is int
               and 0 <= summary["tool_calls"] <= request["max_tool_calls"],"invalid budget evidence")
    frozen = request["critique"]
    raw = op._read_bounded(source/"attempt.jsonl",op.MAX_TRAJECTORY)
    plan,_ = masks._critique_request(raw,source,frozen)
    original_sha = op.validate(plan)
    op.require(original_sha == summary["source_plan_sha256"],"initial plan mismatch")
    history = summary["history"]
    op.require(isinstance(history,list) and len(history) <= request["max_rounds"],
               "invalid round history")
    accepted,records,visited = [],[],{original_sha}
    current_ref = None
    terminal = None
    for index,entry in enumerate(history,1):
        op.require(terminal is None and entry["round"] == index
                   and entry["source_plan_sha256"] == op.validate(plan),"broken round order")
        folder = corpus._evidence_path(root,"round-%02d" % index)
        active = {**frozen,"source_journal_sha256":masks.sha(raw)}
        op.require(_json(folder,"critique-request.json",65536) == active,"criteria changed")
        before = corpus._evidence_path(folder,"before")
        _,inspection,files = _inspection(raw,source,active,before)
        proposal,_,_ = masks._propose_from_inspection(plan,active,inspection,files)
        op.require(op.digest(proposal) == entry["proposal_sha256"]
                   and op.canonical(proposal) == op.canonical(_json(before,"proposal.json"))
                   and proposal["candidate_plan_sha256"] == entry["candidate_plan_sha256"],
                   "proposal replay mismatch")
        context = {"plan":plan,"criteria":active["criteria"],"threshold":active["threshold"],
                   "moving_layer":active["moving_layer"],"source_scores":proposal["source_scores"]}
        action = proposal["change"]
        outcome = None
        if proposal["status"] != "proposal_requires_render":
            op.require(entry["status"] == proposal["status"],"terminal proposal mismatch")
            terminal = ("criteria_met" if proposal["status"] == "already_within_criteria"
                        else "no_improving_translation_found")
            kind = "no_action"
        elif proposal["candidate_plan_sha256"] in visited:
            op.require(entry["status"] == "repeated_plan","repeated plan mismatch")
            terminal,kind = "repeated_plan","no_action"
        elif entry["status"] == "proposal_requires_render":
            op.require(summary["status"] == "blocked" and index == len(history),
                       "unfinished retry in completed run")
            terminal,kind = "blocked","technical_diagnostic"
        else:
            retry_dir = corpus._evidence_path(folder,"retry")
            retry_raw = op._read_bounded(retry_dir/"attempt.jsonl",op.MAX_TRAJECTORY)
            retry = op.audit_trajectory(retry_raw,retry_dir)
            op.require(retry["artifacts_verified"]
                       and retry["journal_sha256"] == entry["retry_journal_sha256"]
                       and retry["journal_sha256"] != masks.sha(raw)
                       and retry["plan_sha256"] == proposal["candidate_plan_sha256"],
                       "retry binding mismatch")
            retry_request = {**active,"source_journal_sha256":retry["journal_sha256"]}
            retry_plan,measured,retry_files = _inspection(retry_raw,retry_dir,retry_request,
                                                          corpus._evidence_path(folder,"after"))
            op.require(measured["capabilities_sha256"] == inspection["capabilities_sha256"],
                       "renderer capabilities changed")
            outcome,_,_ = masks._evaluation_from_inspection(proposal,active,retry,measured,retry_files)
            op.require(op.digest(outcome) == entry["evaluation_sha256"]
                       and outcome["status"] == entry["status"]
                       and op.canonical(outcome) == op.canonical(_json(folder,"after/evaluation.json")),
                       "evaluation replay mismatch")
            visited.add(proposal["candidate_plan_sha256"])
            if outcome["status"] == "improved_without_regression":
                kind = "measured_gain"
                accepted.append(index)
                raw,source,plan = retry_raw,retry_dir,retry_plan
                current_ref = retry_dir.relative_to(root).as_posix()
                if outcome["all_criteria_met"]:
                    terminal = "criteria_met"
            else:
                kind,terminal = "measured_rejection","rejected_retry"
        sample = {"schema":SAMPLE,"group_id":group_id,"split":split,"round":index,
                  "source_kind":source_kind,"source_claim_verified":False,
                  "context":context,"proposed_action":action,"observed_outcome":outcome,
                  "kind":kind,"proposal_sha256":entry["proposal_sha256"],
                  "curation_status":"quarantine","training_eligible":False,
                  "target_used":False,**op.FLAGS}
        records.append({**sample,"sample_sha256":op.digest(sample)})
    if summary["status"] == "blocked":
        op.require(terminal in (None,"blocked"),"blocked run has inconsistent terminal state")
        terminal = "blocked"
    elif terminal is None:
        op.require(len(history) == request["max_rounds"],"missing completed rounds")
        terminal = "round_limit_reached"
    op.require(summary["status"] == terminal and summary["accepted_rounds"] == accepted
               and summary["last_verified_plan_sha256"] == op.validate(plan)
               and summary["last_verified_journal_sha256"] == masks.sha(raw)
               and summary["last_verified_candidate"] == current_ref,
               "final selection mismatch")
    counts = {}
    for sample in records:
        kind = sample["kind"]
        counts[kind] = counts.get(kind,0)+1
    return {"schema":MEMORY,"refinement_sha256":expected_report_sha,"group_id":group_id,
            "split":split,"source_kind":source_kind,"source_claim_verified":False,
            "status":terminal,"source_plan_sha256":original_sha,
            "last_verified_plan_sha256":op.validate(plan),"counts":counts,"samples":records,
            "technical_failure":({"phase":summary["failure_phase"],"type":summary["failure_type"]}
                                 if terminal == "blocked" else None),
            "offline_replay_verified":True,"renderer_identity_verified":False,
            "near_duplicate_review_required":True,"training_eligible_count":0,
            "training_ready":False,"target_used":False,**op.FLAGS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("run","source","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--report-sha",required=True)
    parser.add_argument("--group-id",required=True)
    parser.add_argument("--source-kind",choices=("synthetic","live_claimed","unknown"),required=True)
    args = parser.parse_args()
    try:
        memory = archive(args.run,args.source,args.report_sha,args.group_id,args.source_kind)
        save(args.output,memory)
        print(op.digest(memory))
        return 0
    except (ValueError,KeyError,TypeError,OSError,IndexError,AttributeError,
            StopIteration,ImportError,OverflowError,RecursionError) as exc:
        parser.exit(2,"Refinement memory blocked ("+type(exc).__name__+")\n")


if __name__ == "__main__":
    raise SystemExit(main())
