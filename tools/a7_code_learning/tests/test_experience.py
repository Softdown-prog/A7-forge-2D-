"""Actual pair, storage, signatures and revocation. Only Docker transport is simulated."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from tools.a7_execution_environment import supervisor
from tools.a7_execution_environment.workspace import canonical, digest
from tools.a7_operator_engine import (engine, journal, repair_evaluation, repair_memory,
                                      repair_recall, repair_tree, repair_workspace, snapshot)
from tools.a7_operator_engine.tests.fixture import approve, prepare, DockerFixture
from tools.a7_code_learning import experience, corpus, pilot


class SignedReview(unittest.TestCase):
    def test_real_pair_and_revocation(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        base = Path(temp.name)
        jobs = base/"jobs"
        jobs.mkdir(mode=0o700)
        src = base/"source"
        plan = prepare(src)
        original = "def f()\n    return 4\n"
        (src/"main.py").write_text(original)
        plan.update(steps=[dict(plan["steps"][1], depends_on=[])], permissions=["python.syntax"])

        def evaluate(name, source):
            p = dict(plan, task_id=name, snapshot_sha256=snapshot.snapshot(source))
            g = approve(p)
            engine.admit(jobs, canonical(p), source, g)
            with patch.object(supervisor, "capture", DockerFixture(jobs,task_id=name)):
                engine.run(jobs, g)
            return g, 1, journal.page(jobs,name,"runs")[0]["receipt_sha256"]

        args = jobs, *evaluate("pilot", src)
        preview = repair_workspace.preview(*args)
        grant = dict(schema=repair_workspace.GRANT, task_id="pilot",
                     plan_sha256=args[1]["plan_sha256"], snapshot_sha256=args[1]["snapshot_sha256"],
                     receipt_sha256=args[-1], proposal_sha256=preview["proposal_sha256"])
        staged = repair_workspace.stage(*args, grant)
        tree = repair_tree.materialize(*args, dict(grant, schema=repair_tree.GRANT,
                                      artifact_sha256=staged["artifact"]["sha256"]))
        path = jobs/"pilot/outputs"/tree["tree"]["name"]
        pair = *args, *evaluate("candidate",path), tree["receipt"]["sha256"]
        report = repair_evaluation.compare_tasks(*pair)
        self.assertEqual(report["status"], "improved_checks")
        mg = dict(schema=repair_memory.GRANT, action="archive", task_id="pilot",
                  comparison_sha256=digest(canonical(report)))
        sha = repair_memory.archive(*pair, mg)["artifact"]["sha256"]
        source = dict(zip(repair_recall.SOURCE_FIELDS, (*pair[1:],sha)))
        index = experience.Index(base/"memory.db")
        self.addCleanup(index.db.close)
        with self.assertRaises(ValueError):
            index.record(jobs,source)
        repair_memory.review(*pair,sha,dict(schema=repair_memory.GRANT,action="review",task_id="pilot",
                             experience_sha256=sha,reviewer="human",decision="reviewed_for_analysis"))
        self.assertEqual(index.record(jobs,source),sha)
        sample = pilot.sample("python","repair","train",original,
                              {"patch":(path/"main.py").read_text()}, "sample")
        sample.update(path="main.py",revision=plan["revision"],origin="a7://experience/"+sha)
        sample["artifacts"]["source"]["path"]="main.py"
        sample["validation"].update(evidence=sha, outcome=report["status"])
        sample = corpus.seal(sample)
        keys = {"curator":b"fixture!"*5}
        token = experience.sign(keys["curator"],sha,"curator",1,"export",digest(canonical(sample)))
        with self.assertRaises(ValueError):
            index.review(dict(token,version=2),keys)
        index.review(token,keys)
        with self.assertRaises(ValueError):
            index.review(token,keys)
        query = jobs,{sha:source},keys,"python","SyntaxError"
        self.assertEqual(len(index.search(*query)),1)
        destination = corpus.Corpus(":memory:")
        self.addCleanup(destination.db.close)
        with self.assertRaises(ValueError):
            index.export(jobs,source,keys,dict(sample,category="changed"),pilot.LICENSES,destination)
        index.export(jobs,source,keys,sample,pilot.LICENSES,destination)
        self.assertEqual(destination.manifest()["train"]["count"],1)
        index.review(experience.sign(keys["curator"],sha,"curator",2,"revoked"),keys)
        self.assertEqual(index.search(*query),[])
        with self.assertRaises(ValueError):
            index.export(jobs,source,keys,sample,pilot.LICENSES,destination)
