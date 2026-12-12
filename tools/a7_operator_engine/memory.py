"""Trusted local review of operational observations. No training export."""
import time

from ..a7_execution_environment import attempts
from ..a7_execution_environment.workspace import Workspace, require
from . import evidence, journal
from .protocol import CHECKS, authorize, identifier, positive, validate


def review(root, grant, run, expected_receipt, reviewer, decision):
    """Review one pinned observation, checking the entire receipt chain first."""
    positive(run)
    identifier(reviewer)
    require(decision in ("approved", "rejected", "quarantined"), "bad decision")
    ws = Workspace(root, grant["task_id"], grant["plan_sha256"])
    with attempts.lease(ws) as fd, journal.connect(root, ws.task_id) as db:
        plan = validate(ws.read("inputs", "plan.json", grant["plan_sha256"]))
        policy = authorize(plan, grant)
        job = journal.job(db)
        require(job["state"] in ("completed", "failed", "decision_required")
                and job["image_id"] == policy.image_id and job["plan_sha256"] == grant["plan_sha256"],
                "review needs a closed task")
        evidence.audit(ws, fd, db, plan, {s["id"]: s for s in plan["steps"]}, policy)
        with db:
            now = time.time()
            changed = db.execute("""UPDATE runs SET review=?,reviewer=?,reviewed_at=?
                                  WHERE seq=? AND receipt_sha256=? AND finished IS NOT NULL""",
                                 (decision, reviewer, now, run, expected_receipt))
            require(changed.rowcount == 1, "receipt not reviewed")
            db.execute("INSERT INTO reviews(at,run,reviewer,decision) VALUES(?,?,?,?)",
                       (now, run, reviewer, decision))


def recall(root, task_ids, tool, classification, limit=10):
    """Exact tool + category lookup over explicitly selected tasks, for human inspection."""
    require(tool in CHECKS and positive(limit) <= 500, "invalid query")
    found = {}
    for task_id in task_ids:
        with journal.connect(root, task_id, readonly=True) as db:
            db.execute("BEGIN")
            job = journal.job(db)
            if job["state"] not in ("completed", "failed", "decision_required"):
                continue
            for row in db.execute("""SELECT seq,experience_sha256,receipt_sha256,step,outcome
                                   FROM runs WHERE tool=? AND classification=? AND review='approved'
                                   ORDER BY seq""", (tool, classification)):
                found.setdefault(row["experience_sha256"],
                                 dict(row, task_id=task_id, project=job["project"],
                                      revision=job["revision"], plan_sha256=job["plan_sha256"]))
                if len(found) >= limit:
                    return list(found.values())
    return list(found.values())
