"""Protect public runtime module resolution after physical separation."""
from importlib.util import find_spec
from pathlib import Path
import unittest

import a7_runtime


class NeuralLayoutTests(unittest.TestCase):
    def test_canonical_module_paths(self):
        root = Path(a7_runtime.__file__).resolve().parent
        group = root / "neural_core"
        expected = ("native_neural", "neural", "neural_backup", "neural_engine", "neural_exchange", "neural_incremental", "organic_campaign", "part_classifier")
        self.assertTrue(group.is_dir())
        for name in expected:
            with self.subTest(module=name):
                path = group / (name + ".py")
                self.assertTrue(path.is_file())
                self.assertFalse((root / path.name).exists())
                spec = find_spec("a7_runtime." + name)
                self.assertIsNotNone(spec)
                self.assertEqual(Path(spec.origin).resolve(), path.resolve())


if __name__ == "__main__":
    unittest.main()
