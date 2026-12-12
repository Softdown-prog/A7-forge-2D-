"""Synthetic transport contracts, not live Dataset renderer validation."""
import base64
import hashlib
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from PIL import Image,ImageDraw
from visitor_forge_2d import dataset_operator as op
from visitor_forge_2d import operator_mask_inspection as masks
from visitor_forge_2d import operator_vps_campaign as worker
from test_dataset_operator import Fixture,plan


class MaskFixture(Fixture):
    def __call__(self,endpoint,payload):
        response = super().__call__(endpoint,payload)
        if endpoint != op.RENDER:
            return response
        size = payload["size"]
        image = Image.new("RGBA",(size,size))
        draw = ImageDraw.Draw(image)
        for layer in payload["layers"]:
            cmd = layer["program"]["commands"][0]
            x,y,u = cmd["args"][:3]
            if cmd["op"] == "rect":
                bounds = (x,y,x+u,y+cmd["args"][3])
                paint = draw.rectangle
            else:
                bounds = (x-u,y-u,x+u,y+u)
                paint = draw.ellipse
            ox,oy = layer["offset"]
            paint(tuple(round((v+(ox if i%2==0 else oy))*size)
                        for i,v in enumerate(bounds)),fill=tuple(layer["style"]["fill"]))
        buf = io.BytesIO()
        image.save(buf,format="PNG")
        raw = buf.getvalue()
        response["image"] = {"media_type":"image/png","bytes":len(raw),
                             "sha256":hashlib.sha256(raw).hexdigest(),
                             "png_base64":base64.b64encode(raw).decode()}
        response["alpha_bbox"] = list(image.getchannel("A").getbbox())
        response["layers"] = [{"id":l["id"],"visible":l["visible"],
                               "program_sha256":op.digest(l["program"])} for l in payload["layers"]]
        return response


