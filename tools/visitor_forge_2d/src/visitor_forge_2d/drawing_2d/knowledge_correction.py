"""Bounded silhouette correction and reviewed, immutable feedback.

Only explicit 2D requests, reviewed component revisions and target masks.
No inferred anatomy, automatic approval, model training or runtime promotion.
"""
import argparse
from copy import deepcopy
import io
import json
from pathlib import Path

from PIL import Image

from . import knowledge_composition as comp
from . import knowledge_services as svc
from . import semantic_knowledge as sem

CONTRACT = "A7_CORRECTION_V1"
FEEDBACK = "A7_COMPOSITION_FEEDBACK_V1"
SCOPE = "composition-feedback"
MIN_GAIN = .01
MAX_RENDER = 25


def foreground(image):
    if image.mode not in ("RGBA","L","1"):
        raise ValueError("Target requires explicit alpha or grayscale mask")
    mask=image.getchannel("A") if image.mode=="RGBA" else image.convert("L")
    return {i for i,v in enumerate(mask.tobytes()) if v>=128}


def read_target(path,canvas):
    raw=svc.read_file(path)
    with Image.open(io.BytesIO(raw)) as image:
        if image.format!="PNG" or list(image.size)!=canvas or max(image.size)>256:
            raise ValueError("Expected explicit PNG mask matching canvas, <=256 px")
        points=foreground(image)
    if not points or len(points)==canvas[0]*canvas[1]:
        raise ValueError("Target must contain foreground and background")
    return points,svc.sha256(raw)


def iou(a,b):
    return len(a&b)/len(a|b) if a or b else 0.0


def pinned(request,plan):
    result=deepcopy(request)
    for slot,selected in zip(result["slots"],plan["selections"],strict=True):
        if slot["id"]!=selected["slot"] or selected["status"]!="selected":
            raise ValueError("Unresolved component")
        slot.update(knowledgeId=selected["knowledgeId"],revision=selected["revision"])
    return result


def revisions(plan):
    return [{"slot":s["slot"],"knowledgeId":s["knowledgeId"],
             "revision":s["revision"],"sourceSha256":s["sourceSha256"]}
            for s in plan["selections"]]


def render_score(request,retrieve,target,expected=None):
    plan=comp.plan(request,retrieve)
    if plan["status"]!="ready":
        raise ValueError("Composition has unresolved slots")
    if expected is not None and revisions(plan)!=expected:
        raise ValueError("Component revision changed during correction")
    image,_=comp.render(plan)
    return iou(foreground(image),target),plan,image


def proposals(box,step,w,h):
    x,y,r,b=box
    for dx,dy in ((step,0),(-step,0),(0,step),(0,-step)):
        candidate=[x+dx,y+dy,r+dx,b+dy]
        if 0<=candidate[0]<candidate[2]<=w and 0<=candidate[1]<candidate[3]<=h:
            yield candidate
    cx,cy=(x+r)/2,(y+b)/2
    for factor in (.9,1.1):
        candidate=[round(cx+(x-cx)*factor,6),round(cy+(y-cy)*factor,6),
                   round(cx+(r-cx)*factor,6),round(cy+(b-cy)*factor,6)]
        if 0<=candidate[0]<candidate[2]<=w and 0<=candidate[1]<candidate[3]<=h:
            yield candidate


