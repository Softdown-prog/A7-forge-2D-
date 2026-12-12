"""Acceptance is derived from the frozen request and corroborated observations."""
import re

from ..a7_execution_environment import adapters, attempts, diagnostics
from ..a7_execution_environment.workspace import canonical, require
from .protocol import CHECKS, decode, fields, request


def receipt_name(token):
    return "a7-check-" + token + ".result.json"


def check(ws, row, plan, step, policy):
    raw = ws.read("evidence", receipt_name(row["token"]), row["receipt_sha256"])
    doc = decode(raw)
    req = request(step)
    tool = step["tool"]
    require(doc["operation"] == row["tool"] == tool
            and doc["request_sha256"] == adapters.fingerprint(req)
            and doc["command_sha256"] == adapters.fingerprint(adapters.prepare(req)),
            "wrong request or adapter")
    sup = doc["supervisor"]
    require(sup["image_id"] == policy.image_id
            and canonical(sup["policy"]) == canonical(plan["resources"])
            and all(doc[k] is False for k in ("training_verified", "project_tests_verified",
                                              "sandbox_verified", "external_write_authorized")),
            "wrong execution policy")
    fields(doc["captures"], ("stdout", "stderr"))
    for stream in doc["captures"].values():
        fields(stream, ("bytes", "sha256"))
        require(type(stream["bytes"]) is int and 0 <= stream["bytes"] <= adapters.MAX_CAPTURE
                and attempts.SHA.fullmatch(stream["sha256"]), "invalid capture")
    outcome, category = _classify(doc, plan, tool, sup)
    observation = {
        "project": plan["project"], "revision": plan["revision"], "snapshot": plan["snapshot_sha256"],
        "request": doc["request_sha256"], "command": doc["command_sha256"],
        "image": policy.image_id, "resources": plan["resources"], "captures": doc["captures"],
        "outcome": outcome, "classification": category, "exit_code": doc["exit_code"],
    }
    # Old receipts keep their original experience fingerprint.
    if "diagnostics" in sup:
        observation["diagnostics"] = diagnostics.validate(sup["diagnostics"], req, doc)
    return outcome, category, adapters.fingerprint(observation)


def _classify(doc, plan, tool, sup):
    reason, code, head = sup["reason"], doc["exit_code"], doc["git_head"]
    if reason != "completed":
        outcome = {"timed_out": "timed_out", "capture_limit": "unavailable"}[reason]
        require(code is None and head is None and doc["outcome"] == outcome, "invalid abort")
        return outcome, reason
    require(type(code) is int and type(sup["oom_killed"]) is bool, "missing exit evidence")
    passed = "observation_completed" if tool == "git.head" else "check_passed"
    require(doc["outcome"] == (passed if code == 0 else "check_failed"), "contradictory exit")
    if tool != "git.head" or code != 0:
        require(head is None, "unexpected revision")
    else:
        require(re.fullmatch("[a-f0-9]{40}|[a-f0-9]{64}", head), "invalid revision")
        capture = doc["captures"]["stdout"]
        require(any(capture == {"bytes": len(b), "sha256": adapters.digest(b)}
                    for b in (head.encode(), (head + "\n").encode())), "wrong revision stream")
        if head != plan["revision"]:
            return doc["outcome"], "revision_mismatch"
    if sup["oom_killed"]:
        return doc["outcome"], "oom"
    return doc["outcome"], CHECKS[tool] + "_failed" if code else "accepted"


def audit(ws, task_fd, db, plan, steps, policy):
    """Only pinned receipts may be recovered. A lost response is never replayed."""
    scan = attempts.scan_locked(task_fd, ws.identity)
    require(scan["status"] == "clear", "uncertain supervisor history")
    latest = {}
    count = 0
    for row in db.execute("SELECT * FROM runs ORDER BY seq"):
        if row["outcome"] == "not_started":
            require(row["receipt_sha256"] is None and row["classification"] == "image_unavailable"
                    and row["finished"] is not None, "invalid preflight failure")
            latest[row["step"]] = row
            continue
        count += 1
        require(row["receipt_sha256"] is not None, "unconfirmed attempt")
        step = steps[row["step"]]
        result = check(ws, row, plan, step, policy)
        if row["finished"] is not None:
            require(result == (row["outcome"], row["classification"], row["experience_sha256"]),
                    "wrong checkpoint")
        latest[row["step"]] = row
    require(scan["attempt_count"] == count, "untracked receipt")
    records = {r["id"]: r for r in db.execute("SELECT * FROM steps")}
    require(records.keys() == steps.keys(), "wrong step set")
    for name, record in records.items():
        run = latest.get(name)
        if run is None:
            require(record["state"] == "pending" and record["attempts"] == 0, "lost attempt")
            continue
        require(run["number"] == record["attempts"], "incorrect attempt count")
        require(all(records[d]["state"] == "completed" for d in steps[name]["depends_on"]),
                "unsatisfied dependency")
        if run["finished"] is None:
            require(record["state"] == "validating", "uncertain checkpoint")
        elif run["classification"] == "accepted":
            require(record["state"] == "completed", "lost completion")
        else:
            require(record["state"] in ("failed", "decision_required") or
                    (record["state"] == "ready" and run["classification"] == "timed_out"
                     and run["number"] < plan["execution"]["max_attempts"]), "unexpected retry")
