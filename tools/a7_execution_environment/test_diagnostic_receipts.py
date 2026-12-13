"""Real compiler/receipt integration with a simulated Docker transport."""
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import adapters
import attempts
import diagnostics
import supervisor
from workspace import Workspace, digest


def response(stdout=b"", code=0, reason="completed", stderr=b""):
    return dict(stdout=stdout, stderr=stderr, code=code, reason=reason)


class DiagnosticReceiptTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.ws = Workspace(self.root, "diagnostics", digest(b"plan"))
        self.ws.create()
        self.work = self.root / "diagnostics/work"
        self.policy = supervisor.Policy("sha256:" + "a" * 64, 512, 1, 64, 30, 32)
        self.cid = b"b" * 64

    def invoke(self, tool, name, source, *, oom=False, omit_oom=False, invalid_oom=False):
        (self.work / name).write_bytes(source)
        request = dict(schema=adapters.SCHEMA, operation=tool, parameters={"files": [name]})
        command = adapters.prepare(request)
        exe = shutil.which(Path(command["argv"][0]).name)
        self.assertIsNotNone(exe, "missing local compiler prerequisite")
        result = subprocess.run([exe, *command["argv"][1:]], cwd=self.work,
                                capture_output=True, timeout=30, stdin=subprocess.DEVNULL)
        state = dict(Status="exited", Running=False, ExitCode=result.returncode, Error="")
        if not omit_oom:
            state["OOMKilled"] = "false" if invalid_oom else oom
        with patch.object(supervisor, "capture", side_effect=[response(b"null"), response(self.cid),
                response(result.stdout, result.returncode, stderr=result.stderr),
                response(json.dumps(state).encode()), response(self.cid)]) as transport:
            try:
                report = supervisor.run(request, self.ws, self.policy)
            finally:
                self.assertEqual(transport.call_count, 5)
                self.assertEqual(transport.call_args_list[-1].args[0][-3:],
                                 ["rm", "--force", self.cid.decode()])
        receipt = report.pop("receipt")
        self.assertEqual(json.loads(self.ws.read("evidence", receipt["name"], receipt["sha256"])), report)
        self.assertEqual(attempts.audit(self.ws)["status"], "clear")
        return request, report

    def test_python_diagnostics_in_persisted_receipt(self):
        req, report = self.invoke("python.syntax", "main.py", b"def f()\n    pass\n")
        doc = report["supervisor"]["diagnostics"]
        self.assertEqual(report["outcome"], "check_failed")
        self.assertEqual(doc["items"], [dict(code="SyntaxError", path="main.py", line=1,
                                             column=None, stream="stderr", category="syntax")])
        self.assertEqual(diagnostics.validate(doc, req, report), doc)
        self.assertFalse(doc["complete"])

    def test_typescript_diagnostics_in_persisted_receipt(self):
        req, report = self.invoke("typescript.check", "main.ts", b"const n: number = 'private-marker';\n")
        doc = report["supervisor"]["diagnostics"]
        self.assertEqual(report["outcome"], "check_failed")
        self.assertEqual(doc["items"][0]["code"], "TS2322")
        self.assertEqual(doc["items"][0]["path"], "main.ts")
        self.assertEqual(diagnostics.validate(doc, req, report), doc)
        self.assertNotIn("private-marker", json.dumps(report))

    def test_success_has_no_diagnostic(self):
        _, report = self.invoke("python.syntax", "main.py", b"raise SystemExit(17)\n")
        self.assertEqual(report["outcome"], "check_passed")
        self.assertNotIn("diagnostics", report["supervisor"])

    def test_confirmed_oom_is_not_a_code_diagnostic(self):
        _, report = self.invoke("python.syntax", "main.py", b"def f(\n", oom=True)
        self.assertTrue(report["supervisor"]["oom_killed"])
        self.assertNotIn("diagnostics", report["supervisor"])

    def test_missing_oom_observation_blocks_receipt(self):
        with self.assertRaises(supervisor.Blocked):
            self.invoke("python.syntax", "main.py", b"pass\n", omit_oom=True)
        self.assertEqual(attempts.audit(self.ws)["status"], "reconciliation_required")

    def test_non_boolean_oom_observation_blocks_receipt(self):
        with self.assertRaises(supervisor.Blocked):
            self.invoke("python.syntax", "main.py", b"pass\n", invalid_oom=True)
        self.assertEqual(attempts.audit(self.ws)["status"], "reconciliation_required")
