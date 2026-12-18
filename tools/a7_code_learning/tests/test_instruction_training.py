"""Tiny synthetic updates only; no production corpus, compiler, or VPS."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import contextlib
import io
import json
import unittest
from unittest.mock import patch

import numpy as np

from tools.a7_code_learning import campaign, corpus, curriculum, dataset_forge, tokenizer
from tools.a7_code_learning import instruction_data as data, instruction_training as it
from tools.a7_code_learning import forge_lm_training as lm, forge_lm_inference as inference
from tools.a7_code_learning.transformer import TransformerConfig
from .test_curriculum import APPROVED, PENDING
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


class InstructionTrainingTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.cfg=TransformerConfig(context=32,width=4,heads=2,hidden=8,layers=1)
        self.subjects=["portugues","matematica"]

    def generate(self,name,profile="basic",approval=APPROVED):
        path=self.root/name
        return path,curriculum.export(path,1,approval,profile=profile)["sha256"]

    def index(self,batches,**kwargs):
        opts=dict(context=32,batch_size=2,seed=12,subjects=self.subjects,max_index_mib=8)
        opts.update(kwargs)
        index=it.InstructionIndex(batches,**opts)
        self.addCleanup(index.close)
        return index

    def trainer(self,index):
        return it.InstructionTrainer(index,self.cfg,seed=17,lr=.003)

    def test_gate_and_bounds(self):
        pending=self.generate("pending",approval=PENDING)
        with self.assertRaisesRegex(ValueError,"human review"):
            self.index([pending])
        basic=self.generate("basic")
        with self.assertRaisesRegex(ValueError,"repeated batch"):
            self.index([basic,basic])
        overlap=self.generate("complete",profile="complete")
        with self.assertRaisesRegex(ValueError,"overlapping"):
            self.index([basic,overlap])
        for kwargs in (dict(max_windows=1),dict(max_doc_bytes=1),
                       dict(subjects=["algebra"]),dict(context=1),dict(batch_size=100000)):
            with self.assertRaises(ValueError):
                self.index([basic],**kwargs)
        path,pin=basic
        with (path/"samples.jsonl").open("ab") as stream:
            stream.write(b"{}\n")
        with self.assertRaises(ValueError):
            self.index([basic])

    def test_complete_coverage_and_exact_mask(self):
        batch=self.generate("complete",profile="complete")
        idx=self.index([batch],subjects=None)
        self.assertEqual(len(idx.subjects),24)
        expected=Counter()
        for row in curriculum.verified_rows(*batch):
            expected[row["split"],row["subject"]]+=sum(
                len((" "+m["text"]).encode("utf-8"))+1 for m in row["messages"][1::2])
        for split in corpus.SPLITS:
            for subject in idx.subjects:
                self.assertEqual(idx.counts[split][subject]["tokens"],expected[split,subject])
        trainer=self.trainer(idx)
        report=trainer.evaluate("validation",max_batches_per_subject=1)
        self.assertEqual(set(report["groups"]),set(idx.subjects))
        self.assertFalse(report["complete"])
        self.assertEqual(trainer.optimizer.steps,0)
        self.assertEqual(len({idx.position(s)["subject"] for s in range(24)}),24)
        with self.assertRaises(ValueError):
            trainer.evaluate("train")

    def test_disjoint_batches_order_is_stable(self):
        basic=self.generate("basic")
        advanced=self.generate("advanced",profile="advanced")
        a=self.index([basic,advanced],subjects=None)
        b=self.index([advanced,basic],subjects=None)
        self.assertEqual(a.metadata(),b.metadata())
        self.assertEqual(set(a.subjects),set(curriculum.profile_subjects("combined")))
        for x,y in zip(a.batch(3),b.batch(3)):
            np.testing.assert_array_equal(x,y)

    def test_round_robin_and_permutation(self):
        basic=self.generate("basic")
        idx=self.index([basic])
        clone=self.index([basic],subjects=list(reversed(self.subjects)))
        self.assertEqual(idx.metadata(),clone.metadata())
        for j,subject in enumerate(idx.subjects):
            n=idx.counts["train"][subject]["windows"]
            k=(n+idx.batch_size-1)//idx.batch_size
            for epoch in range(2):
                visits=[]
                for i in range(k):
                    step=(epoch*k+i)*len(idx.subjects)+j
                    pos=idx.position(step)
                    self.assertEqual((pos["subject"],pos["epoch"]),(subject,epoch))
                    visits.extend(idx._ordinals(pos))
                    x,y,lengths,mask=idx.batch(step)
                    for a,b in zip((x,y,lengths,mask),clone.batch(step)):
                        np.testing.assert_array_equal(a,b)
                    self.assertTrue(mask.any(axis=1).all())
                    self.assertFalse(np.any(mask & (y==tokenizer.PAD)))
                self.assertEqual(sorted(visits),list(range(n)))

    def test_resume_and_inference(self):
        idx=self.index([self.generate("basic")])
        continuous=self.trainer(idx)
        continuous.run(steps=4,directory=self.root/"full",checkpoint_every=4)
        partial=self.trainer(idx)
        receipt=partial.run(steps=2,directory=self.root/"part",checkpoint_every=1)
        self.assertEqual({v["updates"] for v in receipt["exposure"].values()},{1})
        restore=dict(seed=17,lr=.003,path=receipt["checkpoint"],pin=receipt["sha256"])
        resumed=it.InstructionTrainer.restore(idx,self.cfg,**restore)
        end=resumed.run(steps=2,directory=self.root/"resume",checkpoint_every=2)
        self.assertEqual(continuous.snapshot(),resumed.snapshot())
        loaded=inference.load_model(end["checkpoint"],end["sha256"])
        self.assertEqual(loaded.schema,data.SCHEMA)
        self.assertEqual(loaded.model.state_dict(),resumed.model.state_dict())
        stdout=io.StringIO()
        args=["forge_lm_inference","--checkpoint",end["checkpoint"],"--pin",end["sha256"],
              "--chat","--max-new-tokens","2","--temperature","0"]
        with patch("sys.argv",args),patch("sys.stdin",io.StringIO("Olá\n/exit\n")),\
                contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(io.StringIO()):
            inference.main()
        output=json.loads(stdout.getvalue())
        self.assertEqual(output["checkpoint_schema"],data.SCHEMA)
        self.assertFalse(output["promoted"])
        report=resumed.evaluate("test")
        self.assertTrue(report["complete"])
        self.assertEqual(report["tokens"],sum(v["tokens"] for v in idx.counts["test"].values()))
        self.assertEqual(resumed.optimizer.steps,4)
        for change in (dict(pin="0"*64),dict(lr=.002),dict(seed=18)):
            with self.assertRaises(ValueError):
                it.InstructionTrainer.restore(idx,self.cfg,**(restore|change))
        altered=partial.snapshot()
        altered["cursor"]["offset"]+=1
        path=self.root/"altered.json"
        pin=campaign.save(path,altered)
        with self.assertRaises(ValueError):
            it.InstructionTrainer.restore(idx,self.cfg,**(restore|dict(path=path,pin=pin)))

    def test_transfer_from_forge_weights(self):
        idx=self.index([self.generate("basic")])
        path=self.root/"lua"
        with patch.object(dataset_forge,"_check",side_effect=simulated_check):
            r=dataset_forge.export(path,None,1,REV,APPROVAL,profile="lua")
        db,pins=lm.load_batches([(path,r["sha256"])])
        self.addCleanup(db.db.close)
        base=lm.SequenceIndex(db,pins,languages=["lua"],context=32,batch_size=2,seed=12)
        self.addCleanup(base.close)
        trainer=lm.LanguageTrainer(base,self.cfg,seed=17,lr=.003)
        r=trainer.run(steps=1,directory=self.root/"base",checkpoint_every=1)
        tuned=it.InstructionTrainer.from_pretrained(idx,self.cfg,seed=17,lr=.003,
                                                     path=r["checkpoint"],pin=r["sha256"])
        self.assertEqual(tuned.model.state_dict(),trainer.model.state_dict())
        self.assertEqual(tuned.optimizer.steps,0)
        self.assertEqual(tuned.initialization,dict(kind="forge-pretrained",sha256=r["sha256"],step=1))
        out=tuned.run(steps=1,directory=self.root/"tuned",checkpoint_every=1)
        resumed=it.InstructionTrainer.restore(idx,self.cfg,seed=17,lr=.003,
                                               path=out["checkpoint"],pin=out["sha256"])
        self.assertEqual(tuned.snapshot(),resumed.snapshot())
        with self.assertRaises(ValueError):
            it.InstructionTrainer.from_pretrained(idx,self.cfg,seed=17,lr=.003,
                                                  path=out["checkpoint"],pin=out["sha256"])

    def test_cli_explicit_and_evaluation(self):
        batch,pin=self.generate("basic")
        args=["instruction_training","--batch",str(batch),pin,"--subjects","portugues","matematica",
              "--context","32","--width","4","--heads","2","--hidden","8","--layers","1",
              "--steps","1","--checkpoint-every","1","--eval-batches-per-subject","1",
              "--output",str(self.root/"cli")]
        with patch("sys.argv",args),contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                it.main()
        stdout,stderr=io.StringIO(),io.StringIO()
        with patch("sys.argv",args+["--from-scratch","--reject-truncated-prompts"]),\
                contextlib.redirect_stderr(stderr),self.assertRaises(SystemExit):
            it.main()
        self.assertIn("instruction_user_text_truncated",stderr.getvalue())
        self.assertFalse((self.root/"cli").exists())
        with patch("sys.argv",args+["--from-scratch"]),contextlib.redirect_stdout(stdout),\
                contextlib.redirect_stderr(io.StringIO()):
            it.main()
        result=json.loads(stdout.getvalue())
        self.assertEqual(result["step"],1)
        self.assertFalse(result["promoted"])
        self.assertNotIn("test",result)
        self.assertEqual(result["initialization"],{"kind":"scratch"})
        self.assertIn("context_coverage",result)
        self.assertGreater(sum(x["user_text_clipped_windows"]
                               for x in result["context_coverage"]["train"].values()),0)


if __name__=="__main__":
    unittest.main()
