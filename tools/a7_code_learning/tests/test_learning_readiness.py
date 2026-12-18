"""Bounded synthetic learning and actual ingestion gate regression."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_code_learning import curriculum, dataset_forge, forge_lm_training as lm
from tools.a7_code_learning import learning_probe as probe, training_readiness as ready
from tools.a7_code_learning.transformer import TransformerConfig
from .test_curriculum import APPROVED, PENDING
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


class LearningReadinessTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.cfg=TransformerConfig(context=16,width=4,heads=2,hidden=8,layers=1)

    def test_probe_learns_unseen_nuisance_digits(self):
        result=probe.run(steps=100,rates=(.001,.003,.01),seed=42)
        self.assertEqual(result["selected_test"]["exact"],4)
        self.assertEqual(result["selected_test"]["total"],4)
        for c in result["candidates"]:
            self.assertLess(c["final"]["development"]["loss"],c["initial"]["development"]["loss"])
            self.assertEqual(c["gradient_health"]["updates"],100)
            self.assertEqual(c["gradient_health"]["zero_gradient_updates"],0)
        self.assertFalse(result["production_training_started"])
        with self.assertRaises(ValueError):
            probe.run(steps=501)

    def test_double_probe_isolates_variable_names(self):
        values=list(probe.DOUBLE_SPLITS.values())
        self.assertEqual(len(set().union(*map(set,values))),sum(map(len,values)))
        result=probe.run_double(steps=2)
        self.assertEqual(result["operation"],"double")
        self.assertEqual(result["steps"],2)
        for key,names in probe.DOUBLE_SPLITS.items():
            self.assertEqual(result["final"][key]["total"],2*len(names))
        self.assertFalse(result["production_training_started"])
        self.assertFalse(result["promoted"])

    def check(self,**kwargs):
        opts=dict(stage="forge",batches=[],config=self.cfg,batch_size=2,seed=42,lr=.003,
                  output=self.root/"new",languages=["lua"],min_free_mib=1,max_index_mib=8)
        return ready.check(**(opts|kwargs))

    def test_missing_and_pending_data(self):
        report=self.check()
        self.assertEqual(report["status"],"blocked")
        self.assertIn("dataset",[x["check"] for x in report["blockers"]])
        pending=self.root/"pending"
        r=curriculum.export(pending,1,PENDING)
        report=self.check(stage="instruction",batches=[(pending,r["sha256"])],from_scratch=True,
                          subjects=["portugues"])
        self.assertEqual(report["status"],"blocked")
        self.assertIn("human review",report["blockers"][0]["error"])
        self.assertFalse((self.root/"new").exists())

    def test_valid_forge_and_transfer_no_update(self):
        path=self.root/"lua"
        with patch.object(dataset_forge,"_check",side_effect=simulated_check):
            receipt=dataset_forge.export(path,None,1,REV,APPROVAL,profile="lua")
        batch=(path,receipt["sha256"])
        report=self.check(batches=[batch])
        self.assertEqual(report["status"],"ready_for_bounded_pilot")
        self.assertEqual(report["checks"][-1]["result"]["updates_performed"],0)
        self.assertFalse((self.root/"new").exists())
        bad=self.check(batches=[(path,"0"*64)])
        self.assertEqual(bad["status"],"blocked")
        db,pins=lm.load_batches([batch])
        self.addCleanup(db.db.close)
        idx=lm.SequenceIndex(db,pins,languages=["lua"],context=16,batch_size=2,seed=42,max_index_mib=8)
        self.addCleanup(idx.close)
        trainer=lm.LanguageTrainer(idx,self.cfg,seed=42,lr=.003)
        base=trainer.run(steps=1,directory=self.root/"checkpoint",checkpoint_every=1)
        self.assertEqual(base["gradient_health"]["updates"],1)
        report=trainer.evaluate("validation",max_batches_per_language=1)
        self.assertFalse(report["complete"])
        full=trainer.evaluate("validation")
        self.assertTrue(full["complete"])
        curr=self.root/"curr"
        r=curriculum.export(curr,1,APPROVED)
        opts=dict(stage="instruction",batches=[(curr,r["sha256"])],subjects=["portugues"],
                  initialize_from=(base["checkpoint"],base["sha256"]))
        good=self.check(**opts)
        self.assertEqual(good["status"],"ready_for_bounded_pilot")
        self.assertEqual(good["checks"][-1]["result"]["optimizer_step"],0)
        coverage=next(x["result"]["context_coverage"] for x in good["checks"]
                      if x["check"]=="verified_data_and_index")
        self.assertGreater(coverage["train"]["portugues"]["user_text_clipped_windows"],0)
        bad=self.check(**(opts|dict(initialize_from=(base["checkpoint"],"0"*64))))
        self.assertEqual(bad["status"],"blocked")


if __name__=="__main__":
    unittest.main()
