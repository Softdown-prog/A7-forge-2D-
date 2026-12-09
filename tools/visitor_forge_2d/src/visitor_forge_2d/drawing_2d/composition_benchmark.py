"""Private offline V3.5 benchmark with held-out families and paired ablations."""
import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import time

from . import autonomous_composition as auto
from . import correction_learning as memory
from . import knowledge_composition as comp
from . import material_learning as materials
from . import native_visual_review as native
from . import semantic_critique as critique
from . import semantic_knowledge as sem
from . import source_semantic_parts as parts
from . import visual_observation_v2 as pilot

MANIFEST="A7_COMPOSITION_BENCHMARK_V1"
RESULT="A7_COMPOSITION_BENCHMARK_RESULT_V1"
MODES=("without_global_target","with_global_target")
MAX_CASES=8


def read(path):
    return parts.read_json(path)


def load_case(root,case,project,split,corpus_sha):
    comp.fields(case,{"id","family","job","jobSha256","manifest","corpus","constraints",
                      "materials","corrections","target"})
    family=comp.name(case["family"])
    comp.name(case["id"])
    def resolve(key):
        value=case[key]
        return memory.local(root,value) if value is not None else None
    def optional(key):
        path=resolve(key)
        return read(path) if path is not None else None
    job=read(resolve("job"))
    if sem.digest(job)!=case["jobSha256"] or job["family"]!=family or job["targetSha256"] is None:
        raise ValueError("Exact frozen benchmark job and target required")
    manifest_path=resolve("manifest")
    manifest=read(manifest_path)
    corpus=read(resolve("corpus"))
    if manifest["corpusSha256"]!=corpus_sha or manifest["request"]["projectId"]!=project:
        raise ValueError("Benchmark requires one frozen semantic corpus and project")
    rows=parts.validate(corpus,corpus_sha)
    by_hash={r["reviewSha256"]:r for r in rows}
    targets=[by_hash[s["targetReviewSha256"]] for s in manifest["request"]["slots"]]
    if not targets or any(r["split"]!=split or r["family"]!=family for r in targets):
        raise ValueError("Target parts must belong to the declared held-out family and split")
    sources={r["review"]["sourceSha256"] for r in targets}
    constraints=optional("constraints")
    mat=optional("materials")
    corr=optional("corrections")
    target=native.read(resolve("target"),pilot.MAX_BYTES)
    if sha256(target).hexdigest()!=job["targetSha256"]:
        raise ValueError("Benchmark target identity mismatch")
    for data,key in ((constraints,"constraintsSha256"),(mat,"materialCorpusSha256"),
                     (corr,"correctionCorpusSha256")):
        if (data is None)!=(job[key] is None):
            raise ValueError("Benchmark artifact/hash mismatch")
    if constraints is not None and sem.digest(constraints)!=job["constraintsSha256"]:
        raise ValueError("Benchmark constraints identity mismatch")
    if mat is not None:
        train=[r for r in materials.validated(mat,job["materialCorpusSha256"]) if r["split"]=="train"]
        if family in {r["family"] for r in train} or sources.intersection(
                r["sample"]["sourceSha256"] for r in train):
            raise ValueError("Material training leakage")
    if corr is not None:
        train=[r for r in memory.validated(corr,job["correctionCorpusSha256"]) if r["split"]=="train"]
        if (family in {r["family"] for r in train}
                or sources.intersection(s for r in train for s in r["targetSources"])
                or job["targetSha256"] in {r["targetSha256"] for r in train}):
            raise ValueError("Correction training leakage")
    if sem.digest(manifest)!=job["manifestSha256"]:
        raise ValueError("Benchmark manifest identity mismatch")
    mask=native.binary(target,manifest["request"]["canvas"])
    if native.count(mask)==mask.width*mask.height:
        raise ValueError("Benchmark mask needs background")
    return job,manifest,corpus,memory.component_loader(manifest_path),constraints,mat,corr,target,sources


