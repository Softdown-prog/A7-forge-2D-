"""Bounded offline orchestration of reviewed procedural 2D asset candidates."""
import argparse
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from . import knowledge_composition as comp
from . import knowledge_correction as correction
from . import semantic_composition as composition
from . import semantic_attachments as attachments
from . import semantic_critique as critique
from . import correction_learning as memory
from . import material_learning as materials
from . import native_visual_review as native
from . import source_semantic_parts as parts
from . import visual_observation_v2 as pilot
from . import semantic_knowledge as sem

JOB="A7_AUTONOMOUS_COMPOSITION_JOB_V1"
RESULT="A7_AUTONOMOUS_COMPOSITION_RESULT_V1"
MAX_SLOTS=8
MAX_RENDER=12
EPS=1e-6


def retained(candidate,baseline):
    return (candidate["iou"]>=baseline["iou"]-EPS
            and candidate["boundaryF1"]>=baseline["boundaryF1"]-EPS
            and candidate["enclosedDifferencePixels"]<=baseline["enclosedDifferencePixels"]
            and candidate["falseForegroundPixels"]+candidate["missingForegroundPixels"]
            <=baseline["falseForegroundPixels"]+baseline["missingForegroundPixels"])


def run(job,manifest,corpus,load,*,constraints=None,material_data=None,
        correction_data=None,target_raw=None):
    comp.fields(job,{"contract","manifestSha256","constraintsSha256","materialCorpusSha256",
                     "correctionCorpusSha256","targetSha256","family","materialSlots","budget"})
    if job["contract"]!=JOB or job["manifestSha256"]!=sem.digest(manifest):
        raise ValueError("Exact composition manifest required")
    family=comp.name(job["family"])
    budget=job["budget"]
    if type(budget) is not int or not 3<=budget<=MAX_RENDER:
        raise ValueError("Composition budget 3..12")
    w,h=comp.dimensions(manifest["request"]["canvas"],256)
    slots=manifest["request"]["slots"]
    if not isinstance(slots,list) or not 1<=len(slots)<=MAX_SLOTS:
        raise ValueError("Autonomous pilot supports 1..8 slots")
    for value,key in ((constraints,"constraintsSha256"),(material_data,"materialCorpusSha256"),
                      (correction_data,"correctionCorpusSha256"),(target_raw,"targetSha256")):
        if (value is None)!=(job[key] is None):
            raise ValueError("Optional artifact and hash must be supplied together")
    if len(slots)>1 and constraints is None:
        raise ValueError("Multi-slot job requires explicit attachment constraints")
    if constraints is not None and sem.digest(constraints)!=job["constraintsSha256"]:
        raise ValueError("Exact attachment specification required")
    target=None
    if target_raw is not None:
        if sha256(target_raw).hexdigest()!=job["targetSha256"]:
            raise ValueError("Exact target mask hash required")
        target=native.binary(target_raw,[w,h])
        if native.count(target)==w*h:
            raise ValueError("Target needs background")
    mapping=job["materialSlots"]
    if not isinstance(mapping,dict) or len(mapping)>64 or bool(mapping)!=(material_data is not None):
        raise ValueError("Explicit material slot map and corpus required together")
    for slot,label in mapping.items():
        comp.name(slot)
        comp.name(label)
    material_model=materials.fit(material_data,job["materialCorpusSha256"]) if material_data is not None else None
    correction_model=None
    if correction_data is not None:
        if target is None:
            raise ValueError("Learned corrections require a target mask")
        correction_model=memory.fit(correction_data,job["correctionCorpusSha256"])
        train=[r for r in memory.validated(correction_data,job["correctionCorpusSha256"]) if r["split"]=="train"]
        target_sources=set(memory.target_sources(manifest,corpus))
        if (family in {r["family"] for r in train} or job["targetSha256"] in {r["targetSha256"] for r in train}
                or target_sources.intersection(s for r in train for s in r["targetSources"])):
            raise ValueError("Correction target must be outside training families and sources")
    for model in (material_model,correction_model):
        if model is not None and model["projectId"]!=manifest["request"]["projectId"]:
            raise ValueError("Cross-project learned knowledge")

    base,request,selected=composition.build_with_context(manifest,corpus,load)
    report={"contract":RESULT,"jobSha256":sem.digest(job),"semanticPlanSha256":base["planSha256"],
            "corpusSha256":manifest["corpusSha256"],
            "materialModelSha256":material_model["modelSha256"] if material_model else None,
            "correctionModelSha256":correction_model["modelSha256"] if correction_model else None,
            "status":"blocked","reason":None,"baselineRecipeSha256":None,"candidateRecipeSha256":None,
            "baselineMetrics":None,"candidateMetrics":None,"attachmentChecks":None,
            "targetValidated":False,"trials":[],"evaluations":0,"maxEvaluations":budget,
            "artApproved":False,"runtimePromotion":False,"sourcePixelsCopied":False}
    artifacts={"semantic-plan.json":base}
    def finish(reason):
        report["reason"]=reason
        return {**report,"resultSha256":sem.digest(report)},artifacts
    if base["status"]!="ready":
        return finish("unresolved_semantic_composition")

    request=correction.pinned(request,base["composition"])
    revisions=correction.revisions(base["composition"])
    retrieve=lambda slot:[selected[slot["id"]]]
    used={layer["paletteSlot"] for item in selected.values() for layer in item["geometry"]["layers"]}
    if set(mapping)-used:
        raise ValueError("Material mapping contains unused palette slots")
    fills={}
    for slot,label in sorted(mapping.items()):
        if label not in material_model["profiles"]:
            return finish("unsupported_material:"+label)
        fills[slot]=materials.palette(material_model,label)
    edges=attachments.validate(constraints,manifest,request,selected) if constraints else []
    def checks(req):
        return attachments.measure(req,selected,constraints,edges) if constraints else None
    def render(req):
        if report["evaluations"]>=budget:
            raise ValueError("Render budget exhausted")
        plan=comp.plan(req,retrieve)
        if plan["status"]!="ready" or correction.revisions(plan)!=revisions:
            raise ValueError("Composition component identity changed")
        image,_=comp.render(plan)
        report["evaluations"]+=1
        return plan,image,critique.measure(image,target) if target is not None else None
    best_request=deepcopy(request)
    best_plan,best_image,best_score=render(best_request)
    baseline=best_score
    report["baselineRecipeSha256"]=sem.digest(best_plan["recipe"])
    report["baselineMetrics"]=baseline
    artifacts.update({"baseline.png":best_image,"baseline-recipe.json":best_plan["recipe"]})
    best_checks=checks(best_request)
    if best_checks is not None and not best_checks["passed"]:
        aligned,translations,reason=attachments.solve(best_request,selected,edges)
        if aligned is None:
            return finish("attachment_"+reason)
        verified=checks(aligned)
        report["attachmentChecks"]=verified
        if not verified["passed"]:
            return finish("attachment_constraints_unsatisfied")
        plan,image,score=render(aligned)
        report["trials"].append({"method":"attachment_alignment","translations":translations,
                                 "metrics":score,"accepted":True})
        best_request,best_plan,best_image,best_score,best_checks=aligned,plan,image,score,verified

    # Reserve one complete render for the material stage. Every correction
    # is scored on the actual composed image and all declared constraints.
    limit=budget-int(bool(fills))
    def attempt(index,box,method,evidence=None):
        nonlocal best_request,best_plan,best_image,best_score,best_checks
        if report["evaluations"]>=limit:
            return
        trial=deepcopy(best_request)
        trial["slots"][index]["box"]=box
        verified=checks(trial)
        entry={"method":method,"slot":trial["slots"][index]["id"],"box":box,
               "evidence":evidence,"accepted":False}
        report["trials"].append(entry)
        if verified is not None and not verified["passed"]:
            entry["reason"]="attachment_regression"
            return
        plan,image,score=render(trial)
        entry["metrics"]=score
        if critique.dominates(score,best_score):
            entry["accepted"]=True
            best_request,best_plan,best_image,best_score,best_checks=trial,plan,image,score,verified
        else:
            entry["reason"]="no_geometric_gain"
    if target is not None:
        for i in range(len(slots)):
            if report["evaluations"]>=limit:
                break
            slot=best_request["slots"][i]
            prediction=memory.suggest(correction_model,memory.role(slot),
                                     memory.context(slot,[w,h])) if correction_model else None
            if prediction:
                dx,dy=prediction["delta"]
                x,y,r,b=slot["box"]
                box=[round(v,6) for v in (x+dx*w,y+dy*h,r+dx*w,b+dy*h)]
                if 0<=box[0]<box[2]<=w and 0<=box[1]<box[3]<=h:
                    attempt(i,box,"learned_translation",prediction)
            start=best_request["slots"][i]["box"][:]
            for box in correction.proposals(start,max(1,round(min(w,h)*.03)),w,h):
                if report["evaluations"]>=limit:
                    break
                attempt(i,box,"local_geometry")
        report["candidateMetrics"]=best_score
        if (not retained(best_score,baseline) or best_score["iou"]<.90
                or best_score["boundaryF1"]<.90 or best_score["enclosedDifferencePixels"]!=0):
            report["attachmentChecks"]=best_checks
            return finish("target_geometry_below_gate")
        report["targetValidated"]=True
    if fills:
        styled=deepcopy(best_request)
        styled["palette"].update(fills)
        plan,image,score=render(styled)
        if image.getchannel("A").tobytes()!=best_image.getchannel("A").tobytes():
            return finish("palette_changed_alpha")
        verified=checks(styled)
        if verified is not None and not verified["passed"]:
            return finish("palette_attachment_regression")
        best_request,best_plan,best_image,best_score,best_checks=styled,plan,image,score,verified

    report.update(status="candidate",candidateRecipeSha256=sem.digest(best_plan["recipe"]),
                  candidateRgbaSha256=sha256(best_image.tobytes()).hexdigest(),
                  candidateMetrics=best_score,attachmentChecks=best_checks,
                  candidateRequest=best_request,components=revisions,learnedFills=fills)
    artifacts.update({"candidate.png":best_image,"candidate-recipe.json":best_plan["recipe"]})
    return finish(None)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("job","manifest","corpus","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    for key in ("constraints","materials","corrections","target"):
        parser.add_argument("--"+key,type=Path)
    args=parser.parse_args()
    try:
        read=lambda path:parts.read_json(path) if path is not None else None
        result,artifacts=run(read(args.job),read(args.manifest),read(args.corpus),
            memory.component_loader(args.manifest),constraints=read(args.constraints),
            material_data=read(args.materials),correction_data=read(args.corrections),
            target_raw=native.read(args.target,pilot.MAX_BYTES) if args.target else None)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in artifacts.items():
            if name.endswith(".png"):
                value.save(args.output/name,format="PNG")
            else:
                parts.write_json(args.output/name,value)
        parts.write_json(args.output/"result.json",result)
        print(json.dumps({"status":result["status"],"reason":result["reason"],"resultSha256":result["resultSha256"]}))
        return 2 if result["status"]=="blocked" else 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Autonomous composition failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
