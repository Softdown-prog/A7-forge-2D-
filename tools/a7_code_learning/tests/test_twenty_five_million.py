from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase, mock

import numpy as np

from .. import twenty_five_million as f


class TwentyFiveMillionTests(TestCase):
    def test_budget(self):
        self.assertEqual(f.TARGET.parameter_count, 24_993_539)
        f.TARGET.check_batch(1, 64)
        with self.assertRaises(ValueError):
            f.expand(f.CausalLanguageModel(f.TransformerConfig(width=12), seed=1))

    def test_round_trip(self):
        base = f.CausalLanguageModel(f.TransformerConfig(width=8, hidden=16, layers=1), seed=3)
        cfg = f.TransformerConfig(width=32, hidden=32, layers=2)
        with TemporaryDirectory() as tmp, mock.patch.object(f, 'TARGET', cfg):
            path = Path(tmp)/'model.npz'
            grown = f.expand(base)
            f.save(grown, path)
            with self.assertRaises(FileExistsError):
                f.save(grown, path)
            restored = f.load(path)
            ids = [[1, 4, 12], [1, 25, 55]]
            np.testing.assert_allclose(restored.next_logits(ids), base.next_logits(ids), atol=1e-10)
            for k, v in restored.named_parameters().items():
                np.testing.assert_array_equal(v.value, grown.named_parameters()[k].value)
