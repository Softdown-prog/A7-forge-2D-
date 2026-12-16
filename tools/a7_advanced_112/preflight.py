"""Read-only diagnostics for direct execution on the VPS. No training or Docker jobs."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

from .panel import REV, NAME, project


def command(*args, expected=None, stdin=""):
    try:
        proc = subprocess.run(args, input=stdin, text=True, timeout=15,
                              capture_output=True, check=True)
        return expected is None or proc.stdout.strip() == expected
    except (OSError, subprocess.SubprocessError):
        return False


def inspect():
    repo = Path(__file__).resolve().parents[2]
    checks = {}
    checks["non_root"] = os.getuid() != 0 and os.getgid() != 0
    checks["utilities"] = all(shutil.which(t) for t in ("git", "bash", "flock", "tar", "tee"))
    checks["generator_commit"] = command("git", "-C", str(repo), "cat-file", "-e", REV+"^{commit}")
    python = os.environ.get("A7_OPERATOR_PYTHON") or "python3"
    checks["python_numpy"] = command(python, "-B", "-c",
        "import sys,numpy as n;sys.exit(int(sys.version_info<(3,11) or n.dot(n.arange(3.),n.arange(3.))!=5))")
    checks["node_typescript"] = command("node", str(repo/"tools/a7_code_learning/structure.cjs"),
                                        stdin="const x: number = 1;")
    docker = ("/usr/bin/docker", "--host", "unix:///var/run/docker.sock")
    checks["docker"] = command(*docker, "version", "--format", "{{.Server.Version}}")
    image = os.environ.get("IMAGE_ID", "")
    checks["image"] = bool(re.fullmatch("sha256:[a-f0-9]{64}", image)) and command(
        *docker, "image", "inspect", image, "--format", "{{.Id}}", expected=image)
    base = Path(os.environ.get("A7_OPERATOR_ROOT", ""))
    checks["storage"] = (base.is_absolute() and base.is_dir() and os.access(base, os.W_OK|os.X_OK)
                         and not base.resolve().is_relative_to(repo))
    approval = Path(os.environ.get("APPROVAL_JSON", ""))
    checks["review_format"] = False
    if (approval.is_absolute() and approval.is_file() and not approval.resolve().is_relative_to(repo)):
        try:
            data = json.loads(approval.read_bytes())
            checks["review_format"] = (isinstance(data, dict)
                and set(data) == {"reviewer","license","license_evidence"}
                and all(isinstance(v, str) and v.strip() for v in data.values())
                and bool(re.fullmatch("[a-z0-9][a-z0-9_-]{0,79}", data["reviewer"])))
        except (OSError, ValueError):
            pass
    state = "not_started" if checks["storage"] else "unavailable"
    if checks["storage"]:
        try:
            jobs, _ = project(base.resolve()/NAME)
            if jobs:
                state = jobs[0]["status"]
        except (ValueError, OSError):
            state = "unavailable"
    return dict(checks=checks, missing=[k for k,v in checks.items() if not v], state=state)


if __name__ == "__main__":
    report = inspect()
    print(json.dumps(report, indent=2))
    sys.exit(int(bool(report["missing"])))
