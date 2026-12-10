import unittest
import numpy as np
from visitor_forge_2d import organic_tree_composition as t


class OrganicTreeCompositionTests(unittest.TestCase):
    def test_contacts_and_visible_labels(self):
        def sprite(x0,y0,x1,y1):
            a=np.zeros((8,8,4),np.uint8)
            a[y0:y1,x0:x1]=[90,130,70,255]
            return a
        trunk=sprite(3,1,5,7)
        roots=sprite(1,5,7,8)
        crown=sprite(1,0,7,3)
        parts=[{"id":"trunk","role":"trunk","parent":None,"offset":[0,0]},
               {"id":"roots","role":"roots","parent":"trunk","offset":[0,0]},
               {"id":"crown","role":"crown","parent":"trunk","offset":[0,0]}]
        layers={k:(v,v.copy()) for k,v in
                (("trunk",trunk),("roots",roots),("crown",crown))}
        images,records=t.assemble(parts,layers,[8,8],[3,6])
        self.assertEqual(records[1]["contact"]["overlapPixels"],4)
        self.assertTrue(all(r["visiblePixels"]>0 for r in records))
        np.testing.assert_array_equal(images["parts.png"]>0,images["mask.png"]>0)
        parts[2]["offset"]=[0,8]
        with self.assertRaisesRegex(ValueError,"clipped"):
            t.assemble(parts,layers,[8,8],[3,6])

    def test_no_contact_is_rejected(self):
        a=np.zeros((8,8,4),np.uint8);a[1:3,1:3]=255
        parts=[{"id":"trunk","role":"trunk","parent":None,"offset":[0,0]},
               {"id":"crown","role":"crown","parent":"trunk","offset":[4,4]}]
        with self.assertRaisesRegex(ValueError,"contact"):
            t.assemble(parts,{"trunk":(a,a),"crown":(a,a)},[8,8],[1,1])
