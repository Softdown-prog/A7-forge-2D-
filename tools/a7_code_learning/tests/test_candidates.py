import unittest

from tools.a7_code_learning import validation, benchmark
from tools.a7_operator_engine import alternatives as alt
from tools.a7_execution_environment import supervisor


class Candidates(unittest.TestCase):
    def test_multi_and_regression(self):
        original = {"a.py":"N = 3", "b.py":"from a import N", "test.py":"pass"}
        updated = alt.rename(original, ["a.py","b.py"], "N", "COUNT")
        self.assertEqual(updated["b.py"], "from a import COUNT")
        self.assertEqual(original["a.py"], "N = 3")
        result = alt.rank(original, [("rename", updated)], lambda d:dict(
            preservation=d==original, another=d!=original), ["a.py","b.py"])
        self.assertIsNone(result["selected"])
        self.assertTrue(result["candidates"][0]["regressions"])
        with self.assertRaises(ValueError):
            alt.rank(original, [("rename", updated)], lambda d:dict(test=False), ["a.py"])

    def test_multiple_logic_hypotheses(self):
        files = {"a.py":"def f(x,y):\n    return x + y"}
        options = alt.candidates(files, "a.py", "logic", 2)
        result = alt.rank(files, options, lambda d:dict(test=" * " in d["a.py"]), ["a.py"])
        self.assertEqual(len(result["candidates"]), 3)
        self.assertTrue(result["selected"])
        self.assertFalse(result["write_authorized"])

    def test_targeted_proposals(self):
        for language, source, category, line, expected in [
            ("py","def f():\nreturn 3","indentation",2,"    return"),
            ("ts","const n:number='2';","type",1,"=2"),
            ("py","import matth","module",1,"import math"),
            ("py","return totall","name",1,"return total"),
            ("py","f(x,x)","arguments",1,"f(x)")]:
            path = "main."+language
            variants = alt.candidates({path:source},path,category,line,
                                      symbols=["total"],modules=["math"])
            self.assertTrue(any(expected in v[path] for _,v in variants))

    def test_authority_independent(self):
        v = validation.Validator(supervisor.Policy("sha256:"+"a"*64,512,1,32,30,32),frozenset())
        for name, profile in validation.PROFILES.items():
            path = "a."+profile[0]
            self.assertTrue(validation.command(name,[path])[0].startswith("/"))
            with self.assertRaises(ValueError):
                v.check(name,{path:"example"})
            with self.assertRaises(ValueError):
                validation.command(name,["../"+path])

    def test_manifest(self):
        db = benchmark.dataset()
        self.addCleanup(db.db.close)
        self.assertEqual(db.manifest()["test"]["count"], 6)
