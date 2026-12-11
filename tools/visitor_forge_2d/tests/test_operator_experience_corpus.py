"""Experience inventory contract tests with synthetic, unapproved evidence."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from visitor_forge_2d import dataset_operator as op
from visitor_forge_2d import operator_experience_corpus as corpus


def write_ref(root, name, raw):
    path = root / name
    path.write_bytes(raw)
    return {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}


def attempt(root, name, plan, failed=True):
    # Generate genuine journal grammar through the executor; transport deliberately fails.
    path = root / name
    def call(endpoint, payload):
        raise TimeoutError("synthetic")
    with op.TrajectoryJournal(path) as journal:
        try:
            op.execute(plan, op.validate(plan), call, journal=journal)
        except TimeoutError:
            pass
    raw = path.read_bytes()
    return {"path": name, "sha256": hashlib.sha256(raw).hexdigest()}


def entry(root, ident, group, offset=.1, intent="study"):
    plan = {"schema": op.PLAN, "intent": intent, "size": 96, "supersample": 2,
            "layers": [{"id": "gem", "family": "circle",
                        "parameters": {"center": [.5, .5], "radius": .2},
                        "style": {"fill": [10, 20, 30, 255], "stroke": None, "stroke_width": 0},
                        "offset": [0, 0], "opacity": 1, "visible": True}]}
    journal = attempt(root, ident + "-before.jsonl", plan)
    feedback = {"schema": op.FEEDBACK, "journal_sha256": journal["sha256"], "verdict": "revise",
                "observations": [{"layer_id": "gem", "category": "technical", "note": "Retry"}],
                "changes": [{"layer_id": "gem", "replace": {"offset": [offset, 0]}}]}
    revised = op.record_feedback((root / journal["path"]).read_bytes(), feedback)["revision_plan"]
    retry = attempt(root, ident + "-after.jsonl", revised)
    criteria = {"schema": op.CRITERIA, "source_journal_sha256": journal["sha256"],
                "feedback_sha256": op.digest(feedback), "metrics": []}
    return {"group_id": group, "source_kind": "synthetic", "journal": journal,
            "retry_journal": retry,
            "feedback": write_ref(root, ident + "-feedback.json", op.canonical(feedback)),
            "criteria": write_ref(root, ident + "-criteria.json", op.canonical(criteria)),
            "artifacts": None, "retry_artifacts": None}


def manifest(*entries):
    return {"schema": corpus.MANIFEST, "entries": list(entries)}


class CorpusTests(unittest.TestCase):
    def test_curate_quarantines_and_partitions_related_attempts(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = entry(root, "a", "same", .1)
            b = entry(root, "b", "same", .2)
            report = corpus.curate(root, manifest(a, b))
            split = corpus.split_for("same")
            self.assertEqual(report["counts"][split], 2)
            self.assertEqual(report["groups"], 1)
            self.assertFalse(report["all_splits_nonempty"])
            self.assertEqual(report["training_eligible_count"], 0)
            self.assertFalse(report["training_ready"])
            self.assertEqual(report["outcomes"], {"both_failed/unavailable": 2})
            for row in report["samples"][split]:
                self.assertEqual(row["source_kind"], "synthetic")
                self.assertFalse(row["training_eligible"])
                self.assertNotIn("observed_outcome", row["context"])
                self.assertEqual(row["sample_sha256"], op.digest(
                    {k: v for k, v in row.items() if k != "sample_sha256"}))
            self.assertEqual(report, corpus.curate(root, manifest(a, b)))

    def test_cross_group_and_duplicate_transition_rejected(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = entry(root, "a", "one")
            b = entry(root, "b", "two", .2, intent="renamed")
            with self.assertRaisesRegex(ValueError, "crosses"):
                corpus.curate(root, manifest(a, b))
            with self.assertRaisesRegex(ValueError, "duplicate"):
                corpus.curate(root, manifest(a, a))

    def test_evidence_hash_and_path_rejected(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            a = entry(root, "a", "one")
            (root / a["feedback"]["path"]).write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "hash mismatch"):
                corpus.curate(root, manifest(a))
            a["journal"]["path"] = "../outside.jsonl"
            with self.assertRaises(ValueError):
                corpus.curate(root, manifest(a))

    def test_partition_stable_and_all_buckets_reachable(self):
        values = [corpus.split_for("group-" + str(i)) for i in range(100)]
        self.assertEqual(set(values), set(corpus.SPLITS))
        self.assertEqual(values, [corpus.split_for("group-" + str(i)) for i in range(100)])


if __name__ == "__main__":
    unittest.main()
