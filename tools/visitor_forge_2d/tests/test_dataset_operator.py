"""Contract tests with an injected transport; not evidence of live integration."""
import base64
from copy import deepcopy
import hashlib
import io
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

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
                        "rectangle": ["origin", "width", "height"], "circle": ["center", "radius"],
                        "ellipse": ["center", "radii", "angle"]}}},
                    "foundation_composition": {"schema": op.COMPOSITION, "resultSchema": op.PREVIEW,
                        "endpoint": op.RENDER, "persistent": False, "families": ["rectangle", "circle", "ellipse"],
                        "sizeRange": [32, 1024], "supersamples": [1, 2, 4]}}
        if endpoint == op.AUTHOR:
            family = payload["source"]["family"]
            params = payload["source"]["parameters"]
            if family == "rectangle":
                commands = [{"op": "rect", "args": params["origin"] + [params["width"], params["height"]]}]
            elif family == "circle":
                commands = [{"op": "arc", "args": params["center"] +
                             [params["radius"], 0, 6.283185307179586, False]},
                            {"op": "closePath", "args": []}]
            elif family == "ellipse":
                commands = [{"op": "ellipse", "args": params["center"] + params["radii"] +
                             [params["angle"], 0, 6.283185307179586, False]},
                            {"op": "closePath", "args": []}]
            else:
                raise ValueError("unsupported fixture family")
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
    def test_graphics_receipt_and_editable_attachment(self):
        layers = [{"id": name, "kind": "path", "opacity": 1, "visible": True,
                   "path": [["M", .1, .1], ["L", .4, .1], ["L", .1, .4], ["Z"]],
                   "fill": {"kind": "solid", "rgba": [10,20,30,255]}, "stroke": None}
                  for name in ("base", "gem", "background")]
        scene = {"schema": op.GRAPHICS, "size": 96, "layers": layers}
        request = {"schema": op.ATTACHMENT, "scene": scene, "parent_layers": ["base"],
                   "child_layers": ["gem"], "socket": [.1,.1], "plug": [.1,.1],
                   "pose": {"rotation_deg": 0, "translation": [0,0]}}
        caps = {"api_version": 1, "automatic_promotion": False, "version": "fixture",
                "graphics_core": {"schema": op.GRAPHICS, "endpoint": op.GRAPHICS_RENDER,
                "attachmentEndpoint": op.ATTACHMENT_RENDER, "attachmentSchema": op.ATTACHMENT,
                "editableAttachment": True, "persistent": False, "training": False,
                "pathBackendAvailable": True, "pathBackend": "skia-cpu", "skiaVersion": "138.0"}}
        png = io.BytesIO()
        Image.new("RGBA", (96,96), (10,20,30,255)).save(png, "PNG")
        raw = png.getvalue()
        bad = None
        calls = []
        def call(endpoint, payload):
            calls.append(endpoint)
            if endpoint == op.CAPABILITIES:
                return caps
            recipe = deepcopy(scene)
            if bad == "background":
                recipe["layers"][-1]["opacity"] = .25
            if bad == "order":
                recipe["layers"].reverse()
            answer = {"schema":"A7_GRAPHICS_PREVIEW_V1", "recipe":recipe,
                      "recipe_sha256":op.digest(recipe), "status":"review_required",
                      "backend":"skia-cpu+pillow", "skia_version":"138.0", **op.FLAGS,
                      "image":{"media_type":"image/png", "bytes":len(raw),
                               "sha256":hashlib.sha256(raw).hexdigest(),
                               "png_base64":base64.b64encode(raw).decode()}}
            if endpoint == op.ATTACHMENT_RENDER:
                answer["attachment"] = {"schema":op.ATTACHMENT, "anchor":[.1,.1],
                                        "request":payload, "request_sha256":op.digest(payload)}
            if bad == "anchor":
                answer["attachment"]["anchor"] = [.5,.5]
            if bad == "request":
                answer["attachment"]["request"]["pose"]["rotation_deg"] = 20
            if bad == "png":
                answer["image"]["sha256"] = "0"*64
            if bad == "flags":
                answer["training_approved"] = True
            return answer

        with self.assertRaises(ValueError):
            op.execute_graphics(request, "0"*64, call)
        self.assertEqual(calls, [])
        for item, endpoint in ((scene, op.GRAPHICS_RENDER), (request, op.ATTACHMENT_RENDER)):
            receipt, recipe, png = op.execute_graphics(item, op.check_graphics(item), call)
            self.assertEqual(calls[-2:], [op.CAPABILITIES, endpoint])
            self.assertEqual(receipt["request_sha256"], op.digest(item))
            self.assertEqual(recipe, scene)
            self.assertEqual(png, raw)
            self.assertFalse(receipt["training_eligible"])
        for bad in ("background", "order", "request", "anchor", "png", "flags"):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                op.execute_graphics(request, op.digest(request), call)
        caps["graphics_core"]["pathBackendAvailable"] = False
        calls.clear()
        with self.assertRaises(ValueError):
            op.execute_graphics(request, op.digest(request), call)
        self.assertEqual(calls, [op.CAPABILITIES])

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

    def test_goal_rejects_topology_cardinality_mismatch(self):
        cases = [
            ({"topology": "closed", "boundary": "linear", "regular": True, "corners": "5-10"},
             {"center": [.5, .5], "radius": .2, "angle": 0, "sides": 4}),
            ({"topology": "open", "boundary": "linear", "segments": "multiple"},
             {"vertices": [[.2, .2], [.8, .8]]}),
            ({"topology": "open", "boundary": "bezier", "degree": 2},
             {"control_points": [[.2, .2], [.4, .7], [.6, .7], [.8, .2]]}),
            ({"topology": "open", "boundary": "bezier", "degree": 3},
             {"control_points": [[.2, .2], [.5, .8], [.8, .2]]}),
            ({"topology": "closed", "boundary": "linear", "corners": 3},
             {"vertices": [[.2, .2], [.2, .8], [.8, .8], [.8, .2]]}),
        ]
        for shape, parameters in cases:
            with self.subTest(shape=shape):
                g = plan()
                g.update(schema=op.GOAL, seed=1, layers=g["layers"][:1])
                layer = g["layers"][0]
                del layer["family"]
                layer.update(shape=shape, parameters=parameters)
                if shape["topology"] == "open":
                    layer["style"] = {"fill": None, "stroke": [255, 0, 0, 255], "stroke_width": 2}
                with self.assertRaises(ValueError):
                    op.prepare_goal(g)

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



    def test_trajectory_success_chain_and_no_raw_png(self):
        p, f = plan(), Fixture()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "attempt.jsonl"
            with op.TrajectoryJournal(path) as journal:
                receipt, recipe, raw = op.execute(p, op.validate(p), f, journal=journal)
            rows = [op.strict_json(line) for line in path.read_bytes().splitlines()]
            self.assertEqual(rows[0]["event"], "attempt_started")
            self.assertEqual(rows[0]["data"]["plan"], p)
            self.assertEqual(rows[-1]["event"], "attempt_finished")
            self.assertEqual(rows[-1]["data"]["png_sha256"], receipt["png_sha256"])
            self.assertEqual([r["data"]["endpoint"] for r in rows if r["event"] == "tool_started"],
                             f.calls)
            self.assertEqual([r["data"]["layer_id"] for r in rows if r["event"] == "layer_verified"],
                             ["base", "gem"])
            previous = None
            for i, row in enumerate(rows):
                self.assertEqual(row["sequence"], i)
                self.assertEqual(row["previous_sha256"], previous)
                self.assertFalse(row["training_approved"])
                previous = row.pop("event_sha256")
                self.assertEqual(previous, op.digest(row))
            self.assertNotIn(b"png_base64", path.read_bytes())
            with self.assertRaises(FileExistsError):
                with op.TrajectoryJournal(path):
                    self.fail("journal must not overwrite")

    def test_trajectory_failure_is_persisted(self):
        p = plan()
        for failure, phase, kind in (("program", "author_layer", "contract_rejected"),
                                    ("image", "verify_preview", "contract_rejected"),
                                    ("transport", "author_layer", "transport_error")):
            with self.subTest(failure=failure), TemporaryDirectory() as tmp:
                f = Fixture()
                f.bad = failure
                path = Path(tmp) / "attempt.jsonl"

                def call(endpoint, payload):
                    if failure == "transport" and endpoint == op.AUTHOR:
                        raise TimeoutError("private endpoint or token must not be logged")
                    return f(endpoint, payload)

                with self.assertRaises((ValueError, TimeoutError)):
                    with op.TrajectoryJournal(path) as journal:
                        op.execute(p, op.validate(p), call, journal=journal)
                rows = [op.strict_json(line) for line in path.read_bytes().splitlines()]
                self.assertEqual(rows[-1]["event"], "attempt_failed")
                self.assertEqual(rows[-1]["data"]["phase"], phase)
                self.assertEqual(rows[-1]["data"]["failure"], kind)
                self.assertFalse(rows[-1]["data"]["training_approved"])
                self.assertNotIn("attempt_finished", [r["event"] for r in rows])
                self.assertNotIn(b"private endpoint", path.read_bytes())
                if failure == "program":
                    self.assertNotIn(op.RENDER, f.calls)

    def test_trajectory_bad_plan_does_not_issue_calls(self):
        p, f, events = plan(), Fixture(), []
        with self.assertRaises(ValueError):
            op.execute(p, "0" * 64, f, journal=lambda *event: events.append(event))
        self.assertEqual(f.calls, [])
        self.assertEqual(events, [])



    def test_audit_trajectory_and_candidate(self):
        p = plan()
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            journal_path = root / "attempt.jsonl"
            with op.TrajectoryJournal(journal_path) as journal:
                receipt, recipe, png = op.execute(p, op.validate(p), Fixture(), journal=journal)
            raw = journal_path.read_bytes()
            report = op.audit_trajectory(raw)
            self.assertEqual(report["status"], "review_required")
            self.assertEqual(report["verified_layers"], 2)
            self.assertEqual(report["tool_calls"], 4)
            self.assertFalse(report["artifacts_verified"])
            self.assertFalse(report["training_eligible"])
            for name, data in (("plan.json", p), ("recipe.json", recipe), ("receipt.json", receipt)):
                (root / name).write_bytes(op.canonical(data))
            (root / "candidate.png").write_bytes(png)
            self.assertTrue(op.audit_trajectory(raw, root)["artifacts_verified"])
            (root / "candidate.png").write_bytes(png + b"x")
            with self.assertRaises(ValueError):
                op.audit_trajectory(raw, root)

    def test_audit_partial_and_failure(self):
        p, f = plan(), Fixture()
        f.bad = "program"
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "failed.jsonl"
            with self.assertRaises(ValueError):
                with op.TrajectoryJournal(path) as journal:
                    op.execute(p, op.validate(p), f, journal=journal)
            raw = path.read_bytes()
            report = op.audit_trajectory(raw)
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["phase"], "author_layer")
            self.assertEqual(report["verified_layers"], 0)
            self.assertEqual(report["failure"], "contract_rejected")
            prefix = b"\n".join(raw.splitlines()[:-1]) + b"\n"
            self.assertEqual(op.audit_trajectory(prefix)["status"], "incomplete")
            self.assertTrue(op.audit_trajectory(prefix + b'{"unfinished"')["torn_tail"])
            self.assertEqual(op.audit_trajectory(b"")["status"], "incomplete")
            with self.assertRaises(ValueError):
                op.audit_trajectory(raw + b"trailing")

    def test_audit_rejects_mutation_and_rehashed_invalid_order(self):
        p = plan()
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "attempt.jsonl"
            with op.TrajectoryJournal(path) as journal:
                op.execute(p, op.validate(p), Fixture(), journal=journal)
            raw = path.read_bytes()
            with self.assertRaises(ValueError):
                op.audit_trajectory(raw.replace(b"two-layer study", b"bad-layer study"))
            rows = [op.strict_json(line) for line in raw.splitlines()]
            # A maliciously recomputed chain must still obey the event grammar.
            rows[2]["data"]["endpoint"] = op.RENDER
            previous = None
            for row in rows:
                del row["event_sha256"]
                row["previous_sha256"] = previous
                previous = op.digest(row)
                row["event_sha256"] = previous
            invalid = b"".join(op.canonical(row) + b"\n" for row in rows)
            with self.assertRaises(ValueError):
                op.audit_trajectory(invalid)



    def _feedback_fixture(self, root, p, fail=False, cropped=False):
        root.mkdir()
        path = root / "attempt.jsonl"
        f = Fixture()
        def call(endpoint, payload):
            response = f(endpoint, payload)
            if cropped and endpoint == op.RENDER:
                img = Image.new("RGBA", (96, 96))
                img.paste((10, 20, 30, 255), (24, 24, 72, 72))
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                data = buf.getvalue()
                response["image"] = {"media_type": "image/png", "bytes": len(data),
                                     "sha256": hashlib.sha256(data).hexdigest(),
                                     "png_base64": base64.b64encode(data).decode()}
            return response
        if fail:
            f.bad = "program"
            with self.assertRaises(ValueError):
                with op.TrajectoryJournal(path) as journal:
                    op.execute(p, op.validate(p), f, journal=journal)
        else:
            with op.TrajectoryJournal(path) as journal:
                receipt, recipe, png = op.execute(p, op.validate(p), call, journal=journal)
            for name, value in (("plan.json", p), ("receipt.json", receipt), ("recipe.json", recipe)):
                (root / name).write_bytes(op.canonical(value))
            (root / "candidate.png").write_bytes(png)
        return path.read_bytes()

    def test_feedback_revision_preserves_original_and_links_retry(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            p = plan()
            source = root / "source"
            raw = self._feedback_fixture(source, p)
            feedback = {"schema": op.FEEDBACK, "journal_sha256": hashlib.sha256(raw).hexdigest(),
                        "verdict": "revise", "observations": [
                            {"layer_id": "gem", "category": "placement", "note": "Move gem right"}],
                        "changes": [{"layer_id": "gem", "replace": {"offset": [.1, 0]}}]}
            record = op.record_feedback(raw, feedback, source)
            revised = record["revision_plan"]
            self.assertEqual(record["original_plan"], p)
            self.assertEqual(revised["layers"][0], p["layers"][0])
            self.assertEqual(revised["layers"][1]["offset"], [.1, 0])
            self.assertNotEqual(record["source_plan_sha256"], record["revision_plan_sha256"])
            self.assertFalse(record["training_eligible"])
            retry_root = root / "retry"
            retry = self._feedback_fixture(retry_root, revised)
            pair = op.link_correction(raw, feedback, retry, source, retry_root)
            self.assertEqual(pair["retry_plan_sha256"], op.validate(revised))
            self.assertFalse(pair["improvement_verified"])
            self.assertFalse(pair["training_eligible"])
            with self.assertRaises(ValueError):
                op.link_correction(raw, feedback, raw, source, source)

    def test_feedback_rejects_unverified_and_noop_changes(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "source"
            raw = self._feedback_fixture(root, plan())
            f = {"schema": op.FEEDBACK, "journal_sha256": hashlib.sha256(raw).hexdigest(),
                 "verdict": "revise", "observations": [
                     {"layer_id": "gem", "category": "geometry", "note": "Adjust"}],
                 "changes": [{"layer_id": "gem", "replace": {"offset": [.1, 0]}}]}
            with self.assertRaises(ValueError):
                op.record_feedback(raw, f)
            for patch in ({"offset": [0, 0]}, {"family": "rectangle"},
                          {"parameters": {"wrong": 1}}, {"opacity": 2}):
                bad = op.strict_json(op.canonical(f))
                bad["changes"][0]["replace"] = patch
                with self.assertRaises(ValueError):
                    op.record_feedback(raw, bad, root)
            f["journal_sha256"] = "0" * 64
            with self.assertRaises(ValueError):
                op.record_feedback(raw, f, root)

    def test_failed_attempt_feedback_is_technical_only(self):
        with TemporaryDirectory() as tmp:
            raw = self._feedback_fixture(Path(tmp) / "failed", plan(), fail=True)
            f = {"schema": op.FEEDBACK, "journal_sha256": hashlib.sha256(raw).hexdigest(),
                 "verdict": "reject", "observations": [
                     {"layer_id": None, "category": "technical", "note": "Contract failure"}],
                 "changes": []}
            record = op.record_feedback(raw, f)
            self.assertEqual(record["source_status"], "failed")
            self.assertIsNone(record["revision_plan"])
            f["verdict"] = "accept"
            with self.assertRaises(ValueError):
                op.record_feedback(raw, f)
            f["verdict"] = "reject"
            f["observations"][0]["category"] = "paint"
            with self.assertRaises(ValueError):
                op.record_feedback(raw, f)



    def test_comparison_measures_declared_requirements(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, retry = root / "source", root / "retry"
            raw = self._feedback_fixture(source, plan())
            f = {"schema": op.FEEDBACK, "journal_sha256": hashlib.sha256(raw).hexdigest(),
                 "verdict": "revise", "observations": [
                     {"layer_id": "gem", "category": "geometry", "note": "Reduce coverage"}],
                 "changes": [{"layer_id": "gem", "replace": {"offset": [.1, 0]}}]}
            revision = op.record_feedback(raw, f, source)["revision_plan"]
            retried = self._feedback_fixture(retry, revision, cropped=True)
            criteria = {"schema": op.CRITERIA, "source_journal_sha256": f["journal_sha256"],
                        "feedback_sha256": op.digest(f), "metrics": [
                            {"metric": "alpha_coverage", "desired": .25, "tolerance": 0}]}
            result = op.evaluate_correction(raw, f, retried, criteria, source, retry)
            self.assertEqual(result["technical_outcome"], "both_completed")
            self.assertEqual(result["metric_outcome"], "improved")
            self.assertEqual(result["metrics"][0]["before"], 1)
            self.assertEqual(result["metrics"][0]["after"], .25)
            self.assertEqual(result["image_difference"]["changed_pixel_fraction"], .75)
            self.assertFalse(result["artistic_improvement_verified"])
            self.assertFalse(result["training_eligible"])
            criteria["metrics"].append({"metric": "bbox_width", "desired": 1, "tolerance": 0})
            self.assertEqual(op.evaluate_correction(raw, f, retried, criteria, source, retry)
                             ["metric_outcome"], "mixed")
            criteria["metrics"] = []
            self.assertEqual(op.evaluate_correction(raw, f, retried, criteria, source, retry)
                             ["metric_outcome"], "descriptive_only")
            criteria["feedback_sha256"] = "0" * 64
            with self.assertRaises(ValueError):
                op.evaluate_correction(raw, f, retried, criteria, source, retry)

    def test_comparison_technical_recovery_is_not_visual_improvement(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = self._feedback_fixture(root / "failed", plan(), fail=True)
            f = {"schema": op.FEEDBACK, "journal_sha256": hashlib.sha256(raw).hexdigest(),
                 "verdict": "revise", "observations": [
                     {"layer_id": None, "category": "technical", "note": "Retry revised plan"}],
                 "changes": [{"layer_id": "gem", "replace": {"offset": [.1, 0]}}]}
            revision = op.record_feedback(raw, f)["revision_plan"]
            retry = root / "retry"
            retried = self._feedback_fixture(retry, revision)
            criteria = {"schema": op.CRITERIA, "source_journal_sha256": f["journal_sha256"],
                        "feedback_sha256": op.digest(f), "metrics": []}
            result = op.evaluate_correction(raw, f, retried, criteria, retry_artifacts=retry)
            self.assertEqual(result["technical_outcome"], "recovered")
            self.assertEqual(result["metric_outcome"], "unavailable")
            self.assertIsNone(result["image_difference"])
            self.assertFalse(result["artistic_improvement_verified"])



    def _relation_plan(self):
        p = plan()
        p["layers"][0]["parameters"] = {"origin": [.15,.20],"width": .20,"height": .20}
        p["layers"][1]["parameters"] = {"center": [.60,.45],"radius": .075}
        return p

    def _relation_request(self, raw):
        return {"schema":op.RELATION_REQUEST,"source_journal_sha256":hashlib.sha256(raw).hexdigest(),
                "moving_layer":"gem","relations":[
                    {"anchor_layer":"base","axis":"x","kind":"gap_after","desired":.05,"tolerance":.005},
                    {"anchor_layer":"base","axis":"y","kind":"center_delta","desired":0,"tolerance":.005}]}

    def test_relation_proposal_and_verified_retry(self):
        p = self._relation_plan()
        with TemporaryDirectory() as tmp:
            before = Path(tmp)/"before"
            raw = self._feedback_fixture(before,p)
            request = self._relation_request(raw)
            result = op.propose_relations(raw,before,request)
            self.assertEqual(result["status"],"proposal_requires_render")
            self.assertFalse(result["execution_authorized"])
            self.assertFalse(result["pixel_relations_verified"])
            candidate = result["candidate_plan"]
            self.assertEqual(candidate["layers"][0],p["layers"][0])
            self.assertEqual(candidate["layers"][1]["parameters"],p["layers"][1]["parameters"])
            self.assertEqual(result["candidate_plan_sha256"],op.validate(candidate))
            for value,rule in zip(result["predicted_values"],request["relations"]):
                self.assertLessEqual(abs(value-rule["desired"]),rule["tolerance"]+1e-9)
            after = Path(tmp)/"after"
            retry = self._feedback_fixture(after,candidate)
            report = op.evaluate_relations(raw,before,request,retry,after)
            self.assertTrue(report["constraints_met_in_authored_geometry"])
            self.assertFalse(report["pixel_relations_verified"])
            self.assertFalse(report["training_eligible"])
            with self.assertRaises(ValueError):
                op.evaluate_relations(raw,before,request,raw,before)

    def test_relation_conflict_noop_and_binding(self):
        p = self._relation_plan()
        with TemporaryDirectory() as tmp:
            before = Path(tmp)/"before"
            raw = self._feedback_fixture(before,p)
            request = self._relation_request(raw)
            bad = deepcopy(request)
            bad["relations"].append({"anchor_layer":"base","axis":"x","kind":"center_delta",
                                     "desired":0,"tolerance":0})
            result = op.propose_relations(raw,before,bad)
            self.assertEqual(result["status"],"infeasible_constraints")
            self.assertIsNone(result["candidate_plan"])
            noop = deepcopy(request)
            noop["relations"][0]["desired"] = .175
            noop["relations"][1]["desired"] = .15
            result = op.propose_relations(raw,before,noop)
            self.assertEqual(result["status"],"already_within_tolerance")
            self.assertIsNone(result["change"])
            with self.assertRaises(ValueError):
                op.propose_relations(raw,before,{**request,"source_journal_sha256":"0"*64})
            wrong = deepcopy(request)
            wrong["relations"][0]["anchor_layer"] = "gem"
            with self.assertRaises(ValueError):
                op.propose_relations(raw,before,wrong)



    def test_v2_containment_preserves_shape_and_margin(self):
        p = self._relation_plan()
        p["layers"][1]["parameters"]["center"] = [.46,.45]
        with TemporaryDirectory() as tmp:
            before = Path(tmp)/"before"
            raw = self._feedback_fixture(before,p)
            request = {**self._relation_request(raw), "schema":op.RELATION_REQUEST_V2,
                       "relations":[{"anchor_layer":"base","axis":"xy","kind":"inside_rectangle",
                                     "desired":.01,"tolerance":0}]}
            result = op.propose_relations(raw,before,request)
            self.assertEqual(result["status"],"proposal_requires_render")
            self.assertGreaterEqual(result["predicted_values"][0],.01-1e-9)
            self.assertEqual(result["candidate_plan"]["layers"][0],p["layers"][0])
            self.assertEqual(result["candidate_plan"]["layers"][1]["parameters"],
                             p["layers"][1]["parameters"])
            after = Path(tmp)/"after"
            retry = self._feedback_fixture(after,result["candidate_plan"])
            report = op.evaluate_relations(raw,before,request,retry,after)
            self.assertTrue(report["constraints_met_in_authored_geometry"])
            self.assertFalse(report["pixel_relations_verified"])
            too_large = deepcopy(request)
            too_large["relations"][0]["desired"] = .08
            self.assertEqual(op.propose_relations(raw,before,too_large)["status"],
                             "infeasible_constraints")
            with self.assertRaises(ValueError):
                op.propose_relations(raw,before,{**request,"schema":op.RELATION_REQUEST})

    def test_v2_rectangle_overlap_and_edge_contact(self):
        p = self._relation_plan()
        p["layers"][1].update(family="rectangle",
                              parameters={"origin":[.40,.37],"width":.15,"height":.12})
        with TemporaryDirectory() as tmp:
            before = Path(tmp)/"before"
            raw = self._feedback_fixture(before,p)
            for kind,axis in (("rectangle_overlap","xy"),("rectangle_contact_after","x")):
                with self.subTest(kind=kind):
                    request = {**self._relation_request(raw),"schema":op.RELATION_REQUEST_V2,
                               "relations":[{"anchor_layer":"base","axis":axis,"kind":kind,
                                             "desired":.04,"tolerance":0}]}
                    result = op.propose_relations(raw,before,request)
                    self.assertEqual(result["status"],"proposal_requires_render")
                    self.assertGreaterEqual(result["predicted_values"][0],.04-1e-9)
                    after = Path(tmp)/kind
                    retry = self._feedback_fixture(after,result["candidate_plan"])
                    report = op.evaluate_relations(raw,before,request,retry,after)
                    self.assertTrue(report["constraints_met_in_authored_geometry"])
                    if kind.startswith("rectangle_contact_"):
                        self.assertAlmostEqual(report["metrics"][0]["after_contact_gap"],0.)
                    conflict = deepcopy(request)
                    conflict["relations"][0]["desired"] = .18
                    self.assertEqual(op.propose_relations(raw,before,conflict)["status"],
                                     "infeasible_constraints")

    def test_v2_rejects_box_overlap_as_curved_contact(self):
        with TemporaryDirectory() as tmp:
            before = Path(tmp)/"before"
            raw = self._feedback_fixture(before,self._relation_plan())
            request = {**self._relation_request(raw),"schema":op.RELATION_REQUEST_V2,
                       "relations":[{"anchor_layer":"base","axis":"xy","kind":"rectangle_overlap",
                                     "desired":.04,"tolerance":0}]}
            with self.assertRaises(ValueError):
                op.propose_relations(raw,before,request)
            request["relations"][0].update(axis="x",kind="rectangle_contact_after")
            with self.assertRaises(ValueError):
                op.propose_relations(raw,before,request)


if __name__ == "__main__":
    unittest.main()
