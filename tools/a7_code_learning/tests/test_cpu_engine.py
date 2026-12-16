"""Parity on a fixed local fixture, not a test of model accuracy."""
import unittest

import numpy as np

from tools.a7_code_learning.cpu_engine import CpuEngine
from tools.a7_code_learning.network import Network, vector


CONFIG = dict(device="cpu", width=128, hidden=24, seed=42, momentum=.8,
              lr=.12, task="classification")
LABELS = ["invalid", "valid"]


def fixture():
    cases = [
        ("python", "main.py", "def run():\n    return 3\n", "valid"),
        ("python", "main.py", "def run(\n", "invalid"),
        ("python", "score.py", "score = 5", "valid"),
        ("python", "score.py", "score = ", "invalid"),
    ]
    rows = [(vector(lang, [(path, src)], CONFIG["width"]), label)
            for lang, path, src, label in cases]
    return [rows[:2], rows[2:], rows, rows[::-1]]


class CpuEngineTests(unittest.TestCase):
    def test_reproduces_existing_trainer(self):
        reference = Network(CONFIG, LABELS)
        engine = CpuEngine(CONFIG, LABELS)
        batches = fixture()
        losses = [reference.update(batch) for batch in batches]
        result = engine.run(batches, steps=len(batches))
        self.assertEqual((result.start_step, result.end_step), (0, 4))
        self.assertEqual(result.losses, tuple(losses))
        self.assertEqual(engine.model.state(), reference.state())

    def test_no_read_past_budget(self):
        def batches():
            yield fixture()[0]
            self.fail("unbounded read")
        self.assertEqual(CpuEngine(CONFIG, LABELS).run(batches(), steps=1).end_step, 1)

    def test_rejects_bad_batch_before_update(self):
        for batch in ([], [([0.], "valid")], [([0.] * 128, "other")],
                      [([float("nan")] * 128, "valid")]):
            with self.subTest(batch=batch):
                engine = CpuEngine(CONFIG, LABELS)
                state = engine.model.state()
                with self.assertRaises(ValueError):
                    engine.run([batch], steps=1)
                self.assertEqual(engine.model.state(), state)

    def test_rejects_empty_stream_and_cuda(self):
        with self.assertRaisesRegex(ValueError, "not enough"):
            CpuEngine(CONFIG, LABELS).run([], steps=1)
        with self.assertRaisesRegex(ValueError, "device=cpu"):
            CpuEngine(dict(CONFIG, device="cuda"), LABELS)


    def test_autodiff_parity_and_resume(self):
        reference=CpuEngine(CONFIG,LABELS)
        autodiff=CpuEngine(CONFIG,LABELS,gradient_backend="autodiff")
        batches=fixture()
        expected=reference.run(batches,steps=4)
        actual=autodiff.run(batches[:2],steps=2)
        resumed=CpuEngine(CONFIG,LABELS,state=autodiff.model.state(),gradient_backend="autodiff")
        continuation=resumed.run(batches[2:],steps=2)
        np.testing.assert_allclose(actual.losses+continuation.losses,expected.losses,
                                   rtol=1e-12,atol=1e-12)
        self.assertEqual(resumed.model.steps,reference.model.steps)
        for a,b in zip(resumed.model.weights+resumed.model.velocity,
                       reference.model.weights+reference.model.velocity):
            np.testing.assert_allclose(a,b,rtol=1e-12,atol=1e-12)
        full=CpuEngine(CONFIG,LABELS,gradient_backend="autodiff")
        full.run(batches,steps=4)
        self.assertEqual(full.model.state(),resumed.model.state())

    def test_autodiff_rejects_overflow_without_optimizer_update(self):
        engine=CpuEngine(dict(CONFIG,lr=1e308),LABELS,gradient_backend="autodiff")
        # Deliberately finite input weights/velocity, but the next momentum
        # update would overflow. No weight, velocity or step may be committed.
        engine.model.velocity[0].fill(1e308)
        before=engine.model.state()
        with self.assertRaises(FloatingPointError):
            engine.run([fixture()[0]],steps=1)
        self.assertEqual(engine.model.state(),before)

    def test_unknown_backend(self):
        with self.assertRaisesRegex(ValueError,"gradient backend"):
            CpuEngine(CONFIG,LABELS,gradient_backend="unknown")
