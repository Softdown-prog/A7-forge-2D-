"""Test-only local compiler adapter, exclusively for built-in synthetic source."""
import ast
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_forge as forge
from tools.a7_execution_environment.workspace import canonical, digest

APPROVAL = dict(reviewer="test-fixture", license="CC0-1.0", license_evidence="a7://test-only/fixture")
REV = "a" * 40


class LocalFixture:
    def check(self, language, sources, *, test=None):
        # Never accept external input. Only called with the built-in generated templates.
        name, text = next(iter(sources.items()))
        with TemporaryDirectory() as folder:
            path = Path(folder)/name
            path.write_text(text + ("\n"+test if test is not None else ""))
            if language == "python":
                args = ([sys.executable, "-I", "-B", str(path)] if test is not None else
                        [sys.executable, "-I", "-B", "-c", "import sys;compile(open(sys.argv[1]).read(),sys.argv[1],'exec')", str(path)])
                result = subprocess.run(args, capture_output=True, timeout=30)
            else:
                args = ["tsc", "--strict", "--pretty", "false", "--target", "ES2022", str(path)]
                if test is None:
                    args.insert(1, "--noEmit")
                result = subprocess.run(args, capture_output=True, timeout=30)
                if test is not None and result.returncode == 0:
                    result = subprocess.run(["node", str(path.with_suffix('.js'))], capture_output=True, timeout=30)
            output = result.stdout + result.stderr
            match = re.search(rb"SyntaxError|TS[0-9]+", output)
            return dict(passed=result.returncode == 0, reason="completed", removed=True,
                        diagnostic=match[0].decode() if match else None, image="local-test-only",
                        output_sha256=digest(output))


class ForgeTests(unittest.TestCase):
    def test_templates_stable_and_grouped(self):
        programs = list(forge.programs(3))
        self.assertEqual(programs, list(forge.programs(3)))
        self.assertEqual(len(programs), 18)
        for p in programs:
            self.assertNotEqual(p.clean, p.syntax)
            self.assertNotEqual(p.clean, p.logic)
            if p.language == "python":
                ast.parse(p.clean)
                ast.parse(p.logic)
                with self.assertRaises(SyntaxError):
                    ast.parse(p.syntax)
        with self.assertRaises(ValueError):
            list(forge.programs(0))

    def test_real_compilers_and_corpus_export(self):
        with TemporaryDirectory() as folder:
            out = Path(folder)/"batch"
            report = forge.export(out, LocalFixture(), 1, REV, APPROVAL)
            self.assertEqual([report["manifest"]["splits"][s]["count"] for s in corpus.SPLITS], [6,6,6])
            rows = [corpus.decode(line) for line in (out/"samples.jsonl").read_bytes().splitlines()]
            proofs = [corpus.decode(line) for line in (out/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows), 18)
            for row, proof in zip(rows, proofs):
                self.assertEqual(row["validation"]["evidence"], digest(canonical(proof)))
                self.assertEqual(row["inputs"], ["source"])
                self.assertNotIn(proof["test"], corpus.inputs(row)[0][1])
            self.assertEqual(report["manifest"]["samples_sha256"], digest((out/"samples.jsonl").read_bytes()))
            self.assertTrue((out/"manifest.json").is_file())
            with self.assertRaises(FileExistsError):
                forge.export(out, LocalFixture(), 1, REV, APPROVAL)

    def test_inconclusive_does_not_publish_complete_batch(self):
        class Blocked:
            def check(self, *args, **kwargs):
                return dict(passed=None, reason="timed_out", removed=True)
        with TemporaryDirectory() as folder:
            out = Path(folder)/"batch"
            with self.assertRaises(ValueError):
                forge.export(out, Blocked(), 1, REV, APPROVAL)
            self.assertFalse((out/"manifest.json").exists())

    def test_explicit_review_required(self):
        with self.assertRaises(ValueError):
            next(forge.records(None, 1, REV, {}))
