"""Run only built-in templates through local compiler fixtures."""
from collections import Counter
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import dataset_forge as forge, dataset_multilang as multi, dataset_extra
from tools.a7_code_learning.languages import diagnostic
from tools.a7_code_learning.validation import command
from .test_dataset_forge import REV, APPROVAL


class LocalFixture:
    def check(self, language, sources, *, test=None):
        name, source = next(iter(sources.items()))
        argv = command(language, [name], behavior=test is not None)
        with TemporaryDirectory() as folder:
            Path(folder, name).write_text(source + ("\n" + test if test is not None else ""))
            # Resolve installed tools and keep all outputs in this temporary directory.
            argv = [arg.replace("/usr/local/bin/python3", "python3").replace("/usr/local/go/bin/", "").replace("/usr/bin/", "")
                    .replace("/tmp", ".") for arg in argv]
            result = subprocess.run(argv, cwd=folder, capture_output=True, timeout=90)
        output = (result.stdout + result.stderr).decode(errors="replace")
        return dict(passed=result.returncode == 0, exit_code=result.returncode,
                    reason="completed", removed=True, image="local-test-only",
                    diagnostic=diagnostic(language, output), output=output[:500])


class MultilangTests(unittest.TestCase):
    def test_splits_and_uniqueness(self):
        for lang in (*multi.TEMPLATES, *dataset_extra.TEMPLATES):
            rows = list(forge.programs(560, lang))
            self.assertEqual(rows, list(forge.SINGLE[lang].programs(560, lang)))
            self.assertEqual(len({s for p in rows for s in (p.clean, p.syntax, p.logic)}), 10080)
            self.assertEqual(Counter(p.split for p in rows),
                             {"train": 1120, "validation": 1120, "test": 1120})
            for p in rows:
                self.assertIn((p.split, p.family.removeprefix(lang+"-")), multi.FAMILIES)
            with self.assertRaises(ValueError):
                list(forge.programs(0, lang))

    def test_infrastructure_failure(self):
        class Failure:
            def check(self, *args, **kwargs):
                return dict(passed=False, exit_code=1, reason="completed", removed=True)
        for lang in (*multi.TEMPLATES, *dataset_extra.TEMPLATES):
            p = next(forge.programs(1, lang))
            with self.assertRaisesRegex(ValueError, "oracle"):
                forge._check(Failure(), p, p.logic, behavior=True, passed=False)

    def check_export(self, lang):
        with TemporaryDirectory() as root:
            dest = Path(root)/"batch"
            doc = forge.export(dest, LocalFixture(), 1, REV, APPROVAL, profile=lang)["manifest"]
            self.assertEqual(doc["profile"], lang)
            self.assertEqual([doc["splits"][k]["count"] for k in
                              ("train", "validation", "test")], [6, 6, 6])
            self.assertFalse(doc["training_started"] or doc["promoted"])

    @unittest.skipUnless(shutil.which("rustc"), "requires rustc")
    def test_rust(self):
        self.check_export("rust")

    @unittest.skipUnless(shutil.which("javac") and shutil.which("java"), "requires JDK")
    def test_java(self):
        self.check_export("java")

    def test_go(self):
        if not shutil.which("go") or not subprocess.run(
                ["go", "version"], capture_output=True).stdout.startswith(b"go version"):
            self.skipTest("requires Go")
        self.check_export("go")

    @unittest.skipUnless(shutil.which("mcs") and shutil.which("mono"), "requires Mono")
    def test_csharp(self):
        self.check_export("csharp")

    @unittest.skipUnless(shutil.which("php"), "requires PHP")
    def test_php(self):
        self.check_export("php")

    @unittest.skipUnless(shutil.which("ruby"), "requires Ruby")
    def test_ruby(self):
        self.check_export("ruby")

    def test_sql(self):
        self.check_export("sql")
