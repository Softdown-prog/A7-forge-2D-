from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import patch_batch as batch


class BatchTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.base = Path(temp.name)
        self.root = self.base / "project"
        self.root.mkdir()
        self.db = self.base / "experience.db"
        self.names = ["a.py", "b.py"]
        for i, name in enumerate(self.names):
            (self.root / name).write_text(f"def value()\n    return {i}\n")
        self.checks = [[sys.executable, "-c", "import a,b; assert a.value()+b.value()==1"]]

    def run_batch(self, **kw):
        return batch.run(self.root, self.names, self.checks, self.db, **kw)

    def test_joint_repair_and_history(self):
        plans = self.run_batch()["alternatives"]
        self.assertEqual(len(plans), 3)
        self.assertFalse(self.db.exists())
        for i in (1, 2, 0):
            output = self.base / str(i)
            report = self.run_batch(approval=plans[i]["approval"], output=output)
            self.assertEqual(report["status"], "rolled_back" if i else "verified_candidate")
            self.assertEqual((output / "candidate").exists(), i == 0)
            if i:
                self.assertEqual(report["finalSnapshot"], report["plan"]["snapshot"])
            else:
                for name in self.names:
                    self.assertIn("value():", (output / "candidate" / name).read_text())
        result = self.run_batch()
        self.assertEqual(result["examples"], 3)
        self.assertEqual([a["previous"] for a in result["alternatives"]],
                         ["passed", "rejected", "rejected"])
        self.assertFalse(any("value():" in (self.root / n).read_text() for n in self.names))

    def test_changed_project_and_checks(self):
        approval = self.run_batch()["alternatives"][0]["approval"]
        self.checks.append([sys.executable, "-V"])
        with self.assertRaises(ValueError):
            self.run_batch(approval=approval, output=self.base / "one")
        self.checks.pop()
        (self.root / "b.py").write_text("def value()\n    return 99")
        with self.assertRaises(ValueError):
            self.run_batch(approval=approval, output=self.base / "two")
        self.assertFalse(self.db.exists())

    def test_invalid_scope(self):
        for names in ([], ["a.py"] * 2, ["../a.py"], list("abcdef")):
            self.names = names
            with self.assertRaises(ValueError):
                self.run_batch()

    def test_missing_tool_does_not_teach(self):
        approval = self.run_batch()["alternatives"][0]["approval"]
        with patch.object(batch.patch, "run_check", side_effect=FileNotFoundError):
            result = self.run_batch(approval=approval, output=self.base / "error")
        self.assertEqual(result["status"], "aborted")
        self.assertFalse(self.db.exists())

    @unittest.skipUnless(shutil.which("gcc"), "GCC")
    def test_mixed_regression(self):
        self.names.append("walk.c")
        (self.root / "walk.c").write_text(
            "int walk(int x){\n return x\n + 1;\n}\nint main(){return walk(1)!=2;}\n")
        self.checks.append([sys.executable, "-c",
            "import subprocess; subprocess.run(['gcc','walk.c','-o','walk'],check=True);"
            "subprocess.run(['./walk'],check=True)"])
        plans = self.run_batch()["alternatives"]
        self.assertEqual(len(plans), 7)
        for i in (0, 1, 2, 3):
            out = self.base / str(i)
            report = self.run_batch(approval=plans[i]["approval"], output=out)
            self.assertEqual((out / "candidate").exists(), i == 1)
            if i == 0:
                self.assertEqual(report["regressions"], [4])
                self.assertEqual(report["finalSnapshot"], report["plan"]["snapshot"])
        with patch.object(batch.patch, "run_check", side_effect=AssertionError):
            ranking = self.run_batch()["alternatives"]
        self.assertEqual(ranking[0]["paths"], ["a.py", "b.py"])
        self.assertEqual(ranking[0]["previous"], "passed")
        self.assertEqual(sum(a["score"] is not None for a in ranking), 3)
        self.assertEqual(ranking[-1]["previous"], "rejected")
