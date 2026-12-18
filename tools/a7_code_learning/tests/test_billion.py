import unittest
from unittest.mock import patch
import numpy as np
from .. import billion as b


class BillionTests(unittest.TestCase):
    def test_profile(self):
        self.assertEqual(b.TARGET.parameter_count, 1_000_012_291)
        b.TARGET.check_batch(1, 64)
        with self.assertRaises(ValueError):
            b.materialize('unused', weight_budget_bytes=4_000_000_000)

    def test_stream_matches_dense(self):
        base = b.CausalLanguageModel(b.TransformerConfig(width=8, hidden=16, layers=1), seed=7)
        cfg = b.TransformerConfig(width=24, hidden=32, layers=3)
        hashes, error = b.verify(base, cfg)
        self.assertLess(error, 1e-10)
        with patch.object(b, 'TARGET', cfg), patch.object(b, 'unpack', return_value=(base, hashes)):
            model = b.materialize('unused', weight_budget_bytes=8*cfg.parameter_count)
            ids = [[1, 42, 99], [1, 33, 32]]
            np.testing.assert_allclose(model.next_logits(ids), base.next_logits(ids), atol=1e-10)
            altered = dict(hashes, **{'head.bias':'invalid'})
            with patch.object(b, 'unpack', return_value=(base, altered)):
                with self.assertRaises(ValueError):
                    b.materialize('unused', weight_budget_bytes=8*cfg.parameter_count)
