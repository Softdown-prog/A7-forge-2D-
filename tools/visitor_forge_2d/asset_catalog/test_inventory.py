import unittest
from check_inventory import check


class InventoryTests(unittest.TestCase):
    def test_valid_and_missing(self):
        row = dict(path="examples/a.json", scope="shared_candidate",
                   family="general", kind="example_data", use="example_only")
        self.assertEqual(check([row], {"examples/a.json"}), [])
        self.assertTrue(check([row], {"examples/a.json", "examples/b.json"}))
        self.assertTrue(check([row, row], {"examples/a.json"}))

    def test_project_reference_cannot_be_promoted(self):
        row = dict(path="projects/terrania/references/a.json", scope="terrania",
                   family="legacy", kind="reference_evidence", use="reference_only")
        self.assertEqual(check([row], {row["path"]}), [])
        self.assertTrue(check([{**row, "use": "training"}], {row["path"]}))
        self.assertTrue(check([{**row, "scope": "shared_candidate"}], {row["path"]}))
