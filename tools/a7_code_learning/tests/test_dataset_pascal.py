"""Free Pascal regression tests; only trusted built-in examples run locally."""
from collections import Counter
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import campaign, corpus, dataset_forge as forge, dataset_pascal as pascal, pilot
from tools.a7_code_learning.languages import PROFILES, diagnostic
from tools.a7_code_learning.validation import command
from tools.a7_execution_environment.workspace import canonical, digest
from .test_dataset_forge import REV, APPROVAL


class FPCFixture:
    def check(self, language, sources, *, test=None):
        if language != "pascal" or set(sources) != {"sample.pas"}:
            raise ValueError("Pascal fixture only")
        source = sources["sample.pas"]
        argv = command(language, ["sample.pas"], behavior=test is not None)
        with TemporaryDirectory() as folder:
            Path(folder, "sample.pas").write_text(
                pascal.with_oracle(source, test) if test is not None else source)
            argv = [arg.replace("/usr/bin/fpc", "fpc").replace("/tmp", ".") for arg in argv]
            result = subprocess.run(argv, cwd=folder, capture_output=True, timeout=30)
        output = result.stdout + result.stderr
        return dict(passed=result.returncode == 0, exit_code=result.returncode,
                    diagnostic=diagnostic(language, output.decode(errors="replace")),
                    reason="completed", removed=True, image="local-fpc-test-only",
                    output_sha256=digest(output))


class PascalTests(unittest.TestCase):
    def test_capacity_and_family_isolation(self):
        rows = list(forge.programs(560, "pascal"))
        self.assertEqual(rows, list(pascal.programs(560)))
        self.assertEqual(Counter(p.split for p in rows), dict(train=1120, validation=1120, test=1120))
        self.assertEqual(len({src for p in rows for src in (p.clean, p.syntax, p.logic)}), 10080)
        self.assertEqual(len({p.family for p in rows}), 6)
        for p in rows:
            self.assertTrue(p.clean.endswith(pascal.ENTRY))
            self.assertNotIn(p.test, p.clean)
            self.assertIn((p.split, p.family.removeprefix("pascal-")), pascal.FAMILIES)
        for n in (False, 0, -1):
            with self.assertRaises(ValueError):
                list(pascal.programs(n))

    def test_profile_and_campaign_config(self):
        self.assertEqual(PROFILES["pascal"][:2], ("pas", "pascal.compile"))
        campaign.config("classification", ["pascal"], REV)
        db = corpus.Corpus(":memory:")
        try:
            db.ingest(pilot.fixtures(["pascal"]), pilot.LICENSES)
            self.assertEqual(sum(x["count"] for x in db.manifest().values()), 6)
        finally:
            db.db.close()

    def test_invalid_harness_and_inconclusive(self):
        with self.assertRaises(ValueError):
            pascal.with_oracle("program P; begin end.", "Halt(42);")
        class Failed:
            def check(self, *args, **kwargs):
                return dict(passed=False, exit_code=1, reason="completed", removed=True)
        p = next(pascal.programs(1))
        with self.assertRaisesRegex(ValueError, "oracle"):
            forge._check(Failed(), p, p.logic, behavior=True, passed=False)
        self.assertEqual(command("pascal", ["sample.pas"])[0], "/usr/bin/fpc")
        with self.assertRaises(ValueError):
            command("pascal", ["sample.pas", "other.pas"], behavior=True)

    @unittest.skipUnless(shutil.which("fpc"), "requires Free Pascal")
    def test_real_compiler_and_oracles(self):
        fixture = FPCFixture()
        for split, family in pascal.FAMILIES:
            for index in (0, 279, 559):
                p = pascal.render(split, family, index)
                with self.subTest(family=family, index=index):
                    checks = [(p.clean, None), (p.clean, p.test), (p.syntax, None),
                              (p.logic, None), (p.logic, p.test)]
                    reports = [fixture.check("pascal", {"sample.pas": src}, test=test)
                               for src, test in checks]
                    self.assertEqual([r["passed"] for r in reports], [True, True, False, True, False])
                    self.assertEqual(reports[2]["diagnostic"], "Fatal: Syntax error")
                    self.assertEqual(reports[-1]["exit_code"], 42)
        for row in pilot.fixtures(["pascal"]):
            report = fixture.check("pascal", {"sample.pas": corpus.inputs(row)[0][1]})
            self.assertEqual(report["passed"], row["artifacts"]["classification"]["text"] == "valid")

    @unittest.skipUnless(shutil.which("fpc"), "requires Free Pascal")
    def test_manifest_integrity(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder)/"batch"
            doc = forge.export(dest, FPCFixture(), 1, REV, APPROVAL, profile="pascal")["manifest"]
            self.assertEqual(doc["profile"], "pascal")
            self.assertEqual([doc["splits"][s]["count"] for s in corpus.SPLITS], [6, 6, 6])
            self.assertFalse(doc["training_started"] or doc["promoted"])
            rows = [corpus.decode(x) for x in (dest/"samples.jsonl").read_bytes().splitlines()]
            proofs = [corpus.decode(x) for x in (dest/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows), 18)
            for row, proof in zip(rows, proofs):
                self.assertEqual(row["language"], "pascal")
                self.assertEqual(row["validation"]["evidence"], digest(canonical(proof)))
                self.assertNotIn(proof["test"], corpus.inputs(row)[0][1])
            self.assertEqual(doc["samples_sha256"], digest((dest/"samples.jsonl").read_bytes()))
            self.assertEqual(doc["evidence_sha256"], digest((dest/"evidence.jsonl").read_bytes()))
