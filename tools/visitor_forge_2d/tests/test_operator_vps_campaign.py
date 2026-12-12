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



    def test_parameter_proposals_reduce_real_measured_residual_in_fixture(self):
        campaign = op.prepare_decision_campaign()
        cases = [next(c for c in campaign["cases"] if
                      c["plan"]["layers"][0]["family"] == family
                      and action in c["proposed_change"]["replace"])
                 for family, action in (("circle", "offset"), ("circle", "parameters"),
                                        ("ellipse", "parameters"))]
        with tempfile.TemporaryDirectory() as tmp:
            for index, case in enumerate(cases):
                with self.subTest(case=case["id"]):
                    folder = Path(tmp) / str(index)
                    folder.mkdir()
                    before = folder / "before"
                    raw = worker.attempt(before, case["plan"], GeometricFixture())
                    action = next(iter(case["proposed_change"]["replace"]))
                    request = {"schema": op.PARAMETER_REQUEST,
                               "source_journal_sha256": hashlib.sha256(raw).hexdigest(),
                               "layer_id": "shape", "action": action, **case["criteria"][0]}
                    proposal = op.propose_parameters(raw, before, request)
                    self.assertEqual(proposal["status"], "proposal_requires_render")
                    self.assertFalse(proposal["learned_parameters"])
                    self.assertFalse(proposal["execution_authorized"])
                    revised = proposal["candidate_plan"]
                    self.assertEqual(op.validate(revised), proposal["candidate_plan_sha256"])
                    self.assertEqual(op.strict_json((before / "plan.json").read_bytes()), case["plan"])
                    feedback = {"schema": op.FEEDBACK, "journal_sha256": request["source_journal_sha256"],
                                "verdict": "revise", "observations": [case["observation"]],
                                "changes": [proposal["change"]]}
                    record = op.record_feedback(raw, feedback, before)
                    self.assertEqual(record["revision_plan"], revised)
                    criteria = {"schema": op.CRITERIA,
                                "source_journal_sha256": request["source_journal_sha256"],
                                "feedback_sha256": op.digest(feedback), "metrics": case["criteria"]}
                    after = folder / "after"
                    retry = worker.attempt(after, revised, GeometricFixture())
                    comparison = op.evaluate_correction(raw, feedback, retry, criteria, before, after)
                    self.assertEqual(comparison["metric_outcome"], "improved")
                    self.assertLessEqual(comparison["metrics"][0]["after_error"], 1e-9)

    def test_parameter_noop_and_out_of_scope_rejected(self):
        case = op.prepare_decision_campaign()["cases"][0]
        with tempfile.TemporaryDirectory() as tmp:
            before = Path(tmp) / "before"
            raw = worker.attempt(before, case["plan"], GeometricFixture())
            measured, _ = op._candidate_metrics(raw, before)
            request = {"schema": op.PARAMETER_REQUEST,
                       "source_journal_sha256": hashlib.sha256(raw).hexdigest(),
                       "layer_id": "shape", "action": "offset", "metric": "bbox_center_x",
                       "desired": measured["bbox_center_x"], "tolerance": .025}
            result = op.propose_parameters(raw, before, request)
            self.assertEqual(result["status"], "already_within_tolerance")
            self.assertIsNone(result["candidate_plan"])
            for patch in ({"source_journal_sha256": "0"*64}, {"action": "style"},
                          {"desired": .99}, {"layer_id": "other"}):
                with self.assertRaises(ValueError):
                    op.propose_parameters(raw, before, {**request, **patch})
            # PNG tampering fails audit before any geometric proposal.
            (before / "candidate.png").write_bytes(b"changed")
            with self.assertRaises(ValueError):
                op.propose_parameters(raw, before, request)


if __name__ == "__main__":
    unittest.main()
