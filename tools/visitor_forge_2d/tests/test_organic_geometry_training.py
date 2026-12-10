import unittest
import numpy as np
from visitor_forge_2d import organic_geometry_training as t


class OrganicGeometryTests(unittest.TestCase):
    def test_descriptor_deterministic(self):
        mask=np.zeros((96,96),np.uint8)
        mask[24:72,24:72]=255
        self.assertEqual(t.descriptor(mask).shape,(64,))
        self.assertAlmostEqual(t.descriptor(mask).mean(),.25)
        mask[0,0]=1
        with self.assertRaises(ValueError):
            t.descriptor(mask)

    def test_normalization_and_rejection(self):
        profile="foliage-v1"
        recipe={"spread":.51,"leaf_width":.065,"leaf_length":.145,
                "branches":6,"leaves_per_branch":5}
        encoded=t.target(profile,recipe)
        result=t.decode(profile,encoded)
        for key,value in recipe.items():
            self.assertAlmostEqual(result[key],value)
        with self.assertRaisesRegex(ValueError,"outside"):
            t.decode(profile,np.full(5,1.1))

    def test_only_train_families(self):
        self.assertNotIn("root_fork",t.families("wood-v1"))
        self.assertNotIn("branching_sapling",t.families("foliage-v1"))
        self.assertNotIn("fractured_mass",t.families("rock-v1"))
