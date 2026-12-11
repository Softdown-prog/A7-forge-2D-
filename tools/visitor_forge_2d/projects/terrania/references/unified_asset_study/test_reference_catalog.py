import tempfile
import unittest
from pathlib import Path
from reference_catalog import read_catalog, summarize, verify_sources


class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.path = Path(__file__).with_name('catalog.tsv')

    def test_inventory_and_transfer(self):
        report = summarize(read_catalog(self.path))
        self.assertEqual(report['references'], 31)
        self.assertEqual(report['categories'], {'creature': 12, 'natural_object': 1, 'weapon': 6, 'clothing': 4, 'armor': 4, 'effect': 4})
        self.assertEqual(set(report['features']['wood']), {'creature', 'natural_object', 'weapon', 'armor'})
        self.assertIn('wrap', report['cross_category_features'])
        self.assertFalse(report['trainingApproved'])

    def test_duplicates_and_unknown_features(self):
        raw = self.path.read_text()
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / 'catalog.tsv'
            for bad in (raw + raw.splitlines()[1] + '\n', raw.replace('mass,articulation', 'unknown,articulation', 1), raw.replace('1000087490.jpg', '../source.jpg', 1)):
                p.write_text(bad)
                with self.assertRaises(ValueError):
                    read_catalog(p)

    def test_wrong_source_digest(self):
        rows = read_catalog(self.path)
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / rows[0]['source']
            p.write_bytes(b'wrong')
            with self.assertRaisesRegex(ValueError, 'digest mismatch'):
                verify_sources(rows, tmp)


if __name__ == '__main__':
    unittest.main()
