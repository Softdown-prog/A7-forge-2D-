"""Offline, resumable CPU campaign for organic models; no runtime deployment."""
import argparse
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import time

# Set before importing NumPy or spawning any training subprocess.
for variable in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[variable]="1"

from . import organic_geometry_training as geo
from . import organic_surface_training as surface
from . import organic_recipe_composition as comp
from . import dataset_bridge as bridge

SCHEMA="A7_ORGANIC_CAMPAIGN_V1"
STATE="A7_ORGANIC_CAMPAIGN_STATE_V1"
PROFILES={"wood-v1":"wood","foliage-v1":"canopy","rock-v1":"weathered-rock"}
MAX_STEPS=18
MAX_TIMEOUT=1800
MAX_INPUT=128*1024*1024
require=surface.require


def hash_file(path):
    h=sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1024*1024),b""):
            h.update(block)
    return h.hexdigest()


def atomic_json(path,value):
    temp=path.with_name("."+path.name+".tmp")
    with temp.open("wb") as f:
        f.write(surface.canonical(value)+b"\n")
        f.flush();os.fsync(f.fileno())
    os.replace(temp,path)


@contextmanager
def exclusive(root):
    # Linux VPS: advisory lock released on process death, not stale PID files.
    import fcntl
    with (root/".lock").open("a") as f:
        fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        try:
            yield
        finally:
            fcntl.flock(f,fcntl.LOCK_UN)


def source(spec,filename):
    require(set(spec)=={"path","sha256"} and isinstance(spec["path"],str),
            "invalid source")
    root=Path(spec["path"]).resolve(strict=True)
    require(root.is_dir(),"expected input directory")
    raw=surface.read(root,filename,32*surface.MAX_FILE)
    require(surface.digest(raw)==spec["sha256"],"source hash mismatch")
    return root,json.loads(raw)


def plan(spec):
    require(set(spec)=={"schema","corpus","surfaceBatches","profiles",
                         "evaluationSeed","timeoutSeconds"}
            and spec["schema"]==SCHEMA,"invalid campaign config")
    profiles=spec["profiles"]
    require(isinstance(profiles,list) and profiles and len(set(profiles))==len(profiles)
            and all(p in PROFILES for p in profiles),"invalid profiles")
    require(set(spec["surfaceBatches"])==set(profiles),"missing surface batch")
    seed=spec["evaluationSeed"]; timeout=spec["timeoutSeconds"]
    require(type(seed) is int and 0<=seed<2**64 and type(timeout) is int
            and 1<=timeout<=MAX_TIMEOUT,"invalid budget")
    corpus,_=source(spec["corpus"],"corpus.json")
    meta=geo.metadata(corpus,spec["corpus"]["sha256"])
    require(all(p in meta["config"]["profiles"] for p in profiles),"profile absent from corpus")
    steps=[]
    for profile in profiles:
        batch,bm=source(spec["surfaceBatches"][profile],"batch.json")
        domain=PROFILES[profile]
        contract=surface.PROFILES[surface.DOMAINS[domain][0]]
        require(bm["schema"]==contract[0] and bm["families"]==contract[3]
                and bm["recipes_only"] is False,"incompatible OOD batch")
        cp=["--corpus",str(corpus),"--corpus-sha",spec["corpus"]["sha256"]]
        bp=["--batch",str(batch),"--batch-sha",spec["surfaceBatches"][profile]["sha256"]]
        for kind,module,base,selector,extra in (
            ("surface","organic_surface_training",bp,["--domain",domain],[]),
            ("geometry","organic_geometry_training",cp,["--profile",profile],[]),
            ("distribution","organic_parameter_distribution",cp,["--profile",profile],
             ["--seed",str(seed)])):
            key=profile+"-"+kind
            steps.append({"id":key+"-fit","module":module,
                          "args":["fit",*base,*selector],"needs":None})
            steps.append({"id":key+"-evaluate","module":module,
                          "args":["evaluate",*base,*extra],"needs":key+"-fit"})
    require(len(steps)<=MAX_STEPS,"step budget exceeded")
    return steps


