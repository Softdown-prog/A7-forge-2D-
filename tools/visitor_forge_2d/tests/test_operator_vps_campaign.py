"""Synthetic VPS collection contract, not evidence of a live run."""
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from visitor_forge_2d import dataset_operator as op
from visitor_forge_2d import operator_vps_campaign as worker
from test_dataset_operator import Fixture


class VPSCampaignTests(unittest.TestCase):
    def test_collect_one_case_and_quarantine(self):
        campaign = op.prepare_decision_campaign()
        campaign["cases"] = campaign["cases"][:1]
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                op, "prepare_decision_campaign", return_value=campaign):
            root = Path(tmp) / "run"
            result = worker.collect(root, Fixture(), source_kind="synthetic")
            self.assertEqual(result["completed_pairs"], 1)
            self.assertFalse(result["training_ready"])
            self.assertEqual(result["status"], "review_required")
            self.assertTrue((root / "inventory.json").is_file())
            with self.assertRaises(FileExistsError):
                worker.collect(root, Fixture(), source_kind="synthetic")

    def test_failure_preserves_journal_without_inventory(self):
        campaign = op.prepare_decision_campaign()
        campaign["cases"] = campaign["cases"][:1]
        def fail(*args):
            raise TimeoutError("fixture")
        with tempfile.TemporaryDirectory() as tmp, patch.object(
                op, "prepare_decision_campaign", return_value=campaign):
            root = Path(tmp) / "run"
            with self.assertRaises(TimeoutError):
                worker.collect(root, fail, source_kind="synthetic")
            report = op.strict_json((root / "collection-result.json").read_bytes())
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["completed_pairs"], 0)
            self.assertFalse((root / "inventory.json").exists())
            journal = root / campaign["cases"][0]["id"] / "before" / "attempt.jsonl"
            self.assertEqual(op.audit_trajectory(journal.read_bytes())["status"], "failed")


if __name__ == "__main__":
    unittest.main()
