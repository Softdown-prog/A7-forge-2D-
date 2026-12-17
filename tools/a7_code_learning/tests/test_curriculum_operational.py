"""Curriculum export, approval, held-out separation and index compatibility."""
from collections import Counter
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from .. import corpus, curriculum as c, operational_eval
from ..instruction_training import InstructionIndex

REVIEW = dict(reviewer="test-fixture",license="CC0-1.0",approved=True,privacy_approved=True)


class OperationalCurriculum(unittest.TestCase):
    def test_export_and_verify_all_profiles(self):
        subjects = {"web-navigation":{"navegacao-web"},"cryptography":{"criptografia"},
                    "operational":{"navegacao-web","criptografia"}}
        with tempfile.TemporaryDirectory() as tmp:
            for profile, expected in subjects.items():
                path=Path(tmp)/profile
                result=c.export(path,1,REVIEW,profile=profile)
                rows=list(c.verified_rows(path,result["sha256"]))
                self.assertEqual({r["subject"] for r in rows},expected)
                self.assertFalse(result["manifest"]["training_started"])
                self.assertFalse(result["manifest"]["promoted"])
                self.assertEqual(len({r["family"] for r in rows}),len(rows))
                groups=Counter((r["subject"],r["split"]) for r in rows)
                self.assertTrue(all(groups[subject,split]>=3
                                    for subject in expected for split in corpus.SPLITS))
                self.assertEqual(set(c.profile_subjects(profile)),expected)
            self.assertFalse(set(c.profile_subjects("complete")) & subjects["operational"])
            self.assertTrue(subjects["operational"] <= set(c.supported_subjects()))

    def test_tamper_review_and_no_fake_variants(self):
        pending=dict(REVIEW,approved=False,privacy_approved=False)
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)/"curriculum"
            with self.assertRaisesRegex(ValueError,"--variants 1"):
                c.export(d,2,pending,profile="operational")
            self.assertFalse(d.exists())
            receipt=c.export(d,1,pending,profile="operational")
            with self.assertRaisesRegex(ValueError,"human review"):
                list(c.verified_rows(d,receipt["sha256"]))
            p=d/"samples.jsonl"
            original=p.read_bytes()
            row=json.loads(original.splitlines()[0])
            row["messages"][1]["text"]="Resposta adulterada."
            p.write_bytes(json.dumps(row).encode()+b"\n"+b"\n".join(original.splitlines()[1:]))
            with self.assertRaisesRegex(ValueError,"altered"):
                list(c.verified_rows(d,receipt["sha256"],require_approved=False))

    def test_real_instruction_index_from_both_subjects(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)/"curriculum"
            report=c.export(d,1,REVIEW,profile="operational")
            index=InstructionIndex([(d,report["sha256"])],context=64,batch_size=2,seed=42)
            try:
                self.assertEqual(index.subjects,["criptografia","navegacao-web"])
                self.assertTrue(all(count["tokens"]>0 for split in index.counts.values()
                                    for count in split.values()))
            finally:
                index.close()

    def test_canaries_do_not_score_lost_context_or_execute_text(self):
        with patch.object(operational_eval,"complete") as completion:
            result=operational_eval.evaluate(SimpleNamespace(config=SimpleNamespace(context=64)))
            completion.assert_not_called()
        self.assertTrue(all(m["total"]==m["insufficient_context"] for m in result["totals"].values()))
        responses=[SimpleNamespace(text=answer,stop_reason="eos") for *_,answer in operational_eval.CASES]
        with patch.object(operational_eval,"complete",side_effect=responses) as completion:
            result=operational_eval.evaluate(SimpleNamespace(config=SimpleNamespace(context=512)))
            self.assertEqual(completion.call_count,len(responses))
            self.assertTrue(all(x.kwargs["context_policy"]=="stop" for x in completion.call_args_list))
        self.assertTrue(all(m["correct"]==m["total"] for m in result["totals"].values()))
        self.assertFalse(result["training_started"])
        self.assertFalse(result["promoted"])


if __name__=="__main__":
    unittest.main()
