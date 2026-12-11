"""Offline, family-separated learning of reviewed 2D placement corrections."""
import argparse
from collections import defaultdict
from copy import deepcopy
from hashlib import sha256
import json
import math
from pathlib import Path
from statistics import median

from . import knowledge_composition as comp
from . import knowledge_correction as correction
from . import semantic_composition as composition
from . import semantic_critique as critique
from . import source_semantic_parts as parts
from . import native_visual_review as native
from . import visual_observation_v2 as pilot
from . import semantic_knowledge as sem

MANIFEST = "A7_CORRECTION_LEARNING_MANIFEST_V1"
CORPUS = "A7_REVIEWED_CORRECTIONS_V1"
MODEL = "A7_PLACEMENT_MEMORY_V1"
MAX_EXAMPLES = 64
MAX_SHIFT = .10
CONTEXT_RADIUS = .15
MAX_DISAGREEMENT = .025
MIN_FAMILIES = 2
EPS = 1e-6


def hashed(data,key):
    return {**data,key:sem.digest(data)}


def check(data,key,expected,contract):
    if (not isinstance(data,dict) or data.get("contract")!=contract
            or data.get(key)!=expected
            or sem.digest({k:v for k,v in data.items() if k!=key})!=expected
            or data.get("artApproved") is not False or data.get("runtimePromotion") is not False):
        raise ValueError("Artifact identity mismatch")


def context(slot,canvas):
    w,h=canvas
    x,y,r,b=slot["box"]
    return [(x+r)/(2*w),(y+b)/(2*h),(r-x)/w,(b-y)/h]


def role(slot):
    return slot["category"]+"/"+slot["role"]


def translations(result):
    a,b=result["baselineRequest"],result["candidateRequest"]
    comp.validate_request(a)
    comp.validate_request(b)
    restored=deepcopy(b)
    w,h=a["canvas"]
    samples=[]
    for old,new in zip(a["slots"],restored["slots"],strict=True):
        x,y,r,bottom=old["box"]
        u,v,s,t=new["box"]
        new["box"]=old["box"]
        if abs((s-u)-(r-x))>EPS or abs((t-v)-(bottom-y))>EPS:
            continue  # Scale corrections remain outside this first learning domain.
        dx,dy=(u-x)/w,(v-y)/h
        if EPS<math.hypot(dx,dy)<=MAX_SHIFT:
            samples.append({"slot":old["id"],"role":role(old),"context":context(old,a["canvas"]),
                            "delta":[dx,dy]})
    if restored!=a:
        raise ValueError("Correction changed non-placement parameters")
    return samples


def target_sources(manifest,corpus):
    reviews=parts.validate(corpus,manifest["corpusSha256"])
    mapping={r["reviewSha256"]:r["review"]["sourceSha256"] for r in reviews}
    return sorted({mapping[s["targetReviewSha256"]] for s in manifest["request"]["slots"]})


def build(spec,load):
    comp.fields(spec,{"contract","projectId","examples"})
    if spec["contract"]!=MANIFEST:
        raise ValueError("Unsupported correction learning manifest")
    project=comp.name(spec["projectId"])
    entries=spec["examples"]
    if not isinstance(entries,list) or not 1<=len(entries)<=MAX_EXAMPLES:
        raise ValueError("Expected 1..64 reviewed corrections")
    families,sources,targets={}, {}, set()
    rows=[]
    for entry in entries:
        comp.fields(entry,{"family","split","manifest","corpus","target","targetSha256",
                           "budget","decision","reviewedCritiqueSha256"})
        family=comp.name(entry["family"])
        split=entry["split"]
        if split not in parts.SPLITS or families.setdefault(family,split)!=split:
            raise ValueError("Family crosses splits")
        if entry["decision"] not in ("accept","reject"):
            raise ValueError("Explicit correction decision required")
        manifest,corpus,loader,target=load(entry)
        if manifest["request"]["projectId"]!=project:
            raise ValueError("Cross-project correction")
        source_ids=target_sources(manifest,corpus)
        for source in source_ids:
            if sources.setdefault(source,(family,split))!=(family,split):
                raise ValueError("Target source crosses families or splits")
        target_sha=entry["targetSha256"]
        if target_sha in targets:
            raise ValueError("Duplicate target mask")
        targets.add(target_sha)
        result,_=critique.critique(manifest,corpus,loader,target,target_sha,entry["budget"])
        if (result["status"]!="improved_candidate"
                or result.get("critiqueSha256")!=entry["reviewedCritiqueSha256"]
                or not critique.dominates(result["candidate"],result["baseline"])):
            raise ValueError("Exact reviewed improved critique required")
        samples=translations(result)
        # Rejected examples remain auditable, never become positive examples.
        rows.append({"family":family,"split":split,"decision":entry["decision"],
                     "targetSha256":target_sha,"targetSources":source_ids,
                     "critiqueSha256":entry["reviewedCritiqueSha256"],
                     "manifestSha256":sem.digest(manifest),
                     "samples":samples})
    rows.sort(key=lambda r:(r["split"],r["family"],r["targetSha256"]))
    return hashed({"contract":CORPUS,"projectId":project,"examples":rows,
                   "artApproved":False,"runtimePromotion":False},"corpusSha256")


