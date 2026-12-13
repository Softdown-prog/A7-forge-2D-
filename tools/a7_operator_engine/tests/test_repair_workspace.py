"""Real private workspace and snapshot, simulated administrative audit boundary."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_execution_environment.workspace import Workspace
from tools.a7_operator_engine import proposals, repair_workspace as r, snapshot


class RepairWorkspaceTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ws = Workspace(self.root, "job", "a" * 64)
        self.ws.create()
        self.work = self.root / "job/work"
        (self.work / "src").mkdir(mode=0o700)
        self.file = self.work / "src/x.py"
        self.original = b"def f()\n    return 1\n"
        self.file.write_bytes(self.original)
        self.plan = {"snapshot_sha256": snapshot.snapshot(self.work),
                     "steps": [{"parameters": {"files": ["src/x.py"]}}]}
        self.context = dict(schema=proposals.CONTEXT, task_id="job", run=2,
                            plan_sha256="a" * 64, snapshot_sha256=self.plan["snapshot_sha256"],
                            receipt_sha256="b" * 64, experience_sha256="c" * 64,
                            status="observed", outcome="check_failed", tool="python.syntax",
                            diagnostics=dict(tool="python.syntax", truncated=False,
                                items=[dict(code="SyntaxError", path="src/x.py", line=1, column=None)]))
        self.args = (self.root, {"task_id": "job"}, 2, "b" * 64)
        patcher = patch.object(r.diagnostic_query, "_audited", self.audit)
        patcher.start()
        self.addCleanup(patcher.stop)

    @contextmanager
    def audit(self, *args):
        self.assertEqual(args, self.args)
        with self.ws._open() as fd:
            snapshot.verify(self.work, self.plan)
            yield self.ws, fd, self.plan, self.context

    def grant(self):
        preview = r.preview(*self.args)
        return dict(schema=r.GRANT, task_id="job", plan_sha256="a" * 64,
                    snapshot_sha256=self.plan["snapshot_sha256"], receipt_sha256="b" * 64,
                    proposal_sha256=preview["proposal_sha256"])

    def test_preview_read_only(self):
        preview = r.preview(*self.args)
        self.assertEqual(preview["proposal"]["status"], "proposed")
        self.assertTrue(preview["proposal"]["snapshot_verified"])
        self.assertFalse(preview["proposal"]["patch_authorized"])
        self.assertEqual(preview, r.preview(*self.args))
        self.assertEqual(self.file.read_bytes(), self.original)
        self.assertFalse(list((self.root / "job/outputs").iterdir()))

    def test_stage_private_copy_and_idempotence(self):
        grant = self.grant()
        result = r.stage(*self.args, grant)
        item = result["artifact"]
        changed = self.ws.read(item["section"], item["name"], item["sha256"])
        self.assertEqual(changed, b"def f():\n    return 1\n")
        compile(changed, "x.py", "exec")
        self.assertEqual(self.file.read_bytes(), self.original)
        self.assertEqual(snapshot.snapshot(self.work), self.plan["snapshot_sha256"])
        self.assertEqual(result, r.stage(*self.args, grant))
        self.assertFalse(result["correction_verified"])
        self.assertFalse(result["publication_authorized"])
        self.assertEqual(len(list((self.root / "job/outputs").iterdir())), 1)

    def test_separate_grant_required(self):
        grant = self.grant()
        for invalid in ({}, dict(grant, proposal_sha256="0" * 64),
                        dict(grant, receipt_sha256="0" * 64), dict(grant, extra=True)):
            with self.assertRaises(ValueError):
                r.stage(*self.args, invalid)
        self.assertFalse(list((self.root / "job/outputs").iterdir()))

    def test_changed_source_blocks(self):
        grant = self.grant()
        self.file.write_bytes(b"pass\n")
        with self.assertRaises(ValueError):
            r.stage(*self.args, grant)
        self.assertFalse(list((self.root / "job/outputs").iterdir()))

    def test_tampered_candidate_never_overwritten(self):
        grant = self.grant()
        result = r.stage(*self.args, grant)
        path = self.root / "job/outputs" / result["artifact"]["name"]
        path.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            r.stage(*self.args, grant)
        self.assertEqual(path.read_bytes(), b"tampered")

    def test_unsafe_source_symlink(self):
        self.file.unlink()
        self.file.symlink_to("/etc/passwd")
        with self.ws._open() as fd, self.assertRaises(OSError):
            r._source(fd, "src/x.py")
        with self.assertRaises(ValueError):
            r.preview(*self.args)

    def test_abstention_cannot_stage(self):
        self.context["status"] = "unrecognized"
        preview = r.preview(*self.args)
        self.assertEqual(preview["proposal"]["status"], "abstained")
        with self.assertRaises(ValueError):
            r.stage(*self.args, self.grant())
        self.assertFalse(list((self.root / "job/outputs").iterdir()))


if __name__ == "__main__":
    unittest.main()
