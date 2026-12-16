"""Local supervised NPC sessions. No shell, network, Blender or publication."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import sqlite3
from uuid import uuid4

from . import npc_context as ctx

COMMANDS = {"inspect": "ver ficha", "prepare": "preparar pedido"}


def digest(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def resolve(turns, done, asset=None):
    previous = None
    if done:
        asset, previous = done[-1]["asset"], done[-1]["action"]
    pending, result = ctx.resolve_turns(turns, asset, previous=previous)
    if not pending:
        raise ValueError(result["status"])
    prepared = {r["asset"] for r in done if r["action"] == "prepare"}
    steps = []
    for target, action, *_ in pending:
        if action == "prepare" and target in prepared:
            raise ValueError("duplicate_job")
        steps.append(dict(asset=target, action=action, pins=ctx.op.PINS[target]))
    return steps


def advance(state):
    step = state["pending"][0]
    action, asset = step["action"], step["asset"]
    if action not in COMMANDS or ctx.op.PINS.get(asset) != step["pins"]:
        raise ValueError("Catalog changed; review the session")
    try:
        proposal = ctx.op.plan(ctx.op.train(), COMMANDS[action], asset, state["root"])
        if proposal["decision"] != action or proposal["sha256"] != step["pins"]:
            raise ValueError("Proposal mismatch")
    except (OSError, ValueError) as error:
        state["failure"] = str(error)
        state["status"] = "blocked"
        return
    state["pending"].pop(0)
    state["done"].append(dict(**step, receipt=proposal, revision=state["revision"]))
    state["status"] = "waiting" if state["pending"] else "complete"


def revise(state, turns):
    if turns:
        state["pending"] = resolve(turns, state["done"], state["initial"])
    elif state["status"] == "blocked":
        # One diagnostic before retrying a preparation. Never skip a failed check.
        first = state["pending"][0]
        if first["action"] == "prepare" and not first.get("diagnosed"):
            first["diagnosed"] = True
            state["pending"].insert(0, dict(first, action="inspect"))
    else:
        raise ValueError("Provide replacement instructions")
    state.pop("failure", None)
    state["status"] = "waiting"


def session(db, command, *, root=None, turns=None, asset=None, expected=None):
    """One private SQLite file per session. The caller supplies the reviewed digest."""
    path = Path(db).absolute()
    if path.is_symlink():
        raise ValueError("Invalid session path")
    if command == "start":
        if root is None or not Path(root).is_dir():
            raise ValueError("Missing checkout")
        initial = resolve(turns, [], asset)
        path.touch(mode=0o600, exist_ok=False)
    with closing(sqlite3.connect(path.as_uri() + "?mode=rw", uri=True)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        if command == "start":
            conn.execute("CREATE TABLE history (revision INTEGER PRIMARY KEY, snapshot TEXT)")
            state = dict(sessionId=uuid4().hex, contract="A7_NPC_SESSION_V1", root=str(Path(root).resolve()),
                         initial=asset, pending=initial, done=[], revision=0, status="waiting")
        else:
            if command == "history":
                entries = []
                for snapshot, in conn.execute("SELECT snapshot FROM history ORDER BY revision"):
                    saved = json.loads(snapshot)
                    entries.append(dict(revision=saved["revision"], status=saved["status"],
                                        completed=len(saved["done"]), pending=len(saved["pending"]),
                                        failure=saved.get("failure"), token=digest(saved)))
                return entries
            row = conn.execute("SELECT snapshot FROM history ORDER BY revision DESC LIMIT 1").fetchone()
            if not row:
                raise ValueError("Empty session")
            state = json.loads(row[0])
            if command == "status":
                return dict(state, token=digest(state))
            if expected != digest(state):
                raise ValueError("Review latest snapshot before proceeding")
            if command == "step" and state["status"] == "waiting":
                advance(state)
            elif command == "replan":
                revise(state, turns)
            else:
                raise ValueError("Invalid transition")
        state["revision"] += 1
        conn.execute("INSERT INTO history VALUES (?,?)", (state["revision"], json.dumps(state)))
        return dict(state, token=digest(state))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("db", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    start = sub.add_parser("start")
    start.add_argument("root", type=Path)
    start.add_argument("turns", nargs="+")
    start.add_argument("--asset", choices=sorted(ctx.op.PINS))
    sub.add_parser("status")
    sub.add_parser("history")
    sub.add_parser("step").add_argument("expected")
    revise_parser = sub.add_parser("replan")
    revise_parser.add_argument("expected")
    revise_parser.add_argument("turns", nargs="*")
    try:
        print(json.dumps(session(**vars(parser.parse_args())), indent=2, ensure_ascii=False))
    except (ValueError, OSError, sqlite3.Error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
