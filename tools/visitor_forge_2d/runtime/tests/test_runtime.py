import hashlib
import io
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from a7_runtime import artifact, github, intake, panel, update, worker
from a7_runtime.contract import Rejected, dumps, load, validate
from a7_runtime.queue import Busy, Queue


def request(key="job-1"):
    return {"version": 1, "operation": "generate", "preset": "orb", "key": key}


def zip_payload(filename, payload):
    output = io.BytesIO()
    with ZipFile(output, "w") as archive:
        archive.writestr(filename, dumps(payload))
    body = output.getvalue()
    return body, "sha256:" + hashlib.sha256(body).hexdigest()


def manifest(digit="1"):
    return {"version": 1, "run": int(digit), "sha": digit * 40, "platform": "linux/amd64",
            "image": github.IMAGE + "@sha256:" + digit * 64}


class QueueTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.queue = Queue(Path(self.directory.name))
        self.queue.initialize()

    def test_idempotency_and_limits_including_pause_and_restart(self):
        self.queue.max_queued = 1
        job = self.queue.submit(request())["id"]
        self.assertEqual(self.queue.submit(request())["id"], job)
        with self.assertRaises(Rejected):
            self.queue.submit({**request(), "preset": "lhs-vending"})
        with self.assertRaises(Busy):
            self.queue.submit(request("second"))
        self.assertEqual(self.queue.claim()[0], job)
        self.queue.set_control("maintenance", True)
        self.queue.set_control("paused", True)
        self.queue.set_control("maintenance", False)
        self.assertIsNone(self.queue.claim())
        self.queue.recover()
        self.assertEqual(self.queue.status(job)["status"], "queued")
        self.assertTrue(self.queue.submit(request())["duplicate"])
        self.queue.set_control("paused", False)
        self.assertEqual(self.queue.claim()[0], job)
        self.queue.recover()
        status = self.queue.status(job)
        self.assertEqual(status["status"], "failed")
        self.assertEqual(status["attempts"], 2)
        self.assertEqual(len(status["logs"]), 5)

    def test_recover_uncommitted_result_and_keep_committed_result(self):
        job = self.queue.submit(request())["id"]
        self.queue.claim()
        directory = self.queue.staging / job
        directory.mkdir()
        (directory / "result.png").write_bytes(b"fixture")
        result = worker.publish(self.queue, job, "local")
        self.assertTrue((self.queue.results / job).exists())
        self.queue.recover()
        self.assertFalse((self.queue.results / job).exists())
        self.queue.claim()
        directory.mkdir()
        (directory / "result.png").write_bytes(b"fixture")
        result = worker.publish(self.queue, job, "local")
        self.queue.finish(job, result, "result published")
        self.queue.recover()
        self.assertEqual(self.queue.status(job)["result"], result)
        self.assertTrue((self.queue.results / job / "result.png").is_file())

    def test_prune_does_not_remove_unfinished_or_recent_records(self):
        old = self.queue.submit(request("old"))["id"]
        self.queue.claim()
        self.queue.finish(old, None, "failed")
        pending = self.queue.submit(request("pending"))["id"]
        with self.queue.transaction() as conn:
            conn.execute("UPDATE jobs SET updated=1")
        recent = self.queue.submit(request("recent"))["id"]
        self.assertEqual(self.queue.prune(), 1)
        with self.assertRaises(Rejected):
            self.queue.status(old)
        self.assertEqual(self.queue.status(pending)["status"], "queued")
        self.assertEqual(self.queue.status(recent)["status"], "queued")

    def test_terminal_record_limit_never_discards_idempotency(self):
        self.queue.max_jobs = 1
        job = self.queue.submit(request())["id"]
        self.queue.claim()
        self.queue.finish(job, None, "failed")
        with self.assertRaises(Busy):
            self.queue.submit(request("another"))
        self.assertTrue(self.queue.submit(request())["duplicate"])

    def test_remote_socket_accepts_only_validated_submissions(self):
        socket_path = self.queue.root / "submit.sock"
        with worker.submit_socket(socket_path, self.queue):
            with self.assertRaises(Rejected):
                intake.deliver(socket_path, {"command": "summary"})
            with self.assertRaises(Rejected):
                intake.deliver(socket_path, {**request(), "path": "/etc/passwd"})
            result = intake.deliver(socket_path, request())
            self.assertEqual(self.queue.status(result["id"])["status"], "queued")
            self.queue.set_control("maintenance", True)
            with self.assertRaises(Busy):
                intake.deliver(socket_path, request("second"))

    def test_heartbeat_rejects_expired_and_unavailable_status(self):
        path = self.queue.root / "health.json"
        worker.atomic_json(path, {"time": int(time.time()), "healthy": True})
        self.assertTrue(worker.health(path)["healthy"])
        worker.atomic_json(path, {"time": 1, "healthy": True})
        with self.assertRaises(Rejected):
            worker.health(path)
        worker.atomic_json(path, {"time": int(time.time()), "healthy": False})
        with self.assertRaises(Rejected):
            worker.health(path)

    def test_panel_exposes_only_runtime_health_and_hides_expired_status(self):
        path = self.queue.root / "panel.json"
        self.assertEqual(panel.snapshot(path)["reason"], "missing_or_invalid")
        running = {"version": 1, "time": int(time.time()), "healthy": True, "dependencies": "ready",
                   "release": "local", **self.queue.summary()}
        worker.atomic_json(path, {**running, "internal": "not for panel"})
        self.assertEqual(panel.snapshot(path), running)
        worker.atomic_json(path, {**running, "time": 1})
        self.assertEqual(panel.snapshot(path), {"version": 1, "healthy": False, "time": 1, "reason": "stale"})


