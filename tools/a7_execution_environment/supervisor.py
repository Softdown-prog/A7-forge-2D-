"""Opt-in local Docker supervisor for typed, read-only checks on Linux."""
from contextlib import contextmanager
from dataclasses import dataclass
import math
import os
from pathlib import Path
import re
import selectors
import signal
import subprocess
import tempfile
import time
import uuid
import json

if __package__:
    from . import adapters, attempts, diagnostics
    from .workspace import canonical
else:
    import adapters
    import attempts
    import diagnostics
    from workspace import canonical

DOCKER = "/usr/bin/docker"
HOST = "unix:///var/run/docker.sock"


class Blocked(RuntimeError):
    """No successful receipt: inspect named container before retrying."""


class ImageUnavailable(Blocked):
    """Image inspection failed before publication of any container intent."""


@dataclass(frozen=True)
class Policy:
    image_id: str
    memory_mib: int
    cpus: float
    pids: int
    timeout_seconds: float
    tmpfs_mib: int

    def validate(self):
        if not isinstance(self.image_id, str) or not re.fullmatch(r"sha256:[a-f0-9]{64}", self.image_id):
            raise ValueError("local immutable image ID required")
        for value in (self.memory_mib, self.pids, self.tmpfs_mib):
            if type(value) is not int or value <= 0:
                raise ValueError("positive integer resource limit required")
        for value in (self.cpus, self.timeout_seconds):
            if type(value) not in (int, float) or not math.isfinite(value) or value <= 0:
                raise ValueError("positive finite resource limit required")