def validated(data,expected):
    check(data,"corpusSha256",expected,CORPUS)
    comp.name(data["projectId"])
    rows=data["examples"]
    if not isinstance(rows,list) or not 1<=len(rows)<=MAX_EXAMPLES:
        raise ValueError("Invalid correction corpus size")
    families,sources,targets={}, {}, set()
    for row in rows:
        comp.fields(row,{"family","split","decision","targetSha256","targetSources",
                         "critiqueSha256","manifestSha256","samples"})
        family=comp.name(row["family"])
        split=row["split"]
        if split not in parts.SPLITS or families.setdefault(family,split)!=split:
            raise ValueError("Family crosses splits")
        if row["decision"] not in ("accept","reject"):
            raise ValueError("Invalid review decision")
        for key in ("targetSha256","critiqueSha256","manifestSha256"):
            if not isinstance(row[key],str) or not sem.SHA.fullmatch(row[key]):
                raise ValueError("Invalid correction hash")
        if row["targetSha256"] in targets:
            raise ValueError("Duplicate target")
        targets.add(row["targetSha256"])
        ids=row["targetSources"]
        if not isinstance(ids,list) or not 1<=len(ids)<=24:
            raise ValueError("Invalid target sources")
        for source in ids:
            if not isinstance(source,str) or not sem.SHA.fullmatch(source):
                raise ValueError("Invalid source hash")
            if sources.setdefault(source,(family,split))!=(family,split):
                raise ValueError("Source crosses splits")
        if not isinstance(row["samples"],list) or len(row["samples"])>24:
            raise ValueError("Invalid translation samples")
        seen=set()
        for sample in row["samples"]:
            comp.fields(sample,{"slot","role","context","delta"})
            sid=comp.name(sample["slot"])
            if sid in seen:
                raise ValueError("Duplicate slot sample")
            seen.add(sid)
            category,separator,name=sample["role"].partition("/")
            if not separator or category not in sem.CATEGORIES:
                raise ValueError("Invalid sample role")
            comp.name(name)
            ctx,delta=sample["context"],sample["delta"]
            if (not isinstance(ctx,list) or len(ctx)!=4 or not isinstance(delta,list) or len(delta)!=2
                    or any(not 0<=comp.number(v)<=1 for v in ctx)
                    or any(not -MAX_SHIFT<=comp.number(v)<=MAX_SHIFT for v in delta)
                    or not EPS<math.hypot(*delta)<=MAX_SHIFT+EPS):
                raise ValueError("Invalid translation vector")
    return rows


def fit(data,expected):
    rows=validated(data,expected)
    examples=[{"family":r["family"],**s} for r in rows
              if r["split"]=="train" and r["decision"]=="accept" for s in r["samples"]]
    support=defaultdict(set)
    for item in examples:
        support[item["role"]].add(item["family"])
    roles=sorted(key for key,families in support.items() if len(families)>=MIN_FAMILIES)
    return hashed({"contract":MODEL,"corpusSha256":expected,"projectId":data["projectId"],
                   "roles":roles,"examples":[e for e in examples if e["role"] in roles],
                   "artApproved":False,"runtimePromotion":False},"modelSha256")


