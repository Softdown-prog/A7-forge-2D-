import unittest
from unittest.mock import patch
import dev_pool as p


class DevPoolTests(unittest.TestCase):
    def test_command_allowlist(self):
        self.assertEqual(p.parse_command("/a7-dev context primitive_geometry_training"),
                         ("context","primitive_geometry_training"))
        for invalid in ("/a7-dev exec ls","/a7-dev find ../secrets",
                        "/a7-dev find a;ls","/a7-dev map x",
                        "/a7-dev find x y","/a7-dev find x\n/a7-dev map"):
            with self.assertRaises(ValueError):
                p.parse_command(invalid)

    def test_parallel_context_reports_symbols_imports_contracts_and_tests(self):
        base="tools/visitor_forge_2d/"
        entries=[p.Entry(base+"src/visitor_forge_2d/drawing_2d/geometry.py",
                         'SCHEMA="A7_GEOMETRY_V1"\ndef fit(): pass\n'),
                 p.Entry(base+"tests/test_geometry.py",
                         "from visitor_forge_2d import geometry\ndef test_fit(): pass\n")]
        with patch.object(p,"snapshot",return_value=("a"*40,entries,0)):
            report=p.run("/a7-dev context geometry",jobs=3)
        self.assertEqual(set(report["workers"]),set(p.WORKERS))
        self.assertEqual(report["workers"]["impact"]["directConsumers"]["count"],1)
        self.assertEqual(report["workers"]["contracts"]["count"],1)
        self.assertEqual(report["workers"]["tests"]["candidates"]["count"],1)
        self.assertFalse(report["testsExecuted"])
        self.assertFalse(report["sourceChanged"])

    def test_index_records_syntax_error_without_importing(self):
        rows,errors=p.index([p.Entry("a.py","raise RuntimeError('not executed')"),
                             p.Entry("b.py","def :")])
        self.assertIn("a.py",rows)
        self.assertEqual(errors[0]["path"],"b.py")

    def test_map_distinguishes_neural_runtime_and_browser_tests(self):
        base="tools/visitor_forge_2d/"
        paths=["src/visitor_forge_2d/learning/model.py",
               "src/visitor_forge_2d/inference/model.py",
               "runtime/a7_runtime/neural_core/neural.py",
               "runtime/a7_runtime/drive/job.py",
               "runtime/a7_runtime/worker.py",
               "runtime/tests/test_neural.py",
               "tests/test_model.py",
               "tests_browser/model_review.py"]
        entries=[p.Entry(base+path,"import model\n") for path in paths]
        parsed,_=p.index(entries)
        groups=p.map_worker(entries,parsed,"")["groups"]
        self.assertEqual(groups,{"forge/learning":1,"forge/inference":1,
                         "forge/runtime/neural_core":1,"forge/runtime/drive":1,
                         "forge/runtime":1,"forge/runtime/tests":1,
                         "forge/tests":1,"forge/tests_browser":1})
        candidates=p.tests_worker(entries,parsed,"model")["candidates"]["items"]
        self.assertTrue(any("/tests_browser/" in row["path"] for row in candidates))
