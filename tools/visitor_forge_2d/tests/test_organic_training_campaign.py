import unittest
from unittest.mock import patch
from pathlib import Path
from tempfile import TemporaryDirectory
from visitor_forge_2d import organic_training_campaign as c


class OrganicCampaignTests(unittest.TestCase):
    def test_atomic_state(self):
        with TemporaryDirectory() as temp:
            p=Path(temp)/"state.json"
            c.atomic_json(p,{"status":"running"})
            self.assertEqual(c.bridge.strict_json(p.read_bytes()),{"status":"running"})
            c.atomic_json(p,{"status":"completed"})
            self.assertEqual(c.bridge.strict_json(p.read_bytes()),{"status":"completed"})
            self.assertFalse((p.parent/".state.json.tmp").exists())

    def test_bad_profile_fails_before_input_read(self):
        spec={"schema":c.SCHEMA,"corpus":{},"surfaceBatches":{},
              "profiles":["unsupported"],"evaluationSeed":729,"timeoutSeconds":120}
        with self.assertRaisesRegex(ValueError,"profiles"):
            c.plan(spec)

    def test_missing_state_with_existing_weights_is_rejected(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            weight=root/"wood-v1-surface-fit.json"
            weight.write_bytes(b"prior weights")
            with self.assertRaisesRegex(c.InvalidCampaignState,"existing campaign artifacts"):
                c.restore_state(root,{})
            self.assertEqual(weight.read_bytes(),b"prior weights")
            self.assertFalse((root/"state.json").exists())

    def test_invalid_state_is_not_replaced(self):
        with TemporaryDirectory() as temp:
            root=Path(temp); state=root/"state.json"
            state.write_bytes(b"{broken")
            with self.assertRaises(c.InvalidCampaignState):
                c.restore_state(root,{})
            self.assertEqual(state.read_bytes(),b"{broken")

    def test_initial_temporary_state_can_be_reconciled(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            initial={"schema":c.STATE,"completed":{}}
            pending=root/".state.json.tmp"
            pending.write_bytes(c.surface.canonical(initial)+b"\n")
            self.assertEqual(c.restore_state(root,initial),initial)
            self.assertTrue((root/"state.json").is_file())
            self.assertFalse(pending.exists())

    def test_unreconciled_temporary_state_is_preserved(self):
        with TemporaryDirectory() as temp:
            root=Path(temp); pending=root/".state.json.tmp"
            pending.write_bytes(b"{")
            with self.assertRaises(c.InvalidCampaignState):
                c.restore_state(root,{})
            self.assertEqual(pending.read_bytes(),b"{")
            self.assertFalse((root/"state.json").exists())

    def test_exclusive_lock_blocks_concurrent_recovery(self):
        with TemporaryDirectory() as temp:
            root=Path(temp)
            with c.exclusive(root):
                with self.assertRaises(BlockingIOError):
                    with c.exclusive(root):
                        self.fail("unexpected concurrent lock")
