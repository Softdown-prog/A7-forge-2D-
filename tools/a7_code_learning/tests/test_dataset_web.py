"""Web profiles: structured checks and real Chromium smoke when available."""
from collections import Counter
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_forge as forge, dataset_web, pilot
from tools.a7_code_learning.languages import diagnostic, PROFILES
from tools.a7_code_learning.validation import command
from tools.a7_code_learning.web_checks import WEB_CHECK
from tools.a7_execution_environment.workspace import canonical, digest
from .test_dataset_forge import APPROVAL, REV


def local_namespace():
    # Load only the fixed trusted checker, not the generated sample text.
    env = {"__name__": "local_fixture"}
    exec(WEB_CHECK, env)
    return env


class LocalFixture:
    def check(self, language, sources, *, test=None):
        name, source = next(iter(sources.items()))
        with TemporaryDirectory() as folder:
            Path(folder, name).write_text(source + ("\n" + test if test else ""), encoding="utf8")
            args = command(language, [name], behavior=test is not None)
            args[0] = sys.executable
            result = subprocess.run(args, cwd=folder, capture_output=True, timeout=30)
        output = result.stdout + result.stderr
        return dict(passed=result.returncode == 0, exit_code=result.returncode,
                    reason="completed", removed=True, image="local-test-only",
                    diagnostic=diagnostic(language, output.decode(errors="replace")),
                    output_sha256=digest(output))


def has_chromium():
    # A real browser launch, not just the presence of a wrapper executable.
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path="/usr/bin/chromium",
                                         args=["--disable-dev-shm-usage"], timeout=5000)
            browser.close()
        return True
    except Exception:
        return False


class WebTests(unittest.TestCase):
    def test_capacity_and_parser_all_variants(self):
        ns = local_namespace()
        for lang in dataset_web.TEMPLATES:
            rows = list(forge.programs(560, lang))
            self.assertEqual(len(rows), 3360)
            self.assertEqual(len({s for p in rows for s in (p.clean, p.syntax, p.logic)}), 10080)
            self.assertEqual(Counter(p.split for p in rows), dict(train=1120, validation=1120, test=1120))
            self.assertEqual(rows, list(forge.programs(560, lang)))
            parser = ns[lang+"_syntax"]
            for p in rows:
                parser(p.clean)
                parser(p.logic)
                with self.assertRaises(ns["SyntaxFailure"]):
                    parser(p.syntax)
                self.assertNotIn(p.test, p.clean)
            with self.assertRaises(ValueError):
                list(dataset_web.programs(0, lang))

    def test_html_semantics_all_variants(self):
        try:
            import lxml.html
        except ImportError:
            self.skipTest("lxml unavailable; HTML semantics not validated")
        ns = local_namespace()
        for p in forge.programs(560, "html"):
            expected = json.loads(p.test)
            self.assertTrue(ns["html_behavior"](p.clean, expected), p.family)
            self.assertFalse(ns["html_behavior"](p.logic, expected), p.family)

    def test_commands_and_scope(self):
        for lang in dataset_web.TEMPLATES:
            ext = PROFILES[lang][0]
            for behavior in (False, True):
                args = command(lang, ["sample."+ext], behavior=behavior)
                self.assertEqual(args[-3:], [lang, "behavior" if behavior else "syntax", "./sample."+ext])
                for files in (["../sample."+ext], ["sample.sh"], ["a."+ext, "b."+ext]):
                    with self.assertRaises(ValueError):
                        command(lang, files, behavior=behavior)
            with self.assertRaises(ValueError):
                command(lang, ["sample."+ext], project=True)
            db = corpus.Corpus(":memory:")
            try:
                db.ingest(pilot.fixtures([lang]), pilot.LICENSES)
                self.assertEqual([db.manifest()[s]["count"] for s in corpus.SPLITS], [2, 2, 2])
            finally:
                db.db.close()

    def test_strict_scope_and_fail_closed(self):
        ns = local_namespace()
        for src in ('<script>bad</script>', '<p onclick="bad">Text</p>', '<!DOCTYPE html><p>Text</p>'):
            with self.assertRaises(ns["SyntaxFailure"]):
                ns["html_syntax"](src)
        for src in ('.a { width: 2px;', '.a { color: rgb(999, 1, 2); }',
                    '.a { width: 2px; width: 3px; }', '@import "url";', '.a {}'):
            with self.assertRaises(ns["SyntaxFailure"]):
                ns["css_syntax"](src)
        class Unobserved:
            def check(self, *args, **kwargs):
                return dict(passed=False, exit_code=1, reason="completed", removed=True)
        for lang in dataset_web.TEMPLATES:
            p = next(forge.programs(1, lang))
            with self.assertRaisesRegex(ValueError, "oracle"):
                forge._check(Unobserved(), p, p.logic, behavior=True, passed=False)

    def verify_export(self, lang):
        with TemporaryDirectory() as folder:
            out = Path(folder)/"batch"
            manifest = forge.export(out, LocalFixture(), 1, REV, APPROVAL, profile=lang)["manifest"]
            self.assertEqual([manifest["splits"][s]["count"] for s in corpus.SPLITS], [6, 6, 6])
            self.assertFalse(manifest["training_started"] or manifest["promoted"])
            rows = [corpus.decode(x) for x in (out/"samples.jsonl").read_bytes().splitlines()]
            proofs = [corpus.decode(x) for x in (out/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows), len(proofs))
            self.assertEqual(len(rows), 18)
            for row, proof in zip(rows, proofs):
                self.assertEqual(row["validation"]["evidence"], digest(canonical(proof)))
                self.assertEqual(row["inputs"], ["source"])
                self.assertNotIn(proof["test"], corpus.inputs(row)[0][1])
            self.assertEqual(manifest["samples_sha256"], digest((out/"samples.jsonl").read_bytes()))

    def test_html_export(self):
        try:
            import lxml.html
        except ImportError:
            self.skipTest("lxml unavailable; HTML export not validated")
        self.verify_export("html")

    def test_css_chromium(self):
        if not has_chromium():
            self.skipTest("working Chromium/Playwright unavailable; CSS layout not validated")
        fixture = LocalFixture()
        for p in forge.programs(560, "css"):
            if p.index not in (0, 279, 559):
                continue
            with self.subTest(family=p.family, index=p.index):
                self.assertTrue(fixture.check("css", {"sample.css": p.clean}, test=p.test)["passed"])
                report = fixture.check("css", {"sample.css": p.logic}, test=p.test)
                self.assertEqual(report["exit_code"], 42, report)
        self.verify_export("css")
