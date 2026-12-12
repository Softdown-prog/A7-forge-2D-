"""Synthetic scoring contracts; never real held-out evidence."""
import unittest
from unittest.mock import patch

from visitor_forge_2d import dataset_operator as op
from visitor_forge_2d import operator_decision_training as trainer
from visitor_forge_2d import operator_decision_evaluation as evaluation


def row(category, action, group, family="circle"):
    return {"features": (family, category, "none", "visible", "single"),
            "action": action, "group": group}


class EvaluationTests(unittest.TestCase):
    def test_fixed_rule_tie_is_not_learned_gain(self):
        train = [row(c, a, g) for c, a in (("placement", "offset"), ("geometry", "parameters"))
                 for g in ("train1", "train2", "train3", "train4")]
        stats = trainer._fit_counts(train)
        test = [row("placement", "offset", "test1"), row("geometry", "parameters", "test2")]
        scored = evaluation.score(test, stats)
        self.assertEqual(scored["policies"]["learned"]["accuracy_all"], 1)
        self.assertEqual(scored["policies"]["fixed_rules"]["accuracy_all"], 1)
        self.assertEqual(scored["group_comparisons"]["fixed_rules"]["ties"], 2)
        self.assertEqual(evaluation.assess(scored, scored)["status"], "not_demonstrated")

    def test_generated_campaign_has_no_headroom_for_learned_gain(self):
        campaign = op.prepare_decision_campaign()
        self.assertEqual(campaign["purpose"], "integration_regression")
        self.assertFalse(campaign["learned_gain_benchmark"])
        for case in campaign["cases"]:
            action = next(iter(case["proposed_change"]["replace"]))
            self.assertEqual(trainer.RULES[case["observation"]["category"]], action)
        scores = {"policies": {name: {"accuracy_all": 1, "coverage": 1, "macro_recall": 1}
                               for name in ("majority", "fixed_rules", "learned")}, "unseen_actions": []}
        result = evaluation.assess(scores, scores)
        self.assertIn("test:insufficient_headroom_vs_fixed_rules", result["reasons"])
        self.assertEqual(result["status"], "not_demonstrated")

    def test_abstention_is_in_denominator(self):
        stats = trainer._fit_counts([row(c, a, g)
                                    for c, a in (("placement", "offset"), ("geometry", "parameters"))
                                    for g in ("t1", "t2", "t3", "t4")])
        test = [row("placement", "offset", "h1"),
                row("geometry", "parameters", "h2", "ellipse"),
                row("geometry", "style", "h3")]
        scored = evaluation.score(test, stats)
        learned = scored["policies"]["learned"]
        self.assertEqual(learned["coverage"], 2/3)
        self.assertEqual(learned["accuracy_all"], 1/3)
        self.assertEqual(learned["confusion"]["parameters"]["abstain"], 1)
        self.assertEqual(scored["unseen_actions"], ["style"])
        self.assertIn("test:unseen_action", evaluation.assess(scored, scored)["reasons"])

    def test_rejects_checkpoint_mismatch_before_test(self):
        model, report = {"candidate": 1}, {"report": 1}
        with patch.object(trainer, "fit") as fit:
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                evaluation.evaluate(None, {}, {}, model, report, inventory_sha="a"*64,
                                    review_sha="b"*64, model_sha="0"*64, report_sha=op.digest(report))
            fit.assert_not_called()
        with patch.object(trainer, "fit", return_value=({"candidate": 2}, report)), \
                patch.object(evaluation, "score") as score:
            with self.assertRaisesRegex(ValueError, "does not reproduce"):
                evaluation.evaluate(None, {}, {}, model, report, inventory_sha="a"*64,
                                    review_sha="b"*64, model_sha=op.digest(model), report_sha=op.digest(report))
            score.assert_not_called()


if __name__ == "__main__":
    unittest.main()
