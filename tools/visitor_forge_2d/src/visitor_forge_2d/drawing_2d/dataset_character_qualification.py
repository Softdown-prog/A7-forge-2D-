"""V6.5: integrated frontal qualification; originals never overwritten."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from . import dataset_bridge as bridge
from . import dataset_character_pilot as pilot
from . import dataset_character_visual_review as visual
from . import dataset_character_refinement as refinement
from . import dataset_character_appearance as outfit
from . import dataset_character_rig as character
from . import native_visual_review as native
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts

RESULT="A7_CHARACTER_QUALIFICATION_V1"
POLICY={"maxTranslationPx":3,"maxRadiusGrowthPx":0,"radiusRoles":[],"maxTrials":24}


def repair_job(rig,appearance,spec):
    return {"contract":refinement.JOB,"rig":deepcopy(rig),"rigSha256":outfit.sha(rig),
            "appearance":deepcopy(appearance),"outfit":deepcopy(spec),**deepcopy(POLICY)}


def qualification(job,source,expected,load,runner):
    review=visual.run(job,source,expected,load)
    rows=[]
    assets={"visual-review.json":review}
    selected={}
    for case,old,diagnostic in zip(job["cases"],source["cases"],review["cases"],strict=True):
        cid=case["id"]
        prefix=cid+"/"
        row={"id":cid,"sourceStatus":old["status"],"sourceReason":old["reason"],
             "sourceFlags":diagnostic["flags"][:],"status":"blocked","reason":None,
             "selectedPngSha256":None,"refinementSha256":None}
        rows.append(row)
        flags=set(diagnostic["flags"])
        if old["status"]=="review_required" and not flags:
            raw=load(prefix+"candidate.png")
            row.update(status="unchanged",selectedPngSha256=bridge.digest(raw))
            selected[cid]=raw
            continue
        # No repair of semantic defects, model errors or disconnected
        # silhouettes without a diagnosed articulation. Radius changes
        # require a separate explicitly authorized V6.4 job.
        if flags-{"canvas_edge_contact","source_model_or_render_rejection"}:
            row["reason"]="unsupported_diagnostic"
            continue
        if old["status"] not in ("review_required","rejected_pose","rejected_equipment"):
            row["reason"]="no_renderable_prediction"
            continue
        read=lambda name:bridge.strict_json(load(prefix+name))
        receipt=read("character-models.json")
        if receipt["outfitHandoffSha256"] is None:
            row["reason"]="no_outfit_evidence"
            continue
        rig=read("rig.json")
        spec=read("appearance-inference.json")["outfit"]
        original=read("outfit-handoff.json")
        reason=original["reason"]
        if original["status"]=="rejected_equipment":
            failures=[c["reason"] for c in original["equipmentChecks"] if not c["passed"]]
            if failures and all(f=="equipment_clipped" for f in failures):
                reason="equipment_clipped"
        if "canvas_edge_contact" in flags:
            reason="canvas_edge_contact"
        if reason not in refinement.CLIP_REASONS:
            row["reason"]="geometry_requires_explicit_authorization"
            continue
        req=repair_job(rig,case["baseAppearance"],spec)
        result,outputs=refinement.run(req,sem.digest(req),runner)
        row["refinementSha256"]=result["resultSha256"]
        assets[cid+"/refinement.json"]=result
        for name,value in outputs.items():
            assets[cid+"/"+name]=value
        baseline=result["attempts"][0]
        if baseline["receiptSha256"]!=receipt["outfitHandoffSha256"] or baseline["reason"]!=reason:
            row["reason"]="original_render_not_reproduced"
            continue
        if result["status"]!="review_required" or result["selectedAttempt"]==0:
            row["reason"]="refinement_not_recovered"
            continue
        raw=outputs["candidate.png"]
        if bridge.digest(raw)!=result["candidatePngSha256"]:
            raise ValueError("Refinement PNG mismatch")
        metrics=visual.raster_metrics(bridge.rgba(raw,pilot.SIZE))
        if metrics["marginPx"]<=0 or metrics["components8"]!=1 or metrics["foregroundRgbCount"]<=1:
            row["reason"]="refined_raster_diagnostic"
            continue
        row.update(status="recovered",selectedPngSha256=bridge.digest(raw))
        selected[cid]=raw
    # Recheck the final set for duplicates after refinement, without
    # equating distinct pixels with aesthetic quality.
    hashes={k:bridge.digest(bridge.rgba(v,pilot.SIZE).tobytes()) for k,v in selected.items()}
    collisions=[[a,b] for i,a in enumerate(hashes) for b in list(hashes)[i+1:] if hashes[a]==hashes[b]]
    counts={s:sum(row["status"]==s for row in rows) for s in ("unchanged","recovered","blocked")}
    images={k:bridge.rgba(v,pilot.SIZE) for k,v in selected.items()}
    board=pilot.board([{**r,"status":r["status"]} for r in rows],images)
    assets["qualification-board.png"]=board
    report={"contract":RESULT,"pilotResultSha256":expected,"visualReviewSha256":review["resultSha256"],
            "models":deepcopy(job["models"]),"conditionSetSha256":source["conditionSetSha256"],
            "caseCount":len(rows),"counts":counts,"cases":rows,"exactRgbaCollisions":collisions,
            "boardSha256":bridge.digest(board),"policy":deepcopy(POLICY),
            "status":"technical_review_required" if not counts["blocked"] and not collisions else "blocked",
            "independentTestEvaluated":False,"neuralMultiView":False,"gameRuntimeTested":False,
            "qualityImprovementProven":False,"targetUsed":False,"artApproved":False,
            "trainingEligible":False,"runtimePromotion":False}
    return {**report,"resultSha256":sem.digest(report)},assets


def clipping_probe(job,source,load,runner):
    """Deliberately perturb one valid pilot, independently of natural coverage."""
    for case,row in zip(job["cases"],source["cases"],strict=True):
        if row["status"]!="review_required":
            continue
        prefix=case["id"]+"/"
        spec=bridge.strict_json(load(prefix+"appearance-inference.json"))["outfit"]
        if spec["equipment"]:
            continue
        rig=bridge.strict_json(load(prefix+"rig.json"))
        bounds=bridge.rgba(load(prefix+"candidate.png"),pilot.SIZE).getchannel("A").getbbox()
        # Move the complete rig exactly to the nearest edge. The renderer
        # must reject the edge, then recover using its unchanged gates.
        margins=[(bounds[0],-1,0),(pilot.SIZE-bounds[2],1,0),
                 (bounds[1],0,-1),(pilot.SIZE-bounds[3],0,1)]
        # A clipping probe must stay within the legacy recipe's center
        # and anchor domain; otherwise it tests a different failure.
        recipe=bridge.strict_json(load(prefix+"anatomy-recipe.json"))
        points=[p["primitive"]["center"] for p in recipe["parts"]]
        points.extend(p["anchor"] for p in recipe["parts"] if p["anchor"] is not None)
        feasible=[(margin,dx,dy) for margin,dx,dy in sorted(margins)
                  if margin>0 and all(abs(x+2*margin*dx/pilot.SIZE)<=.9
                                      and abs(y+2*margin*dy/pilot.SIZE)<=.9 for x,y in points)]
        if not feasible:
            continue
        margin,dx,dy=feasible[0]
        moved=deepcopy(rig)
        root=moved["bones"][0]["joint_offset"]
        root[0]+=2*margin*dx/pilot.SIZE
        root[1]+=2*margin*dy/pilot.SIZE
        request=repair_job(moved,case["baseAppearance"],spec)
        report,assets=refinement.run(request,sem.digest(request),runner)
        recovered=(report["attempts"][0]["reason"] in refinement.CLIP_REASONS
                   and report["status"]=="review_required" and report["selectedAttempt"]>0)
        result={"scope":"deliberate_synthetic_clipping_probe","caseId":case["id"],
                "sourceRigSha256":outfit.sha(rig),"injectedTranslationPx":[margin*dx,margin*dy],
                "refinementSha256":report["resultSha256"],"recovered":recovered,
                "initialReason":report["attempts"][0]["reason"],"naturalCaseCountChanged":False}
        return result,{"probe-refinement.json":report,**assets}
    return {"scope":"deliberate_synthetic_clipping_probe","recovered":False,
            "reason":"no_eligible_source","naturalCaseCountChanged":False},{}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ("pilot-dir","dataset-checkout","output"):
        p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--pilot-sha",required=True)
    p.add_argument("--probe-clipping",action="store_true")
    a=p.parse_args()
    try:
        root=a.pilot_dir.resolve(strict=True)
        def load(name):
            path=(root/name).resolve(strict=True)
            if not path.is_relative_to(root) or not path.is_file():
                raise ValueError("Evidence outside pilot directory")
            return native.read(path,bridge.MAX_PNG if name.endswith(".png") else bridge.MAX_JSON)
        job=bridge.strict_json(load("pilot-job.json"))
        source=bridge.strict_json(load("pilot.json"))
        def runner(rig,appearance,spec):
            return outfit.run(rig,outfit.sha(rig),{},appearance,spec,
                lambda r,d,s:character.backend(a.dataset_checkout,r,d,s),
                lambda r,i:outfit.equipment_backend(a.dataset_checkout,r,i))
        report,assets=qualification(job,source,a.pilot_sha,load,runner)
        assets["qualification.json"]=report
        probe=None
        if a.probe_clipping:
            probe,evidence=clipping_probe(job,source,load,runner)
            assets["probe.json"]=probe
            for name,value in evidence.items():
                assets["probe/"+name]=value
        a.output.mkdir(parents=True,exist_ok=False)
        for name,value in assets.items():
            path=a.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                with path.open("xb") as stream:
                    stream.write(value)
            else:
                parts.write_json(path,value)
        print(json.dumps({"status":report["status"],"counts":report["counts"],
                          "probe":probe,"resultSha256":report["resultSha256"]}))
        return 0 if report["status"]=="technical_review_required" and (probe is None or probe["recovered"]) else 3
    except (ValueError,TypeError,KeyError,OSError) as exc:
        p.exit(2,"Character qualification failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
