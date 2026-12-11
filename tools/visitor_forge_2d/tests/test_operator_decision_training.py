"""Synthetic unit contracts; no actual approved experience or trained release."""
import unittest
from copy import deepcopy

from visitor_forge_2d import dataset_operator as op
from visitor_forge_2d import operator_experience_corpus as corpus
from visitor_forge_2d import operator_decision_training as trainer


def rows():
    return [{"features": ("circle", category, "none", "visible", "single"),
             "action": action, "group": group}
            for category, action in (("placement", "offset"), ("paint", "style"))
            for group in ("g1", "g2", "g3", "g4")]


class DecisionTests(unittest.TestCase):
    def test_learning_and_abstention(self):
        stats = trainer._fit_counts(rows())
        self.assertEqual(trainer._predict(stats, rows()[0]["features"])["action"], "offset")
        self.assertEqual(trainer._predict(stats, rows()[-1]["features"])["action"], "style")
        self.assertIsNone(trainer._predict(stats,
            ("ellipse", "paint", "none", "visible", "single"))["action"])
        self.assertEqual(trainer._metrics(rows(), lambda x: trainer._predict(stats, x)["action"])
                         ["accuracy_all"], 1)
        # This is only a unit test of the counting algorithm, not holdout evidence.
        with self.assertRaises(ValueError):
            trainer._fit_counts(rows()[:4])

    def test_feature_boundary(self):
        context = {"plan": {"schema": op.PLAN, "intent": "private text", "size": 96,
                    "supersample": 2, "layers": [{"id": "gem", "family": "circle",
                    "parameters": {"center": [.5, .5], "radius": .2},
                    "style": {"fill": [10, 20, 30, 255], "stroke": None, "stroke_width": 0},
                    "offset": [0, 0], "opacity": 1, "visible": True}]},
                   "observations": [{"layer_id": "gem", "category": "placement", "note": "Move"}],
                   "criteria": []}
        x = trainer.features(context, "gem")
        self.assertEqual(x, ("circle", "placement", "none", "visible", "single"))
        context["plan"]["intent"] = "different"
        context["observations"][0]["note"] = "different"
        self.assertEqual(x, trainer.features(context, "gem"))
        context["observed_outcome"] = {"metric_outcome": "improved"}
        with self.assertRaises(ValueError):
            trainer.features(context, "gem")

    def test_review_blocks_unapproved_and_insufficient(self):
        row = {"sample_sha256": "a"*64, "source_kind": "synthetic",
               "observed_outcome": {"technical_outcome": "both_completed", "metric_outcome": "improved"}}
        inventory = {"samples": {s: [row] if s == "train" else [] for s in corpus.SPLITS}}
        entry = {"sample_sha256": row["sample_sha256"], "decision": "approve", "note": "test",
                 **{key: True for key in trainer.ATTESTATIONS}}
        review = {"schema": trainer.REVIEW, "inventory_sha256": op.digest(inventory),
                  "reviewer": "fixture", "entries": [entry]}
        with self.assertRaisesRegex(ValueError, "lacks required"):
            trainer._examples(inventory, review)
        rejected = deepcopy(review)
        rejected["entries"][0]["decision"] = "reject"
        with self.assertRaisesRegex(ValueError, "insufficient"):
            trainer._examples(inventory, rejected)
        review["inventory_sha256"] = "0"*64
        with self.assertRaisesRegex(ValueError, "mismatch"):
            trainer._examples(inventory, review)



    def test_pinned_model_proposal_and_rejections(self):
        import hashlib
        from pathlib import Path
        stats = trainer._fit_counts(rows() + rows())
        model = {"schema": trainer.MODEL, "algorithm": "categorical_naive_bayes_v1",
                 "inventory_sha256": "a"*64, "review_sha256": "b"*64,
                 "trainer_sha256": hashlib.sha256(Path(trainer.__file__).read_bytes()).hexdigest(),
                 "train_samples": [f"{i:064x}" for i in range(16)], "stats": stats,
                 "margin": trainer.MARGIN, "automatic_execution": False,
                 "reviewer_identity_verified": False, **op.FLAGS}
        plan = op.prepare_decision_campaign()["cases"][0]["plan"]
        context = {"plan": plan, "observations": [{"layer_id": "shape", "category": "placement",
                                                  "note": "Move"}], "criteria": []}
        original = deepcopy(context)
        result = op.propose_correction(context, "shape", model, op.digest(model))
        self.assertEqual(result["action"], "offset")
        self.assertFalse(result["execution_authorized"])
        self.assertEqual(context, original)
        with self.assertRaises(ValueError):
            op.propose_correction(context, "shape", model, "0"*64)
        bad = deepcopy(model)
        bad["stats"]["counts"]["offset"][0]["circle"] += 1
        with self.assertRaises(ValueError):
            op.propose_correction(context, "shape", bad, op.digest(bad))
        bad = deepcopy(model)
        bad["trainer_sha256"] = "0"*64
        with self.assertRaises(ValueError):
            op.propose_correction(context, "shape", bad, op.digest(bad))

    def test_campaign_predeclares_grouped_cases(self):
        campaign = op.prepare_decision_campaign()
        self.assertEqual(campaign, op.prepare_decision_campaign())
        self.assertEqual(campaign["counts"], {"train": 24, "validation": 8, "test": 8})
        self.assertEqual(len(campaign["cases"]), 40)
        self.assertFalse(campaign["executed"])
        self.assertFalse(campaign["training_eligible"])
        groups = {}
        for case in campaign["cases"]:
            self.assertEqual(case["split"], corpus.split_for(case["group_id"]))
            self.assertEqual(case["plan_sha256"], op.validate(case["plan"]))
            self.assertEqual(case["case_sha256"], op.digest(
                {k: v for k, v in case.items() if k != "case_sha256"}))
            groups.setdefault(case["group_id"], set()).update(case["proposed_change"]["replace"])
        self.assertEqual(len(groups), 20)
        self.assertTrue(all(v == {"offset", "parameters"} for v in groups.values()))


if __name__ == "__main__":
    unittest.main()
