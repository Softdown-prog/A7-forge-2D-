"""Compare two independently admitted tasks without dispatch or modification."""
from contextlib import contextmanager

from ..a7_execution_environment.workspace import canonical, digest, require
from . import comparison, diagnostic_query, journal, protocol, repair_tree, repair_workspace, snapshot


def _latest(root, ws):
    with journal.connect(root, ws.task_id, readonly=True) as db:
        db.execute("BEGIN")
        require(journal.job(db)["state"] in ("completed", "failed", "decision_required"),
                "comparison requires closed tasks")
        rows = {}
        for row in db.execute("SELECT * FROM runs ORDER BY seq"):
            require(row["finished"] is not None, "unfinished comparison attempt")
            rows[row["step"]] = dict(row)
        return rows


def _criteria(plan):
    return canonical({k: v for k, v in plan.items() if k not in ("task_id", "snapshot_sha256")})


@contextmanager
def _compared(root, grant, run, receipt, candidate_grant, candidate_run,
              candidate_receipt, tree_receipt_sha256):
    """Retain both nonblocking leases through trusted memory publication."""
    require(grant["task_id"] != candidate_grant["task_id"], "distinct tasks required")
    with diagnostic_query._audited(root, grant, run, receipt) as (ws, fd, plan, context):
        proposal, _ = repair_workspace._preview(ws, fd, plan, context)
        require(proposal["status"] == "proposed", "repair proposal required")
        sha = digest(canonical(proposal))
        edit = proposal["candidate"]
        work = ws.root / ws.task_id / "work"
        before_manifest = snapshot.manifest(work)
        require(digest(canonical(before_manifest)) == plan["snapshot_sha256"]
                and before_manifest.get(edit["path"]) == edit["before_sha256"],
                "original snapshot mismatch")
        expected = dict(before_manifest)
        expected[edit["path"]] = edit["after_sha256"]
        expected_sha = digest(canonical(expected))
        tree_name = "repair-" + sha + ".tree"
        raw = ws.read("outputs", tree_name + ".json", tree_receipt_sha256)
        tree = protocol.decode(raw)
        require(tree == {"schema": repair_tree.SCHEMA, "task_id": ws.task_id,
                         "plan_sha256": context["plan_sha256"], "proposal_sha256": sha,
                         "receipt_sha256": receipt, "original_snapshot_sha256": plan["snapshot_sha256"],
                         "candidate_snapshot_sha256": expected_sha,
                         "tree": {"section": "outputs", "name": tree_name},
                         "changed_paths": [edit["path"]], "artifact_sha256": edit["after_sha256"],
                         "original_modified": False, "correction_verified": False,
                         "project_tests_verified": False, "sandbox_verified": False,
                         "publication_authorized": False, "training_approved": False}
                and raw == canonical(tree), "tree receipt mismatch")
        require(snapshot.manifest(ws.root / ws.task_id / "outputs" / tree_name) == expected,
                "staged tree changed")
        with diagnostic_query._audited(root, candidate_grant, candidate_run,
                                       candidate_receipt) as (other, _, candidate_plan, candidate_context):
            require(_criteria(plan) == _criteria(candidate_plan)
                    and context["image_id"] == candidate_context["image_id"]
                    and candidate_plan["snapshot_sha256"] == expected_sha,
                    "non-equivalent evaluation")
            candidate_work = other.root / other.task_id / "work"
            require(snapshot.manifest(candidate_work) == expected, "candidate tree mismatch")
            before, after = _latest(root, ws), _latest(root, other)
            target = context["step"]
            require(before[target]["seq"] == run and before[target]["receipt_sha256"] == receipt,
                    "original attempt is not latest")
            last = candidate_context["step"]
            require(after[last]["seq"] == candidate_run
                    and after[last]["receipt_sha256"] == candidate_receipt,
                    "candidate attempt is not latest")
            result = comparison.compare([step["id"] for step in plan["steps"]], target, before, after)
            require(snapshot.manifest(work) == before_manifest
                    and snapshot.manifest(candidate_work) == expected, "snapshot changed during comparison")
            report = {**result, "original_task_id": ws.task_id, "candidate_task_id": other.task_id,
                    "original_plan_sha256": context["plan_sha256"],
                    "candidate_plan_sha256": candidate_context["plan_sha256"],
                    "original_snapshot_sha256": plan["snapshot_sha256"],
                    "candidate_snapshot_sha256": expected_sha, "proposal_sha256": sha,
                    "tree_receipt_sha256": tree_receipt_sha256, "image_id": context["image_id"],
                    "criteria_sha256": digest(_criteria(plan))}

            yield ws, report, context, proposal


def compare_tasks(root, grant, run, receipt, candidate_grant, candidate_run,
                  candidate_receipt, tree_receipt_sha256):
    """Both grants come from the trusted administrator, never the repair proposal."""
    with _compared(root, grant, run, receipt, candidate_grant, candidate_run,
                   candidate_receipt, tree_receipt_sha256) as (_, report, _, _):
        return report
