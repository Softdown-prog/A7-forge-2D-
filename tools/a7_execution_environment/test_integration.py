"""Cross-module regression with a simulated Docker boundary, not a sandbox test."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import adapters
import attempts
import supervisor
from workspace import Workspace, digest


def response(stdout=b"", code=0, reason="completed"):
    return {"stdout": stdout, "stderr": b"", "code": code, "reason": reason}


class IntegrationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.sha = digest(b"fixture-plan")
        self.ws = Workspace(self.root, "integration", self.sha)
        self.ws.create()
        self.req = {"schema": adapters.SCHEMA, "operation": "python.syntax",
                    "parameters": {"files": ["main.py"]}}
        self.policy = supervisor.Policy("sha256:" + "a" * 64, 512, 1, 64, 30, 32)
        self.cid = b"b" * 64

    def reopen(self):
        return Workspace(self.root, "integration", self.sha)

    def run_fixture(self, code):
        state = ('{"Status":"exited","Running":false,"ExitCode":%d,'
                 '"Error":"","OOMKilled":false}' % code).encode()
        with patch("supervisor.capture", side_effect=[response(b"null"),
                   response(self.cid), response(code=code), response(state),
                   response(self.cid)]) as cap:
            report = supervisor.run(self.req, self.reopen(), self.policy)
        self.assertEqual(cap.call_count, 5)
        receipt = report["receipt"]
        self.assertTrue(self.reopen().read(receipt["section"], receipt["name"], receipt["sha256"]))
        return report

    def test_actual_receipts_are_closed_after_reopen(self):
        for code, outcome in ((0, "check_passed"), (1, "check_failed")):
            self.assertEqual(self.run_fixture(code)["outcome"], outcome)
        audit = attempts.audit(self.reopen())
        self.assertEqual(audit["status"], "clear")
        self.assertEqual(audit["closed_record_count"], 2)
        self.assertFalse(audit["retry_authorized"])
        self.assertFalse(audit["daemon_state_verified"])

    def test_interrupted_attempt_blocks_reopened_workspace(self):
        with patch("supervisor.capture", side_effect=[response(b"null"),
                   response(self.cid), response(reason="timed_out", code=None),
                   response(code=1)]):
            with self.assertRaises(supervisor.Blocked):
                supervisor.run(self.req, self.ws, self.policy)
        audit = attempts.audit(self.reopen())
        self.assertEqual(audit["status"], "reconciliation_required")
        self.assertEqual(audit["problems"][0]["reason"], "incomplete_attempt")
        with patch("supervisor.capture") as cap:
            with self.assertRaises(supervisor.Blocked):
                supervisor.run(self.req, self.reopen(), self.policy)
            cap.assert_not_called()


if __name__ == "__main__":
    unittest.main()