def preflight(spec,root):
    comp.fields(spec,{"contract","projectId","split","semanticCorpusSha256","timeoutSeconds","cases"})
    if spec["contract"]!=MANIFEST or spec["split"] not in ("validation","test"):
        raise ValueError("Expected held-out benchmark manifest")
    project=comp.name(spec["projectId"])
    timeout=spec["timeoutSeconds"]
    if type(timeout) is not int or not 5<=timeout<=90:
        raise ValueError("Benchmark timeout 5..90 seconds per mode")
    cases=spec["cases"]
    if not isinstance(cases,list) or not 1<=len(cases)<=MAX_CASES:
        raise ValueError("Expected 1..8 benchmark cases")
    ids,targets=set(),set()
    owners={}
    # Freeze all inputs before the first execution. Recheck in each worker.
    shared=None
    for case in cases:
        job,*_,sources=load_case(root,case,project,spec["split"],spec["semanticCorpusSha256"])
        if case["id"] in ids or job["targetSha256"] in targets:
            raise ValueError("Duplicate benchmark id or target")
        ids.add(case["id"])
        targets.add(job["targetSha256"])
        for source in sources:
            if owners.setdefault(source,case["family"])!=case["family"]:
                raise ValueError("Benchmark source crosses families")
        model_hashes=(job["materialCorpusSha256"],job["correctionCorpusSha256"],job["budget"])
        if shared is None:
            shared=model_hashes
        elif shared!=model_hashes:
            raise ValueError("Use the same learned corpora and budget across cases")
    return cases


def assess(mode,loaded):
    job,manifest,corpus,loader,constraints,mat,corr,target,_=loaded
    if mode not in MODES:
        raise ValueError("Invalid benchmark mode")
    request=deepcopy(job)
    if mode=="without_global_target":
        request.update(targetSha256=None,correctionCorpusSha256=None)
    result,assets=auto.run(request,manifest,corpus,loader,constraints=constraints,
                           material_data=mat,correction_data=corr if mode==MODES[1] else None,
                           target_raw=target if mode==MODES[1] else None)
    # Score the no-global-mask result only after generation has finished.
    mask=native.binary(target,manifest["request"]["canvas"])
    baseline=critique.measure(assets["baseline.png"],mask) if "baseline.png" in assets else None
    candidate=critique.measure(assets["candidate.png"],mask) if "candidate.png" in assets else None
    if (result["status"]=="candidate")!=(candidate is not None):
        raise ValueError("Inconsistent candidate evidence")
    gate=bool(candidate is not None and candidate["iou"]>=.90 and candidate["boundaryF1"]>=.90
              and candidate["enclosedDifferencePixels"]==0
              and (result["attachmentChecks"] is None or result["attachmentChecks"]["passed"]))
    return {"mode":mode,"status":result["status"],"reason":result["reason"],
            "baseline":baseline,"candidate":candidate,"geometryGate":gate,
            "compositionResultSha256":result["resultSha256"],"evaluations":result["evaluations"],
            "candidateRecipeSha256":result["candidateRecipeSha256"],
            "artApproved":False,"runtimePromotion":False}, {"composition-result.json":result,**assets}


def peak_rss():
    # Linux reports KiB; Darwin reports bytes. Never label cumulative child RSS
    # or a platform-dependent unit as per-case memory.
    if sys.platform not in ("linux","darwin"):
        return None
    import resource
    value=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(value/(1024 if sys.platform=="linux" else 1024**2),3)


def worker(path,expected,case_id,mode,output):
    spec=read(path)
    if sem.digest(spec)!=expected:
        raise ValueError("Frozen benchmark identity mismatch")
    matches=[c for c in spec["cases"] if c["id"]==case_id]
    if len(matches)!=1:
        raise ValueError("Unknown benchmark case")
    started=time.perf_counter()
    loaded=load_case(path.resolve().parent,matches[0],spec["projectId"],spec["split"],spec["semanticCorpusSha256"])
    report,assets=assess(mode,loaded)
    output.mkdir(parents=True,exist_ok=False)
    for name,value in assets.items():
        if name.endswith(".png"):
            value.save(output/name,format="PNG")
        else:
            parts.write_json(output/name,value)
    report.update(wallSeconds=round(time.perf_counter()-started,6),peakRssMiB=peak_rss())
    parts.write_json(output/"measurement.json",report)
    return 0


