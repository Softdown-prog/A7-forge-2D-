"""Deterministic original curriculum, exact answers and assistant-only loss."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from tools.a7_code_learning import campaign, corpus, curriculum as c, tokenizer as tok
from tools.a7_code_learning import instruction_data as data
from tools.a7_code_learning.tensor_sequence import sequence_cross_entropy
from tools.a7_code_learning.transformer import CausalLanguageModel, TransformerConfig

PENDING=dict(license="CC0-1.0",reviewer="fixture",approved=False,privacy_approved=False)
APPROVED=dict(PENDING,approved=True,privacy_approved=True)


class CurriculumTests(unittest.TestCase):
    def test_capacity_and_splits(self):
        counts=Counter()
        ids=set()
        prompts=set()
        families={}
        for row in c.records(445,PENDING):
            c.validate(row)
            counts[row["subject"],row["split"]]+=1
            self.assertNotIn(row["id"],ids)
            ids.add(row["id"])
            self.assertEqual(families.setdefault(row["family"],row["split"]),row["split"])
            for msg in row["messages"][::2]:
                self.assertNotIn(msg["text"],prompts)
                prompts.add(msg["text"])
        self.assertEqual(len(ids),10019)
        self.assertEqual(set(counts),{(s,t) for s in c.SUBJECTS for t in corpus.SPLITS})
        self.assertEqual(sum(n for (s,_),n in counts.items() if s in
                         ("matematica","geometria","trigonometria")),9990)

    def test_exact_oracles(self):
        for i in (1,11,555,1000):
            a,b=i+3,2*i+7
            self.assertTrue(c.math_turn("sum",i)[1].endswith(f"= {a+b}."))
            self.assertTrue(c.math_turn("product",i)[1].endswith(f"= {a*b}."))
            self.assertTrue(c.math_turn("difference",i)[1].endswith(f"= {b-a}."))
            self.assertTrue(c.math_turn("quotient",i)[1].endswith(f"é {b}."))
            f=Fraction(1,a)+Fraction(1,b)
            self.assertTrue(c.math_turn("fraction",i)[1].endswith(f"= {f}."))
            self.assertTrue(c.math_turn("percent",i)[1].endswith(f": {a*(5+i%91)}."))
            self.assertTrue(c.math_turn("rectangle-area",i)[1].endswith(f"= {a*b} cm²."))
            self.assertTrue(c.math_turn("square-perimeter",i)[1].endswith(f"= {4*a} m."))
            self.assertTrue(c.math_turn("triangle-area",i)[1].endswith(f"= {a*b} cm²."))
            self.assertTrue(c.math_turn("rectangle-perimeter",i)[1].endswith(f"= {2*(a+b)} m."))
            self.assertTrue(c.math_turn("box-volume",i)[1].endswith(f"= {3*a*b} cm³."))
            self.assertTrue(c.math_turn("circle-area",i)[1].endswith(f"= {a*a}π cm²."))
            for j,family in enumerate(("sine","cosine","tangent","hypotenuse","missing-leg","scaled-sine")):
                m=i+2+3000*j
                o,d,h=2*m,m*m-1,m*m+1
                self.assertEqual(o*o+d*d,h*h)
                expected=(str(Fraction(o,h)),str(Fraction(d,h)),str(Fraction(o,d)),
                          str(h),str(d),str(2*o))[j]
                self.assertTrue(c.math_turn(family,i)[1].endswith(f"= {expected}."))

    def test_hash_and_answer_tampering(self):
        row=next(c.records(1,PENDING))
        row["messages"][1]["text"]="Resposta incorreta."
        from tools.a7_execution_environment.workspace import canonical,digest
        row["sha256"]=digest(canonical({k:v for k,v in row.items() if k!="sha256"}))
        with self.assertRaises(ValueError):
            c.validate(row)

    def test_export_gate_and_tamper(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            p=root/"pending"
            m=c.export(p,2,PENDING)
            with self.assertRaisesRegex(ValueError,"human review"):
                list(c.verified_rows(p,m["sha256"]))
            self.assertEqual(len(list(c.verified_rows(p,m["sha256"],require_approved=False))),101)
            q=root/"approved"
            a=c.export(q,2,APPROVED)
            self.assertEqual(len(list(c.verified_rows(q,a["sha256"]))),101)
            with self.assertRaises(ValueError):
                list(c.verified_rows(q,"0"*64))
            stream=q/"samples.jsonl"
            stream.write_bytes(stream.read_bytes()+b"{}\n")
            with self.assertRaises(ValueError):
                next(c.verified_rows(q,a["sha256"]))

    def test_bad_manifest_and_review(self):
        with TemporaryDirectory() as tmp:
            root=Path(tmp)
            m=c.export(root/"batch",1,APPROVED)
            doc=m["manifest"]
            doc["counts"]["train"]["git"]+=1
            path=root/"batch"/"manifest.json"
            path.unlink()
            pin=campaign.save(path,doc)
            with self.assertRaises(ValueError):
                next(c.verified_rows(root/"batch",pin))
            with self.assertRaises(ValueError):
                c.export(root/"bad",1,dict(PENDING,approved=True))
            with self.assertRaises(ValueError):
                c.export(root/"too-many",1001,PENDING)


class InstructionTests(unittest.TestCase):
    def test_multi_turn_supervision_exact_once(self):
        row=next(r for r in c.records(1,PENDING) if r["family"]=="pt-dialogo")
        expected=[]
        for message in row["messages"][1::2]:
            expected+=tok.encode(" "+message["text"],boundaries=False)+[tok.EOS]
        for context in (2,7,32,128):
            output=[]
            for x,y,mask in data.response_windows(row,context=context):
                self.assertLessEqual(len(x),context)
                self.assertEqual(x[1:],y[:-1])
                self.assertEqual(len(y),len(mask))
                output.extend(t for t,m in zip(y,mask) if m)
            self.assertEqual(output,expected)

    def test_utf8_context_diagnostics_do_not_change_windows(self):
        row=next(r for r in c.records(1,PENDING) if r["family"]=="pt-dialogo")
        sample="Ação: maçã, põe, café."
        self.assertEqual(tok.decode(tok.encode(sample),skip_special=True),sample)
        self.assertEqual(len(tok.encode(sample,boundaries=False)),len(sample.encode("utf-8")))
        self.assertGreater(len(tok.encode(sample,boundaries=False)),len(sample))
        self.assertIn("\nA7:",data.instruction_prompt(sample))
        self.assertNotIn("\\nA7:",data.instruction_prompt(sample))
        for ctx in (8,256):
            with self.subTest(context=ctx):
                counts={}
                windows=list(data.response_windows(row,context=ctx,context_counts=counts))
                self.assertEqual(windows,list(data.response_windows(row,context=ctx)))
                self.assertEqual(counts["windows"],len(windows))
                self.assertEqual(bool(counts["user_text_clipped_windows"]),ctx==8)
                self.assertEqual(bool(counts["user_text_clipped_bytes"]),ctx==8)

    def test_masked_loss_and_update(self):
        row=next(c.records(1,PENDING))
        examples=list(data.response_windows(row,context=32))
        x,y,l,mask=data.padded_instruction_batch(examples[:2],context=32,max_examples=2)
        model=CausalLanguageModel(TransformerConfig(context=32,width=4,heads=2,hidden=8,layers=1),seed=1)
        loss=data.response_loss(model,x,y,l,mask)
        logits=model(x,lengths=l,training=False)
        expected=sequence_cross_entropy(logits,np.where(mask,y,0),ignore_index=0)
        self.assertAlmostEqual(float(loss.data),float(expected.data))
        loss.backward()
        self.assertTrue(all(p.grad is not None for p in model.named_parameters().values()))
        from tools.a7_code_learning.tensor_optimizers import Adam
        Adam(model.named_parameters(),lr=.001).step()
        with self.assertRaises(ValueError):
            data.response_loss(model,x,y,l,np.zeros_like(mask))
        bad=mask.copy()
        bad[0,-1]=True
        if l[0]<x.shape[1]:
            with self.assertRaises(ValueError):
                data.response_loss(model,x,y,l,bad)
