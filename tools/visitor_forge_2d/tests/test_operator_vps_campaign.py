"""Synthetic VPS collection contract, not evidence of a live run."""
import base64
import hashlib
import io
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from PIL import Image, ImageDraw

from visitor_forge_2d import dataset_operator as op
from visitor_forge_2d import operator_vps_campaign as worker
from test_dataset_operator import Fixture


class GeometricFixture(Fixture):
    """Limited analytic test double, not the Dataset Forge renderer."""

    def __call__(self, endpoint, payload):
        response = super().__call__(endpoint, payload)
        if endpoint != op.RENDER:
            return response
        # Controlled pilot uses exactly one unrotated filled circle/ellipse.
        layer, = payload["layers"]
        cmd = layer["program"]["commands"][0]
        a = cmd["args"]
        x, y = a[:2]
        if cmd["op"] == "arc":
            rx = ry = a[2]
        elif cmd["op"] == "ellipse" and a[4] == 0:
            rx, ry = a[2:4]
        else:
            raise ValueError("unsupported geometric fixture")
        x += layer["offset"][0]
        y += layer["offset"][1]
        size = payload["size"]
        image = Image.new("RGBA", (size, size))
        ImageDraw.Draw(image).ellipse(
            tuple(round(v * size) for v in (x-rx, y-ry, x+rx, y+ry)),
            fill=tuple(layer["style"]["fill"]))
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        raw = buf.getvalue()
        response["image"] = {"media_type": "image/png", "bytes": len(raw),
                             "sha256": hashlib.sha256(raw).hexdigest(),
                             "png_base64": base64.b64encode(raw).decode()}
        return response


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



    def test_preflight_does_not_admit_synthetic_or_create_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "probe"
            result = worker.preflight(root, GeometricFixture(), source_kind="synthetic")
            self.assertEqual(result["completed_pairs"], 2)
            self.assertTrue(result["criteria_met"])
            self.assertTrue(result["same_announced_version"])
            self.assertEqual({r["family"] for r in result["checks"]}, {"circle", "ellipse"})
            self.assertEqual(result["status"], "review_required")
            self.assertFalse(result["training_eligible"])
            self.assertFalse(result["collection_authorized"])
            self.assertTrue((root / "preflight-result.json").is_file())
            self.assertFalse((root / "manifest.json").exists())

    def test_full_campaign_preserves_groups_and_quarantine(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "run"
            result = worker.collect(root, GeometricFixture(), source_kind="synthetic")
            self.assertEqual(result["completed_pairs"], 40)
            self.assertEqual(result["counts"], {"train": 24, "validation": 8, "test": 8})
            self.assertEqual(result["outcomes"], {"both_completed/improved": 40})
            inventory = op.strict_json((root / "inventory.json").read_bytes())
            self.assertEqual(inventory["groups"], 20)
            self.assertEqual(inventory["training_eligible_count"], 0)
            self.assertFalse(inventory["training_ready"])

    def test_preflight_records_connection_failure(self):
        def fail(*args):
            raise TimeoutError("private details")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "probe"
            with self.assertRaises(TimeoutError):
                worker.preflight(root, fail, source_kind="live_claimed")
            report = op.strict_json((root / "preflight-result.json").read_bytes())
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["completed_pairs"], 0)
            self.assertNotIn("private details", str(report))
            self.assertFalse(report["training_eligible"])


if __name__ == "__main__":
    unittest.main()
