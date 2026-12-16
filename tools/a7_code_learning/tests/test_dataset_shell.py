"""Trusted synthetic Bash/PowerShell compiler tests. Skips are not approvals."""
from collections import Counter
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import dataset_forge as forge, dataset_shell
from tools.a7_code_learning.languages import diagnostic, PROFILES
from tools.a7_code_learning.validation import command
from .test_dataset_forge import REV, APPROVAL

class LocalFixture:
    def check(self, language, sources, *, test=None):
        name, source = next(iter(sources.items()))
        with TemporaryDirectory() as folder:
            Path(folder, name).write_text(source + (test or ""), encoding="utf8")
            args = command(language, [name], behavior=test is not None)
            args = [x.replace("/bin/bash", "bash").replace("/usr/bin/pwsh", "pwsh") for x in args]
            result = subprocess.run(args, cwd=folder, capture_output=True, timeout=30)
        output = (result.stdout + result.stderr).decode(errors="replace")
        return dict(passed=result.returncode == 0, exit_code=result.returncode,
                    reason="completed", removed=True, image="local-test-only",
                    diagnostic=diagnostic(language, output), output=output[:250])

class ShellTests(unittest.TestCase):
    def test_capacity(self):
        for lang in dataset_shell.TEMPLATES:
            rows = list(forge.programs(560, lang))
            self.assertEqual(len(rows), 3360)
            self.assertEqual(len({s for p in rows for s in (p.clean, p.syntax, p.logic)}), 10080)
            self.assertEqual(Counter(p.split for p in rows),
                             dict(train=1120, validation=1120, test=1120))
            self.assertEqual(PROFILES[lang][0], "sh" if lang == "bash" else "ps1")
            self.assertTrue(all(p.test not in p.clean for p in rows))
            with self.assertRaises(ValueError):
                list(dataset_shell.programs(0, lang))

    def test_command_isolation(self):
        self.assertEqual(command("bash", ["sample.sh"])[-2:], ["-n", "./sample.sh"])
        self.assertIn("ParseFile", " ".join(command("powershell", ["sample.ps1"])))
        self.assertEqual(command("powershell", ["sample.ps1"], behavior=True)[-2:],
                         ["-File", "./sample.ps1"])
        with self.assertRaises(ValueError):
            command("bash", ["../sample.sh"])
        with self.assertRaises(ValueError):
            command("powershell", ["a.ps1", "b.ps1"], behavior=True)

    def test_inconclusive_fails_closed(self):
        class Failure:
            def check(self, *args, **kwargs):
                return dict(passed=False, exit_code=1, reason="completed", removed=True)
        for lang in dataset_shell.TEMPLATES:
            p = next(forge.programs(1, lang))
            with self.assertRaisesRegex(ValueError, "oracle"):
                forge._check(Failure(), p, p.logic, behavior=True, passed=False)

    def verify(self, lang):
        fixture = LocalFixture()
        for family in (f for _, f in dataset_shell.FAMILIES):
            indices = (0, 279, 559) if lang == "bash" else (0, 1)
            for index in indices:
                p = next(p for p in dataset_shell.programs(index+1, lang)
                         if p.family == lang+"-"+family and p.index == index)
                with self.subTest(lang=lang, family=family, index=index):
                    checks = [(p.clean, None), (p.clean, p.test),
                              (p.syntax, None), (p.logic, None), (p.logic, p.test)]
                    receipts = [fixture.check(lang, {"sample."+PROFILES[lang][0]: src}, test=test)
                                for src, test in checks]
                    self.assertEqual([r["passed"] for r in receipts],
                                     [True, True, False, True, False], receipts)
                    self.assertEqual(receipts[2]["diagnostic"],
                                     "syntax error" if lang == "bash" else "A7ParserError:")
                    self.assertEqual(receipts[4]["exit_code"], 42)

    @unittest.skipUnless(shutil.which("bash"), "Bash unavailable")
    def test_bash_compiler(self):
        self.verify("bash")

    @unittest.skipUnless(shutil.which("bash"), "Bash unavailable")
    def test_bash_export(self):
        with TemporaryDirectory() as folder:
            doc = forge.export(Path(folder)/"batch", LocalFixture(), 1, REV,
                               APPROVAL, profile="bash")["manifest"]
            self.assertEqual([doc["splits"][s]["count"] for s in
                              ("train", "validation", "test")], [6, 6, 6])
            self.assertFalse(doc["training_started"] or doc["promoted"])

    @unittest.skipUnless(shutil.which("pwsh"), "pwsh unavailable; no PowerShell validation")
    def test_powershell_compiler(self):
        self.verify("powershell")

    @unittest.skipUnless(shutil.which("pwsh"), "pwsh unavailable; no PowerShell validation")
    def test_powershell_export(self):
        with TemporaryDirectory() as folder:
            doc = forge.export(Path(folder)/"batch", LocalFixture(), 1, REV,
                               APPROVAL, profile="powershell")["manifest"]
            self.assertEqual([doc["splits"][s]["count"] for s in
                              ("train", "validation", "test")], [6, 6, 6])
