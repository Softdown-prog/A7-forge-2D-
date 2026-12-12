"""Single-host scheduler. All tool dispatch remains inside the toolbox supervisor."""
from graphlib import TopologicalSorter
from pathlib import Path
import time
import uuid

from ..a7_execution_environment import attempts, supervisor
from ..a7_execution_environment.workspace import Workspace, canonical, digest, require
from . import evidence, journal, snapshot
from .journal import connect, job, report, transition
from .protocol import authorize, positive, request, validate

UNCERTAIN = (OSError, ValueError, KeyError, TypeError, RecursionError, supervisor.Blocked)
TERMINAL = {"completed", "failed", "cancelled", "decision_required", "reconciliation_required"}


def _open(root, grant):
    return Workspace(root, grant["task_id"], grant["plan_sha256"])


def _binding(db, ws, grant):
    row = job(db)
    require(row["task_id"] == ws.task_id and row["plan_sha256"] == grant["plan_sha256"]
            and row["image_id"] == grant["image_id"] and row["project"] == grant["project"]
            and row["revision"] == grant["revision"], "different admission")


def admit(root, raw, source, grant):
    plan = validate(raw)
    authorize(plan, grant)
    ws = _open(root, grant)
    require(ws.root.resolve() == ws.root, "unsafe workspace root")
    work = ws.root / ws.task_id / "work"
    if not work.parent.exists():
        require(not ws.root.is_relative_to(Path(source)), "source contains operator data")
        snapshot.verify(Path(source), plan)
    try:
        ws.create()
    except FileExistsError:
        with attempts.lease(ws), connect(root, ws.task_id, readonly=True) as db:
            _binding(db, ws, grant)
            ws.read("inputs", "plan.json", grant["plan_sha256"])
            return report(db)
    with attempts.lease(ws):
        ws.publish("inputs", "plan.json", canonical(plan))
        snapshot.snapshot(source, work)
        snapshot.verify(work, plan)
        with connect(root, ws.task_id, create=True) as db:
            journal.initialize(db, plan, grant)
            return report(db)


def _block(db, reason):
    with db:
        for row in db.execute("SELECT id FROM steps WHERE state IN ('running','validating')").fetchall():
            transition(db, "reconciliation_required", "unverified_attempt", row["id"])
        transition(db, "reconciliation_required", reason)
    return report(db)


def _start(db, step, pause):
    name = step["id"]
    with db:
        db.execute("BEGIN IMMEDIATE")
        if job(db)["cancel_requested"]:
            transition(db, "cancelled", "operator_cancel")
            return None
        if pause:
            transition(db, "paused", "dispatch_budget")
            return None
        row = db.execute("SELECT * FROM steps WHERE id=?", (name,)).fetchone()
        require(row["state"] in ("pending", "ready"), "step not dispatchable")
        if row["state"] == "pending":
            transition(db, "ready", "dependencies_satisfied", name)
        token = uuid.uuid4().hex
        db.execute("""INSERT INTO runs(token,step,number,tool,started)
                    VALUES(?,?,?,?,?)""", (token, name, row["attempts"] + 1, step["tool"], time.time()))
        db.execute("UPDATE steps SET attempts=attempts+1 WHERE id=?", (name,))
        transition(db, "running", "dispatch", name)
        transition(db, "running", "dispatch")
        return token


def _preflight_block(db, name, token):
    # The supervisor guarantees no intent or container existed at this point.
    with db:
        db.execute("""UPDATE runs SET finished=?,outcome='not_started',
                   classification='image_unavailable' WHERE token=?""", (time.time(), token))
        transition(db, "decision_required", "image_unavailable", name)
        transition(db, "cancelled" if job(db)["cancel_requested"] else "decision_required",
                   "image_unavailable")
    return report(db)


def _pin(db, name, token, response, elapsed):
    receipt = response["receipt"]
    body = {k: v for k, v in response.items() if k != "receipt"}
    raw = canonical(body)
    require(receipt == {"section": "evidence", "name": evidence.receipt_name(token),
                        "bytes": len(raw), "sha256": digest(raw)}, "wrong receipt")
    with db:
        db.execute("UPDATE runs SET receipt_sha256=?, elapsed_ms=? WHERE token=?",
                   (receipt["sha256"], elapsed, token))
        transition(db, "validating", "receipt_pinned", name)
        transition(db, "validating", "receipt_pinned")


