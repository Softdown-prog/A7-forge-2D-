"""Deterministic synthetic decoding and a real tiny phase-8 checkpoint."""
import codecs
import contextlib
import io
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import numpy as np

from tools.a7_code_learning import campaign, tokenizer as tok, dataset_forge as forge
from tools.a7_code_learning import forge_lm_training as train, forge_lm_inference as inf
from tools.a7_code_learning.transformer import TransformerConfig
from .test_dataset_forge import APPROVAL, REV
from .test_forge_training import simulated_check


class Stub:
    def __init__(self,sequence,context=32):
        self.config=SimpleNamespace(context=context)
        self.sequence=iter(sequence)
        self.calls=[]
    def next_logits(self,ids):
        self.calls.append(list(ids[0]))
        preferred=next(self.sequence,tok.EOS)
        scores=np.full((1,tok.VOCAB_SIZE),-100.)
        scores[0,preferred]=100.
        return scores


class SamplingTests(unittest.TestCase):
    def test_top_k_nucleus_and_ties(self):
        a=np.full(tok.VOCAB_SIZE,-20.)
        a[3:6]=[3.,2.,2.]
        a[tok.PAD]=a[tok.BOS]=100.
        mask=np.ones(tok.VOCAB_SIZE,dtype=bool)
        p=inf.distribution(a,mask,inf.Sampling(1,2,1))
        self.assertEqual(np.flatnonzero(p).tolist(),[3,4])
        np.testing.assert_allclose(p[3:5],np.exp([1.,0.])/(np.e+1))
        q=inf.distribution(a,mask,inf.Sampling(1,3,.55))
        self.assertEqual(np.flatnonzero(q).tolist(),[3])
        greedy=inf.distribution(a,mask,inf.Sampling(0,0,1))
        self.assertEqual(greedy.argmax(),3)
        self.assertEqual(greedy.sum(),1.)
        self.assertEqual(np.flatnonzero(inf.distribution(a,mask,inf.Sampling(1,0,1))).size,257)

    def test_extremes_and_validation(self):
        a=np.full(tok.VOCAB_SIZE,-1e308)
        a[8]=1e308
        mask=np.ones(tok.VOCAB_SIZE,dtype=bool)
        p=inf.distribution(a,mask,inf.Sampling(1e-300,0,1))
        self.assertEqual(p[8],1.)
        for args in ((-1,0,1),(1,-1,1),(1,0,0),(float("nan"),0,1)):
            with self.assertRaises(ValueError):
                inf.Sampling(*args)
        with self.assertRaises(ValueError):
            inf.distribution(a,np.zeros_like(mask),inf.Sampling())
        with self.assertRaises(ValueError):
            inf.distribution(a[:-1],mask,inf.Sampling())

    def test_utf8_masks_boundary_and_illegal(self):
        d=codecs.getincrementaldecoder("utf-8")("strict")
        m=inf.utf8_allowed(d.getstate(),1)
        self.assertTrue(m[tok.EOS])
        self.assertTrue(m[ord("a")+3])
        self.assertFalse(m[0xC3+3])
        self.assertFalse(m[tok.BOS])
        self.assertFalse(m[tok.PAD])
        m=inf.utf8_allowed(d.getstate(),4)
        self.assertTrue(m[0xF0+3])
        self.assertFalse(m[0x80+3])
        self.assertFalse(m[0xC0+3])
        self.assertFalse(m[0xF5+3])
        for prefix,illegal,legal in [(b"\xe0",0x80,0xA0),(b"\xed",0xA0,0x9F),
                                     (b"\xf0",0x80,0x90),(b"\xf4",0x90,0x8F)]:
            d.reset()
            d.decode(prefix)
            m=inf.utf8_allowed(d.getstate(),3)
            self.assertFalse(m[tok.EOS])
            self.assertFalse(m[illegal+3])
            self.assertTrue(m[legal+3])

    def test_portuguese_and_emoji_generation(self):
        answer="Olá, ação! 🐍"
        ids=tok.encode(answer,boundaries=False)
        stub=Stub([*ids,tok.EOS],context=8)
        r=inf.complete(stub,"Pergunta:",sampling=inf.Sampling(0),max_new_tokens=len(ids)+1)
        self.assertEqual(r.text,answer)
        self.assertEqual(r.token_ids,tuple(ids))
        self.assertEqual(r.stop_reason,"eos")
        self.assertEqual(r.sampled_tokens,len(ids)+1)
        self.assertTrue(r.dropped_context_tokens>0)
        self.assertTrue(all(len(call)<=8 for call in stub.calls))
        self.assertNotIn(tok.EOS,stub.calls[0])

    def test_context_stop_and_invalid_utf8_preference(self):
        # Invalid lead at last step is masked; legal tie falls back to EOS.
        stub=Stub([0xF0+3],context=3)
        r=inf.complete(stub,"ab",sampling=inf.Sampling(0),max_new_tokens=9,context_policy="stop")
        self.assertEqual(r.text,"")
        self.assertEqual(r.stop_reason,"eos")
        stub=Stub([ord("x")+3],context=3)
        r=inf.complete(stub,"ab",sampling=inf.Sampling(0),max_new_tokens=9,context_policy="stop")
        self.assertEqual(r.text,"x")
        self.assertEqual(r.stop_reason,"context_limit")
        with self.assertRaises(ValueError):
            inf.complete(stub,"abc",context_policy="stop")
        with self.assertRaises(ValueError):
            inf.complete(stub,"",max_new_tokens=4097)

    def test_seed_and_no_malformed_suffix(self):
        class Flat:
            config=SimpleNamespace(context=8)
            def next_logits(self,ids):
                return np.zeros((1,tok.VOCAB_SIZE))
        s=inf.Sampling(.7,0,1,seed=99)
        a=inf.complete(Flat(),"olá",sampling=s,max_new_tokens=100)
        b=inf.complete(Flat(),"olá",sampling=s,max_new_tokens=100)
        self.assertEqual(a,b)
        self.assertEqual(tok.decode(a.token_ids),a.text)
        self.assertLessEqual(a.sampled_tokens,100)

    def test_chat_history_and_reset(self):
        ids=tok.encode("sim",boundaries=False)
        stub=Stub([*ids,tok.EOS,*ids,tok.EOS,*ids,tok.EOS],context=200)
        chat=inf.Conversation(stub,max_turns=2,max_history_bytes=100)
        chat.ask("Oi",sampling=inf.Sampling(0))
        chat.ask("Tudo bem?",sampling=inf.Sampling(0))
        prompt=tok.decode(stub.calls[4],skip_special=True)
        self.assertIn("Usuário: Oi\nA7:sim",prompt)
        chat.reset()
        chat.ask("Novo",sampling=inf.Sampling(0))
        prompt=tok.decode(stub.calls[8],skip_special=True)
        self.assertNotIn("Tudo bem?",prompt)
        with self.assertRaises(ValueError):
            chat.ask("x"*101)


