"""Small deterministic CPU fixtures, isolated private checkpoints."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from tools.a7_code_learning import campaign
from tools.a7_code_learning.tensor_layers import Sequential, Dense, Tanh, ReLU
from tools.a7_code_learning.tensor_optimizers import Adam, SGD
from tools.a7_code_learning.tensor_training import ArrayLoader, Trainer


def make(opt=Adam, task="classification", activation=Tanh, shift=0., seed=12, batch=3, lr=.01):
    x = np.arange(14).reshape(7, 2)/14 + shift
    y = np.arange(7)%2 if task == "classification" else x*.5
    data = ArrayLoader(x, y, task=task, seed=seed, batch_size=batch, max_bytes=4096)
    model = Sequential(Dense(2, 4, seed=2), activation(), Dense(4, 2, seed=3))
    kwargs = {"momentum": .8} if opt is SGD else {}
    return Trainer(model, opt(model.named_parameters(), lr=lr, **kwargs), data)


class TrainingTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_exact_resume_mid_epoch_and_partial_batch(self):
        for opt in (SGD, Adam):
            for task in ("classification", "regression"):
                with self.subTest(opt=opt, task=task):
                    full = make(opt, task)
                    full.run(steps=13)
                    folder = self.root/opt.__name__/task
                    result = make(opt, task).run(steps=5, directory=folder, checkpoint_every=2)
                    self.assertEqual(len(list(folder.glob("*.json"))), 3)
                    self.assertEqual(result.examples, 13)
                    doc = campaign.load(result.checkpoint, result.sha256)
                    self.assertEqual(doc["cursor"], {"epoch": 1, "offset": 6})
                    resumed = make(opt, task).restore(result.checkpoint, result.sha256)
                    rest = resumed.run(steps=8)
                    self.assertEqual((rest.start_step, rest.end_step, rest.examples), (5,13,18))
                    self.assertEqual(resumed.snapshot(), full.snapshot())

    def test_loader_coverage_and_ownership(self):
        x = np.arange(7).reshape(-1,1)
        data = ArrayLoader(x, x[:,0], task="classification", seed=2, batch_size=3, max_bytes=216)
        x[:] = 0
        self.assertEqual(data.required_bytes, 216)
        for epoch in (0,1,8,0):
            values = []
            for step in range(epoch*3, epoch*3+3):
                a,b = data.batch(step)
                np.testing.assert_array_equal(a[:,0],b)
                values.extend(b.tolist())
                a[:] = 999
            self.assertEqual(sorted(values), list(range(7)))
            if epoch == 0:
                original = getattr(self, "original", values)
                self.original = values
                self.assertEqual(values, original)

    def test_limits(self):
        with self.assertRaisesRegex(ValueError, "budget"):
            ArrayLoader([[1]], [0], task="classification", seed=1, batch_size=1, max_bytes=39)
        engine = make()
        for kwargs in (dict(steps=True), dict(steps=0), dict(steps=1, seconds=-1),
                       dict(steps=1, checkpoint_every=1)):
            with self.assertRaises(ValueError):
                engine.run(**kwargs)
        self.assertEqual(engine.optimizer.steps, 0)
        with patch("tools.a7_code_learning.tensor_training.time.monotonic", side_effect=[0., .5, 2.]):
            result = engine.run(steps=20, seconds=1, directory=self.root)
        self.assertEqual(result.end_step, 2)
        self.assertEqual(campaign.load(result.checkpoint, result.sha256), engine.snapshot())

    def test_reject_changed_contract_and_tampering(self):
        path = self.root/"checkpoint"
        trainer = make()
        trainer.run(steps=2)
        pin = trainer.save(path)
        with self.assertRaises(FileExistsError):
            trainer.save(path)
        for other in (make(shift=.01), make(activation=ReLU), make(seed=3),
                      make(opt=SGD), make(batch=2), make(lr=.1)):
            before = other.snapshot()
            with self.assertRaises(ValueError):
                other.restore(path, pin)
            self.assertEqual(other.snapshot(), before)
        for wrong in (None, "", "f"*64):
            with self.assertRaises(ValueError):
                trainer.restore(path, wrong)
        path.write_bytes(path.read_bytes().replace(b'"step":2', b'"step":3'))
        with self.assertRaises(ValueError):
            trainer.restore(path, pin)

    def test_semantically_invalid_checkpoint(self):
        trainer = make()
        trainer.run(steps=2)
        before = trainer.snapshot()
        for i in range(3):
            doc = trainer.snapshot()
            if i == 0:
                doc["cursor"]["offset"] = 0
            elif i == 1:
                doc["optimizer"]["step"] += 1
            else:
                doc["optimizer"]["slots"]["2.bias"]["second"][0] = -2
            path = self.root/str(i)
            pin = campaign.save(path, doc)
            with self.assertRaises(ValueError):
                trainer.restore(path, pin)
            self.assertEqual(before, trainer.snapshot())

    def test_ownership_and_failed_update(self):
        a, b = make(), make()
        with self.assertRaises(ValueError):
            Trainer(a.model, b.optimizer, a.loader)
        invalid = ArrayLoader([[1.,2.]], [5], task="classification", seed=1,
                              batch_size=1, max_bytes=100)
        trainer = Trainer(a.model, a.optimizer, invalid)
        before = trainer.snapshot()
        with self.assertRaises(ValueError):
            trainer.run(steps=1, directory=self.root)
        self.assertEqual(before, trainer.snapshot())
        self.assertFalse(list(self.root.iterdir()))

    def test_interrupt_after_durable_receipt(self):
        receipts = []

        def stop(path, pin):
            receipts.append((path, pin))
            raise InterruptedError

        with self.assertRaises(InterruptedError):
            make().run(steps=10, directory=self.root, checkpoint_every=4, on_checkpoint=stop)
        self.assertEqual(len(receipts), 1)
        resumed = make().restore(*receipts[0])
        resumed.run(steps=6)
        baseline = make()
        baseline.run(steps=10)
        self.assertEqual(resumed.snapshot(), baseline.snapshot())
