import os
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
