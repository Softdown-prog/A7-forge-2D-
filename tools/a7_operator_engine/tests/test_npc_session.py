import concurrent.futures
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import npc_session as ns


class SessionTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.db = self.root / "state.sqlite"
        pins = {}
        for asset in ("aela", "mira"):
            location = self.root / "tools/terrania/handoffs" / asset
            location.mkdir(parents=True)
            name = asset + ".recipe.json"
            (location / name).write_bytes(b"{}")
            pins[asset] = {name: ns.sha256(b"{}").hexdigest()}
        mock = patch.dict(ns.ctx.op.PINS, pins)
        mock.start()
        self.addCleanup(mock.stop)

    def start(self, text="ver ficha da Aela e depois preparar pedido"):
        return ns.session(self.db, "start", root=self.root, turns=[text])

    def step(self, state):
        return ns.session(self.db, "step", expected=state["token"])

    def test_restart_and_receipts(self):
        first = self.step(self.start())
        self.assertEqual(first, ns.session(self.db, "status"))
        second = self.step(first)
        self.assertEqual(second["status"], "complete")
        self.assertEqual(second["done"][0], first["done"][0])
        self.assertEqual(second["done"][1]["receipt"]["candidate"]["assetId"], "aela")
        with self.assertRaises(ValueError):
            self.step(second)

    def test_block_reinspect_resume(self):
        first = self.step(self.start())
        path = self.root / "tools/terrania/handoffs/aela/aela.recipe.json"
        path.write_bytes(b"bad")
        blocked = self.step(first)
        self.assertEqual(blocked["status"], "blocked")
        self.assertEqual(blocked["done"], first["done"])
        with self.assertRaises(ValueError):
            self.step(blocked)
        revised = ns.session(self.db, "replan", expected=blocked["token"])
        self.assertEqual([s["action"] for s in revised["pending"]], ["inspect", "prepare"])
        path.write_bytes(b"{}")
        last = self.step(self.step(revised))
        self.assertEqual(last["status"], "complete")
        self.assertEqual(last["done"][0], first["done"][0])
        history = ns.session(self.db, "history")
        self.assertEqual([r["completed"] for r in history], [0, 1, 1, 1, 2, 3])
        self.assertEqual(history[2]["status"], "blocked")

    def test_followup_uses_completed_action(self):
        first = self.step(self.start("preparar pedido da Aela"))
        later = ns.session(self.db, "replan", expected=first["token"], turns=["repete para Mira"])
        self.assertEqual(self.step(later)["done"][-1]["receipt"]["candidate"]["assetId"], "mira")

    def test_duplicate_and_invalid_revision_rollback(self):
        first = self.step(self.start("preparar pedido da Aela"))
        for text in ("repita", "publique"):
            with self.assertRaises(ValueError):
                ns.session(self.db, "replan", expected=first["token"], turns=[text])
        self.assertEqual(first, ns.session(self.db, "status"))

    def test_concurrency(self):
        state = self.start()
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            calls = [pool.submit(self.step, state) for _ in range(2)]
        self.assertEqual(sum(isinstance(c.exception(), ValueError) for c in calls), 1)
        self.assertEqual(len(ns.session(self.db, "status")["done"]), 1)

    def test_foreign_and_missing_token(self):
        first = self.start()
        self.db = self.root / "other.sqlite"
        self.start()
        with self.assertRaises(ValueError):
            self.step(first)
        with self.assertRaises(ValueError):
            ns.session(self.db, "step")

    def test_no_dispatch_during_planning(self):
        with patch.object(ns.ctx.op, "plan", side_effect=AssertionError):
            self.start()
            with self.assertRaises(FileExistsError):
                self.start()


@unittest.skipUnless(os.environ.get("A7_CH_ROOT"), "requires CH checkout")
class CatalogTest(unittest.TestCase):
    def test_real(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "state.db"
            state = ns.session(db, "start", root=os.environ["A7_CH_ROOT"],
                               turns=["ver ficha da Aela e depois preparar pedido", "repita para Mira"])
            for _ in range(3):
                state = ns.session(db, "step", expected=state["token"])
            self.assertEqual(state["status"], "complete")
            self.assertEqual(state["done"][-1]["receipt"]["candidate"]["jobId"], "mira.npc-v2.001")
