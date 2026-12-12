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


if __name__ == "__main__":
    unittest.main()
