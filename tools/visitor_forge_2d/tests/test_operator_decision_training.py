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


if __name__ == "__main__":
    unittest.main()
