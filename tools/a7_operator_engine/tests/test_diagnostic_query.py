"""Unit tests of lookup control flow; integrity implementations are mocked."""
from contextlib import nullcontext
import json
from pathlib import Path
import unittest
from unittest.mock import Mock, patch

from tools.a7_operator_engine import diagnostic_query as q


class QueryTests(unittest.TestCase):
    def setUp(self):
        self.sha = "a" * 64
        self.grant = {"task_id": "job", "plan_sha256": "b" * 64}
        self.plan = dict(project="sample", revision="c" * 40, snapshot_sha256="d" * 64,
                         steps=[{"id": "check"}])
        self.row = dict(receipt_sha256=self.sha, token="e" * 32, step="check",
                        tool="python.syntax", outcome="check_failed", classification="syntax_failed",
                        experience_sha256="f" * 64, review="quarantined")
        self.doc = dict(supervisor={"diagnostics": {"status": "observed", "items": []}},
                        request_sha256="1" * 64, command_sha256="2" * 64)
        self.ws = Mock(root=Path("/private"), task_id="job")
        self.ws.read.side_effect = lambda section, name, sha: (b"plan" if section == "inputs"
                                                              else json.dumps(self.doc).encode())
        self.db = Mock()
        self.db.execute.side_effect = lambda sql, *args: Mock(fetchone=Mock(
            return_value=self.row if "WHERE seq=" in sql else None))
        self.p = {}
        for module, attr, kwargs in [
            (q.engine, "_open", {"return_value": self.ws}),
            (q.engine, "_binding", {}),
            (q.attempts, "lease", {"return_value": nullcontext(9)}),
            (q.journal, "connect", {"return_value": nullcontext(self.db)}),
            (q.journal, "job", {"return_value": {"state": "decision_required"}}),
            (q.protocol, "validate", {"return_value": self.plan}),
            (q.protocol, "authorize", {"return_value": Mock(image_id="sha256:" + "3" * 64)}),
            (q.snapshot, "verify", {}),
            (q.evidence, "audit", {}),
            (q.evidence, "receipt_name", {"return_value": "receipt.json"}),
        ]:
            key = attr
            patcher = patch.object(module, attr, **kwargs)
            self.p[key] = patcher.start()
            self.addCleanup(patcher.stop)

    def get(self, sha=None):
        return q.get(Path("/private"), self.grant, 1, sha or self.sha)

    def test_reads_verified_observation(self):
        result = self.get()
        self.assertEqual(result["schema"], q.SCHEMA)
        self.assertEqual(result["status"], "observed")
        self.assertEqual(result["diagnostics"], self.doc["supervisor"]["diagnostics"])
        self.assertFalse(result["patch_authorized"])
        self.assertFalse(result["training_approved"])
        self.p["connect"].assert_called_once_with(Path("/private"), "job", readonly=True)
        self.p["authorize"].assert_called_once_with(self.plan, self.grant)
        self.p["verify"].assert_called_once_with(Path("/private/job/work"), self.plan)
        self.p["audit"].assert_called_once()
        self.ws.read.assert_called_with("evidence", "receipt.json", self.sha)

    def test_denied_grant(self):
        self.p["authorize"].side_effect = ValueError("denied")
        with self.assertRaises(ValueError):
            self.get()
        self.p["audit"].assert_not_called()
        self.assertEqual(self.ws.read.call_count, 1)

    def test_open_task_and_wrong_receipt(self):
        self.p["job"].return_value = {"state": "running"}
        with self.assertRaises(ValueError):
            self.get()
        self.p["job"].return_value = {"state": "failed"}
        with self.assertRaises(ValueError):
            self.get("0" * 64)
        self.p["audit"].assert_not_called()

    def test_changed_snapshot_or_evidence(self):
        for key in ("verify", "audit"):
            self.p[key].side_effect = ValueError("changed")
            with self.assertRaises(ValueError):
                self.get()
            self.p[key].side_effect = None
        self.assertTrue(all(c.args[0] == "inputs" for c in self.ws.read.call_args_list))

    def test_missing_observations_are_explicit(self):
        self.doc["supervisor"] = {}
        self.assertEqual(self.get()["status"], "not_recorded")
        self.row.update(outcome="check_passed", classification="accepted")
        self.assertEqual(self.get()["status"], "not_applicable")

    def test_unfinished_attempt_refused(self):
        self.db.execute.side_effect = lambda *a: Mock(fetchone=Mock(return_value=(1,)))
        with self.assertRaises(ValueError):
            self.get()
        self.p["audit"].assert_not_called()
