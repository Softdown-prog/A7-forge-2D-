import unittest
from unittest.mock import patch
import numpy as np
from visitor_forge_2d import primitive_geometry_training as p


class PrimitiveGeometryTrainingTests(unittest.TestCase):
    def test_all_families_produce_binary_masks(self):
        for family in p.FAMILIES:
            mask=p.mask_for(family,96,.4,.5,.3)
            self.assertEqual(mask.dtype,np.bool_)
            self.assertEqual(p.descriptor(mask).shape,(p.DIM,))
            self.assertTrue(mask.any())

    def test_equivalent_ellipse_parameters(self):
        a={"formula":"ellipsoid","rx":.3,"ry":.5,"angle":.2}
        b={"formula":"ellipsoid","rx":.5,"ry":.3,"angle":.2+np.pi/2}
        np.testing.assert_allclose(p.target(a),p.target(b),atol=1e-12)

    def test_fit_and_validation_only_read_requested_splits(self):
        rng=np.random.default_rng(729)
        def rows(root,expected,checkout,split):
            for f in p.FAMILIES:
                for i in range(12 if split=="train" else 3):
                    key=f"{split}-{f}-{i}"
                    yield key,key,{"formula":f,"size":64,"rx":float(rng.uniform(.3,.55)),
                        "ry":float(rng.uniform(.3,.55)),"angle":float(rng.uniform(-1,1))}
        with patch.object(p,"split_rows",side_effect=rows) as source:
            model=p.fit("corpus","sha","checkout")
            self.assertEqual(source.call_args.args[-1],"train")
            report=p.evaluate("corpus","sha","checkout",model)
            self.assertEqual(source.call_args.args[-1],"validation")
            self.assertEqual(sum(x["samples"] for x in report["families"].values()),18)
            self.assertTrue(0<=report["macroIoUAll"]<=1)
            self.assertFalse(report["artApproved"])

    def test_invalid_geometry_abstains(self):
        self.assertIsNone(p.decode("bevel",96,[1.,.4,1.,0.]))
        self.assertIsNone(p.decode("bevel",96,[.4,.4,0.,0.]))
