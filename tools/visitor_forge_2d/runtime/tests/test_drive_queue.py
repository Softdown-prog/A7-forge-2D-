"""Internal queue invariants independent of Google and installed dependencies."""

from contextlib import closing
import os
from pathlib import Path
import tempfile
from types import ModuleType
import unittest
from unittest.mock import patch

from a7_runtime.contract import Rejected, validate
from a7_runtime.drive.client import FOLDER, MAX_DEPTH, PAGE_SIZE
from a7_runtime.drive.state import DriveQueue, MAX_ATTEMPTS, finish_lease
from a7_runtime.queue import Busy, Queue


class DriveQueueTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.queue = Queue(Path(temp.name))
        self.queue.initialize()
        package = ModuleType("visitor_forge_2d.visual_observation")
        package.VERSION = "fixture-extractor"
        self.extractor = package
        patcher = patch.dict("sys.modules", {package.__name__: package})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.env = patch.dict(os.environ, {"A7_GOOGLE_DRIVE_FOLDER_ID": "fixture-root"})
        self.env.start()
        self.addCleanup(self.env.stop)
        self.drive = DriveQueue(self.queue)
        self.drive.initialize()

    @staticmethod
    def image(identity="fixture", version=1):
        return {"id": identity, "mimeType": "image/png", "parents": ["fixture-root"],
                "trashed": False, "version": str(version), "size": "4"}

    def test_cursor_and_history_survive_restart_and_extractor_change_is_separate(self):
        self.assertEqual(self.drive.claim(), "scan")
        chain, token, pages = self.drive.next_folder()
        self.assertEqual((chain, token, pages), (["fixture-root"], None, 0))
        self.assertTrue(self.drive.save_page(chain, [self.image()], "page-2", pages, False, {"image/png"}))
        finish_lease(self.queue, "interrupted")
        restarted = DriveQueue(self.queue)
        self.assertEqual(restarted.next_folder(), (chain, "page-2", 1))
        self.assertFalse(restarted.save_page(chain, [self.image(), self.image(version=2)], None, 1,
                                             False, {"image/png"}))
        self.assertEqual(restarted.status()["found"], 2)
        with patch.object(self.extractor, "VERSION", "fixture-extractor-v2"):
            upgraded = DriveQueue(self.queue)
            upgraded.initialize()
            self.assertEqual(upgraded.status()["found"], 0)
        self.assertEqual(restarted.status()["found"], 2)
        with closing(self.queue.connect()) as db:
            self.assertEqual(db.execute("PRAGMA user_version").fetchone()[0], 1)
            self.assertEqual(db.execute("PRAGMA journal_mode").fetchone()[0], "wal")

    def test_drain_pauses_admission_and_timed_out_file_retries_then_releases(self):
        self.assertEqual(self.drive.claim(), "scan")
        chain, _, pages = self.drive.next_folder()
        self.assertFalse(self.drive.save_page(chain, [self.image()], None, pages, False, {"image/png"}))
        self.queue.set_control("maintenance", True)
        self.assertEqual(self.queue.summary()["running"], 1)
        self.assertIsNone(self.drive.next_folder())
        with self.assertRaises(Busy):
            self.drive.schedule()
        finish_lease(self.queue, "operation_failed")
        self.assertEqual(self.queue.summary()["running"], 0)
        self.assertIsNone(self.drive.claim())
        self.queue.set_control("maintenance", False)
        with patch("a7_runtime.drive.state.time.time", return_value=1000):
            self.assertEqual(self.drive.claim(), "process")
            finish_lease(self.queue, "timeout")
            self.assertIsNone(self.drive.claim())
        for attempt in range(1, MAX_ATTEMPTS):
            with patch("a7_runtime.drive.state.time.time", return_value=1000 + 100 * attempt):
                self.assertEqual(self.drive.claim(), "process")
                finish_lease(self.queue, "timeout")
        self.assertEqual(self.drive.status()["failed"], 1)
        self.assertEqual(self.queue.summary()["running"], 0)

    def test_scope_checks_and_queue_backpressure(self):
        self.assertEqual(self.drive.claim(), "scan")
        chain, _, _ = self.drive.next_folder()
        invalid = self.image("outside")
        invalid["parents"] = ["outside"]
        shortcut = self.image("shortcut")
        shortcut["mimeType"] = "application/vnd.google-apps.shortcut"
        self.assertTrue(self.drive.save_page(chain, [invalid, shortcut], "next", 0, False, {"image/png"}))
        for page in range(4):
            rows = [self.image(f"fixture-{page}-{i}") for i in range(PAGE_SIZE)]
            self.drive.save_page(chain, rows, "next", page + 1, False, {"image/png"})
        self.assertIsNone(self.drive.next_folder())
        self.assertEqual(self.drive.status()["pending"], 4 * PAGE_SIZE)
        self.assertIsNone(self.drive.next_folder())
        with self.assertRaises(Rejected):
            validate({"version": 1, "key": "drive", "operation": "drive-scan", "preset": "fixture"})

    def test_traversal_limits_are_reported(self):
        self.assertEqual(self.drive.claim(), "scan")
        for depth in range(MAX_DEPTH + 1):
            chain, token, pages = self.drive.next_folder()
            self.assertEqual(len(chain), depth + 1)
            subfolder = {"id": f"folder-{depth}", "mimeType": FOLDER, "parents": chain[-1:],
                         "trashed": False}
            self.assertEqual(self.drive.save_page(chain, [subfolder], token, pages, False, {"image/png"}),
                             depth < MAX_DEPTH)
        self.assertEqual(self.drive.status()["lastScan"], "limited")


if __name__ == "__main__":
    unittest.main()
