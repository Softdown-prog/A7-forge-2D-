"""Opt-in project validation routing and export regressions."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_code_learning import corpus, dataset_forge as forge, validation
from tools.a7_code_learning.tests.test_dataset_projects import APPROVAL
from tools.a7_execution_environment import supervisor


class ProjectProfileTests(unittest.TestCase):
    def test_permission_not_implied_by_single_file_behavior(self):
        policy = supervisor.Policy("sha256:"+"a"*64, 768, 1, 64, 60, 32)
        files = {"main.py":"pass\n", "helper.py":"pass\n"}
        for allowed in (frozenset({"python.behavior"}), frozenset({"python.compile"})):
            v = validation.Validator(policy, allowed)
            with patch.object(supervisor, "capture") as capture:
                with self.assertRaisesRegex(ValueError, "not granted"):
                    v.check("python", files, test="assert True", project_entry="main.py")
                capture.assert_not_called()
        v = validation.Validator(policy, frozenset({"python.project_behavior"}))
        with patch.object(supervisor, "capture") as capture:
            with self.assertRaisesRegex(ValueError, "project entry requires"):
                v.check("python", files, project_entry="main.py")
            with self.assertRaisesRegex(ValueError, "invalid project behavior"):
                v.check("python", files, test="assert True", project_entry="helper.py")
            capture.assert_not_called()

    def test_profile_export_structural_fixture(self):
        # Only export/contract routing is tested here. Compiler checks are separate.
        projects = list(forge.programs(1, "projects"))
        self.assertEqual(len(projects), 6)
        self.assertEqual(len(list(forge.programs(1, "advanced"))), 30)
        self.assertEqual(len(list(forge.programs(1, "expanded"))), 18)
        self.assertEqual(len(list(forge.programs(1))), 6)
        outcomes = {}
        for p in projects:
            for files, test, passed, diagnostic in (
                (p.clean, None, True, None), (p.clean, p.test, True, None),
                (p.broken_import, None, p.language=="python", None if p.language=="python" else "TS2305"),
                (p.broken_import, p.test, False, "ImportError" if p.language=="python" else "TS2305"),
                (p.broken_logic, None, True, None), (p.broken_logic, p.test, False, None),
            ):
                outcomes[(p.language, files, test)] = dict(passed=passed, reason="completed", removed=True,
                                                           image="structural-fixture-only", diagnostic=diagnostic)

        class Fixture:
            def check(self, language, sources, *, test=None, project_entry=None):
                if test is not None and project_entry != next(iter(sources)):
                    raise ValueError("wrong entry")
                return outcomes[language, tuple(sources.items()), test]

        with TemporaryDirectory() as root:
            out = Path(root)/"batch"
            manifest = forge.export(out, Fixture(), 1, "a"*40, APPROVAL, profile="projects")["manifest"]
            self.assertEqual(manifest["profile"], "projects")
            self.assertEqual([manifest["splits"][s]["count"] for s in corpus.SPLITS], [6,6,6])
            self.assertTrue((out/"manifest.json").is_file())
