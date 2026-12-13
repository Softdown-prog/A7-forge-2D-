import copy
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

if __package__:
    from . import diagnostics as d
else:
    import diagnostics as d


def request(tool, *files):
    return {"operation": tool, "parameters": {"files": list(files)}}


def receipt(req, out, err):
    return {"operation": req["operation"], "outcome": "check_failed",
            "supervisor": {"reason": "completed", "oom_killed": False},
            "captures": {"stdout": {"bytes": len(out)}, "stderr": {"bytes": len(err)}}}


class DiagnosticsTests(unittest.TestCase):
    def test_python_real(self):
        with TemporaryDirectory() as tmp:
            Path(tmp, "bad.py").write_text("def broken(:\n")
            proc = subprocess.run([sys.executable, "-I", "-B", "-c",
                "from pathlib import Path;compile(Path('./bad.py').read_bytes(),'./bad.py','exec')"],
                cwd=tmp, capture_output=True, timeout=10)
        self.assertNotEqual(proc.returncode, 0)
        req = request("python.syntax", "bad.py")
        doc = d.extract(req, proc.stdout, proc.stderr)
        self.assertEqual(doc["items"], [dict(code="SyntaxError", path="bad.py", line=1,
                         column=None, stream="stderr", category="syntax")])
        self.assertEqual(d.validate(doc, req, receipt(req, proc.stdout, proc.stderr)), doc)

    def test_python_real_indentation(self):
        with TemporaryDirectory() as tmp:
            Path(tmp, "bad.py").write_text("def f():\npass\n")
            proc = subprocess.run([sys.executable, "-I", "-B", "-c",
                "from pathlib import Path;compile(Path('./bad.py').read_bytes(),'./bad.py','exec')"],
                cwd=tmp, capture_output=True, timeout=10)
        self.assertNotEqual(proc.returncode, 0)
        req = request("python.syntax", "bad.py")
        doc = d.extract(req, proc.stdout, proc.stderr)
        self.assertEqual(doc["items"], [dict(code="IndentationError", path="bad.py", line=2,
                         column=None, stream="stderr", category="indentation")])
        d.validate(doc, req, receipt(req, proc.stdout, proc.stderr))

    def test_python_does_not_reassign_external_location(self):
        req = request("python.syntax", "a.py")
        err = (b'  File "./a.py", line 2\n'
               b'  File "/outside.py", line 8\nSyntaxError: bad\n')
        doc = d.extract(req, b"", err)
        self.assertEqual(doc["status"], "unrecognized")
        d.validate(doc, req, receipt(req, b"", err))

    def test_typescript_real_multiple_categories(self):
        tsc = shutil.which("tsc")
        if not tsc:
            self.skipTest("tsc unavailable")
        with TemporaryDirectory() as tmp:
            Path(tmp, "bad.ts").write_text("import {x} from './missing';\nconst y: number = 'bad';\nunknownName();\n")
            proc = subprocess.run([tsc, "--noEmit", "--strict", "--pretty", "false", "./bad.ts"],
                                  cwd=tmp, capture_output=True, timeout=30)
        self.assertNotEqual(proc.returncode, 0)
        req = request("typescript.check", "bad.ts")
        doc = d.extract(req, proc.stdout, proc.stderr)
        self.assertEqual({(i["code"], i["category"]) for i in doc["items"]},
                         {("TS2307", "module"), ("TS2322", "type"), ("TS2304", "name")})
        d.validate(doc, req, receipt(req, proc.stdout, proc.stderr))

    def test_typescript_real(self):
        tsc = shutil.which("tsc")
        if not tsc:
            self.skipTest("tsc unavailable")
        with TemporaryDirectory() as tmp:
            Path(tmp, "bad.ts").write_text("const x: number = 'bad';\n")
            proc = subprocess.run([tsc, "--noEmit", "--strict", "--pretty", "false", "./bad.ts"],
                                  cwd=tmp, capture_output=True, timeout=30)
        self.assertNotEqual(proc.returncode, 0)
        req = request("typescript.check", "bad.ts")
        doc = d.extract(req, proc.stdout, proc.stderr)
        self.assertEqual(doc["items"][0]["code"], "TS2322")
        self.assertEqual(doc["items"][0]["path"], "bad.ts")
        d.validate(doc, req, receipt(req, proc.stdout, proc.stderr))

    def test_no_messages_or_external_paths(self):
        req = request("typescript.check", "src/a.ts")
        out = (b"/work/src/a.ts(1,2): error TS2307: SECRET\n"
               b"/etc/secret.ts(2,3): error TS2322: private\n"
               b"error TS9999: TOKEN\n")
        doc = d.extract(req, out, out)
        self.assertEqual(len(doc["items"]), 2)
        self.assertEqual(doc["items"][1]["category"], "unclassified")
        self.assertNotIn("SECRET", str(doc))
        self.assertNotIn("TOKEN", str(doc))
        self.assertNotIn("/etc", str(doc))
        d.validate(doc, req, receipt(req, out, out))

    def test_unknown_python_error(self):
        req = request("python.syntax", "a.py")
        for err in (b"FileNotFoundError: private", b'  File "/outside.py", line 1\nSyntaxError: bad\n', b"SyntaxError: fake\nextra"):
            doc = d.extract(req, b"", err)
            self.assertEqual(doc["status"], "unrecognized")
            d.validate(doc, req, receipt(req, b"", err))

    def test_limit_and_duplicates(self):
        req = request("typescript.check", "a.ts")
        out = b"".join(f"a.ts({i},1): error TS1005: bad\n".encode() for i in range(1, 150))
        doc = d.extract(req, out, b"")
        self.assertEqual(len(doc["items"]), d.MAX_ITEMS)
        self.assertTrue(doc["truncated"])
        d.validate(doc, req, receipt(req, out, b""))
        with self.assertRaises(ValueError):
            d.extract(req, b"x" * (d.MAX_CAPTURE + 1), b"")

    def test_reject_invalid_metadata(self):
        req = request("typescript.check", "a.ts")
        out = b"a.ts(1,2): error TS2322: bad\n"
        original = d.extract(req, out, b"")
        rec = receipt(req, out, b"")
        for key, value in (("path", "other.ts"), ("line", True), ("category", "syntax"), ("stream", "stderr")):
            doc = copy.deepcopy(original)
            doc["items"][0][key] = value
            with self.assertRaises(ValueError):
                d.validate(doc, req, rec)
        rec["supervisor"]["oom_killed"] = True
        with self.assertRaises(ValueError):
            d.validate(original, req, rec)


if __name__ == "__main__":
    unittest.main()
