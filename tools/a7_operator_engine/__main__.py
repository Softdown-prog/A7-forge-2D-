"""Local administrative interface. Run from a trusted checkout only."""
import argparse
import json
from pathlib import Path
import sqlite3

from ..a7_execution_environment import attempts
from ..a7_execution_environment.workspace import MAX_CONTROL, canonical, digest
from . import diagnostic_query, engine, journal, protocol, snapshot


def read(path):
    with path.open("rb") as stream:
        return stream.read(MAX_CONTROL + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("validate").add_argument("plan", type=Path)
    actions.add_parser("snapshot").add_argument("source", type=Path)
    actions.add_parser("capabilities").add_argument("--probe", type=Path)
    diagnostic = actions.add_parser("diagnostic")
    diagnostic.add_argument("root", type=Path)
    diagnostic.add_argument("--grant", type=Path, required=True)
    diagnostic.add_argument("--run", type=int, required=True)
    diagnostic.add_argument("--receipt-sha256", required=True)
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
