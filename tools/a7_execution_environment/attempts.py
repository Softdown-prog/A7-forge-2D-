"""Local task lease and fail-closed audit of supervisor attempt records."""
from contextlib import contextmanager
import fcntl
import json
import os
import re

if __package__:
    from .workspace import _directory, _read, canonical, digest
else:
    from workspace import _directory, _read, canonical, digest

SCHEMA = "A7_EXECUTION_ATTEMPT_AUDIT_V1"
NAME = re.compile(r"(a7-check-[a-f0-9]{32})\.(intent|result)\.json\Z")
SHA = re.compile(r"[a-f0-9]{64}\Z")
IMAGE = re.compile(r"sha256:[a-f0-9]{64}\Z")


class Busy(RuntimeError):
    """Another cooperating supervisor holds the task lease."""


@contextmanager
def lease(workspace):
    """Nonblocking Linux flock on the existing private task directory."""
    with workspace._open() as task_fd:
        try:
            fcntl.flock(task_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Busy("task already leased") from exc
        try:
            yield task_fd
        finally:
            fcntl.flock(task_fd, fcntl.LOCK_UN)


def _matches(pattern, value):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def _record(fd, filename):
    raw = _read(fd, filename)
    value = json.loads(raw)
    if not isinstance(value, dict) or canonical(value) != raw:
        raise ValueError("noncanonical control record")
    return raw, value


def _intent_ok(data, name, identity):
    return (set(data) == {"schema", "container_name", "workspace", "image_id",
                          "request_sha256", "command_sha256"}
            and data["schema"] == "A7_EXECUTION_ATTEMPT_V1"
            and data["container_name"] == name and data["workspace"] == identity
            and _matches(IMAGE, data["image_id"])
            and _matches(SHA, data["request_sha256"])
            and _matches(SHA, data["command_sha256"]))


def _result_ok(data, intent, raw, name):
    sup = data.get("supervisor")
    if not isinstance(sup, dict):
        return False
    return (data.get("schema") == "A7_EXECUTION_TOOL_RESULT_V1"
            and data.get("request_sha256") == intent["request_sha256"]
            and data.get("command_sha256") == intent["command_sha256"]
            and data.get("external_write_authorized") is False
            and sup.get("schema") == "A7_EXECUTION_SUPERVISOR_V1"
            and sup.get("container_name") == name
            and sup.get("image_id") == intent["image_id"]
            and _matches(SHA, sup.get("container_id"))
            and sup.get("cleanup_confirmed") is True
            and sup.get("intent") == {"section": "evidence", "name": name + ".intent.json",
                                      "sha256": digest(raw), "bytes": len(raw)})


def scan_locked(task_fd, identity):
    """Inspect private records under caller-held lease; never query Docker."""
    records = {}
    problems = []
    completed = 0
    with _directory("evidence", task_fd) as fd:
        for filename in sorted(os.listdir(fd)):
            if filename.startswith(".pending-"):
                problems.append({"reason": "pending_publication"})
                continue
            if not filename.startswith("a7-check-"):
                continue
            match = NAME.fullmatch(filename)
            if match is None:
                problems.append({"reason": "unexpected_attempt_file"})
                continue
            name, kind = match.groups()
            records.setdefault(name, {})[kind] = filename
        for name, pair in sorted(records.items()):
            if "intent" not in pair:
                problems.append({"container_name": name, "reason": "orphan_result"})
                continue
            try:
                raw, intent = _record(fd, pair["intent"])
                if not _intent_ok(intent, name, identity):
                    raise ValueError("intent mismatch")
            except (OSError, ValueError, TypeError, RecursionError):
                problems.append({"container_name": name, "reason": "invalid_intent"})
                continue
            if "result" not in pair:
                problems.append({"container_name": name, "reason": "incomplete_attempt"})
                continue
            try:
                _, result = _record(fd, pair["result"])
                if not _result_ok(result, intent, raw, name):
                    raise ValueError("result mismatch")
            except (OSError, ValueError, TypeError, RecursionError):
                problems.append({"container_name": name, "reason": "invalid_result"})
                continue
            completed += 1
    return {"schema": SCHEMA, "workspace": dict(identity),
            "status": "reconciliation_required" if problems else "clear",
            "attempt_count": len(records), "closed_record_count": completed,
            "problems": problems, "daemon_state_verified": False,
            "retry_authorized": False}


def audit(workspace):
    """Read-only local audit. Busy is distinct from uncertain history."""
    with lease(workspace) as task_fd:
        return scan_locked(task_fd, workspace.identity)
