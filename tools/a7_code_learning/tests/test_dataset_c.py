"""Regression tests with real GCC for trusted built-in C17 samples only."""
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_c, dataset_forge
from tools.a7_code_learning.languages import diagnostic
from tools.a7_code_learning.validation import command
from tools.a7_code_learning.tests.test_dataset_forge import APPROVAL, REV
from tools.a7_execution_environment.workspace import canonical, digest


class GCCFixture:
    """Local regression evidence; not Docker, production, or VPS homologation."""

    def check(self, language, sources, *, test=None):
        if language != "c" or set(sources) != {"sample.c"}:
            raise ValueError("fixture accepts only the generated C sources")
        with TemporaryDirectory(prefix="a7-c-test-") as folder:
            path = Path(folder)/"sample.c"
            path.write_text(sources["sample.c"] + ("\n" + test if test is not None else ""),
                            encoding="utf8")
            common = ["gcc", "-std=c17", "-O0", "-Wall", "-Wextra", "-Werror"]
            if test is None:
                result = subprocess.run(common+["-fsyntax-only", str(path)],
                                        capture_output=True, timeout=20)
            else:
                binary = Path(folder)/"check"
                result = subprocess.run(common+[str(path), "-o", str(binary)],
                                        capture_output=True, timeout=20)
                if result.returncode == 0:
                    result = subprocess.run([str(binary)], capture_output=True, timeout=20)
            output = result.stdout + result.stderr
            return dict(passed=result.returncode == 0, reason="completed", removed=True,
                        diagnostic=diagnostic(language, output.decode(errors="replace"))
                        if result.returncode else None, image="local-gcc-test-only",
                        output_sha256=digest(output))


class CGeneratorTests(unittest.TestCase):
    def test_deterministic_splits_and_unique_mutations(self):
        rows = list(dataset_c.programs(2))
        self.assertEqual(rows, list(dataset_forge.programs(2, "c")))
        self.assertEqual(len(rows), 12)
        by_split = Counter(p.split for p in rows)
        self.assertEqual(by_split, {"train":4, "validation":4, "test":4})
        linked = defaultdict(set)
        for p in rows:
            linked[p.family].add(p.split)
            self.assertEqual(len({p.clean, p.syntax, p.logic}), 3)
            self.assertNotIn(p.test, p.clean)
        self.assertEqual(set(map(len, linked.values())), {1})
        with self.assertRaises(ValueError):
            list(dataset_c.programs(0))

    def test_gcc_real_syntax_and_behavior(self):
        validator = GCCFixture()
        for p in dataset_c.programs(2):
            with self.subTest(family=p.family, variant=p.index):
                reports = [validator.check("c", {"sample.c":source}, test=test)
                           for source,test in ((p.clean,None),(p.clean,p.test),
                                               (p.syntax,None),(p.logic,None),
                                               (p.logic,p.test))]
                self.assertEqual([r["passed"] for r in reports],
                                 [True,True,False,True,False])
                self.assertEqual(reports[2]["diagnostic"], "error:")

    def test_manifest_integrity_and_no_training(self):
        with TemporaryDirectory() as folder:
            dest = Path(folder)/"batch"
            result=dataset_forge.export(dest, GCCFixture(), 1, REV, APPROVAL, profile="c")
            doc=result["manifest"]
            self.assertEqual(doc["profile"],"c")
            self.assertEqual([doc["splits"][s]["count"] for s in corpus.SPLITS],[6,6,6])
            self.assertFalse(doc["training_started"])
            self.assertFalse(doc["promoted"])
            records=[corpus.decode(x) for x in (dest/"samples.jsonl").read_bytes().splitlines()]
            evidence=[corpus.decode(x) for x in (dest/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(records),18)
            self.assertEqual(Counter(x["category"] for x in records),
                             {"clean":6,"syntax":6,"logic":6})
            for row,proof in zip(records,evidence):
                self.assertEqual(row["language"],"c")
                self.assertEqual(row["validation"]["evidence"],digest(canonical(proof)))
                self.assertNotIn(proof["test"],corpus.inputs(row)[0][1])
            self.assertEqual(doc["samples_sha256"], digest((dest/"samples.jsonl").read_bytes()))
            self.assertEqual(doc["evidence_sha256"], digest((dest/"evidence.jsonl").read_bytes()))

    def test_inconclusive_never_creates_manifest(self):
        class Timeout:
            def check(self,*args,**kwargs):
                return dict(passed=None,reason="timed_out",removed=True)
        with TemporaryDirectory() as folder:
            dest=Path(folder)/"batch"
            with self.assertRaises(ValueError):
                dataset_forge.export(dest,Timeout(),1,REV,APPROVAL,profile="c")
            self.assertFalse((dest/"manifest.json").exists())

    def test_isolated_command_is_fixed_and_previous_profiles_unchanged(self):
        cmd=command("c",["sample.c"],behavior=True)
        self.assertEqual(cmd[0:2],["/bin/sh","-c"])
        self.assertIn("gcc -std=c17",cmd[2])
        self.assertIn("&& exec /tmp/a7_check",cmd[2])
        self.assertEqual(cmd[-1],"./sample.c")
        self.assertEqual(command("c",["sample.c"])[:3],
                         ["/usr/bin/gcc","-std=c17","-fsyntax-only"])
        with self.assertRaises(ValueError):
            command("c",["sample.c","other.c"],behavior=True)
        self.assertEqual(len(list(dataset_forge.programs(1))),6)
        self.assertEqual(len(list(dataset_forge.programs(1,"advanced"))),30)
        self.assertEqual(len(list(dataset_forge.programs(1,"javascript"))),6)


if __name__=="__main__":
    unittest.main()
