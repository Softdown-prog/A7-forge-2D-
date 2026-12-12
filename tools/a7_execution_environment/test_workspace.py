import os
from pathlib import Path
from tempfile import TemporaryDirectory
from concurrent.futures import ThreadPoolExecutor
import unittest
from unittest.mock import patch

from workspace import Workspace, digest, SECTIONS


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.sha = digest(b"plan")
        self.ws = Workspace(self.root, "task-01", self.sha)

    def test_create_reopen_and_isolation(self):
        result = self.ws.create()
        self.assertEqual(self.ws.verify(), result)
        self.assertEqual(Workspace(self.root, "task-01", self.sha).verify(), result)
        for section in SECTIONS:
            self.assertEqual((self.root / "task-01" / section).stat().st_mode & 0o777, 0o700)
        other = Workspace(self.root, "task-02", self.sha)
        other.create()
        self.ws.publish("inputs", "data.json", b"one")
        with self.assertRaises(FileNotFoundError):
            other.read("inputs", "data.json", digest(b"one"))

    def test_reject_duplicate_and_wrong_binding(self):
        self.ws.create()
        with self.assertRaises(FileExistsError):
            self.ws.create()
        with self.assertRaises(ValueError):
            Workspace(self.root, "task-01", digest(b"other")).verify()
        with self.assertRaises(ValueError):
            Workspace(self.root, "../escape", self.sha)

    def test_publish_no_overwrite_and_hash_check(self):
        self.ws.create()
        receipt = self.ws.publish("evidence", "report.json", b"original")
        self.assertEqual(self.ws.read("evidence", "report.json", receipt["sha256"]), b"original")
        with self.assertRaises(FileExistsError):
            self.ws.publish("evidence", "report.json", b"replacement")
        with self.assertRaises(ValueError):
            self.ws.read("evidence", "report.json", digest(b"replacement"))
        (self.root / "task-01/evidence/report.json").write_bytes(b"changed")
        with self.assertRaises(ValueError):
            self.ws.read("evidence", "report.json", receipt["sha256"])

    def test_reject_path_escape_and_work_control(self):
        self.ws.create()
        for name in ("../escape", "/tmp/escape", "sub/file", "..", ".pending-x"):
            with self.assertRaises(ValueError):
                self.ws.publish("inputs", name, b"x")
        with self.assertRaises(ValueError):
            self.ws.publish("work", "file", b"x")

    def test_reject_symlink_hardlink_and_fifo(self):
        self.ws.create()
        folder = self.root / "task-01/evidence"
        outside = self.root / "outside"
        outside.write_bytes(b"private")
        outside.chmod(0o600)
        (folder / "link").symlink_to(outside)
        os.link(outside, folder / "hard")
        os.mkfifo(folder / "fifo", 0o600)
        for name in ("link", "hard", "fifo"):
            with self.assertRaises((ValueError, OSError)):
                self.ws.read("evidence", name, digest(b"private"))
        with self.assertRaises(FileExistsError):
            self.ws.publish("evidence", "link", b"overwrite")
        self.assertEqual(outside.read_bytes(), b"private")

    def test_reject_symlink_section_and_nonprivate_root(self):
        self.ws.create()
        folder = self.root / "task-01/evidence"
        folder.rmdir()
        folder.symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(OSError):
            self.ws.verify()
        self.root.chmod(0o755)
        with self.assertRaises(ValueError):
            Workspace(self.root, "task-02", self.sha).create()
        self.root.chmod(0o700)

    def test_interrupted_create_fails_closed(self):
        with patch("workspace._publish", side_effect=OSError("simulated interruption")):
            with self.assertRaises(OSError):
                self.ws.create()
        with self.assertRaises(FileNotFoundError):
            self.ws.verify()
        with self.assertRaises(FileExistsError):
            self.ws.create()

    def test_concurrent_publication_only_one_winner(self):
        self.ws.create()
        def attempt(raw):
            try:
                return self.ws.publish("outputs", "result", raw)
            except FileExistsError:
                return None
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(attempt, (b"first", b"second")))
        winners = [r for r in results if r is not None]
        self.assertEqual(len(winners), 1)
        self.assertIn(self.ws.read("outputs", "result", winners[0]["sha256"]), (b"first", b"second"))
        self.assertEqual(sorted(p.name for p in (self.root / "task-01/outputs").iterdir()), ["result"])


if __name__ == "__main__":
    unittest.main()
