"""Local baseline tests, including real compiler checks on constant fixtures."""
import hashlib
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_operator_engine import proposals as p


def context(tool="python.syntax", code="SyntaxError", path="x.py", line=1, column=None):
    return dict(schema=p.CONTEXT, status="observed", outcome="check_failed", tool=tool,
                task_id="task", run=2, plan_sha256="a"*64, snapshot_sha256="b"*64,
                receipt_sha256="c"*64, experience_sha256="d"*64,
                diagnostics=dict(tool=tool, truncated=False, items=[dict(code=code, path=path,
                                                                       line=line, column=column)]))


def apply(source, candidate):
    edit = candidate["edits"][0]
    return source[:edit["start_byte"]] + edit["insert"].encode() + source[edit["end_byte"]:]


class ProposalTests(unittest.TestCase):
    def test_python_real_compile_before_after(self):
        source = b"def add(a, b)\n    return a + b\n"
        with self.assertRaises(SyntaxError):
            compile(source, "x.py", "exec")
        result = p.propose(context(), source)
        self.assertEqual(result["status"], "proposed")
        candidate = result["candidate"]
        changed = apply(source, candidate)
        compile(changed, "x.py", "exec")
        self.assertEqual(candidate["before_sha256"], hashlib.sha256(source).hexdigest())
        self.assertEqual(candidate["after_sha256"], hashlib.sha256(changed).hexdigest())
        for flag in ("snapshot_verified", "correction_verified", "patch_authorized", "training_approved"):
            self.assertFalse(result[flag])
        self.assertEqual(p.propose(context(), source), result)

    def test_python_utf8_and_crlf_offsets(self):
        source = "# olá\r\ndef f()  \r\n    pass\r\n".encode()
        result = p.propose(context(line=2), source)
        changed = apply(source, result["candidate"])
        self.assertEqual(changed, source.replace(b"f()", b"f():"))
        compile(changed, "x.py", "exec")

    def test_python_ambiguous_sources_abstain(self):
        for source, line in [(b'"""\ndef f()\n    pass\n"""\n', 2),
                             (b"x = (\ndef f()\n    pass\n)\n", 2),
                             (b"def f()\npass\n", 1),
                             (b"def f(a=1)\n    pass\n", 1),
                             (b"def f():\n    pass\n", 1)]:
            with self.subTest(source=source):
                self.assertEqual(p.propose(context(line=line), source)["status"], "abstained")

    def test_typescript_real_before_after(self):
        tsc = shutil.which("tsc")
        if not tsc:
            self.skipTest("tsc unavailable")
        source = b"const n: number 4;\n"
        ctx = context("typescript.check", "TS1005", "x.ts", column=17)
        with TemporaryDirectory() as tmp:
            file = Path(tmp, "x.ts")
            file.write_bytes(source)
            argv = [tsc, "--noEmit", "--strict", "--pretty", "false", "./x.ts"]
            before = subprocess.run(argv, cwd=tmp, capture_output=True, timeout=30)
            self.assertNotEqual(before.returncode, 0)
            self.assertIn(b"x.ts(1,17): error TS1005", before.stdout)
            result = p.propose(ctx, source)
            self.assertEqual(result["status"], "proposed")
            file.write_bytes(apply(source, result["candidate"]))
            after = subprocess.run(argv, cwd=tmp, capture_output=True, timeout=30)
            self.assertEqual(after.returncode, 0, after.stdout)

    def test_typescript_type_change_and_wrong_column_abstain(self):
        for ctx, src in [(context("typescript.check", "TS2322", "x.ts", column=7), b"const n: number = '4';\n"),
                         (context("typescript.check", "TS1005", "x.ts", column=16), b"const n: number 4;\n"),
                         (context("typescript.check", "TS1005", "x.ts", column=17), b"const n: number 4;\nconst k = 1;\n")]:
            self.assertEqual(p.propose(ctx, src)["status"], "abstained")

    def test_missing_or_multiple_diagnostics_abstain(self):
        ctx = context()
        ctx["diagnostics"]["items"] *= 2
        self.assertEqual(p.propose(ctx)["status"], "abstained")
        ctx = context()
        ctx["diagnostics"]["truncated"] = True
        self.assertEqual(p.propose(ctx)["status"], "abstained")
        ctx = context()
        ctx.update(status="not_recorded", diagnostics=None)
        self.assertEqual(p.propose(ctx)["status"], "abstained")

    def test_scope_and_source_budget(self):
        with self.assertRaises(ValueError):
            p.propose(context(path="../x.py"), b"pass")
        ctx = context()
        ctx["receipt_sha256"] = "bad"
        with self.assertRaises(ValueError):
            p.propose(ctx, b"pass")
        for raw, reason in [(b"x"*(p.MAX_SOURCE + 1), "source_exceeds_rule_budget"),
                            (b"\xff", "unsupported_encoding"), (b"a\x00", "unsupported_source_format")]:
            self.assertEqual(p.propose(context(), raw)["reason"], reason)


if __name__ == "__main__":
    unittest.main()
