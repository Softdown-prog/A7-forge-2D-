"""One worker, with a submit-only socket and a sanitized status export."""

from contextlib import contextmanager
import fcntl
import os
from pathlib import Path
import signal
import socketserver
import stat
import subprocess
import sys
from threading import Thread
import time

from .contract import MAX_REQUEST, Rejected, dumps, load
from .queue import MAX_RESULT_BYTES, Busy, count_env

HEARTBEAT_SECONDS = 2
MAX_HEARTBEAT_AGE = 15


def atomic_json(path, payload):
    temporary = path.with_suffix(".tmp")
    with temporary.open("w", encoding="utf-8") as stream:
        stream.write(dumps(payload) + "\n")
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


@contextmanager
def lock(path):
    with path.open("a") as stream:
        try:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise Busy("exclusive lock already held") from exc
        yield


class SubmitHandler(socketserver.StreamRequestHandler):
    def handle(self):
        self.request.settimeout(3)
        try:
            result = self.server.queue.submit(load(self.rfile.readline(MAX_REQUEST + 1)))
            reply = {"ok": True, **result}
        except Busy as exc:
            reply = {"ok": False, "retry": True, "error": str(exc)}
        except Rejected as exc:
            reply = {"ok": False, "retry": False, "error": str(exc)}
        except TimeoutError:
            return
        try:
            self.wfile.write((dumps(reply) + "\n").encode())
        except OSError:
            pass


@contextmanager
def submit_socket(path, queue):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.unlink(missing_ok=True)
    with socketserver.UnixStreamServer(str(path), SubmitHandler) as server:
        server.queue = queue
        path.chmod(0o660)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield
        finally:
            server.shutdown()
            thread.join()
            path.unlink(missing_ok=True)


def terminate(process):
    try:
        os.killpg(process.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass
    process.wait()


def child_environment():
    # Needed to find the installed package in local development and in the image.
    allowed = ("PATH", "PYTHONPATH", "LANG", "LC_ALL", "A7_RUNTIME_ASSETS", "TZ", "SSL_CERT_FILE")
    return {name: os.environ[name] for name in allowed if name in os.environ}


def start_process(module, *, args=(), directory=None, standard_input=None):
    return subprocess.Popen([sys.executable, "-m", module, *args], cwd=directory, env=child_environment(),
                            stdin=standard_input or subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL, start_new_session=True)


def publish(queue, job_id, release):
    directory = queue.staging / job_id
    files = []
    bytes_written = 0
    for path in sorted(directory.rglob("*")):
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode):
            continue
        if not stat.S_ISREG(info.st_mode):
            raise Rejected("invalid result")
        bytes_written += info.st_size
        files.append(str(path.relative_to(directory)))
        if bytes_written > MAX_RESULT_BYTES or len(files) > 512:
            raise Rejected("result limit reached")
        with path.open("rb") as stream:
            os.fsync(stream.fileno())
    if not files:
        raise Rejected("empty result")
    for folder in (p for p in directory.rglob("*") if p.is_dir()):
        sync_directory(folder)
    sync_directory(directory)
    directory.rename(queue.results / job_id)
    sync_directory(queue.results)
    sync_directory(queue.staging)
    return {"files": files, "bytes": bytes_written, "release": release}


def sync_directory(path):
    descriptor = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(descriptor)
    finally:
        os.close(descriptor)


class Worker:
    def __init__(self, queue, status_path, health_path):
        self.queue = queue
        self.status_path = status_path
        self.health_path = health_path
        self.release = os.environ.get("A7_RUNTIME_SHA", "local")
        self.require_services = os.environ.get("A7_RUNTIME_REQUIRE_SERVICES", "0") == "1"
        self.dependencies = "checking" if self.require_services else "disabled"
        self.task_timeout = count_env("A7_RUNTIME_TASK_TIMEOUT", 120, 1, 300)
        self.probe = None
        self.task = None
        self.stopping = False
        self.next_probe = 0
        self.next_heartbeat = 0

    def stop(self, *_):
        self.stopping = True

    def start_task(self, job_id, request, now):
        directory = self.queue.staging / job_id
        directory.mkdir(mode=0o700)
        process = start_process("a7_runtime.tasks", directory=directory, standard_input=subprocess.PIPE)
        with process.stdin as stream:
            try:
                stream.write(dumps(request).encode())
            except BrokenPipeError:
                pass
        self.task = process, job_id, now + self.task_timeout

    def monitor_task(self, now):
        process, job_id, deadline = self.task
        code = process.poll()
        result = None
        if code is None and now < deadline:
            return
        if code is None:
            terminate(process)
            message = "execution timed out"
        elif code != 0:
            message = "task failed; verify operation inputs and service health"
        else:
            try:
                result = publish(self.queue, job_id, self.release)
                message = "result published"
            except Rejected as exc:
                message = str(exc)
        if result is None:
            self.queue.clean(job_id)
        self.queue.finish(job_id, result, message)
        self.task = None

    def monitor_dependencies(self, now):
        if self.probe:
            process, deadline = self.probe
            code = process.poll()
            if code is None and now < deadline:
                return
            if code is None:
                terminate(process)
            self.dependencies = "ready" if code == 0 else "unavailable"
            self.probe = None
            self.next_probe = now + (60 if code == 0 else 10)
        if now >= self.next_probe and not self.stopping:
            self.probe = start_process("a7_runtime", args=("service-check",)), now + 35

    def heartbeat(self):
        status = {"version": 1, "time": int(time.time()), "release": self.release,
                  "dependencies": self.dependencies, "healthy": not self.stopping and
                  self.dependencies in ("ready", "disabled"), **self.queue.summary()}
        atomic_json(self.health_path, status)
        if self.status_path != self.health_path:
            atomic_json(self.status_path, status)

    def run(self):
        signal.signal(signal.SIGTERM, self.stop)
        signal.signal(signal.SIGINT, self.stop)
        try:
            while not self.stopping or self.task:
                now = time.monotonic()
                if self.require_services:
                    self.monitor_dependencies(now)
                if self.task:
                    self.monitor_task(now)
                if self.task is None and not self.stopping and self.dependencies in ("ready", "disabled"):
                    job = self.queue.claim()
                    if job:
                        self.start_task(*job, now)
                if now >= self.next_heartbeat:
                    self.heartbeat()
                    self.next_heartbeat = now + HEARTBEAT_SECONDS
                time.sleep(0.2)
        finally:
            for process in (entry[0] for entry in (self.task, self.probe) if entry):
                terminate(process)
            self.stopping = True
            self.heartbeat()


def serve(queue, socket_path, status, health):
    with lock(queue.root / "worker.lock"):
        queue.initialize()
        queue.recover()
        worker = Worker(queue, status, health)
        worker.heartbeat()
        with submit_socket(socket_path, queue):
            worker.run()


def health(path):
    status = load(path.read_bytes())
    age = time.time() - status["time"]
    if not status["healthy"] or not -5 <= age <= MAX_HEARTBEAT_AGE:
        raise Rejected("runtime unhealthy or heartbeat expired")
    return status
