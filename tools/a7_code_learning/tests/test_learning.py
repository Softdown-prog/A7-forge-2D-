from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import campaign, corpus, languages, pilot


class Learning(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = corpus.Corpus(":memory:")
        self.addCleanup(self.db.db.close)
        self.c = campaign.config("classification", ["python"], "a"*40)

    def test_all_specialists_and_shared_models(self):
        for lang in languages.PROFILES:
            with self.subTest(lang=lang):
                c = dict(self.c, languages=[lang])
                result = pilot.pilot(self.root/lang, c)
                self.assertTrue(result["resume_equal"] and result["weights_changed"])
                self.assertEqual(result["test"]["n"], 2)
        for task in ("diagnosis", "tool", "patch"):
            result = pilot.pilot(self.root/task, dict(self.c, task=task,
                                                     languages=["python", "typescript"]))
            self.assertGreater(result["steps"], 0)

    def test_unsafe_or_unapproved(self):
        for key, value in [("license", "unknown"), ("approval", dict(reviewer="a", approved=False)),
                           ("privacy_review", {}), ("origin", "https://name:secret@foo"),
                           ("sha256", "f"*64), ("inputs", ["source", "classification"])]:
            with self.subTest(key=key), self.assertRaises(ValueError):
                corpus.validate(dict(next(pilot.fixtures(["python"])), **{key:value}), pilot.LICENSES)

    def test_splits_and_rollback(self):
        for family, text in [("same", "class Q: pass"), ("other", "def g(a): return a*3"),
                             ("other", "def f(n): return n*2")]:
            a = pilot.sample("python", "a", "train", "def f(n): return n*2", {"tool":"x"}, "same")
            b = pilot.sample("python", "b", "test", text, {"tool":"x"}, family)
            with self.assertRaises(ValueError):
                self.db.ingest([a,b], pilot.LICENSES)
            self.assertFalse(list(self.db.rows("train")))

    def test_no_target_in_features(self):
        row = next(pilot.fixtures(["python"]))
        features, label = next(campaign.examples(row, self.c))
        row["artifacts"]["classification"]["text"] = "unknown"
        new, changed = next(campaign.examples(row, self.c))
        self.assertEqual(features, new)
        self.assertNotEqual(label, changed)

    def test_checkpoint_rejects_tampering_and_drift(self):
        self.db.ingest(pilot.fixtures(["python"]), pilot.LICENSES)
        path, pin = campaign.train(self.db, self.root, self.c, 1)
        with self.assertRaises(ValueError):
            campaign.train(self.db, self.root, dict(self.c, seed=2), 1, path, pin)
        with self.assertRaises(FileExistsError):
            campaign.train(self.db, self.root, self.c, 1)
        path.write_bytes(path.read_bytes().replace(b'"seed":42', b'"seed":43'))
        with self.assertRaises(ValueError):
            campaign.restore(path, pin)

    def test_real_ast(self):
        py = set(languages.features("python", [("a.py","async def f(x):\n    return x")]))
        ts = set(languages.features("typescript", [("a.ts","interface I<T> {x:T}")]))
        self.assertTrue({"scope:AsyncFunctionDef", "indent:4", "name:Load"} <= py)
        self.assertIn("ast:InterfaceDeclaration", ts)
        self.assertIn("ast:TypeParameter", ts)
