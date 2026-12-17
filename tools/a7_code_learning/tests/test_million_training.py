"""Exercise the full size profile on CPU using temporary synthetic data."""
import unittest
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path

import numpy as np

from tools.a7_code_learning import campaign, dataset_forge, forge_lm_training as lm
from tools.a7_code_learning import million_training as mt
from tools.a7_code_learning.transformer import TransformerConfig
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


class MillionTests(unittest.TestCase):
    def test_profile(self):
        cfg = mt.target_config(TransformerConfig(),2)
        self.assertEqual(cfg.parameter_count,2053251)
        self.assertEqual(mt.target_config(cfg,2),cfg)
        with self.assertRaises(ValueError):
            mt.target_config(TransformerConfig(width=48),2)
        with self.assertRaises(ValueError):
            mt.target_config(TransformerConfig(),1000)

    def test_real_size_and_continuation(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            batch = root/"lua"
            with patch.object(dataset_forge,"_check",side_effect=simulated_check):
                receipt = dataset_forge.export(batch,None,1,REV,APPROVAL,profile="lua")
            batches = [(batch,receipt["sha256"])]
            db,pins = lm.load_batches(batches)
            self.addCleanup(db.db.close)
            idx = lm.SequenceIndex(db,pins,languages=["lua"],context=32,batch_size=2,seed=42)
            self.addCleanup(idx.close)
            cfg = TransformerConfig(context=32,width=16,heads=2,hidden=32,layers=2)
            old = lm.LanguageTrainer(idx,cfg,seed=42,lr=.001)
            rec = old.run(steps=2,directory=root/"pilot",checkpoint_every=2)
            source = rec["checkpoint"],rec["sha256"]
            with self.assertRaises(ValueError):
                mt.run(*source,[],root/"wrong")
            self.assertFalse((root/"wrong").exists())
            trainer = mt._restore(*source,batches)
            self.addCleanup(trainer.index.close)
            grown,diff = mt.expand(trainer)
            self.assertLess(diff,1e-9)
            self.assertEqual(grown.optimizer.steps,2)
            self.assertEqual(grown.model.config.parameter_count,2049155)
            self.assertEqual(campaign.load(*source),trainer.snapshot())
            np.testing.assert_array_equal(grown.optimizer._state["head.bias"]["first"],
                                          trainer.optimizer._state["head.bias"]["first"])
            for split in ("validation","test"):
                x,_,lengths = next(idx.heldout(split,"lua"))
                np.testing.assert_allclose(grown.model.next_logits(x,lengths=lengths),
                                           old.model.next_logits(x,lengths=lengths),atol=1e-10)
            x,y,lengths = idx.batch(2)
            grown.model.loss(x,y,lengths=lengths).backward()
            grown.optimizer.step()
            self.assertEqual(grown.optimizer.steps,3)
            self.assertTrue(grown.model.blocks[-1].attention.out.weight.value.any())
            self.assertTrue(grown.model.blocks[0].ff.down.weight.value[32:].any())
