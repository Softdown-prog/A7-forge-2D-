import unittest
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
