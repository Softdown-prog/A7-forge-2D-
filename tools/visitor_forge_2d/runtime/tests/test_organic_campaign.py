import os
import json
from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest
from unittest.mock import patch
from a7_runtime.queue import Queue
from a7_runtime.organic_campaign import Schedule


class OrganicLeaseTests(unittest.TestCase):
    def test_pause_and_recovery(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ,
                {"A7_ORGANIC_CONFIG_SHA":"a"*64}):
            queue=Queue(temp);queue.initialize()
            schedule=Schedule(queue,120)
            with patch.object(schedule,"config_ok",return_value=True), \
                 patch("a7_runtime.organic_campaign.available_memory",return_value=True):
                queue.set_control("paused",True)
                self.assertFalse(schedule.claim())
                queue.set_control("paused",False)
                self.assertTrue(schedule.claim())
                self.assertEqual(queue.summary()["running"],1)
                self.assertFalse(schedule.claim())
                queue.recover()
                self.assertEqual(queue.summary()["running"],0)
                self.assertEqual(schedule.status()["state"],"interrupted")


class OrganicStartupRecoveryTests(unittest.TestCase):
    """Exercise the worker lease, executor startup and resume with fake training."""
    def test_interrupted_before_state_recovers_then_skips_checkpoint(self):
        from a7_runtime import worker
        from visitor_forge_2d import organic_training_campaign as campaign
        steps=[{"id":"wood-v1-surface-fit","module":"organic_surface_training",
                "args":["fit"],"needs":None},
               {"id":"wood-v1-surface-evaluate","module":"organic_surface_training",
                "args":["evaluate"],"needs":"wood-v1-surface-fit"}]
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            config={"schema":campaign.SCHEMA,"corpus":{"path":str(root/"corpus")},
                    "surfaceBatches":{},"timeoutSeconds":30}
            sha=campaign.surface.digest(campaign.surface.canonical(config))
            calls=[]
            def train(command,**kwargs):
                calls.append(command[3])
                output=Path(command[command.index("--output")+1])
                output.write_text(json.dumps({"artApproved":False,"runtimePromotion":False}))
                return SimpleNamespace(returncode=0)
            def launch(module,*,args,**kwargs):
                self.assertEqual(module,"visitor_forge_2d.organic_training_campaign")
                with patch.object(campaign.sys,"argv",[module,*args]):
                    try:
                        campaign.main()
                    except SystemExit as exc:
                        code=exc.code
                        return SimpleNamespace(poll=lambda:code)
                return SimpleNamespace(poll=lambda:0)
            with patch.dict(os.environ,{"A7_ORGANIC_ENABLED":"1",
                    "A7_ORGANIC_CONFIG_SHA":sha,"A7_RUNTIME_TASK_TIMEOUT":"120"}), \
                 patch.object(worker,"drive_enabled",return_value=False), \
                 patch.object(worker,"neural_enabled",return_value=False), \
                 patch.object(worker,"start_process",side_effect=launch), \
                 patch.object(Schedule,"config_ok",return_value=True), \
                 patch("a7_runtime.organic_campaign.available_memory",return_value=True), \
                 patch.object(campaign,"plan",return_value=steps), \
                 patch.object(campaign.subprocess,"run",side_effect=train):
                queue=Queue(root/"queue");queue.initialize()
                config_path=queue.root/"organic-input"/"campaign.json"
                config_path.parent.mkdir()
                config_path.write_bytes(campaign.surface.canonical(config))
                first=worker.Worker(queue,root/"status.json",root/"health.json")
                # Crash at the first attempted state write: mkdir and flock
                # occurred, but neither state nor any training result exists.
                with patch.object(campaign,"atomic_json",side_effect=SystemExit(137)):
                    first.schedule(0)
                output=first.organic.output
                self.assertTrue(output.is_dir())
                self.assertFalse((output/"state.json").exists())
                self.assertEqual(set(p.name for p in output.iterdir()),{".lock"})
                self.assertEqual(calls,[])
                self.assertEqual(queue.summary()["running"],1)
                # Simulate serve() recovery after the dead worker is gone.
                queue.recover()
                self.assertEqual(queue.summary()["running"],0)
                with queue.transaction() as conn:
                    conn.execute("UPDATE organic_schedule SET next_at=0")
                second=worker.Worker(queue,root/"status.json",root/"health.json")
                self.assertIn("--resume",second.organic.arguments())
                second.schedule(0)
                second.monitor_task(1)
                self.assertEqual(calls,["fit"])
                self.assertEqual(second.organic.status()["completed"],1)
                self.assertEqual(second.organic.status()["state"],"waiting")
                checkpoint=output/(steps[0]["id"]+".json")
                before=checkpoint.read_bytes(); stamp=checkpoint.stat().st_mtime_ns
                with queue.transaction() as conn:
                    conn.execute("UPDATE organic_schedule SET next_at=0")
                second.schedule(6)
                second.monitor_task(7)
                self.assertEqual(calls,["fit","evaluate"])
                self.assertEqual(second.organic.status()["state"],"completed")
                self.assertEqual(second.organic.status()["completed"],2)
                self.assertEqual(checkpoint.read_bytes(),before)
                self.assertEqual(checkpoint.stat().st_mtime_ns,stamp)
                self.assertEqual(queue.summary()["running"],0)

    def test_worker_reports_invalid_state_and_preserves_existing_weights(self):
        from a7_runtime import worker
        from visitor_forge_2d import organic_training_campaign as campaign
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            config={"schema":campaign.SCHEMA,"corpus":{"path":str(root/"corpus")},
                    "surfaceBatches":{},"timeoutSeconds":30}
            raw=campaign.surface.canonical(config)
            sha=campaign.surface.digest(raw)
            def launch(module,*,args,**kwargs):
                with patch.object(campaign.sys,"argv",[module,*args]):
                    try:
                        campaign.main()
                    except SystemExit as exc:
                        code=exc.code
                        return SimpleNamespace(poll=lambda:code)
                return SimpleNamespace(poll=lambda:0)
            steps=[{"id":"wood-v1-surface-fit","module":"organic_surface_training",
                    "args":["fit"],"needs":None}]
            with patch.dict(os.environ,{"A7_ORGANIC_ENABLED":"1",
                    "A7_ORGANIC_CONFIG_SHA":sha,"A7_RUNTIME_TASK_TIMEOUT":"120"}), \
                 patch.object(worker,"drive_enabled",return_value=False), \
                 patch.object(worker,"neural_enabled",return_value=False), \
                 patch.object(worker,"start_process",side_effect=launch), \
                 patch("a7_runtime.organic_campaign.available_memory",return_value=True), \
                 patch.object(campaign,"plan",return_value=steps), \
                 patch.object(campaign.subprocess,"run") as train:
                queue=Queue(root/"queue");queue.initialize()
                config_path=queue.root/"organic-input"/"campaign.json"
                config_path.parent.mkdir();config_path.write_bytes(raw)
                runner=worker.Worker(queue,root/"status.json",root/"health.json")
                output=runner.organic.output;output.mkdir(parents=True)
                weight=output/"wood-v1-surface-fit.json"
                weight.write_bytes(b"prior weights")
                runner.schedule(0);runner.monitor_task(1)
                self.assertEqual(runner.organic.status()["state"],"invalid_state")
                self.assertEqual(queue.summary()["running"],0)
                self.assertEqual(weight.read_bytes(),b"prior weights")
                self.assertFalse((output/"state.json").exists())
                train.assert_not_called()
