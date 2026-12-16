"""Check routing, manifest compatibility and fail-closed framework behavior."""
from pathlib import Path
import tempfile
import unittest

from .. import dataset_forge as forge
from ..forge_training import load_batches
from ..validation import command


APPROVAL = {"reviewer": "fixture", "license": "internal",
            "license_evidence": "synthetic-framework-fixture"}
REV = "a" * 40
IMAGE = "sha256:" + "b" * 64


class OracleRecorder:
    """Unit-test validator contract; native execution is tested separately."""
    def __init__(self, profile, logic_status=42):
        self.profile = profile
        self.logic_status = logic_status
        self.examples = {}
        for program in forge.programs(2, profile):
            for category in ("syntax", "logic", "clean"):
                text = getattr(program, category)
                if self.examples.setdefault(text, category) != category:
                    raise AssertionError(f"Identical source has conflicting labels in {profile}")

    def check(self, language, sources, *, test=None, framework=None):
        assert language == forge.FRAMEWORKS[self.profile]
        assert framework == ("angular" if self.profile == "angular" else None)
        label = self.examples[next(iter(sources.values()))]
        code = (1 if label == "syntax" else self.logic_status
                if label == "logic" and test is not None else 0)
        return dict(image=IMAGE, passed=code == 0, exit_code=code, reason="completed",
                    removed=True, diagnostic=forge.SYNTAX[language] if label == "syntax" else None)


class FrameworkForgeTests(unittest.TestCase):
    def test_exports_and_merges_without_changing_base_language(self):
        with tempfile.TemporaryDirectory() as tmp:
            batches = []
            for name, language in forge.FRAMEWORKS.items():
                dir_ = Path(tmp) / name
                out = forge.export(dir_, OracleRecorder(name), 2, REV, APPROVAL, profile=name)
                self.assertEqual(out["manifest"]["profile"], name)
                self.assertFalse(out["manifest"]["training_started"])
                self.assertFalse(out["manifest"]["promoted"])
                self.assertEqual(
                    [out["manifest"]["splits"][s]["count"] for s in ("train", "validation", "test")],
                    [12, 12, 12])
                samples = (dir_ / "samples.jsonl").read_text().splitlines()
                self.assertTrue(all(forge.corpus.decode(x)["language"] == language for x in samples))
                batches.append((dir_, out["sha256"]))
            db, pins = load_batches(batches)
            try:
                self.assertEqual(len(pins), 5)
                self.assertEqual(sum(x["count"] for x in db.manifest().values()), 180)
            finally:
                db.db.close()

    def test_runtime_error_is_not_oracle_evidence(self):
        for name in forge.FRAMEWORKS:
            with self.subTest(profile=name), self.assertRaisesRegex(ValueError, "oracle failure"):
                list(forge.records(OracleRecorder(name, 1), 1, REV, APPROVAL, profile=name))

    def test_angular_dispatch_is_explicit_and_closed(self):
        req = command("typescript", ["sample.ts"], framework="angular")
        self.assertEqual(req[-2:], ["compile", "./sample.ts"])
        self.assertIn("strictTemplates: true", req[2])
        self.assertNotEqual(req, command("typescript", ["sample.ts"]))
        for lang, sources, framework in (("typescript", ["other.ts"], "angular"),
                                         ("python", ["sample.py"], "angular"),
                                         ("typescript", ["sample.ts"], "arbitrary")):
            with self.assertRaises(ValueError):
                command(lang, sources, framework=framework)
