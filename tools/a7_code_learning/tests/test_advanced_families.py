"""Real-compiler checks of original synthetic advanced templates only."""
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
import unittest

from tools.a7_code_learning.dataset_advanced import advanced_programs
from tools.a7_code_learning.tests.test_dataset_forge import LocalFixture


class AdvancedFamiliesTests(unittest.TestCase):
    def test_structure_and_split_stability(self):
        programs = list(advanced_programs(3))
        self.assertEqual(programs, list(advanced_programs(3)))
        self.assertEqual(len(programs), 36)
        groups = defaultdict(set)
        counts = Counter()
        for p in programs:
            groups[p.family].add(p.split)
            counts[p.language, p.split] += 1
            self.assertEqual(len({p.clean, p.syntax, p.logic}), 3)
        self.assertEqual(len(groups), 12)
        self.assertTrue(all(len(v) == 1 for v in groups.values()))
        self.assertEqual(set(counts.values()), {6})

    def test_real_compilers(self):
        def verify(p):
            fixture = LocalFixture()
            path = 'sample.py' if p.language == 'python' else 'sample.ts'
            def check(source, behavior=False):
                return fixture.check(p.language, {path: source}, test=p.test if behavior else None)
            return (p, check(p.clean), check(p.clean, True), check(p.syntax),
                    check(p.logic), check(p.logic, True))
        with ThreadPoolExecutor(max_workers=2) as pool:
            for p, clean, behavior, syntax, logic, mutant in pool.map(verify, advanced_programs(1)):
                with self.subTest(family=p.family):
                    self.assertEqual([r['passed'] for r in (clean, behavior, syntax, logic, mutant)],
                                     [True, True, False, True, False])
                    self.assertEqual(syntax['diagnostic'], 'SyntaxError' if p.language == 'python' else 'TS1005')
