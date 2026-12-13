"""Real private artifact storage; paired audit boundary simulated."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_execution_environment.workspace import Workspace, canonical, digest
from tools.a7_operator_engine import repair_memory as m


class RepairMemoryTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.ws = Workspace(self.root, "original", "a" * 64)
        self.ws.create()
        self.report = {"status": "improved_partial_coverage", "full_pair_coverage": False,
                       "training_approved": False, "correction_verified": False}
        self.context = {"project": "sample", "revision": "b" * 40, "tool": "python.syntax",
                        "experience_sha256": "c" * 64}
        self.proposal = {"candidate": {"rule": "python.simple_def_missing_colon.v1", "code": "SyntaxError",
                                       "before_sha256": "d" * 64, "after_sha256": "e" * 64}}
        self.args = (self.root, {"task_id": "original"}, 1, "f" * 64,
                     {"task_id": "candidate"}, 2, "1" * 64, "2" * 64)
        patcher = patch.object(m.repair_evaluation, "_compared", self.pair)
        patcher.start()
        self.addCleanup(patcher.stop)

    @contextmanager
    def pair(self, *args):
        self.assertEqual(args, self.args)
        with self.ws._open():
            yield self.ws, self.report, self.context, self.proposal

    def grant(self):
        return {"schema": m.GRANT, "action": "archive", "task_id": "original",
                "comparison_sha256": digest(canonical(self.report))}

    def archive(self):
        return m.archive(*self.args, self.grant())

    def review_grant(self, sha, decision="reviewed_for_analysis"):
        return {"schema": m.GRANT, "action": "review", "task_id": "original",
                "experience_sha256": sha, "reviewer": "admin", "decision": decision}

    def test_archive_idempotent_and_quarantined(self):
        result = self.archive()
        self.assertEqual(result, self.archive())
        doc = result["experience"]
        self.assertEqual(doc["initial_review"], "quarantined")
        self.assertFalse(doc["training_approved"])
        self.assertFalse(doc["publication_authorized"])
        self.assertEqual(doc["comparison"], self.report)
        item = result["artifact"]
        self.assertEqual(self.ws.read("outputs", item["name"], item["sha256"]), canonical(doc))
        self.assertEqual(len(list((self.root / "original/outputs").iterdir())), 1)

    def test_failure_and_regression_retained(self):
        hashes = set()
        for status in ("candidate_failed", "regression", "inconclusive"):
            self.report["status"] = status
            result = self.archive()
            self.assertEqual(result["experience"]["comparison"]["status"], status)
            hashes.add(result["artifact"]["sha256"])
        self.assertEqual(len(hashes), 3)

    def test_authorization_bound_to_comparison(self):
        grant = self.grant()
        self.report["status"] = "regression"
        for bad in ({}, grant, dict(self.grant(), extra=True)):
            with self.assertRaises(ValueError):
                m.archive(*self.args, bad)
        self.assertFalse(list((self.root / "original/outputs").iterdir()))

    def test_review_events_not_training_approval(self):
        sha = self.archive()["artifact"]["sha256"]
        grant = self.review_grant(sha)
        result = m.review(*self.args, sha, grant)
        self.assertEqual(result, m.review(*self.args, sha, grant))
        self.assertFalse(result["review"]["training_approved"])
        rejected = m.review(*self.args, sha, self.review_grant(sha, "rejected"))
        self.assertNotEqual(rejected["artifact"]["sha256"], result["artifact"]["sha256"])
        self.assertEqual(self.archive()["experience"]["initial_review"], "quarantined")

    def test_missing_tampered_or_changed_experience_blocks_review(self):
        doc = m._record(self.report, self.context, self.proposal)
        sha = digest(canonical(doc))
        grant = self.review_grant(sha)
        with self.assertRaises(FileNotFoundError):
            m.review(*self.args, sha, grant)
        artifact = self.archive()["artifact"]
        self.report["status"] = "inconclusive"
        with self.assertRaises(ValueError):
            m.review(*self.args, sha, grant)
        self.report["status"] = "improved_partial_coverage"
        path = self.root / "original/outputs" / artifact["name"]
        path.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            m.review(*self.args, sha, grant)
        with self.assertRaises(ValueError):
            self.archive()
        self.assertEqual(path.read_bytes(), b"tampered")

    def test_invalid_review_grant(self):
        sha = self.archive()["artifact"]["sha256"]
        for grant in ({}, self.review_grant(sha, "approved"),
                      dict(self.review_grant(sha), reviewer="../admin"),
                      dict(self.review_grant(sha), experience_sha256="0" * 64)):
            with self.assertRaises(ValueError):
                m.review(*self.args, sha, grant)
        self.assertEqual(len(list((self.root / "original/outputs").iterdir())), 1)