def correct(request,retrieve,target,target_sha,budget=MAX_RENDER,learned=None):
    comp.validate_request(request)
    w,h=request["canvas"]
    if max(w,h)>256 or type(budget) is not int or not 2<=budget<=MAX_RENDER:
        raise ValueError("Correction budget or canvas exceeds limit")
    if (not sem.SHA.fullmatch(target_sha) or not target or len(target)>=w*h
            or any(type(i) is not int or not 0<=i<w*h for i in target)):
        raise ValueError("Invalid target identity or pixels")
    baseline,base_plan,base_image=render_score(request,retrieve,target)
    expected=revisions(base_plan)
    best_request=pinned(request,base_plan)
    best_score,best_plan,best_image=baseline,base_plan,base_image
    count=1
    history_used=None
    if learned is not None:
        candidate=feedback_request(learned,request,target_sha,expected)
        score,plan,image=render_score(candidate,retrieve,target,expected)
        count+=1
        if score>=baseline+MIN_GAIN:
            best_request,best_score,best_plan,best_image=candidate,score,plan,image
            history_used=sem.record(learned)["revision"]
    # One bounded coordinate-descent pass. Never alter component geometry or palette.
    step=max(1,round(min(w,h)*.03))
    for index in range(len(best_request["slots"])):
        if count>=budget:
            break
        start=deepcopy(best_request)
        for candidate_box in proposals(start["slots"][index]["box"],step,w,h):
            if count>=budget:
                break
            trial=deepcopy(start)
            trial["slots"][index]["box"]=candidate_box
            score,plan,image=render_score(trial,retrieve,target,expected)
            count+=1
            if score>best_score+1e-12:
                best_request,best_score,best_plan,best_image=trial,score,plan,image
    improved=best_score>=baseline+MIN_GAIN
    if not improved:
        best_request,best_score,best_plan,best_image=deepcopy(request),baseline,base_plan,base_image
        history_used=None
    result={"contract":CONTRACT,"projectId":request["projectId"],"assetId":request["id"],
            "requestSha256":sem.digest(request),"targetSha256":target_sha,
            "components":expected,"baselineIoU":round(baseline,8),
            "candidateIoU":round(best_score,8),"evaluations":count,
            "status":"improved_candidate" if improved else "unchanged",
            "candidateRequest":best_request,"candidateRecipeSha256":sem.digest(best_plan["recipe"]),
            "learnedRevision":history_used,"artApproved":False,"runtimePromotion":False}
    return result,best_image


def feedback_id(request,target_sha):
    return "feedback/"+sem.digest({"request":request,"targetSha256":target_sha})


def feedback_record(result,request,decision,expected_hash):
    # Call only on a freshly recomputed correction, never a supplied result file.
    if decision not in ("accept","reject") or sem.digest(result)!=expected_hash:
        raise ValueError("Review must identify the exact recomputed result")
    if result["requestSha256"]!=sem.digest(request) or result["status"]!="improved_candidate":
        raise ValueError("No improved correction to review")
    evidence={"reviewScope":SCOPE,"contract":FEEDBACK,"decision":decision,
              "requestSha256":result["requestSha256"],"targetSha256":result["targetSha256"],
              "resultSha256":expected_hash,"components":result["components"],
              "baselineIoU":result["baselineIoU"],"candidateIoU":result["candidateIoU"],
              "candidateRequest":result["candidateRequest"]}
    payload={"contract":sem.CONTRACT,"projectId":request["projectId"],
             "knowledgeId":feedback_id(request,result["targetSha256"]),
             "category":"other","label":"composition feedback "+request["id"],
             "tags":["composition","feedback",decision],"sourceSha256":result["targetSha256"],
             "evidence":evidence,"geometry":None,
             "reviewStatus":"reviewed" if decision=="accept" else "observed"}
    sem.record(payload)
    return payload


