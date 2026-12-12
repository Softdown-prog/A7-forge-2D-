"""Materialize a separately authorized, hash-bound project candidate; no execution."""
import os
import stat
from contextlib import ExitStack

from ..a7_execution_environment.workspace import _directory, canonical, digest, require
from . import diagnostic_query, repair_workspace, snapshot

GRANT = "A7_OPERATOR_REPAIR_TREE_GRANT_V1"
SCHEMA = "A7_OPERATOR_REPAIR_TREE_V1"


def _replace_file(tree_fd, path, raw, expected_before):
    # The path comes from the audited proposal, never from the grant.
    parts = path.split("/")
    with ExitStack() as stack:
        fd = tree_fd
        for part in parts[:-1]:
            fd = stack.enter_context(_directory(part, fd))
        flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC
        with os.fdopen(os.open(parts[-1], flags, dir_fd=fd), "r+b") as stream:
            st = os.fstat(stream.fileno())
            require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1
                    and st.st_uid == os.geteuid(), "unsafe candidate file")
            require(digest(stream.read(len(raw) + 1)) == expected_before,
                    "candidate source mismatch")
            stream.seek(0)
            stream.write(raw)
            stream.truncate()
            stream.flush()
            os.fsync(stream.fileno())


def materialize(root, grant, run, expected_receipt, tree_grant):
    """Copy the frozen source tree, changing only the previously staged file."""
    with diagnostic_query._audited(root, grant, run, expected_receipt) as (ws, fd, plan, context):
        proposal, _ = repair_workspace._preview(ws, fd, plan, context)
        require(proposal["status"] == "proposed", "no candidate to materialize")
        sha = digest(canonical(proposal))
        candidate = proposal["candidate"]
        required = {"schema": GRANT, "task_id": ws.task_id,
                    "plan_sha256": context["plan_sha256"],
                    "snapshot_sha256": context["snapshot_sha256"],
                    "receipt_sha256": expected_receipt, "proposal_sha256": sha,
                    "artifact_sha256": candidate["after_sha256"]}
        require(type(tree_grant) is dict and tree_grant == required,
                "separate tree authorization required")
        raw = ws.read("outputs", "repair-" + sha + ".source", candidate["after_sha256"])
        work = ws.root / ws.task_id / "work"
        before = snapshot.manifest(work)
        require(digest(canonical(before)) == plan["snapshot_sha256"]
                and before.get(candidate["path"]) == candidate["before_sha256"],
                "original tree mismatch")
        expected = dict(before)
        expected[candidate["path"]] = candidate["after_sha256"]
        name = "repair-" + sha + ".tree"
        receipt_name = "repair-" + sha + ".tree.json"
        tree = ws.root / ws.task_id / "outputs" / name
        report = {"schema": SCHEMA, "task_id": ws.task_id,
                  "plan_sha256": context["plan_sha256"], "proposal_sha256": sha,
                  "receipt_sha256": expected_receipt, "original_snapshot_sha256": plan["snapshot_sha256"],
                  "candidate_snapshot_sha256": digest(canonical(expected)),
                  "tree": {"section": "outputs", "name": name},
                  "changed_paths": [candidate["path"]], "artifact_sha256": candidate["after_sha256"],
                  "original_modified": False, "correction_verified": False,
                  "project_tests_verified": False, "sandbox_verified": False,
                  "publication_authorized": False, "training_approved": False}
        payload = canonical(report)
        with _directory("outputs", fd) as outputs:
            try:
                os.mkdir(name, 0o700, dir_fd=outputs)
            except FileExistsError:
                # A partial tree is not a completed operation. Do not repair it in place.
                require(ws.read("outputs", receipt_name, digest(payload)) == payload,
                        "tree receipt mismatch")
                with _directory(name, outputs):
                    require(snapshot.manifest(tree) == expected, "candidate tree mismatch")
            else:
                os.fsync(outputs)
                with _directory(name, outputs) as tree_fd:
                    require(snapshot.manifest(work, tree) == before, "source changed while copying")
                    _replace_file(tree_fd, candidate["path"], raw, candidate["before_sha256"])
                    require(snapshot.manifest(tree) == expected, "unexpected tree changes")
                    require(snapshot.manifest(work) == before, "original changed while staging")
                    os.fsync(tree_fd)
                ws.publish("outputs", receipt_name, payload)
        require(snapshot.manifest(work) == before, "original tree changed")
        return {**report, "receipt": {"section": "outputs", "name": receipt_name,
                                      "sha256": digest(payload), "bytes": len(payload)}}
