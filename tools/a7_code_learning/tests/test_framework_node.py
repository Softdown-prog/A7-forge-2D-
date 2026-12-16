"""Local finite smoke checks for authored Node.js fixtures (not Docker evidence)."""

import shutil
import subprocess
import unittest

from tools.a7_code_learning import corpus, dataset_node_rest


class FrameworkNodeTests(unittest.TestCase):
    def test_authoring_and_disjoint_splits(self):
        expected = {"train": 4, "validation": 4, "test": 4}
        all_grams = {
            split: [] for split in expected
        }
        for profile in ("nodejs", "rest-api"):
            rows = list(dataset_node_rest.programs(2, profile))
            self.assertEqual(len(rows), 12)
            self.assertEqual(len({p.clean for p in rows}), 12)
            self.assertEqual({split: sum(p.split == split for p in rows) for split in expected}, expected)
            for item in rows:
                self.assertEqual(item.language, "javascript")
                self.assertEqual(len({item.clean, item.syntax, item.logic}), 3)
                for text in (item.clean, item.syntax, item.logic):
                    all_grams[item.split].append(corpus.shingles(item.language, text))
        for i, group in enumerate(expected):
            for other in list(expected)[:i]:
                for grams1 in all_grams[group]:
                    for grams2 in all_grams[other]:
                        self.assertLess(len(grams1 & grams2) / len(grams1 | grams2), 0.8)

    @unittest.skipUnless(shutil.which("node"), "real Node.js not installed")
    def test_real_node_parser_and_behavior(self):
        node = shutil.which("node")
        self.assertEqual(
            subprocess.run([node, "-e", "if (typeof Request !== 'function') process.exit(1)"],
                           capture_output=True, timeout=10).returncode, 0,
            "a Node.js runtime with native Fetch APIs is required",
        )
        for profile in ("nodejs", "rest-api"):
            for item in dataset_node_rest.programs(2, profile):
                with self.subTest(family=item.family, variant=item.index):
                    for source in (item.clean, item.logic):
                        result = subprocess.run([node, "--check", "-"], input=source,
                                                text=True, capture_output=True, timeout=10)
                        self.assertEqual(result.returncode, 0, result.stderr)
                    invalid = subprocess.run([node, "--check", "-"], input=item.syntax,
                                             text=True, capture_output=True, timeout=10)
                    self.assertNotEqual(invalid.returncode, 0)
                    self.assertIn("SyntaxError", invalid.stderr)
                    for source, expected in ((item.clean, 0), (item.logic, 42)):
                        run = subprocess.run([node, "-"], input=source + item.test,
                                             text=True, capture_output=True, timeout=10)
                        self.assertEqual(run.returncode, expected, run.stderr)

    def test_invalid_inputs(self):
        for bad in (0, -1, True, "1"):
            with self.assertRaises(ValueError):
                list(dataset_node_rest.programs(bad, "nodejs"))
        with self.assertRaises(ValueError):
            list(dataset_node_rest.programs(1, "other"))


if __name__ == "__main__":
    unittest.main()