def _finish(db, ws, step, plan, policy):
    name = step["id"]
    row = db.execute("SELECT * FROM runs WHERE step=? AND finished IS NULL", (name,)).fetchone()
    require(row is not None, "no active attempt")
    outcome, reason, fingerprint = evidence.check(ws, row, plan, step, policy)
    execution = plan["execution"]
    if reason == "accepted":
        state = "completed"
    elif reason == "timed_out":
        # One repeated timeout on the same frozen inputs is no progress.
        state = "ready" if row["number"] < min(2, execution["max_attempts"]) else "decision_required"
    elif reason in ("oom", "capture_limit", "revision_mismatch"):
        state = "decision_required"
    else:
        state = execution["on_failure"]
    with db:
        db.execute("""UPDATE runs SET outcome=?,classification=?,experience_sha256=?,finished=?
                   WHERE token=?""", (outcome, reason, fingerprint, time.time(), row["token"]))
        transition(db, state, reason, name)
        if job(db)["cancel_requested"]:
            transition(db, "cancelled", "operator_cancel")
        elif state in ("failed", "decision_required"):
            transition(db, state, reason)
        elif not db.execute("SELECT 1 FROM steps WHERE state!='completed' LIMIT 1").fetchone():
            transition(db, "completed", "all_accepted")
        else:
            transition(db, "running", "checkpoint")
    return state


def run(root, grant, *, max_steps=None):
    """Run/resume a frozen task. Never infer authority from a persisted plan."""
    if max_steps is not None:
        positive(max_steps)
    ws = _open(root, grant)
    work = ws.root / ws.task_id / "work"
    with supervisor.session(ws) as (fd, dispatch), connect(root, ws.task_id) as db:
        _binding(db, ws, grant)
        try:
            plan = validate(ws.read("inputs", "plan.json", grant["plan_sha256"]))
        except UNCERTAIN:
            return _block(db, "plan_integrity")
        policy = authorize(plan, grant)
        steps = {s["id"]: s for s in plan["steps"]}
        graph = TopologicalSorter({k: v["depends_on"] for k, v in steps.items()})
        order = list(graph.static_order())
        last = order[-1]
        if job(db)["state"] == "reconciliation_required":
            return report(db)
        reason = "snapshot_integrity"
        try:
            snapshot.verify(work, plan)
            reason = "evidence_integrity"
            evidence.audit(ws, fd, db, plan, steps, policy)
            states = dict(db.execute("SELECT id,state FROM steps"))
            require((job(db)["state"] == "completed") ==
                    all(s == "completed" for s in states.values()) or
                    job(db)["state"] == "cancelled", "invalid final state")
            if job(db)["state"] in TERMINAL:
                return report(db)
            for name in order:
                step = steps[name]
                state = states[name]
                while state != "completed":
                    if state != "validating":
                        token = _start(db, step, max_steps == 0)
                        if token is None:
                            return report(db)
                        reason = "dispatch_uncertain"
                        started = time.monotonic_ns()
                        try:
                            result = dispatch(request(step), policy, attempt_id=token)
                        except supervisor.ImageUnavailable:
                            return _preflight_block(db, name, token)
                        reason = "response_integrity"
                        _pin(db, name, token, result, (time.monotonic_ns() - started) // 1_000_000)
                        if max_steps is not None:
                            max_steps -= 1
                        require(attempts.scan_locked(fd, ws.identity)["status"] == "clear",
                                "invalid supervisor records")
                        reason = "snapshot_integrity"
                        snapshot.verify(work, plan)
                    reason = "evidence_integrity"
                    if name == last:
                        evidence.audit(ws, fd, db, plan, steps, policy)
                    state = _finish(db, ws, step, plan, policy)
                    if job(db)["state"] in TERMINAL:
                        return report(db)
            return report(db)
        except UNCERTAIN:
            return _block(db, reason)
