import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import npc_session as ns, npc_bridge as bridge


class BridgeTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.db = self.root / "state.db"
        directory = self.root / "tools/terrania/handoffs/aela"
        directory.mkdir(parents=True)
        self.recipe = directory / "aela.recipe.json"
        self.recipe.write_bytes(b"{}")
        pins = {"aela": {self.recipe.name: bridge.sha256(b"{}").hexdigest()}}
        m = patch.dict(bridge.op.PINS, pins)
        m.start()
        self.addCleanup(m.stop)
        s = ns.session(self.db, "start", root=self.root, turns=["preparar pedido da Aela"])
        self.state = ns.session(self.db, "step", expected=s["token"])

    def run_tool(self, tool, **kwargs):
        self.state = ns.session(self.db, tool, expected=self.state["token"], asset="aela", **kwargs)
        return self.state

    def test_stage(self):
        self.assertEqual(ns.session(self.db, "diagnose")["tool"], "stage")
        self.run_tool("stage")
        request = ns.session(self.db, "request", asset="aela")
        self.assertEqual(request["jobId"], "aela.a7." + self.state["sessionId"])
        self.assertEqual(ns.session(self.db, "diagnose")["tool"], "receive")
        with self.assertRaises(ValueError):
            self.run_tool("stage")

    def test_changed_source(self):
        self.recipe.write_bytes(b"tampered")
        self.run_tool("stage")
        self.assertEqual(self.state["diagnosis"]["tool"], "verify_handoff")
        self.assertNotIn("outbox", self.state)
        self.recipe.write_bytes(b"{}")
        self.assertEqual(self.run_tool("stage")["status"], "complete")

    def test_wrong_pin(self):
        self.run_tool("stage")
        (self.root / "artifact-manifest.json").write_bytes(b"{}")
        self.run_tool("receive", folder=self.root, pin="0"*64)
        self.assertEqual(self.state["diagnosis"]["tool"], "verify_hashes")
        self.assertEqual(self.state["status"], "bridge_blocked")

    def test_bad_manifest(self):
        self.run_tool("stage")
        raw = b'{"jobId":"old"}'
        (self.root / "artifact-manifest.json").write_bytes(raw)
        self.run_tool("receive", folder=self.root, pin=bridge.sha256(raw).hexdigest())
        self.assertEqual(self.state["diagnosis"]["tool"], "locate_matching_manifest")
        self.assertNotIn("review", self.state["outbox"]["aela"])

    def test_no_automatic_retry(self):
        for error in [PermissionError(), FileNotFoundError(), ValueError("unclear")]:
            self.assertFalse(bridge.diagnose(error, "step")["automaticRetry"])

    @unittest.skipUnless(os.environ.get("A7_AELA_OUTPUT"), "requires archived CH output")
    def test_archive_and_session_binding(self):
        folder = Path(os.environ["A7_AELA_OUTPUT"])
        pin = "b4436c2a8269f5b89bdf59cf13a2a7adcc60906c04ca63c15f8cf7166b9629a3"
        self.run_tool("stage")
        self.run_tool("receive", folder=folder, pin=pin)
        self.assertEqual(self.state["diagnosis"]["code"], "wrong_job")
        historical = dict(request=self.state["done"][0]["receipt"]["candidate"])
        bridge.receive(historical, folder, pin)
        self.assertTrue(historical["review"]["reviewRequired"])
        self.assertEqual(historical["review"]["flags"][0]["code"], "SUBTLE_WINDUP")
        # Simulate matching metadata locally. Never label this a new render.
        import shutil
        copy = self.root / "simulation"
        shutil.copytree(folder, copy)
        path = copy / "artifact-manifest.json"
        data = json.loads(path.read_bytes())
        data["jobId"] = self.state["outbox"]["aela"]["request"]["jobId"]
        path.write_text(json.dumps(data))
        pin = bridge.sha256(path.read_bytes()).hexdigest()
        sheet = copy / "aela.png"
        sheet.write_bytes(b"changed")
        self.run_tool("receive", folder=copy, pin=pin)
        self.assertEqual(self.state["diagnosis"]["code"], "integrity_error")
        shutil.copyfile(folder / "aela.png", sheet)
        self.run_tool("receive", folder=copy, pin=pin)
        self.assertEqual(ns.session(self.db, "diagnose")["tool"], "review_flagged_views")
        self.assertIn("review", self.state["outbox"]["aela"])
        with self.assertRaises(ValueError):
            self.run_tool("receive", folder=copy, pin=pin)
