"""Structural routing regression; real compiler checks live in test_dataset_chains."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a7_code_learning import corpus, dataset_forge as forge
from tools.a7_code_learning.tests.test_dataset_projects import APPROVAL


class ChainProfileTests(unittest.TestCase):
    def test_export_and_legacy_counts(self):
        projects = list(forge.programs(1, "chains"))
        self.assertEqual(len(projects), 6)
        for profile, count in (("pilot",6),("expanded",18),("advanced",30),("projects",6)):
            self.assertEqual(len(list(forge.programs(1,profile))),count)
        outcomes = {}
        for p in projects:
            outcomes[p.language,p.clean,None] = True
            outcomes[p.language,p.clean,p.test] = True
            outcomes[p.language,p.broken,None] = True
            outcomes[p.language,p.broken,p.test] = False
            for path,text in p.clean[1:]:
                partial = tuple((name,text if name == path else src) for name,src in p.broken)
                outcomes[p.language,partial,p.test] = False

        class Fixture:
            def check(self, language, sources, *, test=None, project_entry=None):
                if test is not None and project_entry != next(iter(sources)):
                    raise ValueError("wrong project entry")
                return dict(passed=outcomes[language,tuple(sources.items()),test],
                            reason="completed",removed=True,image="structural-fixture-only")

        with TemporaryDirectory() as folder:
            out = Path(folder)/"batch"
            manifest = forge.export(out,Fixture(),1,"a"*40,APPROVAL,profile="chains")["manifest"]
            self.assertEqual(manifest["profile"],"chains")
            self.assertEqual([manifest["splits"][s]["count"] for s in corpus.SPLITS],[4,4,4])
            rows = [corpus.decode(line) for line in (out/"samples.jsonl").read_bytes().splitlines()]
            self.assertEqual(len(rows),12)
            self.assertTrue(all(len(corpus.inputs(r)) == 3 and "patch" not in r["targets"] for r in rows))
            self.assertTrue((out/"manifest.json").is_file())
