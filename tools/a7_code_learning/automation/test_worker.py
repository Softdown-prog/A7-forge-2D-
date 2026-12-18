"""Contract tests plus real tiny synthetic trainer segments; never use production inputs."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from . import worker as w


def spec(root):
    return dict(schema=w.SCHEMA,id="test",authorization="bounded_pilot_only",revision="a"*40,
                stage="instruction",batches=[[str(root/"batch"),"b"*64]],selection=["portugues"],
                steps=50,shape=dict(context=32,width=4,heads=2,hidden=8,layers=1,batch_size=2),
                seed=17,lr=.003,max_validation_loss=20,min_improvement=.00001)


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.inbox=self.root/"inbox"; self.inbox.mkdir()
        self.state=self.root/"state"; self.state.mkdir()
        self.spec=spec(self.root)
        w.atomic(self.inbox/"test.json",self.spec)

    def tick(self, launch, ready=True):
        return w.run_once(self.inbox,self.state,launch,lambda _:ready,lambda:"a"*40)

    def record(self):
        return w.read(self.state/"test"/"state.json")

    def test_invalid_and_resource_wait(self):
        for key,value in (("authorization","production"),("steps",26),("revision","main"),("lr",float("nan"))):
            with self.assertRaises(ValueError):
                w.validate(dict(self.spec,**{key:value}))
        self.assertFalse(self.tick(lambda _: self.fail("launch"),False))
        self.assertEqual(self.record()["step"],0)

    def test_bounded_failures_and_no_replay(self):
        calls=[]
        for _ in range(4):
            self.tick(calls.append)
        self.assertEqual(len(calls),3)
        self.assertEqual(self.record()["status"],"failed")
        self.assertEqual(self.record()["failures"],3)

    def test_restart_reconciles_or_retries(self):
        self.tick(lambda _: None,False)
        directory=self.state/"test"
        state=self.record()
        state.update(attempt=1,status="running")
        w.atomic(directory/"state.json",state)
        self.tick(lambda _:self.fail("must reconcile first"))
        self.assertEqual(self.record()["failures"],1)
        self.assertEqual(self.record()["step"],0)

    def test_modified_job_blocked(self):
        self.tick(lambda _:None,False)
        w.atomic(self.inbox/"test.json",dict(self.spec,steps=75))
        self.assertFalse(self.tick(lambda _:self.fail("mutated spec")))

    def test_reject_regression(self):
        a={"loss":3,"groups":{"x":{"loss":3,"tokens":5}}}
        b={"loss":2,"groups":{"x":{"loss":4,"tokens":5}}}
        self.assertEqual(w.decision(a,b,self.spec),"rejected")

    def test_actual_forge_resume(self):
        from .. import dataset_forge
        from ..tests.test_dataset_forge import APPROVAL, REV
        from ..tests.test_forge_training import simulated_check
        with patch.object(dataset_forge,"_check",side_effect=simulated_check):
            receipt=dataset_forge.export(self.root/"batch",None,1,REV,APPROVAL,profile="lua")
        self.spec.update(stage="forge",selection=["lua"])
        self.spec["batches"][0][1]=receipt["sha256"]
        w.atomic(self.inbox/"test.json",self.spec)
        def local(attempt):
            request=w.read(attempt/"input.json")
            w.chunk(request["spec"],request["state"],attempt/"output")
        self.tick(local)
        self.assertEqual(self.record()["step"],25)
        self.tick(local)
        self.assertEqual(self.record()["step"],50)
        self.assertIn(self.record()["status"],("candidate","rejected"))
        self.assertFalse(self.record()["promoted"])

    def test_actual_instruction_resume(self):
        from .. import curriculum
        from ..tests.test_curriculum import APPROVED
        self.spec["batches"][0][1]=curriculum.export(self.root/"batch",1,APPROVED)["sha256"]
        w.atomic(self.inbox/"test.json",self.spec)
        def local(attempt):
            request=w.read(attempt/"input.json")
            w.chunk(request["spec"],request["state"],attempt/"output")
        self.tick(local)
        first=self.record()
        self.assertEqual(first["step"],25)
        self.assertEqual(first["status"],"queued")
        self.assertTrue(w.checkpoint_valid(Path(first["checkpoint"][0]),first["checkpoint"][1],25))
        self.tick(local)
        final=self.record()
        self.assertEqual(final["step"],50)
        self.assertIn(final["status"],("candidate","rejected"))
        self.assertFalse(final["promoted"])
        self.assertIn("test",final)
        self.assertFalse(self.tick(lambda _:self.fail("terminal replay")))

if __name__=="__main__":
    unittest.main()
