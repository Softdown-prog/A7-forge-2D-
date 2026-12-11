"""Explicit, offline handoff of a frozen A7 neural campaign to external CPU jobs."""
import argparse
import json
import math
import os
from pathlib import Path

from . import neural as n
from . import neural_backup as backup
from . import neural_engine as eng
from . import neural_incremental as inc

BASE = "A7_NEURAL_EXCHANGE_BASE_V1"
CANDIDATE = "A7_NEURAL_EXCHANGE_CANDIDATE_V1"
MAX_BYTES = 2 * 1024**2
MAX_ADVANCE = 480
EPS = 1e-10


def envelope(contract, payload):
    body = {"contract": contract, **payload}
    return {**body, "sha256": n.digest(body)}


def verify(obj, contract, keys):
    if not isinstance(obj, dict) or set(obj) != {"contract","sha256",*keys}:
        raise ValueError("Unexpected exchange fields")
    if obj["contract"] != contract or obj["sha256"] != n.digest(
            {k:v for k,v in obj.items() if k!="sha256"}):
        raise ValueError("Exchange hash or contract mismatch")


def freeze(data, checkpoint, limit):
    inc.validate(data)
    if data.get("model") != n.MODEL:
        raise ValueError("Unsupported dataset model")
    if checkpoint is not None:
        backup.validate(data, checkpoint)
        if checkpoint.get("engine") != eng.ENGINE:
            raise ValueError("Convert legacy checkpoint on VPS first")
    elif data.get("incremental"):
        raise ValueError("Expanded dataset requires a base checkpoint")
    step = checkpoint["step"] if checkpoint else 0
    if type(limit) is not int or not step < limit <= min(100000, step+MAX_ADVANCE):
        raise ValueError("Invalid external campaign limit")
    return envelope(BASE, {"dataset":data,"checkpoint":checkpoint,"limit":limit})


def check_base(base):
    verify(base,BASE,("dataset","checkpoint","limit"))
    rebuilt = freeze(base["dataset"],base["checkpoint"],base["limit"])
    if rebuilt["sha256"] != base["sha256"]:
        raise ValueError("Invalid base")
    return base["checkpoint"]


def evaluate(base, candidate):
    """Recompute MSE with the standard-library engine, never trust remote metrics."""
    previous = check_base(base)
    verify(candidate,CANDIDATE,("baseSha256","checkpoint"))
    if candidate["baseSha256"] != base["sha256"]:
        raise ValueError("Candidate belongs to another base")
    data, cp = base["dataset"],candidate["checkpoint"]
    backup.validate(data,cp)
    start = previous["step"] if previous else 0
    if cp.get("engine") != eng.ENGINE or not start < cp["step"] <= base["limit"]:
        raise ValueError("Invalid external successor")
    rows = [x for _,x in data["validation"]]
    initial = eng.PythonEngine(previous["weights"] if previous else eng.initial_weights(n.SEED)).loss(rows)
    final = eng.PythonEngine(cp["weights"]).loss(rows)
    baseline = previous["initialValidationMSE"] if previous else initial
    if not math.isclose(cp["validationMSE"],final,rel_tol=0,abs_tol=EPS):
        raise ValueError("Reported validation metric does not match weights")
    if not math.isclose(cp["initialValidationMSE"],baseline,rel_tol=0,abs_tol=EPS):
        raise ValueError("Initial baseline changed")
    if final > initial + EPS:
        raise ValueError("External candidate worsens frozen validation")
    if data.get("incremental"):
        retention = previous["retentionBaselineMSE"]
        if cp.get("retentionBaselineMSE") != retention or final > retention+inc.RETENTION_TOLERANCE:
            raise ValueError("External candidate violates retention")
    elif "retentionBaselineMSE" in cp:
        raise ValueError("Unexpected retention metadata")
    return {"baseSha256":base["sha256"],"candidateSha256":candidate["sha256"],
            "datasetSha256":n.digest(data),"baseStep":start,"candidateStep":cp["step"],
            "previousValidationMSE":initial,"validationMSE":final,
            "artApproved":False,"runtimePromotion":False}


def advance(base, candidate=None, steps=10, backend=None):
    previous = check_base(base)
    if candidate is not None:
        evaluate(base,candidate)
        previous = candidate["checkpoint"]
    result = n.train(base["dataset"],previous,steps,base["limit"],backend=backend)
    successor = envelope(CANDIDATE,{"baseSha256":base["sha256"],"checkpoint":result})
    evaluate(base,successor)
    if not inc.acceptable(result,previous,False):
        raise ValueError("Retention rejected")
    return successor


def read(path):
    with Path(path).open("rb") as stream:
        raw=stream.read(MAX_BYTES+1)
    if not 0<len(raw)<=MAX_BYTES:
        raise ValueError("Exchange file exceeds budget")
    return json.loads(raw)


def write(path, value):
    raw=json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False).encode()
    if not 0<len(raw)<=MAX_BYTES:
        raise ValueError("Exchange file exceeds budget")
    # Never overwrite previous checkpoints, including on mounted Drive.
    with os.fdopen(os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600),"wb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())


