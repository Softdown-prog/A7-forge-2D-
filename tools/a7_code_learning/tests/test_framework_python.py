"""Local runtime checks for the framework generators (no Docker or ports)."""
import subprocess
import sys
import unittest

from tools.a7_code_learning.corpus import shingles
from tools.a7_code_learning.dataset_flask_jinja import TEMPLATES, programs


class FrameworkPythonTests(unittest.TestCase):
    def test_deterministic_split_membership_and_syntax(self):
        for profile, expected_families in TEMPLATES.items():
            examples = list(programs(2, profile))
            self.assertEqual(examples, list(programs(2, profile)))
            self.assertEqual(len(examples), 12)
            self.assertEqual(
                {(p.split, p.family) for p in examples},
                {(split, f"{profile}-{family}") for split, family in expected_families},
            )
            for example in examples:
                with self.subTest(family=example.family, index=example.index):
                    compile(example.clean, "source.py", "exec")
                    compile(example.logic, "source.py", "exec")
                    with self.assertRaises(SyntaxError):
                        compile(example.syntax, "source.py", "exec")

    def test_frameworks_do_not_share_near_duplicates_across_splits(self):
        signatures = [(p.family, p.split, shingles("python", source))
                      for profile in TEMPLATES for p in programs(2, profile)
                      for source in (p.clean, p.syntax, p.logic)]
        for i, (family, split, sig) in enumerate(signatures):
            for other_family, other_split, other_sig in signatures[:i]:
                if split != other_split:
                    self.assertLess(len(sig & other_sig) / len(sig | other_sig), .80,
                                    (family, other_family))

    def test_real_behavior_and_mismatch(self):
        deps = subprocess.run([sys.executable, "-I", "-B", "-c", "import flask, jinja2"],
                              capture_output=True, timeout=15, check=False)
        if deps.returncode:
            self.skipTest("requires Flask and Jinja2 in the isolated interpreter")
        for profile in TEMPLATES:
            for example in programs(2, profile):
                for source, expected in ((example.clean, 0), (example.logic, 42)):
                    with self.subTest(family=example.family, index=example.index, expected=expected):
                        result = subprocess.run([sys.executable, "-I", "-B", "-c", source + example.test],
                                                capture_output=True, timeout=15, check=False)
                        self.assertEqual(result.returncode, expected, result.stderr.decode(errors="replace"))


if __name__ == "__main__":
    unittest.main()
