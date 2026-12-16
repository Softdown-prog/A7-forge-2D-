import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import npc_learning as ml, npc_session as ns


class LearningTest(unittest.TestCase):
    def test_probe(self):
        rows = ml.evaluate()
        self.assertEqual(len(rows), 48)
        self.assertFalse(any(r["seen"] for r in rows if r["transfer"]))
        self.assertTrue(all(r["codeOK"] and r["toolOK"] for r in rows if not r["transfer"]))

    def test_unknown(self):
        result = ml.infer(ml.fit(), "step", "xyzxyz")
        self.assertEqual(result, dict(code=None, tool=None))

    def test_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            db = root / "state.db"
            folder = root / "tools/terrania/handoffs/aela"
            folder.mkdir(parents=True)
            recipe = folder / "aela.recipe.json"
            good = b"{}"
            pins = {"aela": {recipe.name: ns.sha256(good).hexdigest()}}
            with patch.dict(ns.ctx.op.PINS, pins):
                state = ns.session(db, "start", root=root, turns=["ver ficha da Aela"] * 3)

                def run(cmd):
                    nonlocal state
                    state = ns.session(db, cmd, expected=state["token"])

                recipe.write_bytes(b"bad")
                run("step")
                self.assertIsNone(ns.session(db, "advise")["experience"])
                with self.assertRaises(ValueError):
                    run("recover")
                run("replan")
                recipe.write_bytes(good)
                run("step")
                source = state["revision"]
                recipe.write_bytes(b"bad")
                run("step")
                self.assertEqual(ns.session(db, "advise")["experience"], source)
                with patch.object(ml, "advise", return_value={"consensus": False}):
                    with self.assertRaises(ValueError):
                        run("recover")
                run("recover")
                self.assertEqual(state["status"], "blocked")
                self.assertEqual(len(state["done"]), 1)
                recipe.write_bytes(good)
                run("recover")
                self.assertEqual(state["lastRecovery"]["sourceRevision"], source)
                self.assertTrue(state["lastRecovery"]["success"])
                self.assertEqual(len(state["done"]), 2)
                self.assertEqual(state["status"], "waiting")
                self.assertNotIn("outbox", state)

    @unittest.skipUnless(os.environ.get("A7_CH_ROOT"), "CH checkout unavailable")
    def test_local_ch_outbox(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "pilot.db"
            state = ns.session(db, "start", root=os.environ["A7_CH_ROOT"],
                               turns=["ver ficha da Aela e depois preparar pedido"])
            for command in ("step", "step", "stage"):
                state = ns.session(db, command, expected=state["token"], asset="aela")
                self.assertNotIn("failure", state)
            request = ns.session(db, "request", asset="aela")
            self.assertEqual(request["jobId"], "aela.a7." + state["sessionId"])
            self.assertEqual(request["contract"], "CH_TERRANIA_BAKE_REQUEST_V2")
