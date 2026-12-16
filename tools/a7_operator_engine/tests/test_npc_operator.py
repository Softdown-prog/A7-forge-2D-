import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools.a7_operator_engine import npc_operator as op


class OperatorTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.net = op.train()

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.folder = self.root / "tools/terrania/handoffs/aela"
        self.folder.mkdir(parents=True)
        self.wrapper = self.folder / "aela.py"
        self.wrapper.write_bytes(b"raise AssertionError()")
        recipe = self.folder / "aela.recipe.json"
        recipe.write_bytes(b'{"assetId":"aela"}')
        pins = {p.name: op.sha256(p.read_bytes()).hexdigest() for p in (recipe, self.wrapper)}
        mock = patch.dict(op.PINS, {"aela": pins})
        mock.start()
        self.addCleanup(mock.stop)

    def plan(self, text, asset="aela"):
        return op.plan(self.net, text, asset, self.root)

    def test_inspect_only(self):
        data = self.plan("ver ficha")
        self.assertEqual(data["decision"], "inspect")
        self.assertNotIn("candidate", data)

    def test_prepare(self):
        data = self.plan("preparar pedido")
        self.assertTrue(data["reviewRequired"])
        self.assertEqual(data["candidate"]["jobId"], "aela.npc-v2.001")
        self.assertEqual(len(list(self.folder.iterdir())), 2)

    def test_refusal_before_read(self):
        self.wrapper.unlink()
        for text in ("não preparar pedido", "conferir e preparar pedido", "",
                     "preparar pedido e publicar", "executar comando"):
            self.assertEqual(self.plan(text)["decision"], "abstain")

    def test_unknown(self):
        with self.assertRaises(ValueError):
            self.plan("ver ficha", "../aela")

    def test_changed(self):
        self.wrapper.write_text("changed")
        with self.assertRaises(ValueError):
            self.plan("preparar pedido")

    def test_link(self):
        target = self.wrapper.rename(self.root / "other")
        self.wrapper.symlink_to(target)
        with self.assertRaises(ValueError):
            self.plan("ver ficha")

    def test_disagreement(self):
        with patch.object(op, "suggest", return_value="inspect"):
            self.assertEqual(self.plan("preparar pedido")["decision"], "abstain")

    def test_holdout(self):
        rows = op.evaluate(self.net)["cases"]
        trained = {s for group in op.TRAIN.values() for s in group}
        self.assertFalse(trained.intersection(r["text"] for r in rows))
        self.assertEqual(len(rows), 12)

    def test_review(self):
        def save(name, data):
            raw = data if isinstance(data, bytes) else json.dumps(data).encode()
            (self.root / name).write_bytes(raw)
            return op.sha256(raw).hexdigest()

        def record(kind, **fields):
            return dict(assetId="aela", contract="CH_TERRANIA_" + kind + "_V2",
                        promotion="candidate-not-approved", **fields)

        views = ["front", "back", "side", "west"]
        from io import BytesIO
        from PIL import Image
        buf = BytesIO()
        Image.new("RGBA", (768, 384)).save(buf, format="PNG")
        png = buf.getvalue()
        sheet = dict(views=views, poses=32, size=[768, 384], layoutVersion=2,
                     bytes=len(png), sha256=save("aela.png", png))
        geo = record("GEOMETRY_PREFLIGHT", status="pass", layoutVersion=2,
                     poses={f"{v}_{i}.png": {} for v in views for i in range(8)})
        audit = record("VISUAL_AUDIT", status="review-required", sheet=sheet,
                       flags=[{"code": "SUBTLE_WINDUP"}])
        evidence = dict(geometrySha256=save("geometry-preflight.json", geo),
                        visualSha256=save("visual-audit.json", audit))
        report = record("CANDIDATE_SHEET", status="pass", layoutVersion=2,
                        reviewEvidence=evidence, sheet=sheet, rows=views)
        pin = save("report.json", report)
        result = op.review(self.root, "aela", pin)
        self.assertEqual(result["flags"], audit["flags"])
        self.assertTrue(result["reviewRequired"])
        with self.assertRaises(ValueError):
            op.review(self.root, "aela", "0" * 64)
        save("aela.png", b"wrong")
        with self.assertRaises(ValueError):
            op.review(self.root, "aela", pin)