def suggest(model,key,ctx):
    by_family={}
    for item in model["examples"]:
        if item["role"]!=key:
            continue
        distance=max(abs(a-b) for a,b in zip(item["context"],ctx,strict=True))
        if distance>CONTEXT_RADIUS:
            continue
        previous=by_family.get(item["family"])
        if previous is None or distance<previous[0]:
            by_family[item["family"]]=(distance,item["delta"])
    if len(by_family)<MIN_FAMILIES:
        return None
    values=[v[1] for v in by_family.values()]
    delta=[median(v[i] for v in values) for i in range(2)]
    if max(math.dist(v,delta) for v in values)>MAX_DISAGREEMENT or math.hypot(*delta)<=EPS:
        return None
    return {"delta":delta,"families":sorted(by_family)}


def evaluate(data,expected,split="validation"):
    if split not in ("validation","test"):
        raise ValueError("Expected held-out split")
    model=fit(data,expected)
    rows=validated(data,expected)
    groups=defaultdict(list)
    rejected_suggestions=0
    rejected_samples=0
    for row in rows:
        if row["split"]!=split:
            continue
        for sample in row["samples"]:
            prediction=suggest(model,sample["role"],sample["context"])
            if row["decision"]=="reject":
                rejected_samples+=1
                rejected_suggestions+=prediction is not None
                continue
            baseline=math.hypot(*sample["delta"])
            error=math.dist(prediction["delta"],sample["delta"]) if prediction else baseline
            groups[row["family"]].append((baseline,error,prediction is not None))
    flat=[v for group in groups.values() for v in group]
    count=len(flat)
    return {"modelSha256":model["modelSha256"],"split":split,"samples":count,
            "families":len(groups),"status":"measured" if count else "insufficient_reviewed_samples",
            "coverage":sum(v[2] for v in flat)/count if count else None,
            "zeroShiftMAE":sum(v[0] for v in flat)/count if count else None,
            "learnedShiftMAE":sum(v[1] for v in flat)/count if count else None,
            "familyMacroGain":sum(sum(v[0]-v[1] for v in group)/len(group)
                                  for group in groups.values())/len(groups) if groups else None,
            "rejectedSamples":rejected_samples,"suggestionsOnRejected":rejected_suggestions,
            "artApproved":False,"runtimePromotion":False}


def apply(data,expected,manifest,corpus,load,target_raw,target_sha,family):
    model=fit(data,expected)
    rows=validated(data,expected)
    family=comp.name(family)
    train=[r for r in rows if r["split"]=="train"]
    source_ids=set(target_sources(manifest,corpus))
    if (family in {r["family"] for r in train} or target_sha in {r["targetSha256"] for r in train}
            or source_ids.intersection(s for r in train for s in r["targetSources"])):
        raise ValueError("Prediction requires a target outside training families and sources")
    if manifest["request"]["projectId"]!=data["projectId"]:
        raise ValueError("Cross-project prediction")
    w,h=comp.dimensions(manifest["request"]["canvas"],256)
    if sha256(target_raw).hexdigest()!=target_sha:
        raise ValueError("Exact target hash required")
    target=native.binary(target_raw,[w,h])
    if native.count(target)==w*h:
        raise ValueError("Target requires background")
    base,request,selected=composition.build_with_context(manifest,corpus,load)
    if base["status"]!="ready":
        return {"status":"blocked","reason":"unresolved_composition","artApproved":False,
                "runtimePromotion":False},{}
    request=correction.pinned(request,base["composition"])
    baseline_image,_=composition.render(base)
    baseline=critique.measure(baseline_image,target)
    best=baseline
    best_request=deepcopy(request)
    best_plan=base["composition"]
    best_image=baseline_image
    expected_revisions=correction.revisions(best_plan)
    trials=[]
    for i,slot in enumerate(request["slots"]):
        prediction=suggest(model,role(slot),context(slot,[w,h]))
        if not prediction:
            continue
        dx,dy=prediction["delta"]
        trial=deepcopy(best_request)
        x,y,r,b=trial["slots"][i]["box"]
        candidate=[round(v,6) for v in (x+dx*w,y+dy*h,r+dx*w,b+dy*h)]
        if not 0<=candidate[0]<candidate[2]<=w or not 0<=candidate[1]<candidate[3]<=h:
            trials.append({"slot":slot["id"],"status":"outside_canvas"})
            continue
        trial["slots"][i]["box"]=candidate
        plan=comp.plan(trial,lambda s:[selected[s["id"]]])
        if plan["status"]!="ready" or correction.revisions(plan)!=expected_revisions:
            raise ValueError("Learned proposal changed component identity")
        image,_=comp.render(plan)
        score=critique.measure(image,target)
        accepted=critique.dominates(score,best)
        trials.append({"slot":slot["id"],"prediction":prediction,"metrics":score,"accepted":accepted})
        if accepted:
            best_request,best_plan,best_image,best=trial,plan,image,score
    changed=best is not baseline
    if changed and not critique.dominates(best,baseline):
        raise ValueError("Learned correction failed retention")
    report={"status":"improved_candidate" if changed else "unchanged",
            "modelSha256":model["modelSha256"],"targetSha256":target_sha,"family":family,
            "semanticPlanSha256":base["planSha256"],"baseline":baseline,"candidate":best,
            "baselineRecipeSha256":sem.digest(base["composition"]["recipe"]),
            "candidateRecipeSha256":sem.digest(best_plan["recipe"]),
            "candidateRequest":best_request,"trials":trials,
            "artApproved":False,"runtimePromotion":False,"sourcePixelsCopied":False}
    return hashed(report,"applicationSha256"),{"baseline.png":baseline_image,
            "candidate.png":best_image,"baseline-recipe.json":base["composition"]["recipe"],
            "candidate-recipe.json":best_plan["recipe"]}


