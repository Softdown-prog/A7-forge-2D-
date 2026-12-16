import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import supervised_patch as sp


class PatchTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "source"
        self.root.mkdir()
        self.out = self.root.parent / "output"
        self.name = "sample.py"
        (self.root / self.name).write_text("def value()\n    return 7\n")
        self.checks = [[sys.executable, "-c", "from sample import value; assert value()==7"]]

    def review(self):
        return sp.prepare(self.root, self.name, self.checks)[0]

    def apply(self, approval=None):
        return sp.apply(self.root, self.name, self.checks,
                        approval or self.review()["approval"], self.out)

    def test_python(self):
        plan = self.review()
        self.assertFalse(self.out.exists())
        self.assertIn("+def value():", plan["diff"])
        report = self.apply(plan["approval"])
        self.assertEqual(report["status"], "verified_candidate")
        self.assertEqual(sp.sha((self.out/"candidate"/self.name).read_bytes()), plan["after"])
        self.assertEqual(sp.sha((self.root/self.name).read_bytes()), plan["before"])
        with self.assertRaises(FileExistsError):
            self.apply()

    def test_binding(self):
        token = self.review()["approval"]
        self.checks.append([sys.executable, "-V"])
        with self.assertRaises(ValueError):
            self.apply(token)
        self.checks.pop()
        (self.root / "data").write_text("changed")
        with self.assertRaises(ValueError):
            self.apply(token)
        self.assertFalse(self.out.exists())

    def test_link(self):
        (self.root / "other").symlink_to(self.root/self.name)
        with self.assertRaises(ValueError):
            self.review()

    def test_unresolved(self):
        self.checks[0][-1] = "raise SystemExit(1)"
        report = self.apply()
        self.assertEqual(report["status"], "rolled_back")
        self.assertEqual(report["finalSnapshot"], report["plan"]["snapshot"])
        self.assertFalse((self.out / "candidate").exists())

    def test_timeout(self):
        with patch.object(sp, "run_check", side_effect=[
                {"exit": 1}, {"exit": 1}, subprocess.TimeoutExpired("test", 20)]):
            report = self.apply()
        self.assertEqual(report["status"], "rolled_back")
        self.assertEqual(report["error"], "TimeoutExpired")
        self.assertFalse((self.out / "candidate").exists())

    def test_abstention(self):
        for text in (b"def value():\n    pass", b"def bad("):
            with self.assertRaises(ValueError):
                sp.propose("sample.py", text)
        with self.assertRaises(ValueError):
            sp.propose("sample.c", b"return 1\nreturn 2\n")

    @unittest.skipUnless(shutil.which("node"), "Node 24")
    def test_typescript(self):
        self.name = "value.mts"
        (self.root/self.name).write_text("const answer: number 42;\n")
        self.checks = [["node", "--no-warnings", self.name]]
        self.assertEqual(self.apply()["status"], "verified_candidate")

    @unittest.skipUnless(shutil.which("gcc") and shutil.which("g++"), "C/C++")
    def test_native(self):
        for suffix, compiler in (("c", "gcc"), ("cpp", "g++")):
            self.name = "sample." + suffix
            self.out = self.root.parent / suffix
            (self.root/self.name).write_text("int main(){\n return 0\n}\n")
            self.checks = [[compiler, self.name, "-o", "program"]]
            self.assertEqual(self.apply()["status"], "verified_candidate")

    @unittest.skipUnless(shutil.which("gcc"), "GCC")
    def test_behavioral_regression(self):
        self.name = "walk.c"
        (self.root / self.name).write_text(
            "int walk(int x){\n return x\n + 1;\n}\n"
            "#ifndef INPUT\n#define INPUT 0\n#define EXPECTED 0\n#endif\nint main(){return walk(INPUT) != EXPECTED;}\n")
        command = ("import subprocess,sys; subprocess.run(['gcc','walk.c','-o','walk',"
                   "'-DINPUT='+sys.argv[1],'-DEXPECTED='+sys.argv[2]],check=True);"
                   "sys.exit(subprocess.call(['./walk']))")
        self.checks = [[sys.executable, "-c", command, x, y] for x, y in (("0","0"),("1","2"))]
        report = self.apply()
        self.assertEqual([r["exit"] for r in report["baseline"]], [0,1,0])
        self.assertEqual([r["exit"] for r in report["candidate"]], [0,0,1])
        self.assertEqual(report["regressions"], [2])
        self.assertEqual(report["status"], "rolled_back")
        self.assertEqual(sp.manifest(sp.snapshot(self.root)), report["finalSnapshot"])
        self.assertFalse((self.out / "candidate").exists())
        self.assertEqual(json.loads((self.out/"receipt.json").read_text()), report)
