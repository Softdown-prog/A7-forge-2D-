import copy
import math
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from visitor_forge_2d.core import canvas_geometry as g
from visitor_forge_2d import transform_verifier as v


class TransformTests(unittest.TestCase):
    def setUp(self):
        self.poly = g.program([{"op":"moveTo","args":[.2,.2]},
                               {"op":"lineTo","args":[.4,.2]},
                               {"op":"lineTo","args":[.2,.4]},
                               {"op":"closePath","args":[]}])

    def test_affine_known_answers(self):
        for op,p,expected in (
            ("translate",{"offset":[.1,.2]},[.3,.4]),
            ("rotate",{"angle":math.pi/2,"pivot":[0,0]},[-.2,.2]),
            ("uniform_scale",{"scale":2,"pivot":[0,0]},[.4,.4]),
            ("anisotropic_scale",{"scale":[2,3],"pivot":[0,0]},[.4,.6]),
            ("reflect",{"axis_angle":0,"pivot":[0,0]},[.2,-.2]),
            ("shear",{"shear_x":.5,"pivot":[0,0]},[.3,.2]),
            ("compose",{"first":[1,0,0,1,.1,0],"second":[2,0,0,2,0,0]},[.6,.4]),
            ("inverse",{"matrix":[2,0,0,2,.1,0]},[.05,.1])):
            with self.subTest(op=op):
                src = {"operation":op,"source":self.poly,"parameters":p}
                result = g.solve(src)
                self.assertLessEqual(v.delta(result["program"]["commands"][0]["args"],expected),v.EPS)
        self.assertNotEqual(g.compose([1,0,0,1,.1,0],[2,0,0,2,0,0]),g.compose([2,0,0,2,0,0],[1,0,0,1,.1,0]))

    def test_subdivision_and_tangent(self):
        for op,p in (("quadratic_split",[[0,0],[1,2],[2,0]]),("cubic_split",[[0,0],[1,2],[2,2],[3,0]])):
            src = {"operation":op,"control_points":p,"t":.25}
            actual = g.solve(src)
            join = v.bernstein(p,.25)
            n = len(p)-1
            derivative = v.bernstein([[n*(b-a) for a,b in zip(x,y)] for x,y in zip(p,p[1:])],.25)
            measured = {"join":join,"degree":n,"join_derivative":derivative}
            self.assertTrue(all(x<=v.EPS for x in v.checks(src,actual,actual,measured).values()))
            broken = copy.deepcopy(actual)
            broken["right_control_points"][1][1] += .01
            self.assertGreater(v.checks(src,broken,actual,measured)["join_tangent"],v.EPS)

    def test_target_cannot_be_used_as_input(self):
        src = {"operation":"translate","source":self.poly,"parameters":{"offset":[.1,.1]}}
        actual = g.solve(src)
        changed = copy.deepcopy(actual)
        changed["program"]["commands"][0]["args"][0] += .01
        self.assertGreater(v.delta(actual,changed),v.EPS)
        self.assertEqual(g.solve(src),actual)
        with self.assertRaises(ValueError):
            g.solve({**src,"target":changed})

    def test_invalid_geometry_and_json(self):
        with self.assertRaises(ValueError): g.inverse([1,0,0,0,0,0])
        with self.assertRaises(ValueError): g.subdivide([[0,0],[1,1],[2,0]],1)
        with self.assertRaises(ValueError): g.vector([True,0],2)
        with self.assertRaises(ValueError): v.strict(b'{"a":1,"a":2}')
        with self.assertRaises(ValueError): v.strict(b'{"a":NaN}')
        with self.assertRaises(ValueError): v.delta({"a":1},{"b":1})

    def test_corrupt_archive(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/"bad.zip"
            path.write_bytes(b"not official")
            with self.assertRaisesRegex(ValueError,"SHA-256"):
                v.verify(path)

    @unittest.skipUnless(os.environ.get("A7_TRANSFORM_ARTIFACT"),"official ZIP not supplied")
    def test_official_artifact_and_failure_reporting(self):
        path = os.environ["A7_TRANSFORM_ARTIFACT"]
        report = v.verify(path)
        self.assertEqual((report["passed"],report["failed"],report["unique_inputs"]),(200,0,1000))
        self.assertTrue(all(s["count"]==20 for s in report["operations"].values()))
        self.assertNotIn("train_audit",report)
        solve = g.solve
        def wrong(source):
            out = solve(source)
            if source["operation"] == "translate":
                out["matrix"][4] += .01
            return out
        with patch.object(g,"solve",side_effect=wrong) as mocked:
            bad = v.verify(path)
        self.assertEqual(mocked.call_count,200)
        self.assertEqual(bad["failed"],20)
        self.assertEqual(bad["operations"]["translate"]["failed"],20)
        self.assertTrue(all("target" in f["checks"] for f in bad["operations"]["translate"]["failures"]))

    @unittest.skipUnless(os.environ.get("A7_TRANSFORM_ARTIFACT"),"official ZIP not supplied")
    def test_explicit_train_audit_keeps_validation_separate(self):
        path = os.environ["A7_TRANSFORM_ARTIFACT"]
        with patch.object(g,"solve",wraps=g.solve) as mocked:
            result = v.verify(path,audit_train=True)
        self.assertEqual(mocked.call_count,1000)
        self.assertEqual((result["passed"],result["failed"]),(200,0))
        self.assertEqual(result["split_counts"],{"train_integrity_only":0,"train_audited":800,"validation":200})
        train = result["train_audit"]
        self.assertEqual((train["count"],train["passed"],train["failed"]),(800,800,0))
        self.assertTrue(all(s["count"]==80 for s in train["operations"].values()))

    def test_evaluate_rows_does_not_use_target_for_solve(self):
        src = {"operation":"translate","source":self.poly,"parameters":{"offset":[.1,.1]}}
        target = g.solve(src)
        q = v.polygon(target["program"])
        measured = {"determinant":1,"source_signed_area":v.area(v.polygon(self.poly)),
                    "target_signed_area":v.area(q),"orientation_reversed":False}
        row = {"input":src,"target":copy.deepcopy(target),"measurements":measured,"sample_id":"regression"}
        row["target"]["matrix"][4] += .01
        with patch.object(g,"solve",wraps=g.solve) as mocked:
            report = v.evaluate_rows([row])
        mocked.assert_called_once_with(src)
        self.assertEqual(report["translate"]["failed"],1)
        self.assertIn("target",report["translate"]["failures"][0]["checks"])
