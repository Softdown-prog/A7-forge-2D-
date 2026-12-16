"""Public diagnostic contract and tiny synthetic integration; no production inference."""
from copy import deepcopy
from contextlib import redirect_stdout
from io import StringIO
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import unittest

from tools.a7_code_learning import campaign, curriculum, dataset_forge, forge_lm_training as lm
from tools.a7_code_learning import instruction_training as it, multidisciplinary_eval as ev
from tools.a7_code_learning.forge_lm_inference import Completion
from tools.a7_code_learning.languages import PROFILES
from tools.a7_code_learning.transformer import TransformerConfig
from .test_curriculum import APPROVED
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


class BenchmarkTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def test_coverage_and_exact_grading(self):
        cases=ev.suite()
        self.assertEqual(len(cases),68)
        answers=iter(cases)
        def reply(model,prompt,**kwargs):
            case=next(answers)
            self.assertIn(case["question"],prompt)
            self.assertTrue(prompt.endswith("\nA7:"))
            self.assertEqual(kwargs["sampling"].temperature,0)
            # All correct except first (truncated despite matching) and second (wrong).
            if case==cases[0]:
                return Completion(case["answer"],(),2,10,1,"max_new_tokens")
            if case==cases[1]:
                return Completion("incorreto",(),2,10,0,"eos")
            return Completion(" "+case["answer"]+" ",(),3,10,0,"eos")
        with patch.object(ev,"complete",side_effect=reply):
            report=ev.evaluate_questions(None)
        self.assertEqual(report["totals"]["curriculum"]["total"],48)
        self.assertEqual(report["totals"]["curriculum"]["correct"],46)
        self.assertEqual(report["totals"]["code_reasoning"]["correct"],20)
        self.assertEqual(report["totals"]["curriculum"]["unfinished"],1)
        self.assertEqual(report["totals"]["curriculum"]["truncated_context"],1)
        self.assertEqual(set(report["groups"]["curriculum"]),set(curriculum.profile_subjects("complete")))
        self.assertEqual(set(report["groups"]["code_reasoning"]),set(PROFILES))
        with self.assertRaises(ValueError):
            ev.evaluate_questions(None,max_new_tokens=257)

    def test_questions_not_identical_to_example_prompts(self):
        prompts={m["text"].strip().casefold() for row in curriculum.records(2,APPROVED,profile="complete")
                 for m in row["messages"][::2]}
        self.assertTrue(all(c["question"].strip().casefold() not in prompts for c in ev.suite()))

    def base(self,profiles):
        batches=[]
        for profile in profiles:
            path=self.root/profile
            with patch.object(dataset_forge,"_check",side_effect=simulated_check):
                r=dataset_forge.export(path,None,1,REV,APPROVAL,profile=profile)
            batches.append((path,r["sha256"]))
        return batches

    def test_full_language_diagnostic(self):
        batches=self.base(("pilot",*dataset_forge.SINGLE))
        db,pins=lm.load_batches(batches,exclude_families=["java-lookup"])
        self.addCleanup(db.db.close)
        idx=lm.SequenceIndex(db,pins,languages=list(PROFILES),context=16,batch_size=2,seed=0)
        self.addCleanup(idx.close)
        model=lm.LanguageTrainer(idx,TransformerConfig(context=16,width=4,heads=2,hidden=8,layers=1),
                                 seed=1,lr=.003).model
        before=model.state_dict()
        report=ev.evaluate_code(model,idx,max_batches_per_language=1)
        self.assertEqual(set(report["groups"]),set(PROFILES))
        self.assertFalse(report["complete"])
        self.assertEqual(model.state_dict(),before)
        with self.assertRaises(ValueError):
            ev.evaluate_code(model,idx,split="train")
        full=ev.evaluate_code(model,idx,split="test",max_batches_per_language=None)
        self.assertTrue(full["complete"])
        self.assertEqual(full["tokens"],sum(v["tokens"] for v in idx.counts["test"].values()))
        self.assertNotEqual(full["index_sha256"],report["index_sha256"])

    def test_real_checkpoint_pair_and_alerts(self):
        batches=self.base(("lua",))
        db,pins=lm.load_batches(batches)
        self.addCleanup(db.db.close)
        cfg=TransformerConfig(context=16,width=4,heads=2,hidden=8,layers=1)
        index=lm.SequenceIndex(db,pins,languages=["lua"],context=16,batch_size=2,seed=0)
        self.addCleanup(index.close)
        trainer=lm.LanguageTrainer(index,cfg,seed=12,lr=.003)
        base=trainer.run(steps=1,directory=self.root/"base",checkpoint_every=1)
        curr=self.root/"curr"
        r=curriculum.export(curr,1,APPROVED)
        idx=it.InstructionIndex([(curr,r["sha256"])],subjects=["portugues"],context=16,
                                batch_size=2,seed=0)
        self.addCleanup(idx.close)
        tuned=it.InstructionTrainer.from_pretrained(idx,cfg,seed=12,lr=.003,
                                                    path=base["checkpoint"],pin=base["sha256"])
        cand=tuned.run(steps=1,directory=self.root/"tuned",checkpoint_every=1)
        opts=dict(baseline=(base["checkpoint"],base["sha256"]),candidate=(cand["checkpoint"],cand["sha256"]),
                  batches=batches,languages=["lua"],max_new_tokens=2,max_batches_per_language=1,
                  max_loss_increase=.01)
        report=ev.run(**opts)
        self.assertTrue(report["comparison"]["recorded_pretraining_source_matches"])
        self.assertTrue(report["same_source_batch_pins"])
        self.assertFalse(report["promoted"])
        self.assertFalse(report["training_started"])
        self.assertEqual(len(report["candidate"]["questions"]["cases"]),68)
        a,b=report["baseline"],deepcopy(report["candidate"])
        b["code"]["groups"]["lua"]["loss"]=a["code"]["groups"]["lua"]["loss"]+.2
        self.assertEqual(ev.compare(a,b,max_loss_increase=.1)["code_alerts"],["lua"])
        b["code"]["index_sha256"]="different"
        with self.assertRaises(ValueError):
            ev.compare(a,b,max_loss_increase=.1)
        # Same checkpoint must not produce a regression.
        same=ev.run(**(opts|dict(candidate=opts["baseline"])))
        self.assertEqual(same["comparison"]["macro_code_loss_delta"],0.)
        self.assertFalse(same["comparison"]["recorded_pretraining_source_matches"])
        self.assertEqual(same["comparison"]["questions_lost"],[])
        self.assertEqual(same["comparison"]["code_alerts"],[])
        p=self.root/"report.json"
        args=["multidisciplinary_eval","--baseline",*opts["baseline"],
              "--candidate",*opts["candidate"],"--batch",str(batches[0][0]),batches[0][1],
              "--languages","lua","--max-new-tokens","2","--max-batches-per-language","1",
              "--max-loss-increase",".01","--output",str(p)]
        with patch("sys.argv",args),redirect_stdout(StringIO()) as out:
            ev.main()
        pin=json.loads(out.getvalue())["sha256"]
        self.assertEqual(campaign.load(p,pin),report)
        with self.assertRaises(ValueError):
            ev.run(**(opts|dict(candidate=(cand["checkpoint"],"0"*64))))


if __name__=="__main__":
    unittest.main()
