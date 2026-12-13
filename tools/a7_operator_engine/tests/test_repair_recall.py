"""Private real storage; paired audit is simulated by explicit fixtures."""
import unittest

from tools.a7_execution_environment.workspace import canonical, digest
from tools.a7_operator_engine import repair_memory as m, repair_recall as r
from tools.a7_operator_engine.tests import test_repair_memory


class RecallTests(unittest.TestCase):
    def setUp(self):
        self.fixture = test_repair_memory.RepairMemoryTests("test_archive_idempotent_and_quarantined")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.f = self.fixture
        self.query = {"tool": "python.syntax", "diagnostic_code": "SyntaxError",
                      "rule": self.f.proposal["candidate"]["rule"], "limit": 10}
        self.sha = self.f.archive()["artifact"]["sha256"]
        self.source = dict(zip(r.SOURCE_FIELDS, (*self.f.args[1:], self.sha)))

    def recall(self, sources=None):
        return r.recall(self.f.root, self.query, [self.source] if sources is None else sources)

    def review(self, decision):
        return m.review(*self.f.args, self.sha, self.f.review_grant(self.sha, decision))

    def test_quarantined_until_reviewed(self):
        self.assertEqual(self.recall()["excluded"]["quarantined"], 1)
        self.assertFalse(self.recall()["matches"])
        event = self.review("reviewed_for_analysis")
        result = self.recall([self.source, self.source])
        self.assertEqual(result["matched_count"], 1)
        self.assertEqual(result["audited_pairs"], 2)
        row = result["matches"][0]
        self.assertEqual(row["review_sha256"], [event["artifact"]["sha256"]])
        self.assertTrue(row["rule_match"])
        self.assertFalse(row["reuse_authorized"])
        self.assertFalse(result["training_approved"])
        self.assertFalse(result["semantic_similarity_verified"])

    def test_rejection_vetoes_review_in_any_order(self):
        self.review("rejected")
        self.review("reviewed_for_analysis")
        result = self.recall()
        self.assertEqual(result["excluded"]["rejected"], 1)
        self.assertFalse(result["matches"])

    def test_quarantine_vetoes_review(self):
        self.review("reviewed_for_analysis")
        self.review("quarantined")
        self.assertFalse(self.recall()["matches"])
        self.assertEqual(self.recall()["excluded"]["quarantined"], 1)

    def test_exact_diagnostic_and_optional_rule(self):
        self.review("reviewed_for_analysis")
        self.query["rule"] = "different.rule"
        self.assertFalse(self.recall()["matches"][0]["rule_match"])
        self.query["diagnostic_code"] = "IndentationError"
        self.assertEqual(self.recall()["matched_count"], 0)
        self.query["diagnostic_code"] = "TS1005"
        with self.assertRaises(ValueError):
            self.recall()

    def test_negative_experience_is_not_a_patch(self):
        self.f.report["status"] = "regression"
        self.sha = self.f.archive()["artifact"]["sha256"]
        self.source["experience_sha256"] = self.sha
        self.review("reviewed_for_analysis")
        result = self.recall()
        self.assertEqual(result["matches"][0]["outcome"], "regression")
        self.assertFalse(result["patch_authorized"])

    def test_tampered_review_blocks(self):
        event = self.review("reviewed_for_analysis")
        file = self.f.root / "original/outputs" / event["artifact"]["name"]
        file.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            self.recall()

    def test_missing_or_tampered_experience_blocks(self):
        with self.assertRaises(ValueError):
            self.recall([dict(self.source, experience_sha256="0" * 64)])
        file = self.f.root / "original/outputs" / ("repair-experience-" + self.sha + ".json")
        file.unlink()
        with self.assertRaises(FileNotFoundError):
            self.recall()

    def test_pending_publication_and_malformed_review_block(self):
        out = self.f.root / "original/outputs"
        pending = out / ".pending-test"
        pending.write_bytes(b"")
        with self.assertRaises(ValueError):
            self.recall()
        pending.unlink()
        raw = canonical({"schema": "invalid"})
        self.f.ws.publish("outputs", "repair-review-" + digest(raw) + ".json", raw)
        with self.assertRaises(ValueError):
            self.recall()

    def test_empty_scope_and_bad_query(self):
        self.assertEqual(self.recall([])["audited_pairs"], 0)
        self.query["limit"] = True
        with self.assertRaises(ValueError):
            self.recall()
