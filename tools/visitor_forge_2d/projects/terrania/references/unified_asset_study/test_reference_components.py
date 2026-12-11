import tempfile
import unittest
from pathlib import Path
from reference_catalog import read_catalog
from reference_components import read_regions


class ComponentTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(__file__).parent
        self.rows = read_catalog(self.root / 'catalog.tsv')
        self.path = self.root / 'components.tsv'

    def test_coverage(self):
        regions = read_regions(self.path, self.rows)
        expected = {r['id'] for r in self.rows if r['category'] in ('armor', 'effect')}
        self.assertEqual({r['reference_id'] for r in regions}, expected)
        self.assertEqual(len(regions), 24)
        for k in expected:
            self.assertEqual(sum(r['reference_id'] == k for r in regions), 3)

    def test_reject_invalid_regions(self):
        raw = self.path.read_text()
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'bad.tsv'
            for bad in (raw+raw.splitlines()[1]+'\n', raw.replace('central_gem', '../gem', 1), raw.replace('\t370\t320\t560\t640', '\t370\t320\t1001\t640', 1), raw.replace('\tinset\tfacets', '\tinset\tcloth', 1)):
                p.write_text(bad)
                with self.assertRaises(ValueError):
                    read_regions(p, self.rows)


if __name__ == '__main__':
    unittest.main()
