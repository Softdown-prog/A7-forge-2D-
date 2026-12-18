"""Persistent, bounded A7 pilot queue. No network, dataset generation or promotion."""
import argparse
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

CHUNK = 25
SCHEMA = "A7_AUTOMATED_PILOT_V1"
TERMINAL = {"candidate", "rejected", "failed"}
PIN = re.compile(r"[a-f0-9]{64}")
JOB = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}")


def read(path):
    with path.open() as stream:
        return json.load(stream)


def atomic(path, value):
    tmp = path.with_suffix(".tmp")
    with tmp.open("w") as stream:
        json.dump(value, stream, allow_nan=False, sort_keys=True)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(tmp, path)
    fd = os.open(path.parent, os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def validate(spec):
    required = {"schema", "id", "authorization", "revision", "stage", "batches", "selection",
                "steps", "shape", "lr", "seed", "max_validation_loss", "min_improvement"}
    if not isinstance(spec, dict) or set(spec) != required or spec["schema"] != SCHEMA:
        raise ValueError("invalid job fields")
    if spec["authorization"] != "bounded_pilot_only" or not JOB.fullmatch(spec["id"]):
        raise ValueError("pilot authorization and safe ID required")
    if not re.fullmatch(r"[a-f0-9]{40}", spec["revision"]):
        raise ValueError("pinned code revision required")
    if spec["stage"] not in ("forge", "instruction"):
        raise ValueError("invalid stage")
    if not isinstance(spec["batches"], list) or not 1 <= len(spec["batches"]) <= 16:
        raise ValueError("pinned batches required")
    for pair in spec["batches"]:
        if not isinstance(pair, list) or len(pair) != 2 or not Path(pair[0]).is_absolute() or not PIN.fullmatch(pair[1]):
            raise ValueError("absolute batch directory and SHA256 required")
    sel = spec["selection"]
    if not isinstance(sel, list) or not sel or len(set(sel)) != len(sel) or not all(JOB.fullmatch(s) for s in sel):
        raise ValueError("explicit languages/subjects required")
    if type(spec["steps"]) is not int or not 25 <= spec["steps"] <= 10000 or spec["steps"] % CHUNK:
        raise ValueError("steps must be a multiple of 25, up to 10000")
    limits = {"context": 128, "width": 64, "heads": 8, "hidden": 128, "layers": 4, "batch_size": 4}
    if not isinstance(spec["shape"], dict) or set(spec["shape"]) != set(limits):
        raise ValueError("explicit bounded shape required")
    for key, cap in limits.items():
        val = spec["shape"][key]
        if type(val) is not int or not 1 <= val <= cap:
            raise ValueError("shape limit: " + key)
    for key, lower, upper in (("lr", 0, .1), ("max_validation_loss", 0, 30), ("min_improvement", 0, 1)):
        val = spec[key]
        if type(val) not in (int, float) or not math.isfinite(val) or not lower < val <= upper:
            raise ValueError("invalid " + key)
    if type(spec["seed"]) is not int or not 0 <= spec["seed"] < 2**32:
        raise ValueError("invalid seed")
    return spec


def digest(spec):
    return hashlib.sha256(json.dumps(spec, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def resources(root):
    mem = next(int(line.split()[1]) for line in Path("/proc/meminfo").read_text().splitlines()
               if line.startswith("MemAvailable:"))
    # Retain the original floor unless Linux enforces a tighter service cap.
    floor_mib = 2_560
    try:
        membership = next(line[3:] for line in Path("/proc/self/cgroup").read_text().splitlines()
                          if line.startswith("0::"))
        group = Path("/sys/fs/cgroup") / membership.lstrip("/")
        cap = int((group / "memory.max").read_text().strip())
        if 512 * 2**20 <= cap <= 1024 * 2**20:
            floor_mib = max(1_536, (cap + 2**20 - 1) // 2**20 + 768)
    except (OSError, ValueError, StopIteration):
        pass
    return mem >= floor_mib * 1024 and shutil.disk_usage(root).free >= 2 * 1024**3


def decision(baseline, final, spec):
    # Validation loss is a numerical learning gate, not proof of useful conversation/code.
    initial, last = baseline["loss"], final["loss"]
    if not all(type(v) in (float, int) and math.isfinite(v) and v >= 0 for v in (initial, last)):
        raise ValueError("nonfinite validation")
    if initial <= 0 or (initial-last)/initial < spec["min_improvement"] or last > spec["max_validation_loss"]:
        return "rejected"
    if set(final["groups"]) != set(baseline["groups"]) or not final["groups"]:
        return "rejected"
    for name, group in final["groups"].items():
        before = baseline["groups"][name]
        if group["tokens"] != before["tokens"] or not math.isfinite(group["loss"]) or group["loss"] > before["loss"]:
            return "rejected"
    return "candidate"


def revision():
    return subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()


def chunk(spec, state, output):
    """Run one existing trainer segment; receipt is committed only after evaluation."""
    from .. import training_readiness as ready
    from ..forge_lm_training import SequenceIndex, LanguageTrainer
    from ..forge_training import load_batches
    from ..instruction_training import InstructionIndex, InstructionTrainer
    from ..transformer import TransformerConfig
    cfg = TransformerConfig(**{k:v for k,v in spec["shape"].items() if k != "batch_size"})
    stage = spec["stage"]
    batch_size = spec["shape"]["batch_size"]
    seed, lr = spec["seed"], spec["lr"]
    resume = state["checkpoint"]
    opts = dict(context=cfg.context, batch_size=batch_size, seed=seed, max_index_mib=512,
                max_windows=10_000_000)
    selection = {"languages" if stage == "forge" else "subjects": spec["selection"]}
    report = ready.check(stage=stage, batches=spec["batches"], config=cfg, batch_size=batch_size,
                         seed=seed, lr=lr, output=output, resume=resume,
                         from_scratch=stage == "instruction" and not resume,
                         min_free_mib=2048, **selection)
    print(json.dumps(report, allow_nan=False), flush=True)
    if report["status"] != "ready_for_bounded_pilot":
        raise ValueError("readiness blocked")
    if stage == "forge":
        db, pins = load_batches(spec["batches"])
        try:
            index = SequenceIndex(db, pins, **selection, **opts)
        finally:
            db.db.close()
    else:
        index = InstructionIndex(spec["batches"], **selection, **opts)
    try:
        if stage == "forge":
            trainer = LanguageTrainer(index, cfg, seed=seed, lr=lr)
            if resume:
                trainer = trainer.restore(*resume)
            ev = {"max_batches_per_language": 8}
        else:
            trainer = (InstructionTrainer.restore(index, cfg, seed=seed, lr=lr, path=resume[0], pin=resume[1])
                       if resume else InstructionTrainer(index,cfg,seed=seed,lr=lr))
            ev = {"max_batches_per_subject": 8}
        if trainer.optimizer.steps != state["step"]:
            raise ValueError("unexpected resume step")
        baseline = state["baseline"] if resume else trainer.evaluate("validation", **ev)
        output.mkdir(mode=0o700)
        result = trainer.run(steps=CHUNK, directory=output, checkpoint_every=CHUNK,
                             on_checkpoint=lambda p, sha: print(json.dumps({"checkpoint": str(p), "sha256": sha}), flush=True))
        final = trainer.evaluate("validation", **ev)
        if result["step"] != state["step"] + CHUNK:
            raise ValueError("incomplete segment")
        receipt = dict(step=result["step"], checkpoint=[result["checkpoint"],result["sha256"]],
                       baseline=baseline, validation=final, training=result, promoted=False)
        if result["step"] == spec["steps"]:
            receipt["decision"] = decision(baseline, final, spec)
            receipt["test"] = trainer.evaluate("test", **ev)
        atomic(output/"receipt.json", receipt)
        print(json.dumps(receipt, allow_nan=False), flush=True)
    finally:
        index.close()


def initial(spec):
    return dict(id=spec["id"], spec_sha256=digest(spec), step=0, checkpoint=None, baseline=None,
                status="queued", attempt=0, failures=0, promoted=False)


def checkpoint_valid(path, pin, step):
    # Same canonical envelope format used by campaign.save; never trust filename alone.
    if path.is_symlink() or path.stat().st_size > 128*2**20:
        return False
    doc = read(path)
    payload = doc["payload"]
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()+b"\n"
    return (set(doc) == {"payload", "sha256"} and doc["sha256"] == pin
            and hashlib.sha256(raw).hexdigest() == pin and payload["step"] == step)


def advance(spec, directory, state, launch):
    """Restart-safe transaction per chunk. Preserve abandoned attempts as evidence."""
    record = directory/"state.json"
    attempt = directory / f"attempt-{state['attempt']:06d}"
    if state["status"] == "running":
        # A fully persisted segment may survive a crash before state commit.
        receipt = attempt/"output"/"receipt.json"
        if receipt.is_file():
            try:
                r = read(receipt)
                expected = str(attempt/"output"/f"step-{state['step']+CHUNK:012d}.json")
                if (r["step"] != state["step"]+CHUNK or r["checkpoint"][0] != expected
                    or not PIN.fullmatch(r["checkpoint"][1])
                    or not checkpoint_valid(Path(expected),r["checkpoint"][1],r["step"])
                    or (state["baseline"] is not None and r["baseline"] != state["baseline"])
                    or (r["step"] == spec["steps"] and "test" not in r)):
                    raise ValueError("bad receipt")
                status = decision(r["baseline"], r["validation"], spec) if r["step"] == spec["steps"] else "queued"
                state.update(step=r["step"], checkpoint=r["checkpoint"], baseline=r["baseline"],
                             validation=r["validation"], status=status, failures=0, last_error=None)
                if "test" in r:
                    state["test"] = r["test"]
                atomic(record, state)
                return
            except (ValueError, KeyError, TypeError, OSError):
                pass
        state.update(failures=state["failures"]+1, status="queued")
        if state["failures"] >= 3:
            state["status"] = "failed"
        state["last_error"] = "missing or invalid durable segment receipt; see attempt log"
        atomic(record,state)
        return
    state.update(status="running", attempt=state["attempt"]+1)
    atomic(record,state)
    attempt = directory / f"attempt-{state['attempt']:06d}"
    attempt.mkdir()
    atomic(attempt/"input.json", {"spec":spec, "state":state})
    try:
        launch(attempt)
    except (OSError, subprocess.SubprocessError) as exc:
        with (attempt/"worker.log").open("a") as stream:
            print(type(exc).__name__, str(exc), file=stream)
    # Always reconcile using the durable receipt, not exit code alone.
    advance(spec, directory, state, launch)


def run_once(inbox, root, launch, ready=resources, get_revision=revision):
    for path in sorted(inbox.glob("*.json")):
        try:
            spec = validate(read(path))
            if path.stem != spec["id"]:
                raise ValueError("filename must match job ID")
            directory = root/spec["id"]
            directory.mkdir(mode=0o700, exist_ok=True)
            record = directory/"state.json"
            state = read(record) if record.exists() else initial(spec)
            if state["spec_sha256"] != digest(spec) or spec["revision"] != get_revision():
                raise ValueError("job or code revision changed; do not replay")
            if state["status"] in TERMINAL:
                continue
            if not record.exists():
                atomic(directory/"spec.json",spec)
                atomic(record,state)
            if not ready(root):
                print(f"{spec['id']}: waiting for RAM/disk", flush=True)
                return False
            advance(spec,directory,state,launch)
            print(json.dumps({"id":spec["id"],"status":state["status"],"step":state["step"]}),flush=True)
            return True
        except (ValueError, TypeError, KeyError, OSError) as exc:
            print(f"{path.name}: blocked: {exc}",flush=True)
    return False


def launch(attempt):
    with (attempt/"worker.log").open("ab", buffering=0) as log:
        subprocess.run([sys.executable,"-m","tools.a7_code_learning.automation.worker",
                        "chunk",str(attempt)], stdout=log, stderr=subprocess.STDOUT,
                       timeout=3600, check=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    c=sub.add_parser("chunk"); c.add_argument("attempt",type=Path)
    d=sub.add_parser("serve"); d.add_argument("--inbox",type=Path,required=True); d.add_argument("--root",type=Path,required=True)
    a=p.parse_args()
    if a.action=="chunk":
        request=read(a.attempt/"input.json")
        chunk(validate(request["spec"]),request["state"],a.attempt/"output")
        return
    a.root.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (a.root/"worker.lock").open("a") as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        while True:
            run_once(a.inbox,a.root,launch)
            time.sleep(15)


if __name__=="__main__":
    main()
