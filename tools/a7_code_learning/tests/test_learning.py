from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import advice, campaign, corpus, languages, pilot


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
        leaked = pilot.sample("python", "leak", "train", "pass", {"code":"pass"})
        with self.assertRaises(ValueError):
            corpus.validate(leaked, pilot.LICENSES)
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

    def test_python_scope_and_calls(self):
        code = "import missing\ndef f(x:int):\n    return x+unknown\nf('a')\nf(1,2)"
        self.assertEqual({a["code"] for a in advice.python_findings(code, set())},
                         {"undeclared_module","possible_unknown_global","possible_arity_mismatch",
                          "possible_literal_type_mismatch"})
        self.assertEqual(advice.python_findings("def g(x):\n    return x"), [])
        self.assertEqual(advice.python_findings("def g():\npass")[0]["code"], "IndentationError")

    def test_predicting_a_tool_never_grants_it(self):
        self.db.ingest(pilot.fixtures(["python","typescript"]),pilot.LICENSES)
        c = dict(self.c,task="tool",languages=["python","typescript"])
        path, sha = campaign.train(self.db,self.root,c,1)
        result = advice.suggest(path,sha,"python",[("a.py","pass")])
        self.assertTrue(result["decision_required"])
        self.assertFalse(result["execution_authorized"])

    def test_code_generation_free_decode(self):
        for split, prompt, solution in zip(corpus.SPLITS,
                ["# add two integers", "# emit", "# build a pair of unrelated symbols"],
                ["a+b","print(1)","(a,b)"]):
            self.db.ingest([pilot.sample("python",split,split,prompt,{"code":solution})],
                           pilot.LICENSES)
        c = dict(self.c, task="code", threshold=0, max_tokens=10)
        path, sha = campaign.train(self.db,self.root,c,3)
        model = campaign.restore(path,sha)
        self.assertEqual(set(model.labels),{"a","+","b","<end>"})
        self.assertEqual(campaign.evaluate(model,self.db,"test")["n"],1)