def execute(spec,config_hash,root,resume=False, *, stage_limit=MAX_STEPS):
    require(type(stage_limit) is int and 1<=stage_limit<=MAX_STEPS,"invalid stage limit")
    steps=plan(spec)
    root=Path(root).resolve()
    # Never create campaign outputs in an input corpus or batch.
    sources=[spec["corpus"],*spec["surfaceBatches"].values()]
    require(all(not root.is_relative_to(Path(s["path"]).resolve()) for s in sources),
            "campaign output inside input dataset")
    if resume:
        require(root.is_dir(),"campaign does not exist")
    else:
        root.mkdir(parents=True,exist_ok=False)
    with exclusive(root):
        state_path=root/"state.json"
        plan_hash=surface.digest(surface.canonical(steps))
        if resume:
            state=bridge.strict_json(state_path.read_bytes())
            require(state["schema"]==STATE and state["configSha256"]==config_hash
                    and state["planSha256"]==plan_hash and state["steps"]==[s["id"] for s in steps]
                    and state["status"] in ("running","failed","completed","waiting"),
                    "resume configuration mismatch")
        else:
            state={"schema":STATE,"configSha256":config_hash,"planSha256":plan_hash,
                   "steps":[s["id"] for s in steps],"completed":{},"status":"running",
                   "current":None,"artApproved":False,"runtimePromotion":False}
        completed=state["completed"]
        require(list(completed.keys())==sorted(completed.keys())
                or not resume,"invalid checkpoint ordering")
        expected_prefix={s["id"] for s in steps[:len(completed)]}
        require(set(completed)==expected_prefix,"non-prefix checkpoints")
        for key,record in completed.items():
            path=root/(key+".json")
            require(path.is_file() and not path.is_symlink()
                    and hash_file(path)==record["sha256"],"checkpoint hash mismatch: "+key)
        state.update(status="running",current=None)
        state.pop("failure",None)
        atomic_json(state_path,state)
        advanced=0
        for step in steps:
            key=step["id"]
            if key in completed:
                continue
            if advanced>=stage_limit:
                state.update(status="waiting",current=None)
                atomic_json(state_path,state)
                return state
            state["current"]=key
            atomic_json(state_path,state)
            print(json.dumps({"stage":key,"status":"running",
                              "completed":len(completed),"total":len(steps)}),flush=True)
            final=root/(key+".json")
            pending=root/("."+key+".pending.json")
            # An interrupted step may have written its result before state commit.
            # Preserve the orphan as evidence rather than treating it as a checkpoint.
            for path in (pending,final):
                if path.exists():
                    path.rename(root/(path.name+".orphan-"+str(time.time_ns())))
            command=[sys.executable,"-m","visitor_forge_2d."+step["module"],*step["args"]]
            if step["needs"]:
                parent=step["needs"]
                command += ["--model",str(root/(parent+".json")),
                            "--model-sha",completed[parent]["sha256"]]
            command += ["--output",str(pending)]
            start=time.monotonic()
            try:
                with (root/(key+".log")).open("ab") as log:
                    subprocess.run(command,check=True,timeout=spec["timeoutSeconds"],
                                   stdout=log,stderr=subprocess.STDOUT)
                require(pending.is_file() and pending.stat().st_size<=MAX_INPUT,
                        "missing or oversized result")
                data=bridge.strict_json(pending.read_bytes())
                require(data["artApproved"] is False and data["runtimePromotion"] is False,
                        "unexpected result flags")
                digest=hash_file(pending)
                pending.rename(final)
                completed[key]={"sha256":digest,"seconds":round(time.monotonic()-start,3)}
                advanced+=1
                atomic_json(state_path,state)
                print(json.dumps({"stage":key,"status":"completed",
                                  "completed":len(completed),"total":len(steps)}),flush=True)
            except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:
                state.update(status="failed",failure={"stage":key,"type":type(exc).__name__})
                atomic_json(state_path,state)
                raise
        state.update(status="completed",current=None)
        atomic_json(state_path,state)
        return state


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config",type=Path,required=True)
    parser.add_argument("--config-sha",required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--resume",action="store_true")
    parser.add_argument("--plan-only",action="store_true")
    parser.add_argument("--stage-limit",type=int,default=MAX_STEPS)
    a=parser.parse_args()
    try:
        spec=bridge.strict_json(comp.checked_file(a.config,a.config_sha,65536))
        if a.plan_only:
            print(json.dumps({"steps":plan(spec),"executionStarted":False}))
        else:
            print(json.dumps(execute(spec,a.config_sha,a.output,a.resume,stage_limit=a.stage_limit)))
    except (OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"organic campaign rejected: {exc}\n")


if __name__=="__main__":
    main()
