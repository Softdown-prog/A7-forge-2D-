"""Propose isolated procedural components for missing reviewed shapes.

Never alters a semantic corpus, resolves a pin, approves a component or
changes a held-out benchmark result.
"""
import argparse
from copy import deepcopy
from pathlib import Path
import json

from . import knowledge_composition as comp
from . import semantic_composition as composition
from . import primitive_authoring as author
from . import source_semantic_parts as parts
from . import semantic_knowledge as sem
from . import native_visual_review as native
from . import visual_observation_v2 as pilot
from . import correction_learning as memory

JOB="A7_COMPONENT_RECOVERY_JOB_V1"
RESULT="A7_COMPONENT_RECOVERY_RESULT_V1"
MAX_MISSING=8
MISSING="no_shape_compatible_reviewed_component"


def source_form(receipt):
    """Reconstruct the exact S2 annotation form, not an invented part."""
    keys=("projectId","sourceSha256","sourceSize","box","partId","category","role")
    form={"contract":parts.FORM,**{k:deepcopy(receipt[k]) for k in keys}}
    if sem.digest(form)!=receipt["formSha256"]:
        raise ValueError("Source part form identity mismatch")
    return form


def recover(job,manifest,corpus,load_component,load_evidence):
    comp.fields(job,{"contract","manifestSha256","blockedPlanSha256","evidence"})
    if job["contract"]!=JOB or job["manifestSha256"]!=sem.digest(manifest):
        raise ValueError("Exact recovery manifest required")
    plan=composition.build(manifest,corpus,load_component)
    if plan["planSha256"]!=job["blockedPlanSha256"] or plan["status"]!="blocked":
        raise ValueError("Exact blocked semantic plan required")
    reviewed={r["reviewSha256"]:r for r in parts.validate(corpus,manifest["corpusSha256"])}
    slots={s["id"]:s for s in manifest["request"]["slots"]}
    missing=[s for s in plan["selections"] if s["status"]=="blocked"]
    eligible={s["slot"]:s for s in missing
              if s["reason"]==MISSING and "knowledgeId" not in slots[s["slot"]]}
    evidence=job["evidence"]
    if not isinstance(evidence,dict) or len(evidence)>MAX_MISSING or set(evidence)-eligible.keys():
        raise ValueError("Evidence must address only unpinned missing components")
    for slot,entry in evidence.items():
        comp.fields(entry,{"source","annotation","style"})
        style=entry["style"]
        comp.fields(style,{"knowledgeId","label","tags","paletteSlot","palette"})
        palette_slot=comp.name(style["paletteSlot"])
        request_palette=manifest["request"]["palette"]
        if palette_slot not in request_palette or style["palette"]!={palette_slot:request_palette[palette_slot]}:
            raise ValueError("Recovery style must use the explicitly requested palette")
        # Reject IDs already in the reviewed catalog; proposals must remain separate.
        if style["knowledgeId"] in {r["knowledgeId"] for r in plan["library"]}:
            raise ValueError("Recovery knowledgeId already in reviewed catalog")
    ids=[e["style"]["knowledgeId"] for e in evidence.values()]
    if len(set(ids))!=len(ids):
        raise ValueError("Recovery proposal IDs must be distinct")

    rows=[]
    artifacts={"blocked-semantic-plan.json":plan}
    for selection in missing:
        sid=selection["slot"]
        row={"slot":sid,"selectionReason":selection["reason"],
             "targetReviewSha256":selection["targetReviewSha256"],"status":"not_attempted"}
        if sid not in eligible:
            row["reason"]="pinned_or_ambiguous_component_requires_operator"
        elif sid not in evidence:
            row["reason"]="missing_explicit_native_evidence"
        else:
            entry=evidence[sid]
            target=reviewed[selection["targetReviewSha256"]]
            receipt=target["review"]
            form=source_form(receipt)
            raw,annotation=load_evidence(entry)
            result,outputs=author.author(form,raw,annotation,selection["targetReviewSha256"],entry["style"])
            row.update(status="review_required" if result["status"]=="candidate" else "shape_below_gate",
                       sourceSplit=target["split"],sourceFamily=target["family"],
                       sourceSha256=receipt["sourceSha256"],
                       authoringSha256=result["authoringSha256"],
                       candidateReceiptSha256=result["componentReceiptSha256"],
                       selectedMethod=result["selectedMethod"],metrics=result.get("metrics"),
                       targetConditioned=True,trainingEligible=False)
            artifacts[sid+"/authoring.json"]=result
            for name,value in outputs.items():
                artifacts[sid+"/"+name]=value
        rows.append(row)
    result={"contract":RESULT,"jobSha256":sem.digest(job),"semanticPlanSha256":plan["planSha256"],
            "corpusSha256":manifest["corpusSha256"],"status":"review_required" if any(
                row["status"]=="review_required" for row in rows) else "blocked",
            "compositionStatus":"blocked","proposals":rows,"catalogModified":False,
            "benchmarkModified":False,"sourcePixelsCopied":False,
            "artApproved":False,"runtimePromotion":False}
    return {**result,"resultSha256":sem.digest(result)},artifacts


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("job","manifest","corpus","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    args=parser.parse_args()
    try:
        root=args.job.resolve().parent
        def evidence(entry):
            return tuple(native.read(memory.local(root,entry[k]),pilot.MAX_BYTES)
                         for k in ("source","annotation"))
        result,artifacts=recover(parts.read_json(args.job),parts.read_json(args.manifest),
            parts.read_json(args.corpus),memory.component_loader(args.manifest),evidence)
        args.output.mkdir(parents=True,exist_ok=False)
        for name,value in artifacts.items():
            path=args.output/name
            path.parent.mkdir(parents=True,exist_ok=True)
            if name.endswith(".png"):
                value.save(path,format="PNG")
            else:
                parts.write_json(path,value)
        parts.write_json(args.output/"recovery.json",result)
        print(json.dumps({"status":result["status"],"resultSha256":result["resultSha256"]}))
        return 2 if result["status"]=="blocked" else 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Component recovery failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
