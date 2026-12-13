import unittest
from tools.a7_operator_engine import comparison as c


def row(kind):
    return {"classification": {"pass": "accepted", "fail": "syntax_failed", "timeout": "timed_out"}[kind],
            "outcome": {"pass": "check_passed", "fail": "check_failed", "timeout": "timed_out"}[kind],
            "receipt_sha256": "a" * 64}


class ComparisonTests(unittest.TestCase):
    def test_full_improvement_not_project_approval(self):
        result = c.compare(["a", "b"], "b", {"a": row("pass"), "b": row("fail")},
                           {"a": row("pass"), "b": row("pass")})
        self.assertEqual(result["status"], "improved_checks")
        self.assertTrue(result["full_pair_coverage"])
        self.assertTrue(result["target_check_resolved"])
        for key in ("correction_verified", "project_tests_verified", "sandbox_verified", "training_approved", "publication_authorized"):
            self.assertFalse(result[key])

    def test_original_unmeasured_downstream(self):
        result = c.compare(["a", "b"], "a", {"a": row("fail")}, {"a": row("pass"), "b": row("pass")})
        self.assertEqual(result["status"], "improved_partial_coverage")
        self.assertFalse(result["full_pair_coverage"])
        self.assertEqual(result["steps"][1]["before"], "not_measured")

    def test_proven_regression(self):
        result = c.compare(["a", "b"], "b", {"a": row("pass"), "b": row("fail")}, {"a": row("fail")})
        self.assertEqual(result["status"], "regression")
        self.assertEqual(result["regressions"], ["a"])

    def test_new_failure_is_not_proven_regression(self):
        result = c.compare(["a", "b"], "a", {"a": row("fail")}, {"a": row("pass"), "b": row("fail")})
        self.assertEqual(result["status"], "candidate_failed")
        self.assertEqual(result["regressions"], [])
        self.assertEqual(result["steps"][1]["status"], "unpaired_failure")

    def test_failure_persists(self):
        result = c.compare(["a"], "a", {"a": row("fail")}, {"a": row("fail")})
        self.assertEqual(result["status"], "candidate_failed")
        self.assertFalse(result["target_check_resolved"])

    def test_timeout_and_missing_after(self):
        for after in ({}, {"a": row("timeout")}, {"a": row("pass"), "b": row("timeout")}):
            result = c.compare(["a", "b"], "a", {"a": row("fail")}, after)
            self.assertEqual(result["status"], "inconclusive")

    def test_invalid_target_or_extra_step(self):
        for target, before, after in [("a", {}, {}), ("a", {"a": row("pass")}, {}),
                                      ("a", {"a": row("fail")}, {"x": row("pass")})]:
            with self.assertRaises(ValueError):
                c.compare(["a"], target, before, after)
