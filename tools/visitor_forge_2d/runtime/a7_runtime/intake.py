"""Pull authenticated main-branch requests without a GitHub runner on the VPS."""

import argparse
from contextlib import closing
import os
from pathlib import Path
import socket
import sqlite3
import sys
import time

from .contract import MAX_REQUEST, Rejected, dumps, load, validate
from .github import TASK_WORKFLOW, configured_github, number
from .queue import Busy
from .worker import lock


def deliver(socket_path, request):
    with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as client:
        client.settimeout(8)
        client.connect(str(socket_path))
        client.sendall((dumps(request) + "\n").encode())
        with client.makefile("rb") as stream:
            reply = load(stream.readline(MAX_REQUEST + 1))
    if not reply["ok"]:
        exc = Busy if reply["retry"] else Rejected
        raise exc(reply["error"])
    return {key: reply[key] for key in ("id", "status", "duplicate")}


def receive(github, run_id, socket_path):
    payload = github.approved_artifact(run_id, TASK_WORKFLOW)
    if set(payload) != {"version", "sha", "run", "request"}:
        raise Rejected("invalid workflow envelope")
    return deliver(socket_path, validate(payload["request"]))


def sweep(github, socket_path, receipts, requested=None):
    receipts.mkdir(mode=0o700, parents=True, exist_ok=True)
    with lock(receipts / "intake.lock"), closing(sqlite3.connect(receipts / "intake.sqlite3")) as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS handled (run INTEGER PRIMARY KEY, time INTEGER, outcome TEXT)")
        conn.execute("DELETE FROM handled WHERE time < ?", (int(time.time()) - 14 * 86400,))
        conn.commit()
        failed = False
        for run_id in (github.task_runs() if requested is None else [requested]):
            row = conn.execute("SELECT outcome FROM handled WHERE run=?", (run_id,)).fetchone()
            if row:
                if requested is not None:
                    print(row[0])
                    return "error" in load(row[0])
                continue
            try:
                outcome = {"run": run_id, **receive(github, run_id, socket_path)}
            except Busy:
                raise
            except Rejected as exc:
                outcome = {"run": run_id, "error": str(exc)}
                failed = True
            serialized = dumps(outcome)
            conn.execute("INSERT INTO handled VALUES (?,?,?)", (run_id, int(time.time()), serialized))
            conn.commit()
            print(serialized, flush=True)
        return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", nargs="?", help="Receive one run ID, or sweep recent runs when omitted")
    args = parser.parse_args()
    try:
        run_id = number(args.run) if args.run is not None else None
        receipts = Path(os.environ.get("A7_RUNTIME_RECEIPTS", "/var/lib/a7-runtime-intake"))
        socket_path = Path(os.environ.get("A7_RUNTIME_HOST_SOCKET", "/var/lib/a7-runtime-inbox/submit.sock"))
        return int(sweep(configured_github(), socket_path, receipts, run_id))
    except Rejected as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except Exception as exc:
        # Transport errors may contain signed URLs.
        print(f"A7 request intake failed ({type(exc).__name__})", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
