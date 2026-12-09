import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from a7_runtime import neural as n, neural_exchange as ex
from a7_runtime.queue import Queue


def fixture():
    return n.dataset([(f"{i:064x}",[float(j==i) for j in range(36)]) for i in range(20)])


class ExchangeTests(unittest.TestCase):
    def test_resume_and_metric_recheck(self):
        data=fixture()
        base=ex.freeze(data,None,10)
        first=ex.advance(base,steps=2,backend="python")
        second=ex.advance(base,first,steps=2,backend="python")
        self.assertEqual(second["checkpoint"]["step"],4)
        self.assertEqual(second["checkpoint"]["weights"],n.train(data,None,4,10,backend="python")["weights"])
        report=ex.evaluate(base,second)
        self.assertLess(report["validationMSE"],report["previousValidationMSE"])
        forged=ex.envelope(ex.CANDIDATE,{"baseSha256":base["sha256"],
            "checkpoint":{**second["checkpoint"],"validationMSE":0.0}})
        with self.assertRaisesRegex(ValueError,"metric"):
            ex.evaluate(base,forged)
        with self.assertRaisesRegex(ValueError,"another base"):
            ex.evaluate(ex.freeze(data,None,9),second)

    def test_accept_empty_then_reject_stale_and_pending(self):
        data=fixture()
        base=ex.freeze(data,None,10)
        cp=ex.advance(base,steps=2,backend="python")
        with tempfile.TemporaryDirectory() as directory:
            q=Queue(Path(directory))
            q.initialize()
            schedule=n.Schedule(q)
            with patch("a7_runtime.neural.capture_dataset",return_value=data), patch(
                    "a7_runtime.neural_backup.enabled",return_value=True):
                with self.assertRaisesRegex(ValueError,"Explicit"):
                    ex.accept(schedule,base,cp,"0"*64)
                report=ex.accept(schedule,base,cp,cp["sha256"])
                self.assertTrue(report["backupPending"])
                self.assertEqual(schedule.status()["steps"],2)
                self.assertEqual(schedule.status()["backupStep"],0)
                with self.assertRaisesRegex(ValueError,"pending"):
                    ex.accept(schedule,base,cp,cp["sha256"])
            with patch("a7_runtime.neural_backup.enabled",return_value=False):
                with self.assertRaisesRegex(ValueError,"Stale"):
                    ex.accept(schedule,base,cp,cp["sha256"])
            self.assertEqual(schedule.status()["steps"],2)

    def test_files_are_immutable(self):
        base=ex.freeze(fixture(),None,10)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/"base.json"
            ex.write(path,base)
            self.assertEqual(n.digest(ex.read(path)),n.digest(base))
            with self.assertRaises(FileExistsError):
                ex.write(path,base)

    def test_resume_existing_campaign(self):
        data=fixture()
        first=n.train(data,None,2,10,backend="python")
        base=ex.freeze(data,first,10)
        candidate=ex.advance(base,steps=2,backend="python")
        with tempfile.TemporaryDirectory() as directory:
            q=Queue(Path(directory))
            q.initialize()
            schedule=n.Schedule(q)
            with q.transaction() as conn:
                conn.execute("UPDATE neural_schedule SET running=1")
            schedule.checkpoint(data,None,first)
            schedule.finish("checkpointed")
            with patch("a7_runtime.neural_backup.enabled",return_value=False):
                self.assertEqual(ex.export(schedule,8)["sha256"],base["sha256"])
                ex.accept(schedule,base,candidate,candidate["sha256"])
            self.assertEqual(schedule.status()["steps"],4)
