"""CPU optimization, pinned evidence, resume and held-out measurements."""
import copy
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import campaign, corpus, dataset_chains, file_localizer as loc
from tools.a7_code_learning.tests.test_dataset_projects import APPROVAL, ProjectFixture
from tools.a7_execution_environment.workspace import canonical, digest


class LocalizerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = TemporaryDirectory()
        cls.addClassCleanup(cls.tmp.cleanup)
        cls.root = Path(cls.tmp.name)
        cls.directory = cls.root/"batch"
        cls.directory.mkdir()
        fixture = ProjectFixture()
        cls.pairs = list(dataset_chains.records(fixture,1,"a"*40,APPROVAL))
        cls.calls = fixture.calls
        db = corpus.Corpus(":memory:")
        licenses = {"CC0-1.0":[APPROVAL["license_evidence"]]}
        try:
            db.ingest((row for row,_ in cls.pairs),licenses)
            raw = b"".join(canonical(row) for row,_ in cls.pairs)
            evidence = b"".join(canonical(proof) for _,proof in cls.pairs)
            (cls.directory/"samples.jsonl").write_bytes(raw)
            (cls.directory/"evidence.jsonl").write_bytes(evidence)
            cls.pin = campaign.save(cls.directory/"manifest.json",dict(schema="A7_CODE_FORGE_BATCH_V1",profile="chains",
                revision="a"*40,variants=1,splits=db.manifest(),samples_sha256=digest(raw),evidence_sha256=digest(evidence),
                licenses=licenses,training_started=False,promoted=False))
        finally:
            db.db.close()

    def test_pinned_batch_and_labels(self):
        self.assertEqual(self.calls,36)
        with loc.batch(self.directory,self.pin) as db:
            for split in corpus.SPLITS:
                items = list(loc._items(db,split))
                self.assertEqual(len(items),4)
                self.assertEqual(sorted(len(truth) for _,_,truth in items),[0,0,2,2])
        with self.assertRaises(ValueError):
            with loc.batch(self.directory,"f"*64):
                pass
        row,proof = next((r,p) for r,p in self.pairs if r["category"]=="multi_logic")
        modified = copy.deepcopy(proof)
        modified["repair"]["edits"][0]["before_sha256"] = "b"*64
        repinned = copy.deepcopy(row)
        repinned["validation"]["evidence"] = digest(canonical(modified))
        with self.assertRaisesRegex(ValueError,"unbound repair"):
            loc.supervision(repinned,modified)
        modified = copy.deepcopy(proof)
        modified["partial_repairs"][0]["observed"]["passed"] = True
        repinned["validation"]["evidence"] = digest(canonical(modified))
        with self.assertRaisesRegex(ValueError,"inconclusive verification"):
            loc.supervision(repinned,modified)

    def test_cpu_training_resume_and_metrics(self):
        full = loc.train(self.directory,self.pin,self.root/"full",4)
        first = loc.train(self.directory,self.pin,self.root/"resumed",2)
        resumed = loc.train(self.directory,self.pin,self.root/"resumed",2,resume=first["path"],resume_pin=first["sha256"])
        a,da = loc.restore(full["path"],full["sha256"])
        b,db = loc.restore(resumed["path"],resumed["sha256"])
        self.assertTrue(full["weights_changed"] and resumed["weights_changed"])
        self.assertEqual(a.xp.__name__,"numpy")
        self.assertEqual(a.steps,8)
        self.assertEqual(a.state(),b.state())
        self.assertEqual(da["history"],db["history"])
        with loc.batch(self.directory,self.pin) as data:
            result = loc.evaluate(a,data,"test",da["threshold"])
            self.assertEqual(result["projects"],4)
            self.assertEqual(result["files"],12)
            self.assertEqual(result["baseline_clean_exact"],2)
            self.assertEqual(result["baseline_dependencies_exact"],2)
            lang,sources,_ = next(loc._items(data,"test"))
            prediction = loc.suggest(a,lang,sources,.55)
            reordered = loc.suggest(a,lang,list(reversed(sources)),.55)
            self.assertEqual({f["path"]:f["decision"] for f in prediction["files"]},
                             {f["path"]:f["decision"] for f in reordered["files"]})
            self.assertFalse(prediction["execution_authorized"])
            self.assertFalse(prediction["publication_authorized"])
            print("LOCALIZER_METRICS",result,flush=True)
        with self.assertRaises(ValueError):
            loc.train(self.directory,self.pin,self.root/"wrong",1,resume=first["path"],resume_pin=first["sha256"],seed=43)

    def test_inputs_exclude_targets(self):
        row,proof = next((r,p) for r,p in self.pairs if r["category"]=="multi_logic" and r["language"]=="python")
        sources = corpus.inputs(row)
        x = list(loc._features(row["language"],sources,128))
        proof = copy.deepcopy(proof)
        proof["test"] = "changed oracle"
        self.assertEqual(x,list(loc._features(row["language"],sources,128)))
        self.assertNotIn(proof["test"],str(sources))
