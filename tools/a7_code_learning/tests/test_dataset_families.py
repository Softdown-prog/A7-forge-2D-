"""Expanded families: real compilers on built-in synthetic fixtures only."""
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_forge as forge
from tools.a7_code_learning.tests.test_dataset_forge import APPROVAL, REV, LocalFixture
from tools.a7_execution_environment.workspace import canonical, digest


class ExpandedFamiliesTests(unittest.TestCase):
    def test_legacy_preserved_and_variants_grouped(self):
        old = list(forge.programs(2))
        expanded = list(forge.programs(2, "expanded"))
        self.assertEqual(len(old), 12)
        self.assertEqual(len(expanded), 36)
        self.assertEqual(expanded[:len(old)], old)
        self.assertEqual(expanded, list(forge.programs(2, "expanded")))
        groups = defaultdict(set)
        counts = Counter()
        for p in expanded:
            groups[p.family].add(p.split)
            counts[p.language, p.split] += 1
            self.assertEqual(len({p.clean, p.syntax, p.logic}), 3)
        self.assertEqual(len(groups), 18)
        self.assertTrue(all(len(s) == 1 for s in groups.values()))
        self.assertEqual(set(counts.values()), {6})
        with self.assertRaises(ValueError):
            list(forge.programs(1, "unknown"))

    def test_expanded_export(self):
        with TemporaryDirectory() as tmp:
            out = Path(tmp)/"batch"
            report = forge.export(out, LocalFixture(), 1, REV, APPROVAL, profile="expanded")
            manifest = report["manifest"]
            self.assertEqual(manifest["profile"], "expanded")
            self.assertEqual([manifest["splits"][s]["count"] for s in corpus.SPLITS], [18,18,18])
            rows = [corpus.decode(line) for line in (out/"samples.jsonl").read_bytes().splitlines()]
            proofs = [corpus.decode(line) for line in (out/"evidence.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows), 54)
            self.assertEqual(len(proofs), 54)
            self.assertEqual(len({r["project_family"] for r in rows}), 18)
            self.assertEqual(Counter(r["category"] for r in rows), dict(clean=18, syntax=18, logic=18))
            for row, proof in zip(rows, proofs):
                self.assertEqual(row["validation"]["evidence"], digest(canonical(proof)))
                self.assertEqual(row["inputs"], ["source"])
                self.assertEqual([r["passed"] for r in proof["reference"]], [True, True])
                self.assertEqual([r["passed"] for r in proof["observed"]],
                                 {"clean": [True, True], "syntax": [False], "logic": [True, False]}[row["category"]])
            self.assertEqual(manifest["samples_sha256"], digest((out/"samples.jsonl").read_bytes()))
            self.assertEqual(manifest["evidence_sha256"], digest((out/"evidence.jsonl").read_bytes()))