class CheckpointTests(unittest.TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        with patch.object(forge,"_check",side_effect=simulated_check):
            receipt=forge.export(self.root/"batch",None,1,REV,APPROVAL,profile="lua")
        db,pins=train.load_batches([(self.root/"batch",receipt["sha256"])])
        try:
            index=train.SequenceIndex(db,pins,languages=["lua"],context=8,batch_size=2,seed=5)
        finally:
            db.db.close()
        self.addCleanup(index.close)
        self.trainer=train.LanguageTrainer(index,TransformerConfig(context=8,width=4,heads=2,
                                              hidden=8,layers=1),seed=4,lr=.001)
        r=self.trainer.run(steps=1,directory=self.root/"run",checkpoint_every=1)
        self.path=Path(r["checkpoint"])
        self.pin=r["sha256"]

    def test_load_without_optimizer_or_dataset_and_logits(self):
        with patch.object(train,"Adam",side_effect=AssertionError("optimizer constructed")), \
             patch.object(train,"load_batches",side_effect=AssertionError("dataset opened")):
            loaded=inf.load_model(self.path,self.pin)
        self.assertEqual(loaded.step,1)
        ids=[[tok.BOS,ord("x")+3]]
        np.testing.assert_array_equal(loaded.model.next_logits(ids),self.trainer.model.next_logits(ids))
        self.assertFalse(loaded.model(ids,training=False).requires_grad)

    def test_reject_wrong_pin_architecture_budget_or_zero_steps(self):
        with self.assertRaises(ValueError):
            inf.load_model(self.path,"f"*64)
        with self.assertRaises(ValueError):
            inf.load_model(self.path,self.pin,limits=inf.InferenceLimits(max_parameters=1))
        oversized=self.root/"large"
        oversized.write_bytes(b" "*((1<<20)+1))
        with self.assertRaisesRegex(ValueError,"file budget"):
            inf.load_model(oversized,self.pin,limits=inf.InferenceLimits(max_checkpoint_mib=1))
        for name,mutate in [
            ("tokenizer",lambda d:d["architecture"].update(tokenizer="wrong")),
            ("step",lambda d:d.update(step=0)),
            ("shape",lambda d:d["model"].update({"head.bias":[1.]}))]:
            doc=campaign.load(self.path,self.pin)
            mutate(doc)
            path=self.root/(name+".json")
            pin=campaign.save(path,doc)
            with self.assertRaises(ValueError):
                inf.load_model(path,pin)

    def test_cli_completion(self):
        args=["forge_lm_inference","--checkpoint",str(self.path),"--pin",self.pin,
              "--prompt","Olá","--max-new-tokens","3","--temperature","0"]
        out=io.StringIO()
        with patch("sys.argv",args),contextlib.redirect_stdout(out):
            inf.main()
        report=json.loads(out.getvalue())
        self.assertEqual(report["step"],1)
        self.assertEqual(tok.decode(report["token_ids"]),report["text"])
        self.assertFalse(report["promoted"])
