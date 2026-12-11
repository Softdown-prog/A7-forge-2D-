import copy
import math
import unittest
from visitor_forge_2d import organic_mass_2d as m


class MassTests(unittest.TestCase):
    def test_presets_contacts_and_resolution(self):
        for name in ('stump','mud_slime','crystal_slime','heavy_rig'):
            r=m.compose(m.preset(name))
            for size in (96,256):
                for pose in (False,True):
                    image,mask,labels,stats=m.raster(r,size,pose)
                    self.assertEqual(len(stats['contacts']),len(r['parts'])-1)
                    self.assertGreater(stats['occupiedPixels'],0)
                    self.assertEqual(image.getchannel('A').tobytes(),mask.tobytes())
                    self.assertEqual(mask.histogram()[255],size*size-labels.histogram()[0])
                    self.assertEqual(stats['hidden'],['leg_left_1','leg_right_1'] if name=='heavy_rig' else []) 

    def test_pose_follows_joint(self):
        s=m.preset('heavy_rig');a=m.compose(s);s['rig']['joint_delta_rad']['arm_left_1']=.18;b=m.compose(s)
        x={p['id']:p for p in a['parts']};y={p['id']:p for p in b['parts']}
        self.assertNotEqual(x['arm_left_3']['poseCenter'],y['arm_left_3']['poseCenter'])
        self.assertEqual(x['arm_right_3']['poseCenter'],y['arm_right_3']['poseCenter'])
        self.assertEqual(x['arm_left_3']['restProgram'],y['arm_left_3']['restProgram'])
        for size in (96,256):m.raster(b,size)

    def test_offset_rotates_with_joint(self):
        s=m.preset('heavy_rig');p=next(p for p in s['parts'] if p['id']=='arm_left_1');p['offset']=[.01,.02]
        s['rig']['joint_delta_rad']['arm_left_1']=.18;r=m.compose(s);q=next(v for v in r['parts'] if v['id']==p['id'])
        joint=r['skeleton']['posed_joints_xy'][q['joint']];offset=m.rotate(p['offset'],.18)
        self.assertAlmostEqual(math.dist(q['poseCenter'],[x+y for x,y in zip(joint,offset)]),0.)

    def test_disconnected_mass(self):
        s=m.preset('stump');s['parts'][1]['offset']=[-.35,-.35];s['parts'][1]['radii']=[.03,.03]
        with self.assertRaisesRegex(ValueError,'disconnected'):m.raster(m.compose(s),96)

    def test_invalid_and_clipped(self):
        s=m.preset('stump');s['parts'][0]['lobes'][0]=float('nan')
        with self.assertRaises(ValueError):m.compose(s)
        s=m.preset('stump');s['parts'][0]['offset']=[.47,0]
        with self.assertRaises(ValueError):m.compose(s)
        s=m.preset('stump');s['parts'][1]['layer']=s['parts'][0]['layer']
        with self.assertRaises(ValueError):m.compose(s)
        s=m.preset('heavy_rig');s['parts'][0]['joint']='missing'
        with self.assertRaises(ValueError):m.compose(s)

    def test_reproducible_paths_and_labels(self):
        s=m.preset('mud_slime');a=m.compose(s);b=m.compose(copy.deepcopy(s));self.assertEqual(a,b)
        self.assertEqual(m.raster(a,96)[2].tobytes(),m.raster(b,96)[2].tobytes())


if __name__=='__main__':unittest.main()