class FixtureGitHub(github.GitHub):
    def __init__(self, workflow=github.TASK_WORKFLOW):
        commit = "1" * 40
        artifact_name, filename, environment = github.ARTIFACTS[workflow]
        payload = manifest() if workflow == github.RELEASE_WORKFLOW else {
            "version": 1, "run": 1, "sha": commit, "request": request(),
        }
        self.archive, digest = zip_payload(filename, payload)
        self.run = {"id": 1, "workflow_id": 2, "head_repository": {"full_name": github.REPO},
                    "head_branch": "main", "event": "workflow_dispatch", "status": "completed",
                    "conclusion": "success", "head_sha": commit, "run_attempt": 1,
                    "actor": {"login": "author"}, "created_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        self.review = {"state": "approved", "user": {"login": "reviewer"}, "environments": [{"name": environment}]}
        self.history = {"status": "ahead", "merge_base_commit": {"sha": commit}}
        self.entries = [{"name": artifact_name, "id": 5, "expired": False, "digest": digest,
                         "size_in_bytes": len(self.archive)}]
        self.endpoints = {
            f"/actions/workflows/{workflow}": {"id": 2}, "/actions/runs/1": self.run,
            "/actions/runs/1/approvals": [self.review], f"/compare/{commit}...main?per_page=1": self.history,
            "/actions/runs/1/artifacts?per_page=100": {"artifacts": self.entries},
        }

    def json(self, path):
        return self.endpoints[path]

    def zip_bytes(self, artifact_id):
        if artifact_id != 5:
            raise AssertionError("unexpected artifact")
        return self.archive

    def task_runs(self):
        return [1]


class ArtifactTests(unittest.TestCase):
    def test_typed_inputs_and_script_path_ref_rejections(self):
        for field, value in (("shell", "echo"), ("url", "https://example.com"), ("ref", "main"),
                             ("preset", "../foo"), ("operation", "exec"), ("version", True), ("key", "a b")):
            with self.subTest(field=field), self.assertRaises(Rejected):
                validate({**request(), field: value})
        with self.assertRaises(Rejected):
            load('{"key":"duplicate","key":"job"}')
        query = {**request(), "operation": "search", "preset": "terrania-local"}
        for text in ("../foo", "https://example.com", "echo; id", "(command)", " "):
            with self.subTest(text=text), self.assertRaises(Rejected):
                validate({**query, "query": text})
        with self.assertRaises(Rejected):
            validate({**query, "query": "madeira", "limit": True})
        environment = {"A7_OPERATION": "search", "A7_PRESET": "terrania-local", "A7_KEY": "busca-1",
                       "A7_QUERY": "  chapéu  verde ", "A7_LIMIT": "2"}
        self.assertEqual(artifact.request_from_environment(environment)["query"], "chapéu verde")

    def test_remote_build_provenance_then_socket_and_durable_receipt(self):
        service = FixtureGitHub()
        with tempfile.TemporaryDirectory() as root:
            queue = Queue(Path(root))
            queue.initialize()
            path = Path(root) / "submit.sock"
            receipts = Path(root) / "intake"
            with worker.submit_socket(path, queue):
                with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                    self.assertFalse(intake.sweep(service, path, receipts))
                    self.assertEqual(json.loads(stdout.getvalue())["id"], queue.status("job-1", by_key=True)["id"])
            # An acknowledged run remains recognized while the runtime is down.
            with patch("sys.stdout", new_callable=io.StringIO) as stdout:
                self.assertFalse(intake.sweep(service, path, receipts, requested=1))
                self.assertIn('"run":1', stdout.getvalue())

    def test_reject_wrong_provenance_before_downloading(self):
        bad_fields = {"head_branch": "feature", "head_repository": {"full_name": "fork/repo"},
                      "event": "pull_request", "workflow_id": 77, "conclusion": "failure",
                      "run_attempt": 2, "created_at": "2000-01-01T00:00:00Z"}
        for field, value in bad_fields.items():
            service = FixtureGitHub()
            service.run[field] = value
            with self.subTest(field=field), patch.object(service, "zip_bytes") as download:
                with self.assertRaises(Rejected):
                    service.approved_artifact(1, github.TASK_WORKFLOW)
                download.assert_not_called()

    def test_missing_or_self_approval_main_history_and_digest(self):
        for invalid in ("approval", "self", "main", "digest"):
            service = FixtureGitHub()
            if invalid == "approval":
                service.review["environments"] = []
            if invalid == "self":
                service.review["user"]["login"] = "AUTHOR"
            if invalid == "main":
                service.history["status"] = "diverged"
            if invalid == "digest":
                service.archive += b"corrupted"
            with self.subTest(invalid=invalid), self.assertRaises(Rejected):
                service.approved_artifact(1, github.TASK_WORKFLOW)

    def test_release_digest_and_zip_contracts(self):
        service = FixtureGitHub(github.RELEASE_WORKFLOW)
        self.assertEqual(github.release(service.approved_artifact(1, github.RELEASE_WORKFLOW)), manifest())
        for reference in (github.IMAGE + ":latest", "evil.invalid/runtime@sha256:" + "1" * 64):
            with self.assertRaises(Rejected):
                github.release({**manifest(), "image": reference})
        with self.assertRaises(Rejected):
            github.unpack(*zip_payload("../request.json", request()), "request.json")
        self.assertTrue(github.safe_download_url("https://test.blob.core.windows.net/artifact"))
        self.assertFalse(github.safe_download_url("https://test.blob.core.windows.net@outside.example/artifact"))


class FakeDocker:
    def __init__(self):
        self.current = None
        self.running = 0
        self.gate = False
        self.unhealthy = set()
        self.operations = []

    def verify_image(self, version, *, pull):
        self.operations.append(("verify", version["sha"], pull))

    def hold_first(self, version):
        assert self.current is None
        self.gate = True

    def migrate(self, version):
        self.operations.append(("migrate", version["sha"]))

    def first_cleanup(self, version):
        self.current = None

    def exec(self, version, command):
        if command in ("maintenance-on", "maintenance-off"):
            self.gate = command == "maintenance-on"
        return {"running": self.running}

    def up(self, version):
        assert self.gate
        assert not self.running
        self.operations.append(("up", version["sha"]))
        self.current = version
        self.healthy(version)

    def healthy(self, version):
        assert self.current == version
        if version["sha"] in self.unhealthy:
            raise Rejected("healthcheck failed")


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.docker = FakeDocker()
        self.path = Path(self.directory.name) / "state.json"
        self.update = update.Update(self.path, self.docker, 0)
        self.first, self.next = manifest(), manifest("2")

    def test_drain_timeout_leaves_version_jobs_and_gate(self):
        self.update.change(self.first, pull=True, bootstrap_migrate=True)
        self.docker.running = 1
        with self.assertRaises(Busy):
            self.update.change(self.next, pull=True)
        self.assertEqual(self.docker.current, self.first)
        self.assertFalse(self.docker.gate)
        self.assertIsNone(self.update.state["pending"])
        self.assertIn(("migrate", self.first["sha"]), self.docker.operations)
        self.assertNotIn(("up", self.next["sha"]), self.docker.operations)

    def test_unhealthy_candidate_rolls_back_and_manual_rollback_is_offline(self):
        self.update.change(self.first, pull=True)
        self.docker.unhealthy.add(self.next["sha"])
        with self.assertRaises(Rejected):
            self.update.change(self.next, pull=True)
        self.assertEqual(self.docker.current, self.first)
        self.assertFalse(self.docker.gate)
        self.assertIsNone(self.update.state["pending"])
        self.docker.unhealthy.clear()
        self.update.change(self.next, pull=True)
        self.assertEqual(self.update.state["previous"], self.first)
        self.update.change(self.first, pull=False)
        self.assertEqual(self.update.state["current"], self.first)

    def test_restart_recovers_interrupted_switch_using_durable_journal(self):
        self.update.change(self.first, pull=True)
        self.docker.gate = True
        self.docker.current = self.next
        self.update.save(pending={"phase": "switching", "candidate": self.next})
        restarted = update.Update(self.path, self.docker, 0)
        self.assertEqual(restarted.recover()["current"], self.first)
        self.assertFalse(self.docker.gate)

    def test_failed_fallback_keeps_hold_and_journal(self):
        self.update.change(self.first, pull=True)
        self.docker.unhealthy.update((self.first["sha"], self.next["sha"]))
        with self.assertRaises(Rejected):
            self.update.change(self.next, pull=True)
        self.assertTrue(self.docker.gate)
        self.assertEqual(self.update.state["pending"]["phase"], "switching")
        self.docker.unhealthy.clear()
        self.assertIsNone(self.update.recover()["pending"])


if __name__ == "__main__":
    unittest.main()