def feedback_request(payload,request,target_sha,expected):
    sem.record(payload)
    evidence=payload["evidence"]
    if (payload["projectId"]!=request["projectId"] or payload["knowledgeId"]!=feedback_id(request,target_sha)
            or payload["sourceSha256"]!=target_sha or payload["reviewStatus"]!="reviewed"
            or payload["geometry"] is not None or evidence.get("reviewScope")!=SCOPE
            or evidence.get("contract")!=FEEDBACK or evidence.get("decision")!="accept"
            or evidence.get("requestSha256")!=sem.digest(request)
            or evidence.get("targetSha256")!=target_sha or evidence.get("components")!=expected):
        raise ValueError("Feedback does not match current approved component revisions and target")
    candidate=deepcopy(evidence["candidateRequest"])
    comp.validate_request(candidate)
    # The only learned parameters are slot boxes and exact component pins.
    restored=deepcopy(candidate)
    if len(restored["slots"])!=len(request["slots"]):
        raise ValueError("Feedback changed slot count")
    for old,new,ref in zip(request["slots"],restored["slots"],expected,strict=True):
        if new.get("knowledgeId")!=ref["knowledgeId"] or new.get("revision")!=ref["revision"]:
            raise ValueError("Feedback changed component")
        new["box"]=old["box"]
        for key in ("knowledgeId","revision"):
            if key in old:
                new[key]=old[key]
            else:
                new.pop(key,None)
    if restored!=request:
        raise ValueError("Feedback changed non-placement parameters")
    return candidate


def load_feedback(conn,request,target_sha,revision):
    if not sem.SHA.fullmatch(revision):
        raise ValueError("Exact feedback revision required")
    with conn.cursor() as cur:
        cur.execute("""SELECT payload FROM a7_knowledge.visual_evidence
            WHERE project_id=%s AND knowledge_id=%s AND revision=%s
              AND vector_model=%s AND review_status='reviewed'""",
            (request["projectId"],feedback_id(request,target_sha),revision,sem.MODEL))
        row=cur.fetchone()
    if row is None or sem.record(row[0])["revision"]!=revision:
        raise ValueError("Missing or mismatched reviewed feedback")
    return row[0]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request",type=Path)
    parser.add_argument("target",type=Path)
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--records",type=Path)
    source.add_argument("--db",action="store_true")
    parser.add_argument("--budget",type=int,default=MAX_RENDER)
    parser.add_argument("--output",type=Path)
    history=parser.add_mutually_exclusive_group()
    history.add_argument("--feedback",type=Path)
    history.add_argument("--feedback-revision")
    parser.add_argument("--review",choices=("accept","reject"))
    parser.add_argument("--expected-result")
    parser.add_argument("--store-review",action="store_true")
    args=parser.parse_args()
    try:
        read=lambda path:json.loads(svc.read_file(path))
        request=comp.validate_request(read(args.request))
        target,sha=read_target(args.target,request["canvas"])
        if (bool(args.review)!=bool(args.expected_result)
                or args.store_review and (not args.db or not args.review)
                or args.feedback_revision and not args.db):
            raise ValueError("Explicit review/hash and DB required for persistence")
        learned=read(args.feedback) if args.feedback else None
        def run(retrieve,conn=None):
            prior=load_feedback(conn,request,sha,args.feedback_revision) if args.feedback_revision else learned
            result,image=correct(request,retrieve,target,sha,args.budget,prior)
            receipt={"result":result,"resultSha256":sem.digest(result)}
            if args.review:
                record=feedback_record(result,request,args.review,args.expected_result)
                receipt["feedback"]=record
                if args.store_review:
                    receipt["storedRevision"]=sem.store(conn,record)
            return receipt,image
        if args.db:
            with svc.database() as conn:
                receipt,image=run(comp.db_retriever(conn,request["projectId"]),conn)
        else:
            receipt,image=run(comp.local_retriever(read(args.records),request["projectId"]))
        if args.output:
            args.output.mkdir(parents=True,exist_ok=False)
            image.save(args.output/"candidate.png",format="PNG")
            with (args.output/"correction.json").open("x",encoding="utf-8") as out:
                json.dump(receipt,out,ensure_ascii=False,indent=2)
        print(json.dumps(receipt,ensure_ascii=False,allow_nan=False))
        return 0
    except Exception as exc:
        parser.exit(2,"A7 correction failed ("+type(exc).__name__+"); verify target, review and configuration.\n")


if __name__=="__main__":
    raise SystemExit(main())
