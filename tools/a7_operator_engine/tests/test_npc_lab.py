import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import npc_lab as lab


class LabTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        folder = self.root / "tools/terrania/handoffs/aela"
        folder.mkdir(parents=True)
        self.files = {"aela.recipe.json": b"{}", "aela.py": b"raise AssertionError"}
        pins = {}
        for name, raw in self.files.items():
            (folder / name).write_bytes(raw)
            pins[name] = lab.sha256(raw).hexdigest()
        mock = patch.dict(lab.ns.ctx.op.PINS, {"aela": pins})
        mock.start()
        self.addCleanup(mock.stop)
        self.dest = self.root / "run"

    def test_isolated_execution(self):
        result = lab.collect(self.root, self.dest, assets=["aela"])
        self.assertEqual(result["verified"], 8)
        self.assertEqual(lab.inputs(self.root, "aela"), self.files)
        self.assertEqual(lab.evaluate(self.dest)["total"], 8)
        path = self.dest / "episodes.jsonl"
        self.assertNotIn(str(self.root), path.read_text())
        for line in path.read_bytes().splitlines():
            row = lab.json.loads(line)
            self.assertEqual(row["original"], row["restored"])
            self.assertEqual(len(row["attempts"]), 2)
            self.assertNotEqual(row["damaged"], row["original"])
        with self.assertRaises(FileExistsError):
            lab.collect(self.root, self.dest, assets=["aela"])
        path.write_bytes(b"")
        with self.assertRaises(ValueError):
            lab.evaluate(self.dest)

    def test_untrusted_original(self):
        (self.root / "tools/terrania/handoffs/aela/aela.py").unlink()
        with self.assertRaises(ValueError):
            lab.collect(self.root, self.dest, assets=["aela"])
        self.assertFalse(self.dest.exists())

    def test_incomplete_run(self):
        with patch.object(lab, "episode", side_effect=ValueError("unverified")):
            with self.assertRaises(ValueError):
                lab.collect(self.root, self.dest, assets=["aela"])
        self.assertFalse((self.dest / "manifest.json").exists())

    def test_unknown_path(self):
        with self.assertRaises(ValueError):
            lab.episode(self.files, "aela", "../outside", "changed", "inspect")

    @unittest.skipUnless(os.environ.get("A7_AELA_OUTPUT"), "requires archived Aela")
    def test_archived(self):
        for fault in ("missing", "changed"):
            row = lab.archived(os.environ["A7_AELA_OUTPUT"], "aela.png", fault)
            self.assertEqual(row["attempts"][0]["status"], "rejected")
            self.assertEqual(row["original"], row["restored"])
