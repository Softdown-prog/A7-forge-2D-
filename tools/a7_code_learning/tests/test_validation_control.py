"""No training. Exercise validation, baseline selection and policy with scripted losses."""
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch, Mock

import numpy as np

from tools.a7_code_learning import campaign, curriculum, dataset_forge, forge_lm_training as lm
from tools.a7_code_learning import instruction_training as it, million_training as mt
from tools.a7_code_learning.learning_health import GradientHealth
from tools.a7_code_learning.tensor_optimizers import Adam
from tools.a7_code_learning.tensor_layers import Parameter
from tools.a7_code_learning.transformer import TransformerConfig
from tools.a7_code_learning.validation_control import ValidationControl
from .test_curriculum import APPROVED
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


def metric(loss, signature="fixed", missing=()):
    families = dict(sha256=signature,missing=list(missing))
    return dict(loss=loss,groups={"python":dict(tokens=20,families=families)})


class Controls(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.cfg = TransformerConfig(context=64,width=8,heads=2,hidden=16,layers=1)

    def test_advanced_coverage_and_repeatability(self):
        path = self.root/"advanced"
        with patch.object(dataset_forge,"_check",side_effect=simulated_check):
            r = dataset_forge.export(path,None,2,REV,APPROVAL,profile="advanced")
        db,pins = lm.load_batches([(path,r["sha256"])])
        self.addCleanup(db.db.close)
        index = lm.SequenceIndex(db,pins,languages=["python","typescript"],context=64,batch_size=2,seed=42)
        self.addCleanup(index.close)
        trainer = lm.LanguageTrainer(index,self.cfg,seed=42,lr=.001)
        with patch.object(Adam,"step",side_effect=AssertionError):
            small = trainer.evaluate("validation",max_batches_per_language=2)
            sample = trainer.evaluate("validation",max_batches_per_language=3)
            self.assertEqual(sample,trainer.evaluate("validation",max_batches_per_language=3))
            full = trainer.evaluate("validation")
        for lang,g in sample["groups"].items():
            self.assertEqual(len(g["families"]["selected"]),5)
            self.assertEqual(g["windows"],6)
            self.assertEqual(g["families"]["missing"],[])
            self.assertEqual(len(small["groups"][lang]["families"]["missing"]),1)
            self.assertEqual(full["groups"][lang]["tokens"],index.counts["validation"][lang]["tokens"])
        self.assertEqual(trainer.optimizer.steps,0)
        with self.assertRaises(ValueError):
            list(index.heldout("train","python",limit=1))

    def test_resume_reduced_rate_without_updates(self):
        path = self.root/"lua"
        with patch.object(dataset_forge,"_check",side_effect=simulated_check):
            r = dataset_forge.export(path,None,1,REV,APPROVAL,profile="lua")
        batches = [(path,r["sha256"])]
        db,pins = lm.load_batches(batches)
        self.addCleanup(db.db.close)
        idx = lm.SequenceIndex(db,pins,languages=["lua"],context=64,batch_size=2,seed=42)
        self.addCleanup(idx.close)
        trainer = lm.LanguageTrainer(idx,self.cfg,seed=42,lr=.001)
        control = ValidationControl(evaluate=Mock(return_value=metric(3.2)))
        control.evaluate(trainer)
        control.record("original","pin",initial=True)
        control.evaluate(trainer)
        # The loader requires a positive cursor. Simulate it without a gradient update.
        trainer.optimizer._steps = 1
        dest = self.root/"snapshot.json"
        restored = mt._restore(dest,trainer.save(dest),batches)
        self.addCleanup(restored.index.close)
        self.assertEqual(restored.lr,.0005)
        self.assertEqual(restored.snapshot(),trainer.snapshot())

    def test_curriculum_mask_and_coverage(self):
        folder = self.root/"curr"
        r = curriculum.export(folder,1,APPROVED)
        idx = it.InstructionIndex([(folder,r["sha256"])],context=64,batch_size=2,seed=42,
                                  subjects=["matematica"])
        self.addCleanup(idx.close)
        trainer = it.InstructionTrainer(idx,self.cfg,seed=42,lr=.001)
        sample = trainer.evaluate("validation",max_batches_per_subject=4)
        self.assertFalse(sample["groups"]["matematica"]["families"]["missing"])
        self.assertEqual(trainer.evaluate("validation")["tokens"],idx.counts["validation"]["matematica"]["tokens"])
        self.assertEqual(trainer.optimizer.steps,0)

    def test_plateau_and_best_even_if_change_below_margin(self):
        trainer = SimpleNamespace(lr=.001,optimizer=Mock())
        control = ValidationControl(evaluate=Mock(side_effect=[metric(x) for x in (3.2,3.,2.9999,4.,5.)]))
        for i in range(5):
            trainer.optimizer.steps=i*50
            control.evaluate(trainer)
            control.record(self.root/f"s{i}.json",str(i),initial=i==0)
        self.assertTrue(control.stopped)
        self.assertEqual(control.best["step"],100)
        self.assertEqual(trainer.lr,.00025)
        self.assertEqual(campaign.load(self.root/"s4.validation.json")["best"],control.best)

    def test_rejects_inconsistent_or_unusable_samples(self):
        t = SimpleNamespace(lr=.001,optimizer=SimpleNamespace(steps=100))
        for bad in (metric(3.0,"other"),metric(float("nan")),metric(2.,missing=["b"])):
            control = ValidationControl(evaluate=Mock(side_effect=[metric(3.2),bad]))
            control.evaluate(t)
            control.record("base","pin",initial=True)
            with self.assertRaises(ValueError):
                control.evaluate(t)

    def test_controller_integration_without_updates(self):
        opt = SimpleNamespace(steps=100,set_lr=Mock())
        index = SimpleNamespace(batch_size=2,close=Mock())
        cfg = mt.target_config(self.cfg,2)
        trainer = SimpleNamespace(model=SimpleNamespace(config=cfg,architecture=lambda:{}),
            index=index,lr=.001,optimizer=opt,evaluate=Mock(side_effect=[metric(x) for x in (3.2,4.,5.,6.)]))
        def scripted(**kwargs):
            control=kwargs["controller"]
            for i in range(10):
                opt.steps+=50
                control.evaluate(trainer)
                file=kwargs["directory"]/f"s{i}.json"
                control.record(file,"pin")
                kwargs["on_checkpoint"](file,"pin")
                if control.stopped:
                    break
            return dict(step=opt.steps)
        trainer.run=scripted
        out=self.root/"out"
        with patch.object(mt,"_restore",return_value=trainer),patch("builtins.print"),\
                patch.object(mt.shutil,"disk_usage",return_value=SimpleNamespace(free=10**11)):
            report=mt.run("original","original-pin",[],out,steps=500,lr=.0001)
        self.assertEqual(report["additional_steps"],150)
        self.assertEqual(campaign.load(out/"best.json")["sha256"],"original-pin")
        self.assertTrue(report["control"]["stopped_early"])
        self.assertFalse(report["promoted"])
        index.close.assert_called_once()

    def test_layer_norms_and_invalid_policy(self):
        health=GradientHealth()
        health.observe_layers({"blocks.0.ff.up.weight":np.array([3.]),
                               "blocks.0.attention.q.weight":np.array([4.]),"head.bias":np.zeros(2)})
        groups=health.report()["layer_norms_after_clipping"]
        self.assertEqual(groups["blocks.0"]["mean"],5.)
        self.assertEqual(groups["head"]["zero_updates"],1)
        opt=Adam({"p":Parameter(np.zeros(2))},lr=.001)
        opt.set_lr(.0001)
        self.assertEqual(opt.state_dict()["config"]["lr"],.0001)
        with self.assertRaises(ValueError):
            opt.set_lr(0.)
        for opts in (dict(factor=1.),dict(patience=1),dict(min_delta=-1)):
            with self.assertRaises(ValueError):
                ValidationControl(evaluate=Mock(),**opts)
