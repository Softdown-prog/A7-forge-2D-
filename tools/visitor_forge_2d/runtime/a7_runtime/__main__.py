"""Local A7 runtime CLI. Queue submission uses versioned JSON on stdin."""

import argparse
import os
from pathlib import Path
import sys

from .contract import MAX_REQUEST, Rejected, dumps, load
from .queue import Queue
from .worker import health, serve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("serve", "submit", "summary", "health", "pause", "resume", "maintenance-on",
                 "maintenance-off", "prune", "service-check", "service-smoke", "migrate",
                 "drive-scan", "migrate-drive"):
        commands.add_parser(name)
    status = commands.add_parser("status")
    lookup = status.add_mutually_exclusive_group(required=True)
    lookup.add_argument("--id")
    lookup.add_argument("--key")
    args = parser.parse_args()
    root = Path(os.environ.get("A7_RUNTIME_STATE", "/var/lib/a7-runtime"))
    health_path = Path(os.environ.get("A7_RUNTIME_HEALTH", "/tmp/a7-health.json"))
    status_path = Path(os.environ.get("A7_RUNTIME_STATUS", str(root / "status.json")))
    socket_path = Path(os.environ.get("A7_RUNTIME_SOCKET", str(root / "submit.sock")))
    try:
        command = args.command
        if command == "health":
            result = health(health_path)
        elif command in ("service-check", "service-smoke", "migrate"):
            from .tasks import knowledge
            result = knowledge(command.removeprefix("service-"))
        elif command == "migrate-drive":
            from .drive.storage import migrate
            result = migrate()
        else:
            queue = Queue(root)
            queue.initialize()
            operations = {
                "submit": lambda: queue.submit(load(sys.stdin.buffer.read(MAX_REQUEST + 1))),
                "summary": queue.summary,
                "status": lambda: queue.status(args.key if args.key is not None else args.id,
                                               by_key=args.key is not None),
                "pause": lambda: queue.set_control("paused", True),
                "resume": lambda: queue.set_control("paused", False),
                "maintenance-on": lambda: queue.set_control("maintenance", True),
                "maintenance-off": lambda: queue.set_control("maintenance", False),
                "prune": lambda: {"pruned": queue.prune()},
            }
            if command == "drive-scan":
                from .drive.client import enabled
                from .drive.state import DriveQueue
                if not enabled():
                    raise Rejected("Drive ingestion is disabled")
                drive = DriveQueue(queue)
                drive.initialize()
                result = drive.schedule()
            elif command == "serve":
                serve(queue, socket_path, status_path, health_path)
                return 0
            else:
                result = operations[command]()
    except Rejected as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except Exception as exc:
        # Includes SDK and database errors, whose raw messages may contain credentials.
        print(f"A7 runtime operation failed ({type(exc).__name__})", file=sys.stderr)
        return 1
    print(dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
