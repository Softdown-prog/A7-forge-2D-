"""Fixtures exercise coverage, not compiler homologation."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import campaign, corpus, dataset_forge, mixed_coverage
from tools.a7_execution_environment.workspace import canonical, digest

REV = "a" * 40


def batch(root, profile, *, miss=None):
    path = root/profile
    path.mkdir()
    pairs = mixed_coverage.expected_pairs(profile)
    rows = []
    for split, language in sorted(pairs - ({miss} if miss else set())):
        rows.append(dict(revision=REV, split=split, language=language, category="clean",
                         inputs=["src"], targets={"classification": "label"},
                         artifacts={"src": corpus.artifact("input", "sample.txt", "sample"),
                                    "label": corpus.artifact("target", "label.txt", "valid")}))
    samples = b"".join(canonical(row) for row in rows)
    evidence = canonical({"fixture": True}) * len(rows)
    (path/"samples.jsonl").write_bytes(samples)
    (path/"evidence.jsonl").write_bytes(evidence)
    m = dict(schema=dataset_forge.SCHEMA, profile=profile, revision=REV,
             splits={s:{"count":sum(row["split"] == s for row in rows)} for s in corpus.SPLITS},
             samples_sha256=digest(samples), evidence_sha256=digest(evidence),
             training_started=False, promoted=False)
    return profile, path, campaign.save(path/"manifest.json", m)


class MixedCoverageTests(unittest.TestCase):
    def test_empty_is_blocked_and_catalog_remains_dynamic(self):
        report = mixed_coverage.audit([])
        self.assertEqual(set(report["missing"]), set(dataset_forge.PROFILES_FORGE))
        self.assertEqual(report["status"], "blocked")
        self.assertFalse(report["training_started"])

    def test_advanced_covers_nested_profiles_but_not_frameworks(self):
        with TemporaryDirectory() as d:
            rows = [batch(Path(d), "advanced"), batch(Path(d), "bash")]
            report = mixed_coverage.audit(rows)
            self.assertEqual(report["code_profiles"]["pilot"], {
                "state":"covered_by", "profile":"advanced"})
            self.assertEqual(report["code_profiles"]["expanded"]["state"], "covered_by")
            self.assertEqual(report["code_profiles"]["angular"]["state"], "missing")
            self.assertEqual(report["code_profiles"]["advanced"]["clean_examples"]["train"],
                             {"python":1,"typescript":1})

    def test_all_unique_profiles_open_only_the_preflight(self):
        with TemporaryDirectory() as d:
            rows = [batch(Path(d), p) for p in dataset_forge.PROFILES_FORGE
                    if p not in {"pilot", "expanded"}]
            report = mixed_coverage.audit(rows)
            self.assertEqual(report["errors"], {})
            self.assertEqual(report["missing"], [])
            self.assertEqual(report["status"], "ready_for_training_readiness")
            self.assertEqual(report["instruction_stage"]["status"], "separate_gate_required")
            self.assertFalse(report["training_started"])
            self.assertFalse(report["promoted"])

    def test_pinned_manifest_cannot_be_relabelled(self):
        with TemporaryDirectory() as d:
            _, path, pin = batch(Path(d), "bash")
            report = mixed_coverage.audit([("angular",path,pin)])
            self.assertIn("expected angular", report["errors"]["angular"])

    def test_mutation_wrong_pin_and_missing_split_are_blocked(self):
        with TemporaryDirectory() as d:
            _, path, pin = batch(Path(d), "bash")
            self.assertIn("corrupt artifact", mixed_coverage.audit([("bash",path,"0"*64)])["errors"]["bash"])
            with (path/"evidence.jsonl").open("ab") as f:
                f.write(canonical({"extra": True}))
            self.assertIn("content hash mismatch", mixed_coverage.audit([("bash",path,pin)])["errors"]["bash"])
            other = batch(Path(d), "angular", miss=("validation","typescript"))
            self.assertIn("validation/typescript", mixed_coverage.audit([other])["errors"]["angular"])

    def test_real_bash_export_registers_without_unlocking_the_mix(self):
        from .test_dataset_shell import LocalFixture, APPROVAL
        from tools.a7_code_learning.forge_training import load_batches
        with TemporaryDirectory() as d:
            out = Path(d)/"bash"
            pin = dataset_forge.export(out, LocalFixture(), 1, REV, APPROVAL, profile="bash")["sha256"]
            report = mixed_coverage.audit([("bash", out, pin)])
            self.assertEqual(report["code_profiles"]["bash"]["state"], "verified")
            self.assertEqual(report["code_profiles"]["bash"]["clean_examples"]["train"], {"bash":2})
            self.assertEqual(report["status"], "blocked")
            db, _ = load_batches([(out, pin)])
            try:
                self.assertEqual(db.manifest()["train"]["count"], 6)
            finally:
                db.db.close()

    def test_duplicate_and_nested_receipts_never_report_ready(self):
        with TemporaryDirectory() as d:
            root = Path(d)
            py = batch(root, "pilot")
            adv = batch(root, "advanced")
            sh = batch(root, "bash")
            report = mixed_coverage.audit([py, adv, sh, sh])
            self.assertIn("overlapping", report["errors"]["pilot"])
            self.assertIn("multiple receipts", report["errors"]["bash"])
            self.assertEqual(report["status"], "blocked")
