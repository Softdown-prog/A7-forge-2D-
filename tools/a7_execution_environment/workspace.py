"""Private task directories and immutable, hash-bound control artifacts (Linux)."""
import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import uuid

SCHEMA = "A7_EXECUTION_WORKSPACE_V1"
SECTIONS = ("inputs", "work", "outputs", "evidence")
ARTIFACT_SECTIONS = ("inputs", "outputs", "evidence")
ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,79}\Z")
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
SHA = re.compile(r"[a-f0-9]{64}\Z")
# Control records only, not a limit on work files or training datasets.
MAX_CONTROL = 16 * 1024 * 1024
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | os.O_CLOEXEC
READ_FLAGS = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | os.O_CLOEXEC


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def binding(task_id, plan_sha256):
    require(isinstance(task_id, str) and ID.fullmatch(task_id), "invalid task ID")
    require(isinstance(plan_sha256, str) and SHA.fullmatch(plan_sha256), "invalid plan hash")
    return {"schema": SCHEMA, "task_id": task_id, "plan_sha256": plan_sha256}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode() + b"\n"


def _private(st):
    require(st.st_uid == os.geteuid() and not st.st_mode & 0o077,
            "workspace must be owned by manager and private")


@contextmanager
def _directory(name, parent=None):
    fd = os.open(name, DIR_FLAGS, dir_fd=parent)
    try:
        _private(os.fstat(fd))
        yield fd
    finally:
        os.close(fd)


def _read(fd, name):
    file_fd = os.open(name, READ_FLAGS, dir_fd=fd)
    with os.fdopen(file_fd, "rb") as stream:
        st = os.fstat(stream.fileno())
        _private(st)
        require(stat.S_ISREG(st.st_mode) and st.st_nlink == 1, "unsafe control file")
        require(st.st_size <= MAX_CONTROL, "control record too large")
        raw = stream.read(MAX_CONTROL + 1)
        require(len(raw) <= MAX_CONTROL, "control record too large")
        return raw


def _publish(fd, name, raw):
    require(isinstance(raw, bytes) and len(raw) <= MAX_CONTROL, "invalid control record")
    tmp = ".pending-" + uuid.uuid4().hex
    file_fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                      0o600, dir_fd=fd)
    try:
        with os.fdopen(file_fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        # Atomic publication without replacement; concurrent writers fail closed.
        os.link(tmp, name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
    finally:
        os.unlink(tmp, dir_fd=fd)
        os.fsync(fd)
    return digest(raw)


class Workspace:
    """Trusted manager only. A workspace is not a container security boundary."""
    def __init__(self, root, task_id, plan_sha256):
        self.root = Path(root)
        require(self.root.is_absolute(), "absolute private root required")
        self.identity = binding(task_id, plan_sha256)
        self.task_id = task_id

    def create(self):
        """Allocate once; incomplete creation is never silently reused."""
        with _directory(self.root) as parent:
            os.mkdir(self.task_id, 0o700, dir_fd=parent)
            os.fsync(parent)
            with _directory(self.task_id, parent) as task:
                for section in SECTIONS:
                    os.mkdir(section, 0o700, dir_fd=task)
                os.fsync(task)
                _publish(task, "workspace.json", canonical(self.identity))
        return self.identity.copy()

    @contextmanager
    def _open(self):
        with _directory(self.root) as parent, _directory(self.task_id, parent) as task:
            require(_read(task, "workspace.json") == canonical(self.identity),
                    "workspace binding mismatch")
            for section in SECTIONS:
                with _directory(section, task):
                    pass
            yield task

    def verify(self):
        with self._open():
            return self.identity.copy()

    @contextmanager
    def _section(self, section, name):
        require(section in ARTIFACT_SECTIONS, "invalid control section")
        require(isinstance(name, str) and NAME.fullmatch(name), "invalid artifact name")
        with self._open() as task, _directory(section, task) as fd:
            yield fd

    def publish(self, section, name, raw):
        with self._section(section, name) as fd:
            sha = _publish(fd, name, raw)
        return {"section": section, "name": name, "sha256": sha, "bytes": len(raw)}

    def read(self, section, name, expected_sha256):
        require(isinstance(expected_sha256, str) and SHA.fullmatch(expected_sha256),
                "expected artifact hash required")
        with self._section(section, name) as fd:
            raw = _read(fd, name)
        require(digest(raw) == expected_sha256, "artifact hash mismatch")
        return raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("create", "verify"))
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--task-id", required=True)
    parser.add_argument("--plan-sha256", required=True)
    args = parser.parse_args()
    try:
        workspace = Workspace(args.root, args.task_id, args.plan_sha256)
        report = getattr(workspace, args.operation)()
        print(json.dumps(report, sort_keys=True, separators=(",", ":")))
        return 0
    except (OSError, ValueError) as exc:
        parser.exit(2, "workspace blocked (" + type(exc).__name__ + ")\n")


if __name__ == "__main__":
    raise SystemExit(main())
