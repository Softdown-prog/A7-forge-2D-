import unittest
from unittest.mock import patch
import numpy as np
from visitor_forge_2d import organic_recipe_composition as c


class OrganicCompositionTests(unittest.TestCase):
    def setUp(self):
        self.mask=np.zeros((96,96),np.uint8)
        self.mask[24:72,24:72]=255
        self.form={"schema":c.FORM,"profile":"wood-v1","authorFields":{
            "schema":"A7_ORGANIC_WOOD_RECIPE_V1","family":"branch_curved","size":96,
            "seed":42,"angle":0.,"depth":.3,"bend":0.,"detail":.4,"branches":4,
            "bark":[100,80,60],"cut":[140,120,90],"light":[0,0,1],"ambient":.3}}
        self.model={"profile":"wood-v1"}

    def test_composition_preserves_author_fields(self):
        with patch.object(c.geometry,"predict",return_value={"width":.17,"length":.58}), \
             patch.object(c.geometry,"model_arrays",return_value=(None,np.array([.5,.5]))):
            candidate,baseline=c.compose(self.form,self.model,self.mask)
        self.assertEqual(candidate["seed"],42)
        self.assertEqual(candidate["width"],.17)
        self.assertAlmostEqual(baseline["width"],.16)
        self.assertNotIn("width",self.form["authorFields"])

    def test_reject_target_fields(self):
        self.form["authorFields"]["width"]=.17
        with self.assertRaisesRegex(ValueError,"non-predicted"):
            c.compose(self.form,self.model,self.mask)

    def test_iou(self):
        self.assertEqual(c.iou(self.mask,self.mask),1)
        self.assertEqual(c.iou(self.mask,np.zeros_like(self.mask)),0)