def summarize(rows):
    summary={}
    for mode in MODES:
        subset=[r for r in rows if r["mode"]==mode]
        groups=defaultdict(list)
        decided=[r for r in subset if r.get("candidate") is not None]
        for row in subset:
            groups[row["family"]].append(int(row.get("geometryGate",False)))
        # All attempted cases count, including timeouts, errors and blocked results.
        n=len(subset)
        summary[mode]={"attempted":n,"statuses":dict(Counter(r["status"] for r in subset)),
                       "candidateCoverage":len(decided)/n if n else None,
                       "geometryPassRate":sum(r.get("geometryGate",False) for r in subset)/n if n else None,
                       "familyMacroPassRate":sum(sum(g)/len(g) for g in groups.values())/len(groups) if groups else None,
                       "meanIoUOfEmitted":sum(r["candidate"]["iou"] for r in decided)/len(decided) if decided else None,
                       "meanBoundaryF1OfEmitted":sum(r["candidate"]["boundaryF1"] for r in decided)/len(decided) if decided else None,
                       "maxPeakRssMiB":max((r["peakRssMiB"] for r in subset if r.get("peakRssMiB") is not None),default=None),
                       "totalWallSeconds":round(sum(r.get("wallSeconds",0) for r in subset),6)}
    by_id=defaultdict(dict)
    for row in rows:
        by_id[row["id"]][row["mode"]]=row
    paired=[(m[MODES[0]]["candidate"]["iou"],m[MODES[1]]["candidate"]["iou"])
            for m in by_id.values() if all(m.get(k,{}).get("candidate") is not None for k in MODES)]
    return {"modes":summary,"pairedEmittedCases":len(paired),
            "pairedMeanIoUGain":sum(b-a for a,b in paired)/len(paired) if paired else None}


def run(path,output):
    spec=read(path)
    identity=sem.digest(spec)
    cases=preflight(spec,path.resolve().parent)
    output.mkdir(parents=True,exist_ok=False)
    rows=[]
    for case in cases:
        for mode in MODES:
            directory=output/case["id"]/mode
            started=time.perf_counter()
            try:
                process=subprocess.run([sys.executable,"-m","visitor_forge_2d.composition_benchmark",
                    "_worker",str(path.resolve()),identity,case["id"],mode,str(directory.resolve())],
                    timeout=spec["timeoutSeconds"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                    check=False)
                if process.returncode==0:
                    row=read(directory/"measurement.json")
                else:
                    row={"mode":mode,"status":"error","exitCode":process.returncode}
            except subprocess.TimeoutExpired:
                row={"mode":mode,"status":"timed_out"}
            row.update(id=case["id"],family=case["family"],
                       wallSeconds=round(time.perf_counter()-started,6))
            rows.append(row)
    report={"contract":RESULT,"benchmarkSha256":identity,"split":spec["split"],
            "familyCount":len({c["family"] for c in cases}),"rows":rows,
            "summary":summarize(rows),"artApproved":False,"runtimePromotion":False}
    report["reportSha256"]=sem.digest(report)
    parts.write_json(output/"benchmark.json",report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    commands=parser.add_subparsers(dest="command",required=True)
    batch=commands.add_parser("run")
    batch.add_argument("manifest",type=Path)
    batch.add_argument("--output",type=Path,required=True)
    child=commands.add_parser("_worker")
    child.add_argument("manifest",type=Path)
    child.add_argument("expected")
    child.add_argument("case_id")
    child.add_argument("mode",choices=MODES)
    child.add_argument("output",type=Path)
    args=parser.parse_args()
    try:
        if args.command=="_worker":
            return worker(args.manifest,args.expected,args.case_id,args.mode,args.output)
        report=run(args.manifest,args.output)
        print(json.dumps({"reportSha256":report["reportSha256"],"summary":report["summary"]}))
        return 1 if any(r["status"] in ("error","timed_out") for r in report["rows"]) else 0
    except (ValueError,TypeError,KeyError,OSError) as exc:
        parser.exit(2,"Composition benchmark failed ("+type(exc).__name__+")\n")


if __name__=="__main__":
    raise SystemExit(main())
