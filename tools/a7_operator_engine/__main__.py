"""Local administrative interface. Run from a trusted checkout only."""
import argparse
import json
from pathlib import Path
import sqlite3

from ..a7_execution_environment import attempts
from ..a7_execution_environment.workspace import MAX_CONTROL, canonical, digest
from . import diagnostic_query, engine, journal, protocol, repair_evaluation, repair_memory, repair_recall, repair_tree, repair_workspace, snapshot


def read(path):
    with path.open("rb") as stream:
        return stream.read(MAX_CONTROL + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("validate").add_argument("plan", type=Path)
    actions.add_parser("snapshot").add_argument("source", type=Path)
    actions.add_parser("capabilities").add_argument("--probe", type=Path)
    recall = actions.add_parser("repair-recall")
    recall.add_argument("root", type=Path)
    recall.add_argument("--query", type=Path, required=True)
    recall.add_argument("--sources", type=Path, required=True)
    for key in ("diagnostic", "repair-preview", "repair-stage", "repair-tree", "repair-compare",
                "repair-archive", "repair-review"):
        sub = actions.add_parser(key)
        sub.add_argument("root", type=Path)
        sub.add_argument("--grant", type=Path, required=True)
        sub.add_argument("--run", type=int, required=True)
        sub.add_argument("--receipt-sha256", required=True)
        if key == "repair-stage":
            sub.add_argument("--repair-grant", type=Path, required=True)
        if key == "repair-tree":
            sub.add_argument("--tree-grant", type=Path, required=True)
        if key in ("repair-compare", "repair-archive", "repair-review"):
            sub.add_argument("--candidate-grant", type=Path, required=True)
            sub.add_argument("--candidate-run", type=int, required=True)
            sub.add_argument("--candidate-receipt-sha256", required=True)
            sub.add_argument("--tree-receipt-sha256", required=True)
        if key in ("repair-archive", "repair-review"):
            sub.add_argument("--memory-grant", type=Path, required=True)
        if key == "repair-review":
            sub.add_argument("--experience-sha256", required=True)
    for key in ("admit", "run", "status", "cancel", "events", "runs", "steps", "reviews"):
        sub = actions.add_parser(key)
        sub.add_argument("root", type=Path)
        if key in ("admit", "run"):
            sub.add_argument("--grant", type=Path, required=True)
        else:
            sub.add_argument("task_id")
        if key == "admit":
            sub.add_argument("plan", type=Path)
            sub.add_argument("source", type=Path)
        if key == "run":
            sub.add_argument("--max-steps", type=int)
        if key in ("events", "runs", "steps", "reviews"):
            sub.add_argument("--after", type=int, default=0)
            sub.add_argument("--limit", type=int, default=50)
    a = parser.parse_args()
    try:
        if a.action == "validate":
            plan = protocol.validate(read(a.plan))
            result = {"task_id": plan["task_id"], "plan_sha256": digest(canonical(plan))}
        elif a.action == "capabilities":
            result = protocol.capabilities(protocol.decode(read(a.probe)) if a.probe else None)
        elif a.action == "snapshot":
            result = {"snapshot_sha256": snapshot.snapshot(a.source)}
        elif a.action == "admit":
            result = engine.admit(a.root, read(a.plan), a.source, protocol.decode(read(a.grant)))
        elif a.action == "run":
            result = engine.run(a.root, protocol.decode(read(a.grant)), max_steps=a.max_steps)
        elif a.action == "diagnostic":
            result = diagnostic_query.get(a.root, protocol.decode(read(a.grant)),
                                          a.run, a.receipt_sha256)
        elif a.action in ("repair-preview", "repair-stage", "repair-tree"):
            args = (a.root, protocol.decode(read(a.grant)), a.run, a.receipt_sha256)
            if a.action == "repair-preview":
                result = repair_workspace.preview(*args)
            elif a.action == "repair-stage":
                result = repair_workspace.stage(*args, protocol.decode(read(a.repair_grant)))
            else:
                result = repair_tree.materialize(*args, protocol.decode(read(a.tree_grant)))
        elif a.action in ("repair-compare", "repair-archive", "repair-review"):
            pair = (a.root, protocol.decode(read(a.grant)), a.run, a.receipt_sha256,
                    protocol.decode(read(a.candidate_grant)), a.candidate_run,
                    a.candidate_receipt_sha256, a.tree_receipt_sha256)
            if a.action == "repair-compare":
                result = repair_evaluation.compare_tasks(*pair)
            elif a.action == "repair-archive":
                result = repair_memory.archive(*pair, protocol.decode(read(a.memory_grant)))
            else:
                result = repair_memory.review(*pair, a.experience_sha256,
                                              protocol.decode(read(a.memory_grant)))
        elif a.action == "repair-recall":
            result = repair_recall.recall(a.root, protocol.decode(read(a.query)),
                                         protocol.decode(read(a.sources)))
        elif a.action in ("status", "cancel"):
            result = getattr(journal, a.action)(a.root, a.task_id)
        else:
            result = journal.page(a.root, a.task_id, a.action, a.after, a.limit)
    except (attempts.Busy, sqlite3.Error, ValueError, OSError, TypeError, KeyError,
            OverflowError, RecursionError) as exc:
        parser.exit(2, f"blocked ({type(exc).__name__})\n")
    print(json.dumps(result, sort_keys=True, allow_nan=False))
    if a.action == "run" and result["state"] != "completed":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
