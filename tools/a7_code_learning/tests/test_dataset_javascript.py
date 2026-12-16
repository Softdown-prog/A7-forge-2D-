"""JavaScript generator: run only built-in templates through a local Node fixture.

The local fixture is regression evidence, not Docker/VPS homologation.
"""
from collections import Counter, defaultdict
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_forge, dataset_javascript
from tools.a7_code_learning.validation import command
from tools.a7_code_learning.tests.test_dataset_forge import APPROVAL, REV
from tools.a7_execution_environment.workspace import canonical, digest
from tools.a7_code_learning.languages import diagnostic


class NodeFixture:
    def check(self, language, sources, *, test=None):
        if language != "javascript" or set(sources) != {"sample.js"}:
            raise ValueError("fixture only accepts the generated JavaScript")
        text = sources["sample.js"]
        with TemporaryDirectory(prefix="a7-js-test-") as folder:
            path = Path(folder)/"sample.js"
            path.write_text(text + ("\n" + test if test is not None else ""), encoding="utf8")
            result = subprocess.run(
                ["node", str(path)] if test is not None else ["node", "--check", str(path)],
                capture_output=True, timeout=20, check=False)
            output = result.stdout + result.stderr
            return dict(
                passed=result.returncode == 0, reason="completed", removed=True,
                diagnostic=diagnostic(language, output.decode(errors="replace"))
                    if result.returncode else None,
                image="local-node-test-only", output_sha256=digest(output),
            )


class JavascriptDatasetTests(unittest.TestCase):
    def test_deterministic_families_and_disjoint_splits(self):
        programs = list(dataset_javascript.programs(2))
        self.assertEqual(len(programs), 12)
        self.assertEqual(programs, list(dataset_javascript.programs(2)))
        self.assertEqual(set(p.language for p in programs), {"javascript"})
        group_splits = defaultdict(set)
        counts = Counter()
        for p in programs:
            group_splits[p.family].add(p.split)
            counts[p.split] += 1
            self.assertEqual(len({p.clean, p.syntax, p.logic}), 3)
            self.assertNotIn(p.test, p.clean)
        self.assertEqual(set(map(len, group_splits.values())), {1})
        self.assertEqual(dict(counts), {"train":4, "validation":4, "test":4})
        with self.assertRaises(ValueError):
            list(dataset_javascript.programs(0))
        with self.assertRaises(ValueError):
            list(dataset_forge.programs(1, "not-a-profile"))

    def test_node_compiles_and_rejects_syntax_and_logic_mutations(self):
        validator = NodeFixture()
        for p in dataset_javascript.programs(2):
            with self.subTest(family=p.family, variant=p.index):
                results = [
                    validator.check("javascript", {"sample.js":p.clean}),
                    validator.check("javascript", {"sample.js":p.clean}, test=p.test),
                    validator.check("javascript", {"sample.js":p.syntax}),
                    validator.check("javascript", {"sample.js":p.logic}),
                    validator.check("javascript", {"sample.js":p.logic}, test=p.test),
                ]
                self.assertEqual([r["passed"] for r in results],
                                 [True, True, False, True, False])
                self.assertEqual(results[2]["diagnostic"], "SyntaxError")

    def test_private_export_manifest_and_evidence(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"batch"
            result = dataset_forge.export(out, NodeFixture(), 1, REV, APPROVAL,
                                          profile="javascript")
            manifest = result["manifest"]
            self.assertEqual(manifest["profile"], "javascript")
            self.assertEqual([manifest["splits"][split]["count"] for split in corpus.SPLITS],
                             [6, 6, 6])
            self.assertFalse(manifest["training_started"])
            self.assertFalse(manifest["promoted"])
            rows = [corpus.decode(line) for line in (out/"samples.jsonl").read_bytes().splitlines()]
            proofs = [corpus.decode(line) for line in (out/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows), 18)
            self.assertEqual(Counter(row["category"] for row in rows),
                             {"clean":6, "syntax":6, "logic":6})
            for row, proof in zip(rows, proofs):
                self.assertEqual(row["language"], "javascript")
                self.assertEqual(row["validation"]["evidence"], digest(canonical(proof)))
                self.assertNotIn(proof["test"], corpus.inputs(row)[0][1])
            self.assertEqual(manifest["samples_sha256"],
                             digest((out/"samples.jsonl").read_bytes()))
            self.assertEqual(manifest["evidence_sha256"],
                             digest((out/"evidence.jsonl").read_bytes()))
            self.assertEqual(dataset_forge.programs(1, "javascript").__class__.__name__,
                             "generator")

    def test_no_manifest_for_inconclusive_checks(self):
        class Timeout:
            def check(self, *args, **kwargs):
                return {"passed":None,"reason":"timed_out","removed":True}
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"batch"
            with self.assertRaises(ValueError):
                dataset_forge.export(out, Timeout(), 1, REV, APPROVAL, profile="javascript")
            self.assertFalse((out/"manifest.json").exists())

    def test_validator_uses_node_for_behavior_without_changing_old_runtimes(self):
        self.assertEqual(command("javascript", ["sample.js"], behavior=True),
                         ["/usr/local/bin/node", "./sample.js"])
        self.assertEqual(command("javascript", ["sample.js"], behavior=False),
                         ["/usr/local/bin/node", "--check", "./sample.js"])
        self.assertEqual(command("python", ["sample.py"], behavior=True)[0],
                         "/usr/local/bin/python3")
        self.assertEqual(command("typescript", ["sample.ts"], behavior=True)[0],
                         "/usr/local/bin/node")
        self.assertEqual(len(list(dataset_forge.programs(1))), 6)
        self.assertEqual(len(list(dataset_forge.programs(1, "advanced"))), 30)


if __name__ == "__main__":
    unittest.main()
