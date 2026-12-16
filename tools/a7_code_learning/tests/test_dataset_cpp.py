"""Exercise fixed commands on trusted, built-in fixtures only."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import dataset_cpp, dataset_forge
from tools.a7_code_learning.languages import diagnostic
from tools.a7_code_learning.validation import command
from .test_dataset_forge import REV, APPROVAL


class LocalFixture:
    def check(self, language, sources, *, test=None):
        name, source = next(iter(sources.items()))
        argv = command(language, [name], behavior=test is not None)
        with TemporaryDirectory() as folder:
            Path(folder, name).write_text(source + (test or ""))
            if test is not None:
                argv[2] = argv[2].replace("/tmp/a7_check", "./check")
            result = subprocess.run(argv, cwd=folder, capture_output=True, timeout=20)
        return dict(passed=result.returncode == 0, exit_code=result.returncode,
                    reason="completed", removed=True, image="local-test-only",
                    diagnostic=diagnostic(language, result.stderr.decode()) if result.stderr else None)


class CppTests(unittest.TestCase):
    def test_generation(self):
        rows = list(dataset_forge.programs(2, "cpp"))
        self.assertEqual(rows, list(dataset_cpp.programs(2)))
        self.assertEqual(len({s for p in rows for s in (p.clean, p.logic, p.syntax)}), 36)
        self.assertEqual(len({p.family for p in rows}), 6)
        for n in (False, 0, -1):
            with self.assertRaises(ValueError):
                list(dataset_cpp.programs(n))

    def test_export(self):
        with TemporaryDirectory() as root:
            result = dataset_forge.export(Path(root)/"batch", LocalFixture(), 1,
                                          REV, APPROVAL, profile="cpp")["manifest"]
            self.assertEqual(result["profile"], "cpp")
            self.assertEqual([result["splits"][k]["count"] for k in
                              ("train", "validation", "test")], [6, 6, 6])
            self.assertFalse(result["training_started"] or result["promoted"])

    def test_binary_runs(self):
        for lang in ("c", "cpp"):
            report = LocalFixture().check(lang, {"sample."+lang: "int x;\n"},
                                          test="int main(void) { return 42; }")
            self.assertEqual(report["exit_code"], 42)

    def test_link_failure_is_not_logic_evidence(self):
        p = next(dataset_cpp.programs(1))
        with self.assertRaisesRegex(ValueError, "oracle"):
            dataset_forge._check(LocalFixture(), p, "int missing(); int x = missing();\n" + p.logic,
                                 behavior=True, passed=False)
