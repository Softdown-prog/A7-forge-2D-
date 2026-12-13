"""Retrieve reviewed repair metadata from explicitly authorized, re-audited pairs."""
import os
import re

from ..a7_execution_environment.workspace import SHA, _read, canonical, digest, require
from . import protocol, repair_evaluation, repair_memory

SCHEMA = "A7_OPERATOR_REPAIR_RECALL_V1"
REVIEW_NAME = re.compile(r"repair-review-([a-f0-9]{64})\.json\Z")
SOURCE_FIELDS = ("grant", "run", "receipt_sha256", "candidate_grant", "candidate_run",
                 "candidate_receipt_sha256", "tree_receipt_sha256", "experience_sha256")
CODES = {"python.syntax": re.compile(r"(?:SyntaxError|IndentationError|TabError)\Z"),
         "typescript.check": re.compile(r"TS[0-9]{4,5}\Z")}
RULE = re.compile(r"[a-z][a-z0-9_.]{0,127}\Z")


def _review_state(ws, experience_sha):
    """Conservative unordered review policy: any negative statement vetoes reuse."""
    decisions = set()
    hashes = []
    with ws._section("outputs", "review-scan") as fd, os.scandir(fd) as entries:
        for entry in entries:
            name = entry.name
            require(not name.startswith(".pending-"), "pending output publication")
            if not name.startswith("repair-review-"):
                continue
            match = REVIEW_NAME.fullmatch(name)
            require(match is not None, "invalid review filename")
            raw = _read(fd, name)
            require(digest(raw) == match[1], "review hash mismatch")
            event = protocol.decode(raw)
            protocol.fields(event, ("schema", "experience_sha256", "task_id", "reviewer",
                                    "decision", "training_approved", "publication_authorized"))
            require(raw == canonical(event) and event["schema"] == repair_memory.REVIEW
                    and event["task_id"] == ws.task_id
                    and isinstance(event["experience_sha256"], str)
                    and SHA.fullmatch(event["experience_sha256"])
                    and event["decision"] in repair_memory.DECISIONS
                    and event["training_approved"] is False
                    and event["publication_authorized"] is False, "invalid review event")
            protocol.identifier(event["reviewer"])
            if event["experience_sha256"] == experience_sha:
                decisions.add(event["decision"])
                hashes.append(match[1])
    if "rejected" in decisions:
        state = "rejected"
    elif "quarantined" in decisions or not decisions:
        state = "quarantined"
    else:
        state = "reviewed_for_analysis"
    return state, sorted(hashes)


def recall(root, query, sources):
    """Read-only retrieval; no patch, execution, training export or global scan."""
    protocol.fields(query, ("tool", "diagnostic_code", "rule", "limit"))
    tool, code, rule, limit = (query[k] for k in ("tool", "diagnostic_code", "rule", "limit"))
    require(isinstance(tool, str) and tool in CODES and isinstance(code, str)
            and CODES[tool].fullmatch(code), "invalid diagnostic query")
    require(rule is None or isinstance(rule, str) and RULE.fullmatch(rule), "invalid rule query")
    require(type(limit) is int and 1 <= limit <= 500, "invalid result limit")
    require(type(sources) is list, "explicit source list required")
    found = {}
    excluded = {"rejected": 0, "quarantined": 0}
    seen = set()
    for source in sources:
        protocol.fields(source, SOURCE_FIELDS)
        sha = source["experience_sha256"]
        require(isinstance(sha, str) and SHA.fullmatch(sha), "invalid experience hash")
        args = tuple(source[k] for k in SOURCE_FIELDS[:-1])
        with repair_evaluation._compared(root, *args) as (ws, report, context, proposal):
            doc = repair_memory._record(report, context, proposal)
            require(digest(canonical(doc)) == sha, "experience identity mismatch")
            require(ws.read("outputs", "repair-experience-" + sha + ".json", sha) == canonical(doc),
                    "archived experience mismatch")
            state, reviews = _review_state(ws, sha)
            key = (ws.task_id, sha)
            if key in seen:
                continue
            seen.add(key)
            if doc["tool"] != tool or doc["diagnostic_code"] != code:
                continue
            if state != "reviewed_for_analysis":
                excluded[state] += 1
                continue
            found[key] = {"task_id": ws.task_id, "experience_sha256": sha,
                          "review_sha256": reviews, "tool": tool, "diagnostic_code": code,
                          "rule": doc["rule"], "rule_match": rule is not None and doc["rule"] == rule,
                          "outcome": report["status"], "full_pair_coverage": report["full_pair_coverage"],
                          "project": doc["project"], "revision": doc["revision"],
                          "review_state": state, "reuse_authorized": False}
    ordered = sorted(found.values(), key=lambda row: (not row["rule_match"], row["task_id"], row["experience_sha256"]))
    return {"schema": SCHEMA, "query": query.copy(), "matches": ordered[:limit],
            "matched_count": len(ordered), "excluded": excluded, "audited_pairs": len(sources),
            "method": "exact_tool_code_optional_rule_priority", "semantic_similarity_verified": False,
            "patch_authorized": False, "training_approved": False}
