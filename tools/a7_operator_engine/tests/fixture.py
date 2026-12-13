"""Only constant local test sources. Never point this harness at project code."""
import json
import os
from pathlib import Path
import shutil
import subprocess
from unittest.mock import patch

from tools.a7_execution_environment import supervisor
from tools.a7_execution_environment.workspace import canonical, digest
from tools.a7_operator_engine import engine, protocol, snapshot

PILOT = Path(__file__).with_name("pilot.json")
IMAGE = "sha256:" + "a" * 64
CID = b"b" * 64


def prepare(source, invalid=False):
    source.mkdir()
    files = {"main.py": "def broken(:\n" if invalid else "raise SystemExit(17)\n",
             "main.js": "throw Error('should never execute');\n",
             "main.ts": "const n: number = 4;\n",
             "main.cpp": "static_assert(3 + 4 == 7);\n"}
    for filename, content in files.items():
        (source / filename).write_text(content)

    def git(*args):
        return subprocess.check_output(
            ["git", "-c", "maintenance.auto=false", "-c", "gc.auto=0", *args], cwd=source,
            env={"PATH": os.environ["PATH"], "HOME": str(source), "GIT_CONFIG_NOSYSTEM": "1",
                 "GIT_AUTHOR_DATE": "2020-01-01T00:00:00Z", "GIT_COMMITTER_DATE": "2020-01-01T00:00:00Z"})

    git("init", "-q", "--template=", "-b", "fixture")
    git("add", "--", *files)
    git("-c", "user.name=Fixture", "-c", "user.email=test@example.invalid", "commit", "-qm", "pilot")
    plan = json.loads(PILOT.read_bytes())
    plan["revision"] = git("rev-parse", "HEAD").decode().strip()
    plan["snapshot_sha256"] = snapshot.snapshot(source)
    return plan


def approve(plan):
    # Test authority only. Production has no auto-grant helper.
    return dict(schema=protocol.GRANT, task_id=plan["task_id"], plan_sha256=digest(canonical(plan)),
                project="sample", revision=plan["revision"], snapshot_sha256=plan["snapshot_sha256"],
                tools=list(plan["permissions"]), image_id=IMAGE, limits=dict(plan["resources"]),
                max_attempts=3)


def response(stdout=b"", code=0, reason="completed", stderr=b""):
    return dict(stdout=stdout, code=code, reason=reason, stderr=stderr)


class DockerFixture:
    """Simulated Docker CLI lifecycle with real, fixed local check commands."""

    def __init__(self, root, fault=None, *, task_id="pilot"):
        self.task_id = task_id
        self.work = root / task_id / "work"
        self.fault = fault
        self.calls = []

    def __call__(self, argv, env, timeout):
        action = argv[5]
        if action == "image":
            return response(b"null")
        if action == "create":
            # Check the supervisor actually requested this fixture's task and mount.
            # Never silently run a candidate check against the original fixture.
            i = argv.index("--entrypoint")
            options = argv[6:i]
            labels = [options[j + 1] for j, v in enumerate(options) if v == "--label"]
            mounts = [options[j + 1] for j, v in enumerate(options) if v == "--mount"]
            expected = f"type=bind,src={self.work},dst=/work,readonly,bind-recursive=disabled"
            task_labels = [v for v in labels if v.startswith("com.softdown.a7.task=")]
            if mounts != [expected] or task_labels != ["com.softdown.a7.task=" + self.task_id]:
                raise AssertionError("fixture task or mount mismatch")
            if self.fault == "creation":
                os._exit(71)
            self.binary = Path(argv[i + 1]).name
            self.args = argv[i + 3:]
            return response(CID)
        if action == "start":
            self.calls.append(self.binary)
            if self.fault == "timeout":
                return response(code=None, reason="timed_out")
            exe = shutil.which(self.binary)
            if not exe:
                raise AssertionError(f"missing test prerequisite {self.binary}")
            result = subprocess.run([exe, *self.args], cwd=self.work, timeout=timeout,
                                    stdin=subprocess.DEVNULL, capture_output=True,
                                    env={"PATH": os.environ["PATH"], "HOME": str(self.work),
                                         "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"})
            self.code = result.returncode
            return response(result.stdout, self.code, stderr=result.stderr)
        if action == "inspect":
            return response(json.dumps(dict(Status="exited", Running=False, ExitCode=self.code,
                                            Error="", OOMKilled=False)).encode())
        if action == "rm":
            return response(CID, 1 if self.fault == "cleanup" else 0)
        raise AssertionError("unknown docker lifecycle action")


def worker(root, grant, limit=None, fault=None):
    with patch.object(supervisor, "capture", DockerFixture(root, fault, task_id=grant["task_id"])):
        if fault == "pinned":
            with patch.object(engine, "_finish", side_effect=lambda *_: os._exit(72)):
                engine.run(root, grant)
        elif fault == "lost":
            with patch.object(engine, "_pin", side_effect=lambda *_: os._exit(73)):
                engine.run(root, grant)
        else:
            engine.run(root, grant, max_steps=limit)
