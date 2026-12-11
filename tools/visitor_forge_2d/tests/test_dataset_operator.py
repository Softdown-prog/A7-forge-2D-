"""Contract tests with an injected transport; not evidence of live integration."""
import base64
from copy import deepcopy
import hashlib
import io
import unittest

from PIL import Image
from visitor_forge_2d import dataset_operator as op


def plan():
    return {"schema": op.PLAN, "intent": "two-layer study", "size": 96, "supersample": 2,
            "layers": [
                {"id": "base", "family": "rectangle",
                 "parameters": {"origin": [.2, .2], "width": .5, "height": .5},
                 "style": {"fill": [90, 60, 30, 255], "stroke": None, "stroke_width": 0},
                 "offset": [0, 0], "opacity": 1, "visible": True},
                {"id": "gem", "family": "circle",
                 "parameters": {"center": [.5, .5], "radius": .2},
                 "style": {"fill": [30, 90, 200, 255], "stroke": None, "stroke_width": 0},
                 "offset": [0, 0], "opacity": 1, "visible": True}]}


class Fixture:
    def __init__(self):
        self.calls = []
        self.bad = None

    def __call__(self, endpoint, payload):
        self.calls.append(endpoint)
        if endpoint == op.CAPABILITIES:
            return {"api_version": 1, "automatic_promotion": False, "version": "fixture",
                    "geometry_authoring": {"schema": op.GEOMETRY, "endpoint": op.AUTHOR,
                        "raster": False, "foundation": {"program": op.PROGRAM, "families": {
                        "rectangle": ["origin", "width", "height"], "circle": ["center", "radius"]}}},
                    "foundation_composition": {"schema": op.COMPOSITION, "resultSchema": op.PREVIEW,
                        "endpoint": op.RENDER, "persistent": False, "families": ["rectangle", "circle"],
                        "sizeRange": [32, 1024], "supersamples": [1, 2, 4]}}
        if endpoint == op.AUTHOR:
            family = payload["source"]["family"]
            params = payload["source"]["parameters"]
            commands = ([{"op": "rect", "args": params["origin"] + [params["width"], params["height"]]}]
                        if family == "rectangle" else [{"op": "arc", "args": params["center"] +
                        [params["radius"], 0, 6.283185307179586, False]}, {"op": "closePath", "args": []}])
            program = {"schema": op.PROGRAM, "coordinates": "normalized_xy_y_down", "commands": commands}
            return {"schema": op.GEOMETRY, "kernel": "foundation", "art_approved": False,
                    "training_approved": False, "result": {"family": family, "program": program,
                    "program_sha256": "bad" if self.bad == "program" else op.digest(program)}}
        b = io.BytesIO()
        Image.new("RGBA", (96, 96), (0, 0, 0, 0) if self.bad == "empty" else (10, 20, 30, 255)).save(b, "PNG")
        raw = b.getvalue()
        result = {"schema": op.PREVIEW, "status": "review_required", **op.FLAGS,
                  "recipe": deepcopy(payload), "recipe_sha256": op.digest(payload),
                  "image": {"media_type": "image/png", "bytes": len(raw),
                            "sha256": hashlib.sha256(raw).hexdigest(),
                            "png_base64": base64.b64encode(raw).decode()}}
        if self.bad == "image":
            result["image"]["sha256"] = "bad"
        if self.bad == "approval":
            result["art_approved"] = True
        if self.bad == "recipe":
            result["recipe"]["size"] = 128
        return result


