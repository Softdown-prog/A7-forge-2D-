"""Explicit, journaled A7 update and rollback on a fresh environment or healthy baseline."""

import argparse
import os
from pathlib import Path
import subprocess
import sys
import time

from .contract import Rejected, dumps, load
from .github import IMAGE, RELEASE_WORKFLOW, configured_github, number, release
from .queue import Busy, count_env
from .worker import atomic_json, lock, sync_directory


class Docker:
    def __init__(self, directory):
        self.base = ["docker", "compose", "--project-name", "a7-forge-runtime", "--env-file",
                     os.environ.get("A7_RUNTIME_CONFIG", "/etc/a7-runtime/runtime.env"),
                     "-f", str(directory / "compose.yaml"), "-f", str(directory / "compose.production.yaml")]
        if os.environ.get("A7_RUNTIME_DRIVE_OVERLAY", "0") == "1":
            self.base.extend(("-f", str(directory / "compose.drive.yaml")))

    @staticmethod
    def command(arguments, *, environment=None, timeout=120):
        process = subprocess.run(arguments, env=environment, text=True, stdout=subprocess.PIPE,
                                 stderr=subprocess.PIPE, timeout=timeout, check=False)
        if process.returncode:
            raise Rejected("Docker operation failed; inspect runtime status and Docker service locally")
        return process.stdout.strip()

    def compose(self, version, *arguments, timeout=120):
        environment = {**os.environ, "A7_RUNTIME_IMAGE": version["image"]}
        return self.command(self.base + list(arguments), environment=environment, timeout=timeout)

    def verify_image(self, version, *, pull):
        image = version["image"]
        if pull:
            self.command(["docker", "pull", image], timeout=300)
        fmt = '{{ index .Config.Labels "org.opencontainers.image.revision" }} {{.Os}}/{{.Architecture}}'
        if self.command(["docker", "image", "inspect", "--format", fmt, image]) != (
                version["sha"] + " " + version["platform"]):
            raise Rejected("image label or platform differs from approved manifest")
        # Keeps rollback images tagged locally, while all executions use registry digest references.
        tag = f"{IMAGE}:retained-{version['sha']}-{image.split(':')[-1][:16]}"
        self.command(["docker", "tag", image, tag])

    def exec(self, version, command):
        return load(self.compose(version, "exec", "-T", "runtime", "python", "-m", "a7_runtime", command,
                                 timeout=15))

    def hold_first(self, version):
        if self.compose(version, "ps", "--all", "--quiet", "runtime"):
            raise Rejected("existing runtime without a journal; restore its admin state before bootstrap")
        self.compose(version, "run", "-T", "--rm", "--no-deps", "--pull", "never", "runtime", "maintenance-on")

    def first_cleanup(self, version):
        self.compose(version, "rm", "--stop", "--force", "runtime")

    def healthy(self, version):
        status = self.exec(version, "health")
        if status["release"] != version["sha"] or status["dependencies"] != "ready":
            raise Rejected("runtime health or release mismatch")
        return status

    def up(self, version):
        self.compose(version, "up", "--detach", "--no-deps", "--no-build", "--pull", "never",
                     "--wait", "--wait-timeout", "95", "runtime", timeout=110)
        self.healthy(version)
        queue = self.exec(version, "summary")
        if not queue["maintenance"] or queue["running"]:
            raise Rejected("candidate did not start with the expected maintenance gate")

    def migrate(self, version):
        self.compose(version, "run", "-T", "--rm", "--no-deps", "--pull", "never", "migrate")


class Update:
    def __init__(self, state_path, docker, drain_seconds):
        self.state_path = state_path
        self.docker = docker
        self.drain_seconds = drain_seconds
        if state_path.exists():
            self.state = load(state_path.read_bytes(), 8192)
            if self.state["version"] != 1:
                raise Rejected("unsupported updater journal version")
        else:
            self.state = {"version": 1, "current": None, "previous": None, "pending": None}

    def save(self, **changes):
        state = {**self.state, **changes}
        atomic_json(self.state_path, state)
        sync_directory(self.state_path.parent)
        self.state = state

    def drain(self, version):
        self.docker.exec(version, "maintenance-on")
        deadline = time.monotonic() + self.drain_seconds
        while self.docker.exec(version, "summary")["running"]:
            if time.monotonic() >= deadline:
                raise Busy("drain deadline reached; update deferred")
            time.sleep(min(0.5, max(0, deadline - time.monotonic())))

    def recover(self):
        pending, current = self.state["pending"], self.state["current"]
        if pending is None:
            return self.state
        phase, candidate = pending["phase"], pending["candidate"]
        if phase == "switching":
            if current:
                self.docker.verify_image(current, pull=False)
                self.docker.up(current)
            else:
                self.docker.first_cleanup(candidate)
        elif phase == "enable":
            self.docker.healthy(current)
        if current:
            self.docker.exec(current, "maintenance-off")
        self.save(pending=None)
        return self.state

    def change(self, candidate, *, pull, bootstrap_migrate=False):
        if self.state["pending"] is not None:
            raise Rejected("update pending; run recover")
        current = self.state["current"]
        if bootstrap_migrate and current:
            raise Rejected("bootstrap migration applies only before the first runtime installation")
        if candidate == current:
            self.docker.healthy(current)
            return self.state
        self.docker.verify_image(candidate, pull=pull)
        if current:
            # Verify the pinned rollback image remains available before changing any service.
            self.docker.verify_image(current, pull=False)
        pending = {"phase": "draining", "candidate": candidate}
        self.save(pending=pending)
        try:
            if current:
                self.drain(current)
            else:
                self.docker.hold_first(candidate)
                if bootstrap_migrate:
                    self.docker.migrate(candidate)
            self.save(pending={**pending, "phase": "switching"})
            self.docker.up(candidate)
        except (Rejected, subprocess.TimeoutExpired):
            # If fallback fails, leave the journal and maintenance gate intact for recover.
            self.recover()
            raise
        self.save(current=candidate, previous=current, pending={**pending, "phase": "enable"})
        return self.recover()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    apply = commands.add_parser("apply")
    apply.add_argument("run", help="Approved release workflow run ID")
    apply.add_argument("--bootstrap-migrate", action="store_true")
    for name in ("rollback", "recover", "status"):
        commands.add_parser(name)
    args = parser.parse_args()
    try:
        state = Path(os.environ.get("A7_RUNTIME_ADMIN_DIR", "/var/lib/a7-runtime-admin"))
        state.mkdir(mode=0o700, parents=True, exist_ok=True)
        with lock(state / "update.lock"):
            update = Update(state / "release.json", Docker(Path(__file__).resolve().parents[1]),
                            count_env("A7_RUNTIME_DRAIN_SECONDS", 45, 0, 300))
            if args.command == "apply":
                data = release(configured_github().approved_artifact(number(args.run), RELEASE_WORKFLOW))
                result = update.change(data, pull=True, bootstrap_migrate=args.bootstrap_migrate)
            elif args.command == "rollback":
                data = update.state["previous"]
                if not data:
                    raise Rejected("no last healthy version available")
                result = update.change(data, pull=False)
            elif args.command == "recover":
                result = update.recover()
            else:
                result = update.state
            print(dumps(result))
        return 0
    except Rejected as exc:
        print(str(exc), file=sys.stderr)
        return 2
    except Exception as exc:
        print(f"A7 update failed ({type(exc).__name__}); check the local release journal", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
