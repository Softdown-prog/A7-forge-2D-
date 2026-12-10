import unittest
import numpy as np
from visitor_forge_2d import organic_surface_training as t
from visitor_forge_2d import organic_map_bridge as bridge


class ExpandedOrganicProfiles(unittest.TestCase):
    def maps(self):
        mask = np.array([[255,255],[0,255]],dtype=np.uint8)
        normal = np.zeros((2,2,4),dtype=np.uint8)
        normal[mask>0] = [128,128,255,255]
        return {"mask":mask,"normal":normal,"depth":np.zeros((2,2),np.uint16),
                "albedo":np.full((2,2,3),100,np.uint8),
                "materials":np.array([[1,2],[0,2]],np.uint8)}

    def test_canopy_vein_separate_from_part_id(self):
        arrays=self.maps()
        arrays["materials"][1,1]=3
        arrays["parts"]=np.array([[1,7],[0,9]],np.uint8)
        recipe={"schema":t.PROFILES["canopy"][2],"family":"rosette_cluster",
                "light":[0,0,1],"ambient":.3}
        _,x,_,_=t.features(recipe,arrays)
        self.assertEqual(x.shape,(3,3,8))
        self.assertEqual(x[0,0,6],0)
        self.assertGreater(x[2,0,6],0)

    def test_rock_continuous_blend(self):
        arrays=self.maps()
        arrays["blend"]=np.array([[64,180],[0,255]],np.uint8)
        recipe={"schema":t.PROFILES["rock"][2],"family":"moss_cluster",
                "light":[0,0,1],"ambient":.3}
        _,x,_,_=t.features(recipe,arrays)
        self.assertAlmostEqual(x[0,0,3],100/255*64/255)
        arrays["blend"][0,0]=255
        with self.assertRaisesRegex(ValueError,"blend/material"):
            t.features(recipe,arrays)

    def test_reserved_map_export_rejected_before_checkout(self):
        with self.assertRaisesRegex(ValueError,"reserved test"):
            bridge.export({"schema":t.PROFILES["canopy"][2],
                           "family":"branching_sapling","size":96}, "unused","unused")
