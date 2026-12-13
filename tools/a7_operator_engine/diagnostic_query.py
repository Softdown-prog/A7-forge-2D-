"""Administrative, read-only lookup of a pinned diagnostic observation."""
from contextlib import contextmanager

from ..a7_execution_environment import attempts, diagnostics
from ..a7_execution_environment.workspace import require
from . import engine, evidence, journal, protocol, snapshot

SCHEMA = "A7_OPERATOR_DIAGNOSTIC_CONTEXT_V1"


@contextmanager
def _audited(root, grant, run, expected_receipt):
    """Private trusted boundary: retain the lease across the caller's operation."""
    protocol.positive(run)
    require(isinstance(expected_receipt, str) and attempts.SHA.fullmatch(expected_receipt),
            "expected receipt hash required")
    ws = engine._open(root, grant)
    with attempts.lease(ws) as fd, journal.connect(root, ws.task_id, readonly=True) as db:
        db.execute("BEGIN")
        plan = protocol.validate(ws.read("inputs", "plan.json", grant["plan_sha256"]))
        policy = protocol.authorize(plan, grant)
        engine._binding(db, ws, grant)
        require(journal.job(db)["state"] in ("completed", "failed", "decision_required"),
                "diagnostic lookup requires a closed task")
        require(not db.execute("SELECT 1 FROM runs WHERE finished IS NULL LIMIT 1").fetchone(),
                "unfinished attempt")
        row = db.execute("SELECT * FROM runs WHERE seq=?", (run,)).fetchone()
        require(row is not None and row["receipt_sha256"] == expected_receipt,
                "diagnostic receipt not pinned")
        steps = {s["id"]: s for s in plan["steps"]}
        snapshot.verify(ws.root / ws.task_id / "work", plan)
        evidence.audit(ws, fd, db, plan, steps, policy)
        doc = protocol.decode(ws.read("evidence", evidence.receipt_name(row["token"]),
                                      expected_receipt))
        observation = doc["supervisor"].get("diagnostics")
        if observation is not None:
            status = observation["status"]
        elif (row["tool"] in diagnostics.TOOLS and row["outcome"] == "check_failed"
              and row["classification"] != "oom"):
            status = "not_recorded"
        else:
            status = "not_applicable"
        context = {"schema": SCHEMA, "status": status, "task_id": ws.task_id,
                "plan_sha256": grant["plan_sha256"], "project": plan["project"],
                "revision": plan["revision"], "snapshot_sha256": plan["snapshot_sha256"],
                "run": run, "step": row["step"], "tool": row["tool"],
                "classification": row["classification"], "outcome": row["outcome"],
                "receipt_sha256": expected_receipt, "experience_sha256": row["experience_sha256"],
                "request_sha256": doc["request_sha256"], "command_sha256": doc["command_sha256"],
                "image_id": policy.image_id, "review": row["review"],
                "diagnostics": observation, "root_cause_verified": False,
                "patch_authorized": False, "training_approved": False}

        yield ws, fd, plan, context


def get(root, grant, run, expected_receipt):
    """Return metadata only, never dispatch, change the task or authorize a patch."""
    with _audited(root, grant, run, expected_receipt) as (_, _, _, context):
        return context
