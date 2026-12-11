import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
try:
    from visitor_forge_2d import arch_composition_training as a
except ModuleNotFoundError:
    import arch_composition_training as a


class ArchTests(unittest.TestCase):
    def setUp(self):
        self.x={"width":.56,"height":.56,"style":"round","pierHint":None}

    def test_three_styles(self):
        for style in a.STYLES:
            x={**self.x,"style":style};r=a.recipe(x,a.rule(x));m=a.inspect(x,r)
            self.assertGreater(m["openingFraction"],.18)
            self.assertGreater(m["contactArea"],1e-5)
            self.assertLess(m["widthError"],1e-6)
            self.assertLess(m["heightError"],1e-6)

    def test_disconnected_pier(self):
        r=a.recipe(self.x,a.rule(self.x));pier=r["parts"][0]["commands"][0]["args"]
        pier[1]+=.04;pier[3]-=.04
        with self.assertRaisesRegex(ValueError,"disconnected"):a.inspect(self.x,r)

    def test_bad_span_and_coordinates(self):
        r=a.recipe(self.x,a.rule(self.x));r["parts"][0]["commands"][0]["args"][2]+=.3
        with self.assertRaises(ValueError):a.inspect(self.x,r)
        r=a.recipe(self.x,a.rule(self.x));r["parts"][2]["commands"][1]["args"][0]=-1
        with self.assertRaises(ValueError):a.inspect(self.x,r)

    def test_rejects_outside_parameters(self):
        p=a.rule(self.x);p[0]=.8
        with self.assertRaisesRegex(ValueError,"outside bounds"):a.recipe(self.x,p)

    def test_holdout_cells_and_seeds_disjoint(self):
        self.assertEqual(len(set().union(*map(set,a.CELLS.values()))),12)
        self.assertEqual(sum(map(len,a.CELLS.values())),12)
        self.assertEqual(len(set(a.SEEDS.values())),3)

    def test_pilot_without_test_file_and_edit_sequence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"corpus";a.build(root,8);sha=a.sha((root/"corpus.json").read_bytes())
            (root/"test.jsonl").unlink()
            # Fit also succeeds with validation inaccessible.
            val=root/"validation.jsonl";raw=val.read_bytes();val.unlink()
            model=a.fit(root,sha);val.write_bytes(raw)
            report=a.evaluate(root,sha,model);self.assertFalse(report["testAccessed"])
            self.assertEqual(report["default"],"rules")
            self.assertEqual(report["methods"]["rules"]["valid"],24)
            for method in a.METHODS:
                self.assertEqual(report["methods"][method]["count"],24)
                s=a.sequence(model,method)["cases"]
                self.assertEqual(len(s),4)
                self.assertTrue(all(x["fixed"]["prediction"]==s[0]["fixed"]["prediction"] for x in s))
            with self.assertRaisesRegex(ValueError,"sealed"):a.rows(root,sha,"test")
            with self.assertRaisesRegex(ValueError,"corpus hash"):a.fit(root,"0"*64)
            val.write_bytes(raw+b"\n")
            with self.assertRaisesRegex(ValueError,"split hash"):a.evaluate(root,sha,model)

    def test_rejections_count_as_failures(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"corpus";a.build(root,8);sha=a.sha((root/"corpus.json").read_bytes());model=a.fit(root,sha)
            with patch.object(a,"predict",return_value=np.ones(5)):
                report=a.evaluate(root,sha,model)
            for m in report["methods"].values():
                self.assertEqual(m["invalidRate"],1.)
                self.assertEqual(m["openingMAEAll"],1.)
                self.assertEqual(m["contactPassRate"],0.)


if __name__=="__main__":unittest.main()
