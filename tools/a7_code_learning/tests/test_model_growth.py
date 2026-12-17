"""Growth with real A7 checkpoint serialization and tiny synthetic updates."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from tools.a7_code_learning import campaign, curriculum, dataset_forge, forge_lm_training as lm
from tools.a7_code_learning import instruction_training as it
from tools.a7_code_learning.forge_lm_inference import load_model, InferenceLimits
from tools.a7_code_learning.model_growth import grow
from tools.a7_code_learning.transformer import TransformerConfig
from .test_curriculum import APPROVED
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


class GrowthTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cfg = TransformerConfig(context=16,width=8,heads=2,hidden=16,layers=1)
        self.opts = dict(seed=42,lr=.003)

    def source(self,trainer):
        result = trainer.run(steps=2,directory=self.root/"start",checkpoint_every=2)
        return Path(result["checkpoint"]),result["sha256"]

    def instruction(self):
        path = self.root/"curriculum"
        receipt = curriculum.export(path,1,APPROVED)
        idx = it.InstructionIndex([(path,receipt["sha256"])],subjects=["portugues"],
                                  context=16,batch_size=2,seed=42)
        self.addCleanup(idx.close)
        return it.InstructionTrainer(idx,self.cfg,**self.opts)

    def test_instruction_retention_and_new_gradients(self):
        trainer = self.instruction()
        path,pin = self.source(trainer)
        out = self.root/"larger.json"
        result = grow(path,pin,out,layers=2,hidden=32)
        self.assertLess(result["max_abs_logit_difference"],1e-10)
        self.assertEqual(campaign.load(path,pin),trainer.snapshot())
        cfg = replace(self.cfg,layers=2,hidden=32)
        grown = it.InstructionTrainer.restore(trainer.index,cfg,**self.opts,path=out,pin=result["sha256"])
        self.assertEqual(grown.optimizer.steps,2)
        self.assertEqual(grown.snapshot()["cursor"],trainer.snapshot()["cursor"])
        before,after = trainer.snapshot(),grown.snapshot()
        for name,value in before["model"].items():
            slices = tuple(slice(n) for n in np.shape(value))
            np.testing.assert_array_equal(np.asarray(after["model"][name])[slices],value)
            for key,slot in before["optimizer"]["slots"][name].items():
                migrated = np.array(after["optimizer"]["slots"][name][key])
                np.testing.assert_array_equal(migrated[slices],slot)
                migrated[slices] = 0
                self.assertFalse(migrated.any())
        x,_,lengths,_ = trainer.index.batch(2)
        np.testing.assert_allclose(trainer.model.next_logits(x,lengths=lengths),
                                   grown.model.next_logits(x,lengths=lengths),atol=1e-10)
        grown.run(steps=2,directory=self.root/"continue",checkpoint_every=2)
        self.assertTrue(grown.model.blocks[1].ff.down.weight.value.any())
        self.assertTrue(grown.model.blocks[1].attention.out.weight.value.any())
        self.assertTrue(grown.model.blocks[0].ff.down.weight.value[16:].any())

    def test_forge_resume_and_repeated_growth(self):
        folder = self.root/"lua"
        with patch.object(dataset_forge,"_check",side_effect=simulated_check):
            receipt = dataset_forge.export(folder,None,1,REV,APPROVAL,profile="lua")
        db,pins = lm.load_batches([(folder,receipt["sha256"])])
        self.addCleanup(db.db.close)
        idx = lm.SequenceIndex(db,pins,languages=["lua"],context=16,batch_size=2,seed=42)
        self.addCleanup(idx.close)
        path,pin = self.source(lm.LanguageTrainer(idx,self.cfg,**self.opts))
        first = grow(path,pin,self.root/"one",hidden=25)
        second = grow(first["checkpoint"],first["sha256"],self.root/"two",layers=3)
        cfg = replace(self.cfg,layers=3,hidden=25)
        trainer = lm.LanguageTrainer(idx,cfg,**self.opts).restore(second["checkpoint"],second["sha256"])
        self.assertEqual(second["new_parameters"],cfg.parameter_count)
        result = trainer.run(steps=1,directory=self.root/"resume",checkpoint_every=1)
        self.assertEqual(load_model(result["checkpoint"],result["sha256"]).step,3)

    def test_rejects_unsafe_changes_and_bad_state(self):
        path,pin = self.source(self.instruction())
        out = self.root/"bad"
        for args in ({},{"hidden":15,"layers":2},{"layers":10000},
                     {"layers":2,"limits":InferenceLimits(max_parameters=self.cfg.parameter_count)}):
            with self.assertRaises(ValueError):
                grow(path,pin,out,**args)
        with self.assertRaises(ValueError):
            grow(path,"0"*64,out,layers=2)
        with self.assertRaises(ValueError):
            grow(path,pin,path,layers=2)
        doc = campaign.load(path,pin)
        doc["optimizer"]["slots"]["head.bias"]["second"][0] = -1
        bad = self.root/"broken"
        with self.assertRaises(ValueError):
            grow(bad,campaign.save(bad,doc),out,layers=2)
        self.assertFalse(out.exists())
