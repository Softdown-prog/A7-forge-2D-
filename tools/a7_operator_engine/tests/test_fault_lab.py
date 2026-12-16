import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from tools.a7_operator_engine import fault_lab as lab


class FaultTest(unittest.TestCase):
    def test_python(self):
        for kind in ("syntax", "dependency"):
            row = lab.experiment(("python", kind, 0), None)
            evidence = row["evidence"]
            self.assertEqual(evidence["control"], evidence["restored"])
            self.assertNotEqual(evidence["control"], evidence["broken"])
            self.assertEqual(len(evidence["attempts"]), 2)

    def test_frozen(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            path = folder / "walk.json"
            path.write_text(json.dumps([list(range(6))]*4))
            self.assertFalse(lab.probe(folder, "ch", "animation"))
            path.write_text(json.dumps([[1]*6]*4))
            self.assertIn("Frozen", lab.probe(folder, "ch", "animation"))

    @unittest.skipUnless(os.environ.get("A7_CH_ROOT") and os.environ.get("A7_AELA_OUTPUT")
                         and all(shutil.which(t) for t in ("gcc", "g++", "node")),
                         "requires CH, archived sheet and compilers")
    def test_resume(self):
        with tempfile.TemporaryDirectory() as tmp:
            args = [sys.executable, "-m", lab.__name__, os.environ["A7_CH_ROOT"],
                    os.environ["A7_AELA_OUTPUT"], tmp]
            first = json.loads(subprocess.check_output(args + ["--limit", "10"]))
            self.assertFalse(first["complete"])
            self.assertFalse((Path(tmp) / "manifest.json").exists())
            again = json.loads(subprocess.check_output(args))
            self.assertEqual((again["resumed"], again["created"]), (10, 34))
            self.assertEqual(lab.learn(tmp)["evaluated"] + lab.learn(tmp)["excluded"], 22)
            db = sqlite3.connect(Path(tmp) / "progress.sqlite")
            with db:
                db.execute("UPDATE episodes SET checksum='bad' WHERE id=0")
            db.close()
            with self.assertRaisesRegex(ValueError, "Checkpoint"):
                lab.collect(*args[3:])
            (Path(tmp) / "episodes.jsonl").write_bytes(b"")
            with self.assertRaisesRegex(ValueError, "Unverified"):
                lab.learn(tmp)
