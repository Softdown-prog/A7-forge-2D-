"""V3.9: isolated target-conditioned composition of recovered components."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from . import autonomous_composition as auto
from . import component_recovery as recovery
from . import correction_learning as memory
from . import knowledge_composition as comp
from . import knowledge_correction as correction
from . import semantic_composition as semantic
from . import semantic_attachments as att
from . import semantic_critique as critique
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts
from . import native_visual_review as native
from . import visual_observation_v2 as pilot
from .core.shape_recipe import render_shape_recipe

RESULT="A7_EXPERIMENTAL_COMPOSITION_V1"


def raster(request,selected):
    layers=[]
    for slot in request["slots"]:
        geom=selected[slot["id"]]["geometry"]
        transformed,_=comp.transform(geom,slot,request["palette"])
        layers.extend(transformed)
    if len(layers)>48 or sum(len(l["shapes"]) for l in layers)>512:
        raise ValueError("Composition exceeds resource budget")
    recipe={"contract":comp.RECIPE_CONTRACT,"id":request["id"],
            "canvas":request["canvas"],"anchor":request["anchor"],"layers":layers}
    return recipe,render_shape_recipe(recipe)[0]


def validate_original(spec,manifest,request):
    # Old sockets refer to different component revisions. Only their
    # non-socket constraints can be evaluated without new socket evidence.
    comp.fields(spec,{"contract","manifestSha256","attachments","overlaps","visibility"})
    if spec["contract"]!=att.CONTRACT or spec["manifestSha256"]!=sem.digest(manifest):
        raise ValueError("Original constraints identity mismatch")
    ids={s["id"] for s in request["slots"]}
    if not isinstance(spec["attachments"],list) or not 1<=len(spec["attachments"])<=att.MAX_EDGES:
        raise ValueError("Invalid original attachment graph")
    seen=set()
    if not isinstance(spec["overlaps"],list) or len(spec["overlaps"])>att.MAX_PAIRS:
        raise ValueError("Overlap constraint budget")
    for pair in spec["overlaps"]:
        comp.fields(pair,{"a","b","minFraction","maxFraction"})
        a,b=pair["a"],pair["b"]
        key=frozenset((a,b))
        if a==b or a not in ids or b not in ids or key in seen:
            raise ValueError("Invalid overlap pair")
        seen.add(key)
        att.bounded(pair["maxFraction"],att.bounded(pair["minFraction"],0,1),1)
    seen=set()
    if not isinstance(spec["visibility"],list) or len(spec["visibility"])>len(ids):
        raise ValueError("Visibility constraint budget")
    for row in spec["visibility"]:
        comp.fields(row,{"slot","minFraction"})
        if row["slot"] not in ids or row["slot"] in seen:
            raise ValueError("Invalid visibility slot")
        seen.add(row["slot"])
        att.bounded(row["minFraction"],0,1)


def retain_constraints(old,new,recovered):
    if old["overlaps"]!=new["overlaps"] or old["visibility"]!=new["visibility"]:
        raise ValueError("Cannot change original overlap or visibility constraints")
    def edges(spec):
        result={}
        for edge in spec["attachments"]:
            key=(edge["parent"]["slot"],edge["child"]["slot"])
            if key in result:
                raise ValueError("Duplicate attachment")
            result[key]=edge
        return result
    a,b=edges(old),edges(new)
    if a.keys()!=b.keys():
        raise ValueError("Cannot change original attachment topology")
    for key in a:
        for field in ("tolerance","maxTranslation","contactRadius"):
            if a[key][field]!=b[key][field]:
                raise ValueError("Cannot change original attachment thresholds")
        for endpoint in ("parent","child"):
            if a[key][endpoint]["slot"] not in recovered and a[key][endpoint]!=b[key][endpoint]:
                raise ValueError("Cannot change socket on unchanged component")


def run(job,manifest,corpus,load_component,load_evidence,expected_recovery,
        target_job,target_raw,original_constraints=None,revised_constraints=None,revised_sha=None):
    if target_job["contract"]!=auto.JOB or target_job["manifestSha256"]!=sem.digest(manifest):
        raise ValueError("Exact original target job required")
    budget=target_job["budget"]
    if type(budget) is not int or not 3<=budget<=auto.MAX_RENDER:
        raise ValueError("Invalid original evaluation budget")
    size=comp.dimensions(manifest["request"]["canvas"],256)
    if len(manifest["request"]["slots"])>auto.MAX_SLOTS:
        raise ValueError("Experimental slot budget")
    if sha256(target_raw).hexdigest()!=target_job["targetSha256"]:
        raise ValueError("Exact original target hash required")
    target=native.binary(target_raw,size)
    if native.count(target)==size[0]*size[1]:
        raise ValueError("Target needs background")
    if (original_constraints is None)!=(target_job["constraintsSha256"] is None):
        raise ValueError("Original constraints required with original hash")
    if original_constraints is not None and sem.digest(original_constraints)!=target_job["constraintsSha256"]:
        raise ValueError("Original constraints hash mismatch")
    if (revised_constraints is None)!=(revised_sha is None) or (revised_constraints is not None
            and sem.digest(revised_constraints)!=revised_sha):
        raise ValueError("Exact revised constraints hash required")

    recovered,proposals=recovery.recover(job,manifest,corpus,load_component,load_evidence)
    if recovered["resultSha256"]!=expected_recovery:
        raise ValueError("Exact frozen recovery required")
    base,request,selected=semantic.build_with_context(manifest,corpus,load_component)
    if base["planSha256"]!=recovered["semanticPlanSha256"]:
        raise ValueError("Blocked plan identity mismatch")
    report={"contract":RESULT,"recoverySha256":expected_recovery,
            "semanticPlanSha256":base["planSha256"],"originalTargetJobSha256":sem.digest(target_job),
            "targetSha256":target_job["targetSha256"],"revisedConstraintsSha256":revised_sha,
            "status":"blocked","reason":None,"components":[],"trials":[],"evaluations":0,
            "targetConditioned":True,"trainingEligible":False,"benchmarkModified":False,
            "catalogModified":False,"originalCompositionStatus":"blocked",
            "artApproved":False,"runtimePromotion":False,"sourcePixelsCopied":False}
    assets={"original-recovery.json":recovered,"blocked-semantic-plan.json":base}
    def finish(reason):
        report["reason"]=reason
        return {**report,"resultSha256":sem.digest(report)},assets
    by_slot={r["slot"]:r for r in recovered["proposals"]}
    recovered_ids=set()
    for slot in request["slots"]:
        sid=slot["id"]
        if sid in selected:
            report["components"].append({"slot":sid,"origin":"reviewed_catalog",
                "revision":selected[sid]["revision"],"knowledgeId":selected[sid]["knowledgeId"]})
            continue
        row=by_slot.get(sid)
        if row is None or row["status"]!="review_required":
            return finish("unresolved_slot:"+sid)
        form=proposals[sid+"/component-form.json"]
        receipt=proposals[sid+"/component-receipt.json"]["receipt"]
        if sem.digest(receipt)!=row["candidateReceiptSha256"] or receipt["reviewStatus"]!="observed":
            raise ValueError("Recovered receipt identity mismatch")
        selected[sid]={"geometry":deepcopy(form["geometry"]),"revision":receipt["candidateRevision"]}
        recovered_ids.add(sid)
        report["components"].append({"slot":sid,"origin":"observed_recovery",
            "revision":receipt["candidateRevision"],"knowledgeId":form["knowledgeId"],
            "receiptSha256":row["candidateReceiptSha256"],"sourceSplit":row["sourceSplit"]})
    # Do not call comp.plan with forged reviewed status. Only transform the
    # geometries in memory and render a separate diagnostic recipe.
    if original_constraints:
        validate_original(original_constraints,manifest,request)
    spec=revised_constraints or original_constraints
    if revised_constraints:
        if original_constraints:
            retain_constraints(original_constraints,revised_constraints,recovered_ids)
        edges=att.validate(revised_constraints,manifest,request,selected)
    else:
        edges=[]
    socket_complete=bool(revised_constraints) or len(request["slots"])==1 and spec is None
    report["socketsValidated"]=False
    report["requiresNewSockets"]=not socket_complete
    def evaluate(req,method):
        comp.validate_request(req)
        recipe,image=raster(req,selected)
        score=critique.measure(image,target)
        checks=att.measure(req,selected,spec,edges) if spec else None
        report["evaluations"]+=1
        report["trials"].append({"method":method,"metrics":score,"checks":checks,
                                 "recipeSha256":sem.digest(recipe)})
        return req,recipe,image,score,checks
    best=evaluate(request,"original_layout")
    baseline=best
    assets.update({"baseline.png":best[2],"baseline-recipe.json":best[1]})
    def acceptable(row):
        return row[4] is None or row[4]["passed"]
    def consider(row):
        nonlocal best
        if acceptable(row) and (not acceptable(best) or critique.dominates(row[3],best[3])):
            best=row
    if edges and not acceptable(best):
        aligned,_,_=att.solve(request,selected,edges)
        if aligned is not None:
            consider(evaluate(aligned,"socket_alignment"))
    # Native positions are legitimate only if all annotated parts share
    # one original canvas/source. This is conditional reconstruction.
    refs={r["reviewSha256"]:r["review"] for r in parts.validate(corpus,manifest["corpusSha256"])}
    target_parts=[refs[s["targetReviewSha256"]] for s in manifest["request"]["slots"]]
    if len({r["sourceSha256"] for r in target_parts})==1 and all(r["sourceSize"]==size for r in target_parts):
        native_layout=deepcopy(request)
        for slot,part in zip(native_layout["slots"],target_parts,strict=True):
            slot["box"]=part["box"][:]
        if report["evaluations"]<budget:
            consider(evaluate(native_layout,"native_part_boxes"))
    w,h=size
    for index in range(len(request["slots"])):
        start=best[0]["slots"][index]["box"][:]
        for box in correction.proposals(start,max(1,round(min(w,h)*.03)),w,h):
            if report["evaluations"]>=budget:
                break
            trial=deepcopy(best[0])
            trial["slots"][index]["box"]=box
            consider(evaluate(trial,"local_geometry"))
    score=best[3]
    report.update(baselineMetrics=baseline[3],previewMetrics=score,attachmentChecks=best[4],
                  previewRecipeSha256=sem.digest(best[1]),previewRgbaSha256=sha256(best[2].tobytes()).hexdigest(),
                  previewRequest=best[0],socketsValidated=bool(socket_complete and acceptable(best)))
    assets.update({"diagnostic.png":best[2],"diagnostic-recipe.json":best[1]})
    gate=(acceptable(best) and socket_complete and auto.retained(score,baseline[3])
          and score["iou"]>=.90 and score["boundaryF1"]>=.90 and score["enclosedDifferencePixels"]==0)
    if not gate:
        report["status"]="diagnostic_only"
        return finish("new_sockets_required" if not socket_complete else "composition_gate_not_met")
    report["status"]="review_required"
    assets.update({"candidate.png":best[2],"candidate-recipe.json":best[1]})
    return finish(None)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("job","manifest","corpus","target-job","target","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    parser.add_argument("--recovery-sha",required=True)
    parser.add_argument("--original-constraints",type=Path)
    parser.add_argument("--revised-constraints",type=Path)
    parser.add_argument("--revised-sha")
    args=parser.parse_args()
    try:
        root=args.job.resolve().parent
        def evidence(entry):
            return tuple(native.read(memory.local(root,entry[k]),pilot.MAX_BYTES) for k in ("source","annotation"))
        read=lambda path:parts.read_json(path) if path else None
        result,assets=run(read(args.job),read(args.manifest),read(args.corpus),
            memory.component_loader(args.manifest),evidence,args.recovery_sha,
            read(args.target_job),native.read(args.target,pilot.MAX_BYTES),
            read(args.original_constraints),read(args.revised_constraints),args.revised_sha)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in assets.items():
            path=args.output/name
            if name.endswith(".png"):
                value.save(path,format="PNG")
            else:
                parts.write_json(path,value)
        parts.write_json(args.output/"experiment.json",result)
        print(json.dumps({"status":result["status"],"reason":result["reason"],
                          "resultSha256":result["resultSha256"]}))
        return 0 if result["status"]=="review_required" else 2
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Experimental composition failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
