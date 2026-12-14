"""Real compiler verification of built-in chains and independent partial failures."""
from collections import Counter
import unittest

from tools.a7_code_learning import corpus, dataset_chains as forge
from tools.a7_code_learning.tests.test_dataset_projects import APPROVAL, ProjectFixture
from tools.a7_execution_environment.workspace import canonical, digest


class ChainTests(unittest.TestCase):
    def test_stable_families(self):
        programs = list(forge.chains(3))
        self.assertEqual(programs,list(forge.chains(3)))
        self.assertEqual(len(programs),18)
        self.assertEqual(len({p.family for p in programs}),6)
        for p in programs:
            self.assertEqual(len(p.clean),3)
            self.assertEqual(p.clean[0],p.broken[0])
            self.assertEqual(len(forge.repair_bundle(p)["edits"]),2)
        with self.assertRaises(ValueError):
            list(forge.chains(0))

    def test_real_records(self):
        programs = list(forge.chains(1))
        validator = ProjectFixture()
        db = corpus.Corpus(":memory:")
        self.addCleanup(db.db.close)
        rows = []
        for row,proof in forge.records(validator,1,"a"*40,APPROVAL):
            db.ingest([row],{"CC0-1.0":[APPROVAL["license_evidence"]]})
            self.assertEqual(len(corpus.inputs(row)),3)
            self.assertNotIn("patch",row["targets"])
            self.assertEqual(row["validation"]["evidence"],digest(canonical(proof)))
            self.assertEqual(proof["sources_sha256"],digest(canonical(dict(corpus.inputs(row)))))
            if row["category"] == "multi_logic":
                self.assertEqual([x["observed"]["passed"] for x in proof["partial_repairs"]],[False,False])
                before = dict(corpus.inputs(row))
                repaired = dict(before)
                for edit in proof["repair"]["edits"]:
                    self.assertEqual(edit["before_sha256"],digest(before[edit["path"]].encode()))
                    self.assertEqual(edit["after_sha256"],digest(edit["text"].encode()))
                    repaired[edit["path"]] = edit["text"]
                expected = next(p for p in programs if p.family == row["project_family"])
                self.assertEqual(repaired,dict(expected.clean))
            rows.append(row)
        self.assertEqual(len(rows),12)
        self.assertEqual(Counter(r["category"] for r in rows),dict(clean=6,multi_logic=6))
        self.assertEqual([db.manifest()[s]["count"] for s in corpus.SPLITS],[4,4,4])
        self.assertEqual(validator.calls,36)