class MaskTests(unittest.TestCase):
    def test_pixel_metrics_and_row_boundary(self):
        result = masks.measure_pair({0,1},{1,2},4)
        self.assertEqual(result["intersection_pixels"],1)
        self.assertAlmostEqual(result["iou"],1/3)
        self.assertEqual(result["a_inside_b_fraction"],.5)
        self.assertEqual(masks.measure_pair({3},{4},4)["sampled_relation"],"separate_4")
        self.assertEqual(masks.measure_pair({3},{7},4)["sampled_relation"],"adjacent_4")

    def test_isolated_masks_from_audited_source(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp)/"before"
            f = MaskFixture()
            raw = worker.attempt(source,plan(),f)
            req = {"schema":masks.REQUEST,"source_journal_sha256":masks.sha(raw),
                   "threshold":128,"pairs":[{"a":"gem","b":"base"}]}
            f.calls.clear()
            report,files = masks.inspect(raw,source,req,f)
            self.assertEqual(f.calls,[op.CAPABILITIES,op.RENDER,op.RENDER,op.CAPABILITIES])
            self.assertEqual(len(files),4)
            pair = report["pairs"][0]
            self.assertEqual(pair["sampled_relation"],"overlap")
            self.assertGreater(pair["iou"],0)
            self.assertFalse(report["continuous_contact_verified"])
            self.assertFalse(report["training_eligible"])
            for layer in report["layers"]:
                with Image.open(io.BytesIO(files[layer["alpha_file"]])) as image:
                    self.assertEqual(image.mode,"L")
                self.assertEqual(masks.sha(files[layer["alpha_file"]]),layer["alpha_sha256"])

    def test_rejects_duplicate_pairs_and_changed_renderer(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp)/"before"
            f = MaskFixture()
            raw = worker.attempt(source,plan(),f)
            req = {"schema":masks.REQUEST,"source_journal_sha256":masks.sha(raw),
                   "threshold":128,"pairs":[{"a":"gem","b":"base"}]}
            f.calls.clear()
            with self.assertRaises(ValueError):
                masks.inspect(raw,source,{**req,"pairs":req["pairs"]+[{"a":"base","b":"gem"}]},f)
            self.assertEqual(f.calls,[])
            def changed(endpoint,payload):
                response = f(endpoint,payload)
                if endpoint == op.CAPABILITIES:
                    response["version"] = "changed"
                return response
            with self.assertRaises(ValueError):
                masks.inspect(raw,source,req,changed)
            self.assertEqual(f.calls,[op.CAPABILITIES])



    def _critique_fixture(self,root):
        p = plan()
        p["layers"][0]["parameters"] = {"origin":[.20,.20],"width":.25,"height":.25}
        p["layers"][1]["parameters"] = {"center":[.49,.32],"radius":.08}
        f = MaskFixture()
        raw = worker.attempt(root,p,f)
        req = {"schema":masks.CRITIQUE_REQUEST,"source_journal_sha256":masks.sha(raw),
               "threshold":128,"moving_layer":"gem","step_pixels":4,"radius_steps":4,
               "criteria":[{"a":"gem","b":"base","metric":"a_inside_b_fraction",
                            "minimum":.9,"maximum":1}]}
        return p,f,raw,req

    def test_critique_and_actual_retry(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp)/"before"
            p,f,raw,req = self._critique_fixture(source)
            proposal,_,_ = masks.critique(raw,source,req,f)
            self.assertEqual(proposal["status"],"proposal_requires_render")
            self.assertLessEqual(proposal["trials_evaluated"],80)
            self.assertFalse(proposal["rerender_verified"])
            candidate = proposal["candidate_plan"]
            self.assertEqual(candidate["layers"][0],p["layers"][0])
            self.assertEqual(candidate["layers"][1]["parameters"],p["layers"][1]["parameters"])
            self.assertEqual(op.validate(candidate),proposal["candidate_plan_sha256"])
            self.assertEqual(op.strict_json((source/"plan.json").read_bytes()),p)
            after = Path(tmp)/"after"
            retry = worker.attempt(after,candidate,f)
            evaluation,_,_ = masks.evaluate_critique(raw,source,req,op.digest(proposal),retry,after,f)
            self.assertEqual(evaluation["status"],"improved_without_regression")
            self.assertTrue(evaluation["all_criteria_met"])
            self.assertFalse(evaluation["training_eligible"])
            with self.assertRaises(ValueError):
                masks.evaluate_critique(raw,source,req,"0"*64,retry,after,f)

    def test_critique_already_satisfied_and_conflicting_intervals(self):
        with TemporaryDirectory() as tmp:
            source = Path(tmp)/"before"
            _,f,raw,req = self._critique_fixture(source)
            satisfied = {**req,"criteria":[{**req["criteria"][0],"minimum":0}]}
            proposal,_,_ = masks.critique(raw,source,satisfied,f)
            self.assertEqual(proposal["status"],"already_within_criteria")
            # One rule requires moving inside, another protects the current IoU
            # via an upper bound of zero. This deliberately prevents easy gains.
            conflict = {**req,"criteria":req["criteria"]+[
                {"a":"gem","b":"base","metric":"iou","minimum":0,"maximum":0}]}
            proposal,_,_ = masks.critique(raw,source,conflict,f)
            self.assertEqual(proposal["status"],"no_improving_translation_found")
            self.assertIsNone(proposal["candidate_plan"])
            f.calls.clear()
            with self.assertRaises(ValueError):
                masks.critique(raw,source,{**req,"radius_steps":5},f)
            self.assertEqual(f.calls,[])



    def test_refinement_keeps_only_verified_gain(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            p,f,raw,req = self._critique_fixture(root/"before")
            request = {"schema":masks.REFINEMENT_REQUEST,"critique":req,
                       "max_rounds":3,"max_tool_calls":100}
            result = masks.refine(raw,root/"before",request,op.digest(request),f,root/"refine")
            self.assertEqual(result["status"],"criteria_met")
            self.assertTrue(result["accepted_rounds"])
            self.assertFalse(result["training_eligible"])
            self.assertFalse(result["runtime_promotion"])
            latest = root/"refine"/result["last_verified_candidate"]
            self.assertEqual(op.validate(op.strict_json((latest/"plan.json").read_bytes())),
                             result["last_verified_plan_sha256"])
            self.assertEqual(op.strict_json((root/"before"/"plan.json").read_bytes()),p)
            self.assertTrue((root/"refine"/"round-01"/"before"/"proposal.json").is_file())
            self.assertTrue((root/"refine"/"round-01"/"after"/"evaluation.json").is_file())
            with self.assertRaises(FileExistsError):
                masks.refine(raw,root/"before",request,op.digest(request),f,root/"refine")

    def test_refinement_budget_and_request_binding(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            p,f,raw,req = self._critique_fixture(root/"before")
            request = {"schema":masks.REFINEMENT_REQUEST,"critique":req,
                       "max_rounds":2,"max_tool_calls":1}
            f.calls.clear()
            with self.assertRaises(ValueError):
                masks.refine(raw,root/"before",request,"0"*64,f,root/"invalid")
            self.assertEqual(f.calls,[])
            self.assertFalse((root/"invalid").exists())
            with self.assertRaises(RuntimeError):
                masks.refine(raw,root/"before",request,op.digest(request),f,root/"blocked")
            report = op.strict_json((root/"blocked"/"refinement.json").read_bytes())
            self.assertEqual(report["status"],"blocked")
            self.assertEqual(report["tool_calls"],1)
            self.assertEqual(report["last_verified_plan_sha256"],op.validate(p))
            self.assertIsNone(report["last_verified_candidate"])
            self.assertEqual(report["accepted_rounds"],[])



    def test_refinement_memory_replay_and_tamper_detection(self):
        from visitor_forge_2d import operator_refinement_memory as memory
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _,f,raw,req = self._critique_fixture(root/"before")
            request = {"schema":masks.REFINEMENT_REQUEST,"critique":req,
                       "max_rounds":3,"max_tool_calls":100}
            result = masks.refine(raw,root/"before",request,op.digest(request),f,root/"run")
            f.calls.clear()
            archive = memory.archive(root/"run",root/"before",op.digest(result),
                                     "fixture-group","synthetic")
            self.assertEqual(f.calls,[])
            self.assertTrue(archive["offline_replay_verified"])
            self.assertGreater(archive["counts"]["measured_gain"],0)
            self.assertEqual(archive["training_eligible_count"],0)
            self.assertFalse(archive["training_ready"])
            with self.assertRaises(ValueError):
                memory.archive(root/"run",root/"before","0"*64,"fixture-group","synthetic")
            alpha = root/"run"/"round-01"/"before"/"layer-00.alpha.png"
            alpha.write_bytes(b"tampered")
            with self.assertRaises(ValueError):
                memory.archive(root/"run",root/"before",op.digest(result),"fixture-group","synthetic")

    def test_refinement_memory_blocked_without_reward(self):
        from visitor_forge_2d import operator_refinement_memory as memory
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _,f,raw,req = self._critique_fixture(root/"before")
            request = {"schema":masks.REFINEMENT_REQUEST,"critique":req,
                       "max_rounds":2,"max_tool_calls":1}
            with self.assertRaises(RuntimeError):
                masks.refine(raw,root/"before",request,op.digest(request),f,root/"run")
            result = op.strict_json((root/"run"/"refinement.json").read_bytes())
            archive = memory.archive(root/"run",root/"before",op.digest(result),
                                     "blocked-group","synthetic")
            self.assertEqual(archive["status"],"blocked")
            self.assertEqual(archive["samples"],[])
            self.assertEqual(archive["technical_failure"]["type"],"RuntimeError")


if __name__ == "__main__":
    unittest.main()
