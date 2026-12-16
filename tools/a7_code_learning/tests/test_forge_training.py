"""Integration fixtures use generated templates and simulated receipts, never production data."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_code_learning import campaign, dataset_forge as forge, forge_training as bridge
from tools.a7_code_learning.languages import PROFILES
from tools.a7_code_learning.tests.test_dataset_forge import APPROVAL, REV


def simulated_check(validator, program, source, *, behavior, passed):
    # Test-only fixture; never run source or represent actual compiler evidence.
    return dict(passed=passed, diagnostic=forge.SYNTAX[program.language] if not passed else None,
                image="simulated-test-only", reason="completed", removed=True)


class ForgeTrainingTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def generate(self, profile, name=None):
        path = self.root/(name or profile)
        with patch.object(forge,"_check",side_effect=simulated_check):
            receipt = forge.export(path,None,1,REV,APPROVAL,profile=profile)
        return path,receipt["sha256"]

    def data(self, db, pins, languages, **kwargs):
        options = dict(task="classification",languages=languages,width=32,batch_size=7,
                       seed=7,max_bytes=2**20)
        options.update(kwargs)
        return bridge.ForgeData(db,pins,**options)

    def test_all_twenty_forge_profiles_and_resume(self):
        batches = [self.generate(p) for p in ("pilot", *forge.SINGLE)]
        with self.assertRaisesRegex(ValueError,"near duplicate across splits"):
            bridge.load_batches(batches)
        db,pins = bridge.load_batches(batches,exclude_families=["java-lookup"])
        self.assertEqual(db.forge_omitted,{"java-lookup":3})
        self.addCleanup(db.db.close)
        data = self.data(db,pins,list(PROFILES))
        self.assertEqual(len(data.languages),20)
        self.assertTrue(all(len(c)==20 and min(c.values())>0 for c in data.counts.values()))
        self.assertEqual(data.loader.metadata()["rows"],sum(data.counts["train"].values()))
        for task in ("tool","diagnosis"):
            d = self.data(db,pins,list(PROFILES),task=task)
            self.assertGreaterEqual(len(d.labels),2)
            model = d.trainer(hidden=5,seed=3,lr=.01)
            model.run(steps=1)
            self.assertEqual(d.evaluate(model,"validation")["n"],sum(d.counts["validation"].values()))
        continuous = data.trainer(hidden=5,seed=3,lr=.01)
        continuous.run(steps=9)
        saved = data.trainer(hidden=5,seed=3,lr=.01).run(steps=4,directory=self.root/"run")
        resumed = data.trainer(hidden=5,seed=3,lr=.01).restore(saved.checkpoint,saved.sha256)
        resumed.run(steps=5)
        self.assertEqual(resumed.snapshot(),continuous.snapshot())
        self.assertEqual(data.evaluate(resumed,"test")["n"],sum(data.counts["test"].values()))
        with self.assertRaisesRegex(ValueError,"budget"):
            self.data(db,pins,list(PROFILES),max_bytes=1)
        with self.assertRaises(ValueError):
            reduced = self.data(db,pins,["python"])
            reduced.trainer(hidden=5,seed=3,lr=.01).restore(saved.checkpoint,saved.sha256)

    def test_manifest_tamper_missing_and_duplicate(self):
        batch = self.generate("lua")
        with self.assertRaises(ValueError):
            bridge.load_batches([(batch[0],"f"*64)])
        with self.assertRaises(ValueError):
            bridge.load_batches([batch,batch])
        db,pins = bridge.load_batches([batch])
        self.addCleanup(db.db.close)
        with self.assertRaisesRegex(ValueError,"missing selected language"):
            self.data(db,pins,["lua","swift"])
        proof = batch[0]/"evidence.jsonl"
        proof.write_bytes(proof.read_bytes()+b"{}\n")
        with self.assertRaises(ValueError):
            bridge.load_batches([batch])

    def test_split_manifest_pin_and_hash(self):
        path,pin = self.generate("pascal")
        m = campaign.load(path/"manifest.json",pin)
        m["splits"]["train"]["count"] += 1
        (path/"manifest.json").unlink()
        changed = campaign.save(path/"manifest.json",m)
        with self.assertRaisesRegex(ValueError,"split manifest"):
            bridge.load_batches([(path,changed)])

    def test_no_structural_subprocess_or_target_features(self):
        db,pins = bridge.load_batches([self.generate("pilot")])
        self.addCleanup(db.db.close)
        with patch("tools.a7_code_learning.languages._typescript",side_effect=AssertionError("parser invoked")):
            data = self.data(db,pins,["python","typescript"])
            row = next(data.rows("train"))
            baseline = data.encode(row)
            row["artifacts"][row["targets"]["classification"]]["text"] = "changed label"
            self.assertEqual(data.encode(row),baseline)

    def test_cli_end_to_end(self):
        import contextlib
        import io
        import json
        path,pin = self.generate("lua")
        out = self.root/"cli"
        args = ["forge_training","--batch",str(path),pin,"--output",str(out),
                "--languages","lua","--steps","2","--checkpoint-every","1",
                "--max-array-mib","1","--evaluate-test"]
        stdout,stderr = io.StringIO(),io.StringIO()
        with patch("sys.argv",args), contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            bridge.main()
        report = json.loads(stdout.getvalue())
        self.assertEqual(report["step"],2)
        self.assertEqual(len(stderr.getvalue().splitlines()),2)
        self.assertEqual(report["test"]["n"],6)
        self.assertFalse(report["promoted"])
        self.assertTrue(Path(report["checkpoint"]).exists())