@unittest.skipUnless(os.environ.get("A7_CH_ROOT"), "requires CH Blender checkout")
class CatalogTest(unittest.TestCase):
    def test_all_handoffs(self):
        net = op.train()
        self.assertEqual(len(op.PINS), 33)
        for asset in op.PINS:
            result = op.plan(net, "preparar pedido", asset, os.environ["A7_CH_ROOT"])
            self.assertEqual(result["recipe"]["assetId"], asset)
            self.assertEqual(result["candidate"]["assetId"], asset)


class IntentEvaluationTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.net = op.train()

    def test_separate_phrases(self):
        seen = set()
        for group in (op.TRAIN, op.HELD_OUT, *op.CHALLENGE.values(), *op.PROBE.values()):
            for texts in group.values():
                for text in texts:
                    key = " ".join(op.normalize(text).split())
                    self.assertNotIn(key, seen)
                    seen.add(key)
        self.assertEqual(sum(map(len, op.TRAIN.values())), 72)

    def test_legacy_commands(self):
        self.assertEqual(op.evaluate(self.net)["correct"]["decision"], 12)

    def test_informal_requests(self):
        for text, intent in (("me mostra a ficha", "inspect"),
                             ("monta uma prancha pra mim", "prepare"),
                             ("PODERIA GERAR UM RASCUNHO?", "prepare")):
            with self.subTest(text=text):
                self.assertEqual(op.route(self.net, text)["decision"], intent)

    def test_reject_partial_matches_despite_neural_suggestion(self):
        with patch.object(op, "suggest", return_value="prepare"):
            for text in ("preparar pedido 2", "pedido preparar", "preparar pedido /",
                         "montar job depois", "não preparar pedido", "montar job e ver ficha"):
                result = op.route(self.net, text)
                self.assertEqual(result["decision"], "abstain")
                self.assertEqual(result["reason"], "unsupported_or_unclear")

    def test_input_limit_before_inference(self):
        with patch.object(op, "suggest", side_effect=AssertionError):
            self.assertEqual(op.route(self.net, "x" * 257)["reason"], "too_long")

    def test_counts_and_no_wrong_action(self):
        for families, expected in ((op.CHALLENGE, 48), (op.PROBE, 24)):
            data = op.challenge(self.net, families)
            self.assertEqual(data["total"], expected)
            for key, scores in data["metrics"].items():
                self.assertEqual(sum(scores.values()), expected)
                actions = [r for r in data["cases"] if r[key] not in ("abstain", r["expected"])]
                self.assertEqual(len(actions), scores["wrongAction"])
            self.assertEqual(data["metrics"]["decision"]["wrongAction"], 0)
            self.assertGreaterEqual(data["metrics"]["decision"]["correct"],
                                    48 if families is op.CHALLENGE else 18)


class CandidateTest(unittest.TestCase):
    def test_no_duplicate_phrases(self):
        groups = (op.CANDIDATE, op.HELD_OUT, *op.CHALLENGE.values(),
                  *op.PROBE.values(), *op.TRANSFER.values())
        phrases = [" ".join(op.normalize(s).split())
                   for group in groups for texts in group.values() for s in texts]
        self.assertEqual(len(phrases), len(set(phrases)))
        self.assertEqual(sum(map(len, op.CANDIDATE.values())), 108)

    def test_no_rule_in_neural_prediction(self):
        with patch.object(op, "rule", side_effect=AssertionError):
            net = op.train(candidate=True)
            self.assertEqual(op.suggest(net, "ver ficha"), "inspect")
            self.assertEqual(op.suggest(net, "não verificar o modelo"), "abstain")
        self.assertFalse(op.train().config["candidate"])

    def test_compare(self):
        runs = op.comparison()
        self.assertEqual(len(runs), 6)
        for run in runs:
            for suite in run["scores"].values():
                self.assertEqual(sum(suite["neural"].values()), suite["total"])
                self.assertEqual(len(suite["neuralErrors"]),
                                 suite["total"] - suite["neural"]["correct"])
            if run["candidate"]:
                transfer = run["scores"]["transfer"]
                self.assertEqual(transfer["neural"]["wrongAction"], 0)
                self.assertGreaterEqual(transfer["neural"]["correct"], 20)
                self.assertEqual(transfer["seenVectors"], 2)
