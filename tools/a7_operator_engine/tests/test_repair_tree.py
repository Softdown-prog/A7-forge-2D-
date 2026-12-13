"""Real filesystem and artifact tests; administrative audit is simulated."""
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_execution_environment.workspace import Workspace, canonical, digest
from tools.a7_operator_engine import proposals, repair_tree as t, repair_workspace as r, snapshot


class RepairTreeTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.ws = Workspace(self.root, "job", "a" * 64)
        self.ws.create()
        self.work = self.root / "job/work"
        (self.work / "src").mkdir(mode=0o700)
        (self.work / "empty").mkdir(mode=0o700)
        self.file = self.work / "src/x.py"
        self.original = b"def f()\n    return 1\n"
        self.file.write_bytes(self.original)
        (self.work / "src/other.py").write_bytes(b"pass\n")
        (self.work / "binary").write_bytes(b"\x00\xff")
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
        preview = r.preview(*self.args)
        self.grant = dict(schema=r.GRANT, task_id="job", plan_sha256="a" * 64,
                          snapshot_sha256=self.plan["snapshot_sha256"], receipt_sha256="b" * 64,
                          proposal_sha256=preview["proposal_sha256"])
        self.staged = r.stage(*self.args, self.grant)
        self.tree_grant = dict(self.grant, schema=t.GRANT,
                               artifact_sha256=self.staged["artifact"]["sha256"])
        self.outputs = self.root / "job/outputs"

    @contextmanager
    def audit(self, *args):
        self.assertEqual(args, self.args)
        with self.ws._open() as fd:
            snapshot.verify(self.work, self.plan)
            yield self.ws, fd, self.plan, self.context

    def build(self):
        return t.materialize(*self.args, self.tree_grant)

    def test_manifest_backward_compatible_and_exact_delta(self):
        before = snapshot.manifest(self.work)
        self.assertEqual(digest(canonical(before)), self.plan["snapshot_sha256"])
        result = self.build()
        tree = self.outputs / result["tree"]["name"]
        expected = dict(before, **{"src/x.py": self.tree_grant["artifact_sha256"]})
        self.assertEqual(snapshot.manifest(tree), expected)
        self.assertEqual(snapshot.manifest(self.work), before)
        self.assertEqual((tree / "src/x.py").read_bytes(), b"def f():\n    return 1\n")
        self.assertEqual(snapshot.snapshot(tree), result["candidate_snapshot_sha256"])
        self.assertEqual(self.file.read_bytes(), self.original)
        for key in ("correction_verified", "project_tests_verified", "sandbox_verified", "publication_authorized", "training_approved"):
            self.assertFalse(result[key])
        receipt = result["receipt"]
        self.assertEqual(self.ws.read("outputs", receipt["name"], receipt["sha256"]),
                         canonical({k: v for k, v in result.items() if k != "receipt"}))

    def test_idempotent_and_tampered_tree_blocked(self):
        result = self.build()
        self.assertEqual(result, self.build())
        tree = self.outputs / result["tree"]["name"]
        (tree / "binary").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual((tree / "binary").read_bytes(), b"changed")

    def test_wrong_authority_no_tree(self):
        for grant in ({}, self.grant, dict(self.tree_grant, artifact_sha256="0" * 64)):
            with self.assertRaises(ValueError):
                t.materialize(*self.args, grant)
        self.assertEqual(list(self.outputs.glob("*.tree")), [])

    def test_missing_or_tampered_staged_artifact(self):
        path = self.outputs / self.staged["artifact"]["name"]
        path.write_bytes(b"tampered")
        with self.assertRaises(ValueError):
            self.build()
        path.unlink()
        with self.assertRaises(FileNotFoundError):
            self.build()
        self.assertEqual(list(self.outputs.glob("*.tree")), [])

    def test_interrupted_copy_is_not_replayed(self):
        with patch.object(t, "_replace_file", side_effect=OSError("interrupted")):
            with self.assertRaises(OSError):
                self.build()
        self.assertEqual(len(list(self.outputs.glob("*.tree"))), 1)
        self.assertEqual(list(self.outputs.glob("*.tree.json")), [])
        with self.assertRaises(FileNotFoundError):
            self.build()
        self.assertEqual(self.file.read_bytes(), self.original)

    def test_changed_original_refused(self):
        (self.work / "src/other.py").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.build()
        self.assertEqual(list(self.outputs.glob("*.tree")), [])

    def test_symlink_in_existing_tree_refused(self):
        result = self.build()
        path = self.outputs / result["tree"]["name"] / "binary"
        path.unlink()
        path.symlink_to("/etc/passwd")
        with self.assertRaises(ValueError):
            self.build()
