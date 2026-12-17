"""Independent local parser/runtime checks for the built-in inventory fixtures only."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from .. import corpus, dataset_forge, dataset_project5 as forge, project5_rehearsal as rehearsal
from ..forge_training import load_batches
from ..project_checks import project_command

REV = "c" * 40
IMAGE = "sha256:" + "b" * 64
APPROVAL = dict(reviewer="fixture",license="test-only",license_evidence="original synthetic fixture")


class LocalFixture:
    """Test-only execution of checked-in fixture sources, never caller source."""
    def __init__(self):
        self.calls=0

    def check(self, language, sources, *, project_entry=None, test=None):
        self.calls+=1
        if test is None:
            for path, text in sources.items():
                compile(text,path,"exec")
            rc=0
        else:
            with TemporaryDirectory() as tmp:
                root=Path(tmp)
                for path, text in sources.items():
                    (root/path).write_text(text + ("\n"+test if path==project_entry else ""),encoding="utf-8")
                argv=project_command(language,list(sources),project_entry)
                argv[0]=sys.executable
                result=subprocess.run(argv,cwd=root,capture_output=True,timeout=10)
                rc=result.returncode
        return dict(passed=rc==0,exit_code=rc,reason="completed",removed=True,image=IMAGE)


class InventoryForgeTests(unittest.TestCase):
    def test_real_fixture_export_and_pinned_reingestion(self):
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"batch"
            check=LocalFixture()
            receipt=dataset_forge.export(path,check,2,REV,APPROVAL,profile="project5")
            self.assertEqual(check.calls,24)
            self.assertFalse(receipt["manifest"]["training_started"])
            self.assertFalse(receipt["manifest"]["promoted"])
            db,_=load_batches([(path,receipt["sha256"])])
            try:
                for split in corpus.SPLITS:
                    rows=list(db.rows(split))
                    self.assertEqual(len(rows),4)
                    self.assertEqual(len({r["project_family"] for r in rows}),1)
                    for row in rows:
                        sources=corpus.inputs(row)
                        self.assertEqual(len(sources),5)
                        self.assertEqual(sum(p.endswith(".py") for p,_ in sources),4)
                        self.assertTrue(sources[-1][0].endswith("_requirements.md"))
                        self.assertTrue(all(p.endswith((".py",".md")) for p,_ in sources))
                        self.assertEqual("patch" in row["targets"], row["category"]=="logic")
            finally:
                db.db.close()
            for sample, proof in zip((path/"samples.jsonl").read_bytes().splitlines(),
                                     (path/"evidence.jsonl").read_bytes().splitlines()):
                row,p=(json.loads(x) for x in (sample,proof))
                self.assertTrue(all(p["test"] not in text for _,text in corpus.inputs(row)))

    def test_missing_oracle_outcome_cannot_publish_manifest(self):
        class InfraError(LocalFixture):
            def check(self,*args,**kwargs):
                res=super().check(*args,**kwargs)
                if res["exit_code"]==42: res["exit_code"]=1
                return res
        with TemporaryDirectory() as tmp:
            path=Path(tmp)/"batch"
            with self.assertRaisesRegex(ValueError,"expected oracle"):
                dataset_forge.export(path,InfraError(),1,REV,APPROVAL,profile="project5")
            self.assertFalse((path/"manifest.json").exists())

    def test_checkpoint_resumes_without_retesting_baseline_or_repeating_candidate(self):
        case=next(forge.projects(1))
        before=LocalFixture()
        after=LocalFixture()
        opts=dict(revision=REV,image_id=IMAGE)
        with TemporaryDirectory() as tmp:
            d=Path(tmp)/"run"
            prep=rehearsal.prepare(d,case,before,**opts)
            self.assertEqual(before.calls,2)
            self.assertFalse((d/"result.json").exists())
            with self.assertRaisesRegex(ValueError,"corrupt artifact"):
                rehearsal.resume(d,"0"*64,case,after,**opts)
            self.assertEqual(after.calls,0)
            with self.assertRaisesRegex(ValueError,"does not match"):
                rehearsal.resume(d,prep["checkpoint_pin"],list(forge.projects(1))[1],after,**opts)
            result=rehearsal.resume(d,prep["checkpoint_pin"],case,after,**opts)
            duplicate=rehearsal.resume(d,prep["checkpoint_pin"],case,after,**opts)
            self.assertEqual(after.calls,2)
            self.assertEqual(result["changed_files"],["reserve_rules.py"])
            self.assertFalse(result["model_used"])
            self.assertFalse(result["baseline_replayed"])
            self.assertTrue(duplicate["already_recorded"])

    def test_failed_candidate_is_not_replayed_automatically(self):
        class BrokenVerifier(LocalFixture):
            def check(self,*args,**kwargs):
                result=super().check(*args,**kwargs)
                if kwargs.get("test") is not None:
                    result.update(passed=None,reason="timed_out")
                return result
        project=next(forge.projects(1))
        opts=dict(revision=REV,image_id=IMAGE)
        with TemporaryDirectory() as tmp:
            d=Path(tmp)/"run"
            first=rehearsal.prepare(d,project,LocalFixture(),**opts)
            broken=BrokenVerifier()
            with self.assertRaisesRegex(ValueError,"inconclusive"):
                rehearsal.resume(d,first["checkpoint_pin"],project,broken,**opts)
            self.assertFalse((d/"result.json").exists())
            with self.assertRaisesRegex(ValueError,"already claimed"):
                rehearsal.resume(d,first["checkpoint_pin"],project,broken,**opts)
            self.assertEqual(broken.calls,2)


if __name__=="__main__":
    unittest.main()