class OperatorTests(unittest.TestCase):
    def test_two_layers_and_receipt(self):
        p = plan()
        f = Fixture()
        receipt, recipe, raw = op.execute(p, op.validate(p), f)
        self.assertEqual(f.calls, [op.CAPABILITIES, op.AUTHOR, op.AUTHOR, op.RENDER])
        self.assertEqual([l["id"] for l in recipe["layers"]], ["base", "gem"])
        self.assertEqual(receipt["recipe_sha256"], op.digest(recipe))
        self.assertEqual(receipt["png_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertFalse(receipt["learned_policy"])
        self.assertTrue(all(receipt[k] is False for k in op.FLAGS))

    def test_changed_plan_blocks_before_network(self):
        p = plan()
        sha = op.validate(p)
        p["layers"][0]["opacity"] = .5
        f = Fixture()
        with self.assertRaises(ValueError):
            op.execute(p, sha, f)
        self.assertEqual(f.calls, [])

    def test_unsupported_late_layer_blocks_authoring(self):
        p = plan()
        p["layers"][1]["family"] = "unknown"
        f = Fixture()
        with self.assertRaises(ValueError):
            op.execute(p, op.validate(p), f)
        self.assertEqual(f.calls, [op.CAPABILITIES])

    def test_reject_invalid_receipts(self):
        for error in ("program", "image", "approval", "recipe", "empty"):
            with self.subTest(error=error):
                p, f = plan(), Fixture()
                f.bad = error
                with self.assertRaises(ValueError):
                    op.execute(p, op.validate(p), f)
                if error == "program":
                    self.assertNotIn(op.RENDER, f.calls)

    def test_duplicate_id_and_nonfinite(self):
        p = plan()
        p["layers"][1]["id"] = "base"
        with self.assertRaises(ValueError):
            op.validate(p)
        p = plan()
        p["layers"][0]["parameters"]["width"] = float("nan")
        with self.assertRaises(ValueError):
            op.validate(p)

    def test_transport_policy(self):
        for origin in ("http://example.com", "https://user:secret@example.com",
                       "https://example.com/path", "file:///tmp"):
            with self.subTest(origin=origin), self.assertRaises(ValueError):
                op.DatasetClient(origin, "x" * 24)
        client = op.DatasetClient("http://127.0.0.1:8765", "x" * 24)
        with self.assertRaises(ValueError):
            client("/api/v1/jobs", {})

    def test_strict_json(self):
        for raw in (b'{"a":1,"a":2}', b'{"a":NaN}'):
            with self.assertRaises(ValueError):
                op.strict_json(raw)


    def test_foundation_preparation(self):
        from visitor_forge_2d import foundation_geometry_training as trainer
        from pathlib import Path
        model = {"schema": trainer.MODEL, "datasetRevisionExpected": trainer.REVISION,
                 "trainerSha256": trainer.digest(Path(trainer.__file__).read_bytes()),
                 "corpusSha256": "1" * 64, "trainManifestSha256": "2" * 64,
                 **trainer.FLAGS, "families": {}}
        for family in trainer.SUPPORTED:
            n = len(trainer.BOUNDS[family])
            model["families"][family] = {"count": 20, "alpha": [3.] * n,
                                         "beta": [3.] * n,
                                         "groups": [.25] * 4 if family == "cubic" else [1., 0., 0., 0.]}
        raw = op.canonical(model)
        sha = hashlib.sha256(raw).hexdigest()
        j = plan()
        j.update(schema=op.FOUNDATION_JOB, seed=729)
        j["layers"][1]["parameters"] = None
        before = deepcopy(j)
        p, report = op.prepare_foundation(j, raw, sha)
        self.assertEqual(j, before)
        self.assertEqual(p["layers"][0], j["layers"][0])
        self.assertEqual(report["decisions"][1]["source"], "foundation_distribution")
        self.assertEqual(report["model_sha256"], sha)
        self.assertEqual(report["plan_sha256"], op.validate(p))
        self.assertFalse(report["learned_tool_selection"])
        self.assertEqual(op.prepare_foundation(j, raw, sha), (p, report))
        f = Fixture()
        receipt, recipe, _ = op.execute(p, report["plan_sha256"], f)
        self.assertEqual(receipt["plan_sha256"], report["plan_sha256"])
        self.assertEqual(recipe["layers"][1]["program"]["commands"][0]["args"][:2],
                         p["layers"][1]["parameters"]["center"])
        with self.assertRaises(ValueError):
            op.prepare_foundation(j, raw, "0" * 64)
        goal = deepcopy(j)
        goal["schema"] = op.GOAL
        for layer, shape in zip(goal["layers"], (
                {"topology": "closed", "boundary": "linear", "corners": 4, "right_angles": True},
                {"topology": "closed", "boundary": "elliptic", "axes": "equal"})):
            del layer["family"]
            layer["shape"] = shape
        prepared, routing = op.prepare_goal(goal, raw, sha)
        self.assertEqual(prepared, p)
        self.assertEqual(routing["preparation"], report)
        self.assertEqual(routing["routes"][1]["parameter_source"], "foundation_distribution")
        j["layers"][1]["family"] = "triangle"
        with self.assertRaises(ValueError):
            op.prepare_foundation(j, raw, sha)



    def test_goal_routing_exact_and_preserved(self):
        p = plan()
        g = deepcopy(p)
        g.update(schema=op.GOAL, seed=2026)
        for layer, shape in zip(g["layers"], (
                {"topology": "closed", "boundary": "linear", "corners": 4, "right_angles": True},
                {"topology": "closed", "boundary": "elliptic", "axes": "equal"})):
            del layer["family"]
            layer["shape"] = shape
        original = deepcopy(g)
        prepared, routing = op.prepare_goal(g)
        self.assertEqual(g, original)
        self.assertEqual(prepared, p)
        self.assertEqual([r["family"] for r in routing["routes"]], ["rectangle", "circle"])
        self.assertEqual(routing["plan_sha256"], op.validate(prepared))
        self.assertEqual(routing["policy"], "topology_rules_v1")
        self.assertFalse(routing["learned_tool_selection"])
        f = Fixture()
        receipt, _, _ = op.execute(prepared, routing["plan_sha256"], f)
        self.assertEqual(receipt["plan_sha256"], routing["plan_sha256"])

    def test_goal_routing_all_families(self):
        cases = [
            ({"topology": "point"}, "point", {"position": [.5, .5]}),
            ({"topology": "open", "boundary": "linear", "segments": 1},
             "segment", {"start": [.2, .2], "end": [.8, .8]}),
            ({"topology": "open", "boundary": "linear", "segments": "multiple"},
             "polyline", {"vertices": [[.2, .2], [.5, .8], [.8, .2]]}),
            ({"topology": "open", "boundary": "bezier", "degree": 2},
             "quadratic", {"control_points": [[.2, .2], [.5, .8], [.8, .2]]}),
            ({"topology": "open", "boundary": "bezier", "degree": 3},
             "cubic", {"control_points": [[.2, .2], [.4, .8], [.6, .8], [.8, .2]]}),
            ({"topology": "closed", "boundary": "elliptic", "axes": "equal"},
             "circle", {"center": [.5, .5], "radius": .2}),
            ({"topology": "closed", "boundary": "elliptic", "axes": "independent"},
             "ellipse", {"center": [.5, .5], "radii": [.2, .1], "angle": 0}),
            ({"topology": "closed", "boundary": "linear", "corners": 4, "right_angles": True},
             "rectangle", {"origin": [.2, .2], "width": .5, "height": .5}),
            ({"topology": "closed", "boundary": "linear", "corners": 3},
             "triangle", {"vertices": [[.2, .2], [.5, .8], [.8, .2]]}),
            ({"topology": "closed", "boundary": "linear", "regular": True, "corners": "5-10"},
             "regular_polygon", {"center": [.5, .5], "radius": .2, "angle": 0, "sides": 6}),
        ]
        for shape, family, params in cases:
            with self.subTest(family=family):
                g = plan()
                g.update(schema=op.GOAL, seed=1, layers=g["layers"][:1])
                layer = g["layers"][0]
                del layer["family"]
                layer.update(shape=shape, parameters=params)
                if shape["topology"] != "closed":
                    layer["style"] = {"fill": None, "stroke": [255, 0, 0, 255], "stroke_width": 2}
                prepared, routing = op.prepare_goal(g)
                self.assertEqual(prepared["layers"][0]["family"], family)
                self.assertEqual(prepared["layers"][0]["parameters"], params)
                self.assertEqual(routing["routes"][0]["parameter_source"], "explicit")

    def test_goal_rejects_ambiguity_and_missing_model(self):
        g = plan()
        g.update(schema=op.GOAL, seed=1, layers=g["layers"][1:])
        layer = g["layers"][0]
        del layer["family"]
        layer["shape"] = {"topology": "closed", "boundary": "elliptic", "axes": "equal"}
        for shape in ({"topology": "closed", "boundary": "elliptic"},
                      {**layer["shape"], "texture": "gold"}):
            wrong = deepcopy(g)
            wrong["layers"][0]["shape"] = shape
            with self.assertRaises(ValueError):
                op.prepare_goal(wrong)
        wrong = deepcopy(g)
        wrong["layers"][0]["parameters"] = {"radius": .2}
        with self.assertRaises(ValueError):
            op.prepare_goal(wrong)
        layer["parameters"] = None
        with self.assertRaises(ValueError):
            op.prepare_goal(g)


if __name__ == "__main__":
    unittest.main()
