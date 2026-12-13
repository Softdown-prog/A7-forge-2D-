"""Bind repair proposals to an audited workspace; stage only private file copies."""
from contextlib import ExitStack
import os
import stat

from ..a7_execution_environment.workspace import READ_FLAGS, _directory, canonical, digest, require
from . import diagnostic_query, proposals, snapshot

GRANT = "A7_OPERATOR_REPAIR_GRANT_V1"
STAGED = "A7_OPERATOR_REPAIR_STAGED_V1"


def _source(task_fd, path):
    # path was selected by proposals.target, not by an external patch.
    parts = path.split("/")
    with ExitStack() as stack:
        fd = stack.enter_context(_directory("work", task_fd))
        for part in parts[:-1]:
            fd = stack.enter_context(_directory(part, fd))
        with os.fdopen(os.open(parts[-1], READ_FLAGS, dir_fd=fd), "rb") as stream:
            st = os.fstat(stream.fileno())
            require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1
                    and st.st_uid == os.geteuid(), "unsafe source file")
            return stream.read(proposals.MAX_SOURCE + 1)


def _preview(ws, fd, plan, context):
    item = proposals.target(context)
    raw = _source(fd, item["path"]) if item is not None else None
    result = proposals.propose(context, raw)
    snapshot.verify(ws.root / ws.task_id / "work", plan)
    result["snapshot_verified"] = True
    return result, raw


def preview(root, grant, run, expected_receipt):
    """Recompute from the verified original, never accept caller-supplied bytes."""
    with diagnostic_query._audited(root, grant, run, expected_receipt) as (ws, fd, plan, context):
        result, _ = _preview(ws, fd, plan, context)
        return {"proposal": result, "proposal_sha256": digest(canonical(result))}


def stage(root, grant, run, expected_receipt, repair_grant):
    """A separate trusted authorization permits only a private candidate artifact."""
    with diagnostic_query._audited(root, grant, run, expected_receipt) as (ws, fd, plan, context):
        proposal, raw = _preview(ws, fd, plan, context)
        sha = digest(canonical(proposal))
        required = {"schema": GRANT, "task_id": ws.task_id,
                    "plan_sha256": context["plan_sha256"],
                    "snapshot_sha256": context["snapshot_sha256"],
                    "receipt_sha256": expected_receipt, "proposal_sha256": sha}
        require(type(repair_grant) is dict and repair_grant == required,
                "separate repair authorization required")
        require(proposal["status"] == "proposed", "no candidate to stage")
        candidate = proposal["candidate"]
        require(digest(raw) == candidate["before_sha256"], "source hash mismatch")
        edits = candidate["edits"]
        require(len(edits) == 1, "unsupported edit count")
        edit = edits[0]
        offset = edit["start_byte"]
        require(type(offset) is int and 0 <= offset <= len(raw)
                and edit["end_byte"] == offset and edit["insert"] in (":", "= "),
                "unsupported edit")
        changed = raw[:offset] + edit["insert"].encode("ascii") + raw[offset:]
        require(digest(changed) == candidate["after_sha256"], "candidate hash mismatch")
        name = "repair-" + sha + ".source"
        try:
            artifact = ws.publish("outputs", name, changed)
        except FileExistsError:
            # Content-addressed publication can be observed again, never replaced.
            require(ws.read("outputs", name, candidate["after_sha256"]) == changed,
                    "candidate artifact mismatch")
            artifact = {"section": "outputs", "name": name,
                        "sha256": candidate["after_sha256"], "bytes": len(changed)}
        return {"schema": STAGED, "proposal_sha256": sha,
                "task_id": ws.task_id, "snapshot_sha256": context["snapshot_sha256"],
                "receipt_sha256": expected_receipt, "path": candidate["path"],
                "artifact": artifact, "original_modified": False,
                "correction_verified": False, "project_tests_verified": False,
                "publication_authorized": False, "training_approved": False}
