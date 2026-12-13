"""CPU-only optimization and restoration smoke test, not a quality benchmark."""
import unittest

from tools.a7_code_learning.dataset_forge import programs
from tools.a7_code_learning.network import Network, vector


class CPUBackendTests(unittest.TestCase):
    def test_cpu_weights_and_resume(self):
        config = dict(device="cpu", width=128, hidden=24, seed=42, momentum=.8,
                      lr=.12, task="classification")
        labels = ["invalid", "valid"]
        train, test = [], []
        for program in programs(1):
            path = "sample.py" if program.language == "python" else "sample.ts"
            if program.split == "train":
                for src, label in ((program.clean, "valid"), (program.syntax, "invalid"),
                                   (program.logic, "invalid")):
                    train.append((vector(program.language, [(path, src)], 128), label))
            elif program.split == "test":
                test.append((program.language, [(path, program.clean)]))
        continuous = Network(config, labels)
        self.assertEqual(continuous.xp.__name__, "numpy")
        initial = continuous.state()
        for _ in range(10):
            continuous.update(train)
        resumed = Network(config, labels, continuous.state())
        for _ in range(10):
            continuous.update(train)
            resumed.update(train)
        self.assertEqual(continuous.steps, 20)
        self.assertNotEqual(initial["weights"], continuous.state()["weights"])
        self.assertEqual(continuous.state(), resumed.state())
        for lang, src in test:
            output, confidence = resumed.predict(lang, src)
            self.assertIn(output, labels)
            self.assertTrue(0 <= confidence <= 1)
