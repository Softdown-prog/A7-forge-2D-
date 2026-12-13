import select
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import adapters
import attempts
import supervisor
from workspace import Workspace, canonical, digest

NAME = "a7-check-" + "a" * 32


class AttemptTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ws = Workspace(Path(self.tmp.name), "task", digest(b"plan"))
        self.ws.create()
        self.req = {"schema": adapters.SCHEMA, "operation": "git.head", "parameters": {}}
        self.policy = supervisor.Policy("sha256:" + "b" * 64, 512, 1, 64, 30, 32)
        self.intent = {"schema": "A7_EXECUTION_ATTEMPT_V1", "container_name": NAME,
                       "workspace": self.ws.identity.copy(), "image_id": self.policy.image_id,
                       "request_sha256": adapters.fingerprint(self.req),
                       "command_sha256": adapters.fingerprint(adapters.prepare(self.req))}

    def publish_intent(self):
        return self.ws.publish("evidence", NAME + ".intent.json", canonical(self.intent))

    def publish_result(self, receipt, **overrides):
        report = {"schema": adapters.REPORT, "request_sha256": self.intent["request_sha256"],
                  "command_sha256": self.intent["command_sha256"], "external_write_authorized": False,
                  "supervisor": {"schema": "A7_EXECUTION_SUPERVISOR_V1", "container_name": NAME,
                                 "container_id": "c" * 64, "image_id": self.policy.image_id,
                                 "cleanup_confirmed": True, "intent": receipt, **overrides}}
        self.ws.publish("evidence", NAME + ".result.json", canonical(report))

    def test_empty_and_closed_history(self):
        self.assertEqual(attempts.audit(self.ws)["status"], "clear")
        self.publish_result(self.publish_intent())
        result = attempts.audit(self.ws)
        self.assertEqual(result["status"], "clear")
        self.assertEqual(result["closed_record_count"], 1)
        self.assertFalse(result["daemon_state_verified"])
        self.assertFalse(result["retry_authorized"])

    def test_missing_result_blocks_before_docker(self):
        self.publish_intent()
        result = attempts.audit(self.ws)
        self.assertEqual(result["problems"], [{"container_name": NAME, "reason": "incomplete_attempt"}])
        with patch("supervisor.capture") as cap:
            with self.assertRaisesRegex(supervisor.Blocked, "requires reconciliation"):
                supervisor.run(self.req, self.ws, self.policy)
            cap.assert_not_called()

    def test_orphan_result(self):
        self.publish_result({})
        self.assertEqual(attempts.audit(self.ws)["problems"][0]["reason"], "orphan_result")

    def test_invalid_intent(self):
        self.intent["workspace"]["task_id"] = "other"
        self.publish_intent()
        self.assertEqual(attempts.audit(self.ws)["problems"][0]["reason"], "invalid_intent")

    def test_result_requires_binding(self):
        receipt = self.publish_intent()
        self.publish_result(dict(receipt, sha256="0" * 64))
        self.assertEqual(attempts.audit(self.ws)["problems"][0]["reason"], "invalid_result")

    def test_result_requires_cleanup(self):
        self.publish_result(self.publish_intent(), cleanup_confirmed=False)
        self.assertEqual(attempts.audit(self.ws)["problems"][0]["reason"], "invalid_result")

    def test_unfinished_publication_and_symlink(self):
        evidence = self.ws.root / "task/evidence"
        (evidence / ".pending-crash").write_bytes(b"partial")
        (evidence / (NAME + ".intent.json")).symlink_to("/etc/passwd")
        reasons = {p["reason"] for p in attempts.audit(self.ws)["problems"]}
        self.assertEqual(reasons, {"pending_publication", "invalid_intent"})

    def test_lease_excludes_other_process_and_releases_after_exit(self):
        script = ("from workspace import Workspace; from attempts import lease; "
                  "import sys,time; ws=Workspace(sys.argv[1], 'task',sys.argv[2]); "
                  "exec(\"with lease(ws):\\n print('ready',flush=True)\\n time.sleep(60)\")")
        with subprocess.Popen([sys.executable, "-B", "-c", script, str(self.ws.root),
                               self.ws.identity["plan_sha256"]],
                              cwd=Path(__file__).resolve().parent,
                              stdout=subprocess.PIPE, text=True) as proc:
            try:
                self.assertTrue(select.select([proc.stdout], [], [], 5)[0])
                self.assertEqual(proc.stdout.readline().strip(), "ready")
                with self.assertRaises(attempts.Busy):
                    attempts.audit(self.ws)
                with patch("supervisor.capture") as cap:
                    with self.assertRaises(attempts.Busy):
                        supervisor.run(self.req, self.ws, self.policy)
                    cap.assert_not_called()
                proc.kill()
                proc.wait(timeout=5)
                self.assertEqual(attempts.audit(self.ws)["status"], "clear")
            finally:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait(timeout=5)


if __name__ == "__main__":
    unittest.main()