def capture(argv, env, timeout, limit=adapters.MAX_CAPTURE):
    """Drain both streams with a hard capture bound; kill CLI group on abort."""
    deadline = time.monotonic() + timeout
    buffers = {"stdout": bytearray(), "stderr": bytearray()}
    proc = subprocess.Popen(argv, env=env, cwd="/", stdin=subprocess.DEVNULL,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                            start_new_session=True)
    reason = "completed"
    try:
        with selectors.DefaultSelector() as sel:
            for key in buffers:
                sel.register(getattr(proc, key), selectors.EVENT_READ, key)
            while sel.get_map():
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    reason = "timed_out"
                    break
                for event, _ in sel.select(remaining):
                    data = os.read(event.fd, 65536)
                    if not data:
                        sel.unregister(event.fileobj)
                        continue
                    buf = buffers[event.data]
                    room = limit - len(buf)
                    buf.extend(data[:room])
                    if len(data) > room:
                        reason = "capture_limit"
                        break
                if reason != "completed":
                    break
            if reason == "completed":
                try:
                    proc.wait(timeout=max(0, deadline - time.monotonic()))
                except subprocess.TimeoutExpired:
                    reason = "timed_out"
    finally:
        if reason != "completed" or proc.poll() is None:
            try:
                os.killpg(proc.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            proc.wait()
        proc.stdout.close()
        proc.stderr.close()
    return {"reason": reason, "code": proc.returncode if reason == "completed" else None,
            **{key: bytes(buf) for key, buf in buffers.items()}}


def create_args(command, policy, work, name, uid, gid):
    """Only called for adapters.prepare output, never exposed to a plan."""
    policy.validate()
    if uid <= 0 or gid <= 0:
        raise ValueError("non-root manager UID/GID required")
    if not work.is_absolute() or any(c in str(work) for c in (",", "\n", "\r")):
        raise ValueError("invalid bind source")
    args = ["create", "--name", name, "--label", "com.softdown.a7.check=1",
            "--pull=never", "--init", "--read-only", "--network=none",
            "--cap-drop=ALL", "--security-opt=no-new-privileges:true",
            "--user", f"{uid}:{gid}", "--pids-limit", str(policy.pids),
            "--memory", f"{policy.memory_mib}m", "--memory-swap", f"{policy.memory_mib}m",
            "--cpus", str(policy.cpus), "--log-driver=none", "--workdir", "/work",
            "--tmpfs", f"/tmp:rw,nosuid,nodev,size={policy.tmpfs_mib}m,mode=1777",
            "--mount", f"type=bind,src={work},dst=/work,readonly,bind-recursive=disabled"]
    for key, value in sorted(command["env"].items()):
        args += ["--env", f"{key}={value}"]
    return args + ["--entrypoint", command["argv"][0], policy.image_id, *command["argv"][1:]]


def _ok(result):
    return result["reason"] == "completed" and result["code"] == 0


def run(request, workspace, policy):
    """Trusted supervisor entrypoint; policy/workspace are not task parameters."""
    adapters.prepare(request)
    policy.validate()
    with session(workspace) as (_, dispatch):
        return dispatch(request, policy)


@contextmanager
def session(workspace):
    """Keep the same supervisor lease across orchestration and tool calls."""
    with attempts.lease(workspace) as task_fd:
        active = True

        def dispatch(request, policy, *, attempt_id=None):
            if not active:
                raise Blocked("session ended")
            adapters.prepare(request)
            policy.validate()
            audit = attempts.scan_locked(task_fd, workspace.identity)
            if audit["status"] != "clear":
                raise Blocked("attempt history requires reconciliation")
            token = uuid.uuid4().hex if attempt_id is None else attempt_id
            if not isinstance(token, str) or not re.fullmatch(r"[a-f0-9]{32}", token):
                raise ValueError("invalid supervisor attempt id")
            return _run_locked(request, workspace, policy, "a7-check-" + token)

        try:
            yield task_fd, dispatch
        finally:
            active = False


def _run_locked(request, workspace, policy, name):
    work = workspace.root / workspace.task_id / "work"
    uid, gid = os.geteuid(), os.getegid()
    command = adapters.prepare(request)
    args = create_args(command, policy, work, name, uid, gid)
    args[1:1] = ["--label", "com.softdown.a7.task=" + workspace.task_id]
    attempt = {"schema": "A7_EXECUTION_ATTEMPT_V1", "container_name": name,
               "workspace": workspace.identity.copy(), "image_id": policy.image_id,
               "request_sha256": adapters.fingerprint(request),
               "command_sha256": adapters.fingerprint(command)}
    # Administrator must ensure a trusted rootful local daemon and stable,
    # private, quiescent source tree (same UID, no secrets or production mounts).
    if work.stat().st_gid != gid:
        raise ValueError("work GID must match manager")
    with tempfile.TemporaryDirectory(prefix="a7-docker-") as config:
        env = {"PATH": "/usr/bin:/bin", "HOME": config, "LANG": "C", "LC_ALL": "C"}

        def docker(tail, timeout=30):
            return capture([DOCKER, "--config", config, "--host", HOST, *tail], env, timeout)

        try:
            volumes = docker(["image", "inspect", "--format", "{{json .Config.Volumes}}", policy.image_id])
        except OSError as exc:
            raise ImageUnavailable("local Docker unavailable") from exc
        if not _ok(volumes) or volumes["stdout"].strip() not in (b"null", b"{}"):
            raise ImageUnavailable("image unavailable or declares volumes")
        # Persist intent before any container creation. Missing final receipt is
        # an uncertain attempt, not permission to replay it.
        intent = workspace.publish("evidence", name + ".intent.json", canonical(attempt))
        created = docker(args)
        raw = created["stdout"].strip()
        if not _ok(created) or not re.fullmatch(rb"[a-f0-9]{64}", raw):
            raise Blocked("creation uncertain; reconcile " + name)
        cid = raw.decode("ascii")
        detail = {}

        def runner(_):
            observed = docker(["start", "--attach", cid], policy.timeout_seconds)
            reason = observed["reason"]
            if reason == "completed":
                state = docker(["inspect", "--format", "{{json .State}}", cid])
                if not _ok(state):
                    raise Blocked("exit state uncertain; reconcile " + cid)
                try:
                    data = json.loads(state["stdout"])
                    valid = (data["Status"] == "exited" and data["Running"] is False
                             and type(data["ExitCode"]) is int and not data["Error"]
                             and type(data["OOMKilled"]) is bool
                             and data["ExitCode"] == observed["code"])
                except (ValueError, KeyError, TypeError):
                    valid = False
                if not valid:
                    raise Blocked("exit state mismatch; reconcile " + cid)
                detail["oom_killed"] = data["OOMKilled"]
                if (observed["code"] != 0 and not detail["oom_killed"]
                        and request["operation"] in diagnostics.TOOLS):
                    detail["diagnostics"] = diagnostics.extract(
                        request, observed["stdout"], observed["stderr"])
            detail["reason"] = reason
            return {"status": {"completed": "completed", "timed_out": "timed_out",
                               "capture_limit": "unavailable"}[reason],
                    "exit_code": observed["code"], "stdout": observed["stdout"],
                    "stderr": observed["stderr"]}

        try:
            report = adapters.execute(request, runner)
        finally:
            try:
                removed = docker(["rm", "--force", cid])
                if not _ok(removed) or removed["stdout"].strip() != raw:
                    raise Blocked("removal not confirmed; reconcile " + cid)
            except OSError as exc:
                raise Blocked("removal not confirmed; reconcile " + cid) from exc
        report["supervisor"] = {"schema": "A7_EXECUTION_SUPERVISOR_V1", "container_id": cid,
                                "intent": intent, "container_name": name,
                                "image_id": policy.image_id, "cleanup_confirmed": True,
                                "policy": {"memory_mib": policy.memory_mib, "cpus": policy.cpus,
                                           "pids": policy.pids, "timeout_seconds": policy.timeout_seconds,
                                           "tmpfs_mib": policy.tmpfs_mib}, **detail}
        receipt = workspace.publish("evidence", name + ".result.json", canonical(report))
        return {**report, "receipt": receipt}