def current(schedule):
    with schedule.queue.transaction() as conn:
        row=conn.execute("SELECT data,checkpoint,steps,running,backup_step FROM neural_schedule WHERE id=1").fetchone()
        if row["running"] or conn.execute("SELECT count(*) FROM jobs WHERE status='running'").fetchone()[0]:
            raise ValueError("Stop and drain worker before handoff")
        data,cp=(json.loads(row[k]) if row[k] is not None else None for k in ("data","checkpoint"))
        if (data is None)!=(cp is None) or row["steps"]!=(cp["step"] if cp else 0):
            raise ValueError("Inconsistent campaign")
        if backup.enabled() and row["backup_step"]<row["steps"]:
            raise ValueError("Archive pending checkpoint before handoff")
        return data,cp


def export(schedule, steps):
    data,cp=current(schedule)
    if data is None:
        data=n.capture_dataset()
    if data is None:
        raise ValueError("Insufficient distinct descriptors")
    if type(steps) is not int or not 1<=steps<=MAX_ADVANCE:
        raise ValueError("Invalid handoff budget")
    return freeze(data,cp,min(schedule.total,(cp["step"] if cp else 0)+steps))


def accept(schedule, base, candidate, expected_sha):
    """Operator-only, called under the same exclusive worker lock as restore."""
    report=evaluate(base,candidate)
    if expected_sha!=report["candidateSha256"]:
        raise ValueError("Explicit candidate hash required")
    data,cp=current(schedule)
    if n.digest(cp)!=n.digest(base["checkpoint"]):
        raise ValueError("Stale base: VPS campaign advanced")
    if data is None:
        data=n.capture_dataset()
    if data is None or n.digest(data)!=n.digest(base["dataset"]):
        raise ValueError("Stale dataset: export a fresh base")
    result=candidate["checkpoint"]
    if result["step"]>schedule.total:
        raise ValueError("Candidate exceeds local campaign budget")
    # Recheck exact base inside the write transaction. Backup remains pending
    # until the existing worker archives the newly committed state.
    with schedule.queue.transaction() as conn:
        row=conn.execute("SELECT data,checkpoint,steps,running,backup_step FROM neural_schedule WHERE id=1").fetchone()
        stored=json.loads(row["checkpoint"]) if row["checkpoint"] else None
        stored_data=json.loads(row["data"]) if row["data"] else None
        if (row["running"] or n.digest(stored)!=n.digest(cp)
                or row["steps"]!=(cp["step"] if cp else 0)
                or (cp is not None and n.digest(stored_data)!=n.digest(data))
                or (cp is None and stored_data is not None)
                or (backup.enabled() and row["backup_step"]<row["steps"])):
            raise ValueError("Campaign changed during import")
        conn.execute("""UPDATE neural_schedule SET data=?,checkpoint=?,steps=?,
            result='external_candidate_imported',next_at=0 WHERE id=1""",
            (json.dumps(data,allow_nan=False),json.dumps(result,allow_nan=False),result["step"]))
    return {**report,"imported":True,"backupPending":backup.enabled()}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    exp=sub.add_parser("export")
    exp.add_argument("--steps",type=int,default=480)
    exp.add_argument("--output",type=Path,required=True)
    job=sub.add_parser("train")
    job.add_argument("--base",type=Path,required=True)
    job.add_argument("--resume",type=Path)
    job.add_argument("--steps",type=int,default=10)
    job.add_argument("--output",type=Path,required=True)
    for name in ("inspect","accept"):
        cmd=sub.add_parser(name)
        cmd.add_argument("--base",type=Path,required=True)
        cmd.add_argument("--candidate",type=Path,required=True)
        if name=="accept":
            cmd.add_argument("--accept-sha",required=True)
    args=parser.parse_args()
    try:
        if args.command=="train":
            base=read(args.base)
            result=advance(base,read(args.resume) if args.resume else None,args.steps)
            write(args.output,result)
            report=evaluate(base,result)
        elif args.command=="inspect":
            report=evaluate(read(args.base),read(args.candidate))
        else:
            from .queue import Queue
            from .worker import lock
            queue=Queue(Path(os.environ.get("A7_RUNTIME_STATE","/var/lib/a7-runtime")))
            with lock(queue.root/"worker.lock"):
                queue.initialize()
                schedule=n.Schedule(queue)
                if args.command=="export":
                    result=export(schedule,args.steps)
                    write(args.output,result)
                    report={"baseSha256":result["sha256"],"limit":result["limit"]}
                else:
                    report=accept(schedule,read(args.base),read(args.candidate),args.accept_sha)
        print(json.dumps(report,allow_nan=False))
    except Exception as exc:
        parser.exit(2,"A7 exchange failed ("+type(exc).__name__+"): "+str(exc)
                    if isinstance(exc,ValueError) else "A7 exchange failed ("+type(exc).__name__+")")


if __name__=="__main__":
    main()
