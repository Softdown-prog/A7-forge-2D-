"""Synthetic Forge receipts only; no interpreters or production training."""
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import numpy as np

from tools.a7_code_learning import campaign, corpus, dataset_forge as forge, tokenizer
from tools.a7_code_learning import forge_lm_training as lm
from tools.a7_code_learning.languages import PROFILES
from tools.a7_code_learning.transformer import TransformerConfig
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


class ForgeLanguageTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)

    def generate(self, profile):
        path=self.root/profile
        with patch.object(forge,"_check",side_effect=simulated_check):
            receipt=forge.export(path,None,1,REV,APPROVAL,profile=profile)
        return path,receipt["sha256"]

    def index(self, db,pins,languages,**kwargs):
        opts=dict(context=64,batch_size=3,seed=5,max_index_mib=4)
        opts.update(kwargs)
        idx=lm.SequenceIndex(db,pins,languages=languages,**opts)
        self.addCleanup(idx.close)
        return idx

    def trainer(self,index,**kwargs):
        cfg=TransformerConfig(context=index.context,width=4,heads=2,hidden=8,layers=1)
        opts=dict(seed=8,lr=.003)
        opts.update(kwargs)
        return lm.LanguageTrainer(index,cfg,**opts)

    def test_all_languages_clean_only_and_evaluate(self):
        batches=[self.generate(p) for p in ("pilot",*forge.SINGLE)]
        db,pins=lm.load_batches(batches,exclude_families=["java-lookup"])
        self.addCleanup(db.db.close)
        index=self.index(db,pins,list(PROFILES))
        for split in corpus.SPLITS:
            expected=set()
            for row in db.rows(split):
                if row["category"]=="clean":
                    for _,text in corpus.inputs(row):
                        expected.add((row["language"],text))
            self.assertEqual(sum(c["documents"] for c in index.counts[split].values()),len(expected))
            self.assertEqual(sum(c["tokens"] for c in index.counts[split].values()),
                             sum(len(text.encode("utf-8"))+1 for _,text in expected))
            self.assertEqual(set(index.counts[split]),set(PROFILES))
            self.assertTrue(all(c["documents"] for c in index.counts[split].values()))
        trainer=self.trainer(index)
        result=trainer.run(steps=1,directory=self.root/"run",checkpoint_every=1)
        self.assertEqual(result["step"],1)
        report=trainer.evaluate("validation")
        self.assertEqual(report["tokens"],sum(c["tokens"] for c in index.counts["validation"].values()))
        self.assertEqual(set(report["groups"]),set(PROFILES))
        self.assertAlmostEqual(report["perplexity"],np.exp(report["loss"]))
        self.assertEqual(trainer.optimizer.steps,1)

    def test_epoch_permutation_and_window_integrity(self):
        db,pins=lm.load_batches([self.generate("lua")])
        self.addCleanup(db.db.close)
        index=self.index(db,pins,["lua"],context=13,batch_size=4)
        # Every ordinal visited exactly once, even for a non-divisible batch.
        for epoch in range(3):
            a,b=index._permutation(epoch)
            self.assertEqual(len({(a*i+b)%index._n for i in range(index._n)}),index._n)
            n=0
            for step in range(epoch*index._batches,(epoch+1)*index._batches):
                x,y,l=index.batch(step)
                n+=len(x)
                for row in range(len(x)):
                    length=l[row]
                    np.testing.assert_array_equal(x[row,1:length],y[row,:length-1])
                    np.testing.assert_array_equal(x[row,length:],0)
                    np.testing.assert_array_equal(y[row,length:],0)
            self.assertEqual(n,index._n)
        self.assertEqual(index.position(index._batches),{"epoch":1,"offset":0})
        clone=self.index(db,pins,["lua"],context=13,batch_size=4)
        self.assertEqual(clone.metadata(),index.metadata())
        for a,b in zip(clone.batch(4),index.batch(4)):
            np.testing.assert_array_equal(a,b)

    def test_resume_exact_and_reject_changed_contract(self):
        db,pins=lm.load_batches([self.generate("lua")])
        self.addCleanup(db.db.close)
        index=self.index(db,pins,["lua"],context=16,batch_size=3)
        continuous=self.trainer(index)
        continuous.run(steps=5,directory=self.root/"all",checkpoint_every=5)
        partial=self.trainer(index)
        r=partial.run(steps=2,directory=self.root/"first",checkpoint_every=1)
        fresh=self.trainer(index)
        resumed=fresh.restore(r["checkpoint"],r["sha256"])
        self.assertEqual(fresh.optimizer.steps,0)
        resumed.run(steps=3,directory=self.root/"second",checkpoint_every=3)
        self.assertEqual(continuous.snapshot(),resumed.snapshot())
        with self.assertRaises(ValueError):
            fresh.restore(r["checkpoint"],"0"*64)
        with self.assertRaises(ValueError):
            self.trainer(index,lr=.01).restore(r["checkpoint"],r["sha256"])
        changed=self.index(db,pins,["lua"],context=16,batch_size=3,seed=99)
        with self.assertRaises(ValueError):
            self.trainer(changed).restore(r["checkpoint"],r["sha256"])
        doc=campaign.load(r["checkpoint"],r["sha256"])
        doc["cursor"]["offset"]+=1
        pin=campaign.save(self.root/"bad.json",doc)
        with self.assertRaises(ValueError):
            fresh.restore(self.root/"bad.json",pin)
        self.assertEqual(fresh.optimizer.steps,0)

    def test_budgets_and_missing_coverage(self):
        db,pins=lm.load_batches([self.generate("lua")])
        self.addCleanup(db.db.close)
        for options in (dict(max_doc_bytes=1),dict(max_windows=1),dict(context=2**20,batch_size=2)):
            with self.assertRaisesRegex(ValueError,"budget"):
                self.index(db,pins,["lua"],**options)
        with self.assertRaisesRegex(ValueError,"missing clean"):
            self.index(db,pins,["lua","swift"])
        index=self.index(db,pins,["lua"])
        with self.assertRaises(ValueError):
            list(index.heldout("train","lua"))
        with self.assertRaises(ValueError):
            self.trainer(index).evaluate("train")

    def test_cli_receipts_and_explicit_test(self):
        path,pin=self.generate("lua")
        args=["forge_lm_training","--batch",str(path),pin,"--output",str(self.root/"cli"),
              "--languages","lua","--steps","1","--checkpoint-every","1",
              "--context","32","--width","4","--heads","2","--hidden","8","--layers","1"]
        stdout,stderr=io.StringIO(),io.StringIO()
        with patch("sys.argv",args),contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
            lm.main()
        report=json.loads(stdout.getvalue())
        receipt=json.loads(stderr.getvalue())
        self.assertEqual(report["step"],1)
        self.assertNotIn("test",report)
        self.assertFalse(report["promoted"])
        self.assertEqual(receipt["sha256"],report["sha256"])
        self.assertTrue(Path(receipt["checkpoint"]).exists())
        args[args.index("--output")+1]=str(self.root/"resume")
        args += ["--resume",receipt["checkpoint"],receipt["sha256"],"--evaluate-test"]
        stdout,stderr=io.StringIO(),io.StringIO()
        with patch("sys.argv",args),contextlib.redirect_stdout(stdout),contextlib.redirect_stderr(stderr):
            lm.main()
        report=json.loads(stdout.getvalue())
        self.assertEqual(report["step"],2)
        self.assertIn("test",report)
