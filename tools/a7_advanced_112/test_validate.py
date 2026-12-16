"""Local contract checks. Simulated receipts are never published."""
import sqlite3
import unittest
from collections import Counter
from types import SimpleNamespace
from unittest.mock import Mock

from . import validate as v


class ValidationTest(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.runner = Mock(policy=SimpleNamespace(image_id="fixture"))
        self.sources = {"sample.py": "pass"}
        self.runner.check.return_value = dict(
            reason="completed", removed=True, input_sha256=v.digest(v.canonical(self.sources)),
            capability="python.compile", image="fixture", passed=True, exit_code=0)
        self.cache = v.Resume(self.db, self.runner, "binding")

    def test_resume_and_binding(self):
        self.cache.check("python", self.sources)
        other = v.Resume(self.db, self.runner, "binding")
        other.check("python", self.sources)
        self.assertEqual(other.reused, 1)
        v.Resume(self.db, self.runner, "other").check("python", self.sources)
        self.assertEqual(self.runner.check.call_count, 2)

    def test_tampered_receipt(self):
        self.cache.check("python", self.sources)
        self.db.execute("UPDATE checks SET hash='changed'")
        with self.assertRaises(ValueError):
            self.cache.check("python", self.sources)

    def test_inconclusive_never_cached(self):
        for change in (dict(removed=False), dict(reason="oom"), dict(exit_code=1),
                       dict(image="other"), dict(input_sha256="other")):
            with self.subTest(change=change):
                old = self.runner.check.return_value
                self.runner.check.return_value = dict(old, **change)
                with self.assertRaises(ValueError):
                    self.cache.check("python", self.sources)
                self.runner.check.return_value = old
        self.assertEqual(self.db.execute("SELECT count(*) FROM checks").fetchone()[0], 0)

    def test_profile(self):
        counts = Counter()
        families = {}
        texts = set()
        for p in v.dataset_forge.programs(112, "advanced"):
            family = p.family.split("-", 1)[1]
            self.assertEqual(families.setdefault(family, p.split), p.split)
            for text in (p.clean, p.syntax, p.logic):
                self.assertNotIn(p.test, text)
                texts.add(text)
                counts[p.language, p.split] += 1
        self.assertEqual(len(texts), 10080)
        self.assertEqual(len(families), 15)
        self.assertEqual(counts, Counter({(l,s):1680 for l in v.LANGS for s in v.corpus.SPLITS}))

    def test_no_release_on_partial_export(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as tmp:
            base = Path(tmp)
            work = base / "attempt"
            batch = work / "batch"
            batch.mkdir(parents=True)
            for file in ("samples.jsonl", "evidence.jsonl"):
                (batch/file).write_bytes(b"")
            manifest = dict(revision=v.REV, profile="advanced", variants=112,
                            training_started=False, promoted=False, licenses={},
                            samples_sha256=v.digest(b""), evidence_sha256=v.digest(b""))
            pin = v.campaign.save(batch/"manifest.json", manifest)
            with self.assertRaises(ValueError):
                v.finish(base, work, batch, dict(sha256=pin), self.runner.policy, self.cache, {})
            self.assertFalse((base/"READY.json").exists())
