"""Private, content-addressed repair experiences and independent review events."""
from ..a7_execution_environment.workspace import canonical, digest, require
from . import protocol, repair_evaluation

SCHEMA = "A7_OPERATOR_REPAIR_EXPERIENCE_V1"
REVIEW = "A7_OPERATOR_REPAIR_REVIEW_V1"
GRANT = "A7_OPERATOR_REPAIR_MEMORY_GRANT_V1"
DECISIONS = ("reviewed_for_analysis", "rejected", "quarantined")


def _record(report, context, proposal):
    candidate = proposal["candidate"]
    return {"schema": SCHEMA, "comparison": report,
            "project": context["project"], "revision": context["revision"],
            "tool": context["tool"], "rule": candidate["rule"],
            "diagnostic_code": candidate["code"],
            "original_experience_sha256": context["experience_sha256"],
            "before_file_sha256": candidate["before_sha256"],
            "after_file_sha256": candidate["after_sha256"],
            "initial_review": "quarantined", "training_approved": False,
            "publication_authorized": False}


def _publish(ws, name, document):
    raw = canonical(document)
    sha = digest(raw)
    try:
        return ws.publish("outputs", name, raw)
    except FileExistsError:
        require(ws.read("outputs", name, sha) == raw, "memory artifact mismatch")
        return {"section": "outputs", "name": name, "sha256": sha, "bytes": len(raw)}


def archive(root, grant, run, receipt, candidate_grant, candidate_run,
            candidate_receipt, tree_receipt_sha256, memory_grant):
    """Recompute the pair under both leases; store no source or raw compiler output."""
    with repair_evaluation._compared(root, grant, run, receipt, candidate_grant,
                                     candidate_run, candidate_receipt, tree_receipt_sha256) as (ws, report, context, proposal):
        doc = _record(report, context, proposal)
        sha = digest(canonical(doc))
        expected = {"schema": GRANT, "action": "archive", "task_id": ws.task_id,
                    "comparison_sha256": digest(canonical(report))}
        require(type(memory_grant) is dict and memory_grant == expected,
                "separate memory authorization required")
        artifact = _publish(ws, "repair-experience-" + sha + ".json", doc)
        return {"experience": doc, "artifact": artifact}


def review(root, grant, run, receipt, candidate_grant, candidate_run,
           candidate_receipt, tree_receipt_sha256, experience_sha256, memory_grant):
    """Append an immutable human review statement, not an active approval state."""
    with repair_evaluation._compared(root, grant, run, receipt, candidate_grant,
                                     candidate_run, candidate_receipt, tree_receipt_sha256) as (ws, report, context, proposal):
        doc = _record(report, context, proposal)
        require(digest(canonical(doc)) == experience_sha256, "experience mismatch")
        protocol.fields(memory_grant, ("schema", "action", "task_id", "experience_sha256", "reviewer", "decision"))
        require(memory_grant["schema"] == GRANT and memory_grant["action"] == "review"
                and memory_grant["task_id"] == ws.task_id
                and memory_grant["experience_sha256"] == experience_sha256
                and memory_grant["decision"] in DECISIONS, "invalid memory review authorization")
        reviewer = protocol.identifier(memory_grant["reviewer"])
        require(ws.read("outputs", "repair-experience-" + experience_sha256 + ".json",
                        experience_sha256) == canonical(doc), "archived experience mismatch")
        event = {"schema": REVIEW, "experience_sha256": experience_sha256,
                 "task_id": ws.task_id, "reviewer": reviewer, "decision": memory_grant["decision"],
                 "training_approved": False, "publication_authorized": False}
        sha = digest(canonical(event))
        artifact = _publish(ws, "repair-review-" + sha + ".json", event)
        return {"review": event, "artifact": artifact}