def local(root,value):
    if not isinstance(value,str) or not value or Path(value).is_absolute():
        raise ValueError("Expected relative file path")
    path=(root/value).resolve()
    if not path.is_relative_to(root):
        raise ValueError("Path escapes manifest")
    return path


def component_loader(path):
    root=path.resolve().parent
    return lambda row:(parts.read_json(local(root,row["form"])),
                       native.read(local(root,row["source"]),pilot.MAX_BYTES))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    build_cmd=sub.add_parser("build")
    build_cmd.add_argument("manifest",type=Path)
    build_cmd.add_argument("--output",type=Path,required=True)
    for name in ("fit","evaluate","apply"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--corrections",required=True,type=Path)
        cmd.add_argument("--corrections-sha",required=True)
        cmd.add_argument("--output",required=True,type=Path)
        if name=="evaluate":
            cmd.add_argument("--split",choices=("validation","test"),default="validation")
        if name=="apply":
            for key in ("manifest","corpus","target"):
                cmd.add_argument("--"+key,required=True,type=Path)
            cmd.add_argument("--target-sha",required=True)
            cmd.add_argument("--family",required=True)
    args=parser.parse_args()
    try:
        if args.command=="build":
            root=args.manifest.resolve().parent
            def load(row):
                manifest=local(root,row["manifest"])
                return (parts.read_json(manifest),parts.read_json(local(root,row["corpus"])),
                        component_loader(manifest),native.read(local(root,row["target"]),pilot.MAX_BYTES))
            result=build(parts.read_json(args.manifest),load)
        else:
            data=parts.read_json(args.corrections)
            if args.command=="fit":
                result=fit(data,args.corrections_sha)
            elif args.command=="evaluate":
                result=evaluate(data,args.corrections_sha,args.split)
            else:
                result,artifacts=apply(data,args.corrections_sha,parts.read_json(args.manifest),
                    parts.read_json(args.corpus),component_loader(args.manifest),
                    native.read(args.target,pilot.MAX_BYTES),args.target_sha,args.family)
                args.output.mkdir(parents=True,exist_ok=False)
                for name,value in artifacts.items():
                    if name.endswith(".png"):
                        value.save(args.output/name,format="PNG")
                    else:
                        parts.write_json(args.output/name,value)
                parts.write_json(args.output/"application.json",result)
                return 2 if result["status"]=="blocked" else 0
        parts.write_json(args.output,result)
        print(json.dumps({"status":result.get("status","written"),"modelSha256":result.get("modelSha256")}))
        return 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Correction learning failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
