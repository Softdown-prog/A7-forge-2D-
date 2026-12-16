import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import npc_context as ctx


class ContextTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.intent = ctx.op.train()
        cls.context = ctx.train()

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        pins = {}
        for asset in ("aela", "mira"):
            target = self.root / "tools/terrania/handoffs" / asset
            target.mkdir(parents=True)
            name = asset + ".recipe.json"
            (target / name).write_bytes(b"{}")
            pins[asset] = {name: ctx.op.sha256(b"{}").hexdigest()}
        mock = patch.dict(ctx.op.PINS, pins)
        mock.start()
        self.addCleanup(mock.stop)

    def plan(self, *turns, asset=None):
        return ctx.propose(self.root, list(turns), asset, intent=self.intent, context=self.context)

    def test_order_and_rebinding(self):
        result = self.plan("ver ficha da Aela e depois preparar pedido para ela",
                           "faz o mesmo para Mira")
        steps = result["steps"]
        self.assertEqual([s["dependsOn"] for s in steps], [[], [1], [2]])
        self.assertEqual([s["turn"] for s in steps], [1, 1, 2])
        self.assertNotIn("candidate", steps[0]["proposal"])
        self.assertEqual([s["proposal"]["candidate"]["assetId"] for s in steps[1:]],
                         ["aela", "mira"])
        self.assertTrue(result["reviewRequired"])

    def test_same_words_different_actions(self):
        for command, action in (("ver ficha", "inspect"), ("preparar pedido", "prepare")):
            result = self.plan(command, "repete para Mira", asset="aela")
            self.assertEqual(result["steps"][1]["proposal"]["decision"], action)

    def test_missing_context_and_no_leakage(self):
        self.plan("ver ficha da Aela")
        for phrase in ("repete para Mira", "ver ficha dela", "ver ficha de fulano"):
            self.assertEqual(self.plan(phrase)["status"], "clarify")

    def test_no_partial_or_read(self):
        with patch.object(ctx.op, "plan", side_effect=AssertionError):
            for phrase in ("não faz igual", "publique", "preparar pedido para outro",
                           "ver ficha da Mira ou da Aela", "repita e execute"):
                result = self.plan("ver ficha da Aela", phrase)
                self.assertEqual(result["steps"], [])
                self.assertEqual(result["status"], "clarify")

    def test_duplicate(self):
        result = self.plan("preparar pedido da Aela", "repita")
        self.assertEqual(result["status"], "duplicate_job")
        self.assertFalse(result["steps"])

    def test_model_disagreement(self):
        with patch.object(ctx, "predict", return_value="prepare"):
            self.assertEqual(self.plan("ver ficha da Aela", "repete")["status"], "clarify")

    def test_limits(self):
        for turns in ([], ["ver ficha da Aela"] * 9, ["a" * 257], ["ver ficha da Aela;" * 9]):
            with self.assertRaises(ValueError):
                self.plan(*turns)

    def test_paired_evaluation(self):
        self.assertFalse(set(ctx.PROBE + ctx.NEGATIVE) & set(ctx.REPEAT + ctx.STOP))
        for row in ctx.evaluate():
            self.assertEqual(row["total"], 24)
            self.assertEqual(row["seen"], 3)
            self.assertGreater(row["correct"]["contextual"], row["correct"]["masked"])

    def test_modified_recipe(self):
        (self.root / "tools/terrania/handoffs/mira/mira.recipe.json").write_bytes(b"x")
        with self.assertRaises(ValueError):
            self.plan("ver ficha da Aela", "repita para Mira")


@unittest.skipUnless(os.environ.get("A7_CH_ROOT"), "requires CH checkout")
class RealCatalogTest(unittest.TestCase):
    def test_sequence(self):
        result = ctx.propose(os.environ["A7_CH_ROOT"],
                             ["ver ficha da Aela e depois preparar pedido dela",
                              "faz o mesmo para Mira"])
        self.assertEqual(result["steps"][2]["proposal"]["candidate"]["jobId"], "mira.npc-v2.001")
