import copy
import math
import unittest
from visitor_forge_2d import organic_mass_attachments as a


class AttachmentTests(unittest.TestCase):
    def test_contacts_and_visibility(self):
        for name in ('stump','mud_slime','crystal_slime','heavy_rig'):
            s=a.preset(name);r=a.compose(s);ids={p['id'] for p in s['attachments']}
            for size in (96,256):
                for pose in (False,True):
                    _,_,_,m=a.mass.raster(r,size,pose)
                    self.assertEqual(len(m['contacts']),len(r['parts'])-1)
                    self.assertFalse(ids.intersection(m['hidden']))
                    self.assertTrue(all(c['overlapPixels']>=2 for c in m['contacts']))

    def test_pose_rigidly_transforms_attachment(self):
        s=a.preset('heavy_rig');s['mass']['rig']['joint_delta_rad']['arm_left_1']=.18;r=a.compose(s)
        p=next(p for p in r['parts'] if p['id']=='arm_leaf');f=next(f for f in r['sockets'] if f['id']==p['id'])
        self.assertNotEqual(f['restAnchor'],f['poseAnchor']);self.assertAlmostEqual(f['restRadius'],f['poseRadius'])
        for c,d in zip(p['restProgram']['commands'],p['poseProgram']['commands']):
            for i in range(0,len(c['args']),2):
                v=a.mass.rotate([x-y for x,y in zip(c['args'][i:i+2],f['restAnchor'])],.18)
                self.assertLess(math.dist([x+y for x,y in zip(v,f['poseAnchor'])],d['args'][i:i+2]),1e-12)
        for size in (96,256):a.mass.raster(r,size)

    def test_uniform_parent_resize(self):
        s=a.preset('mud_slime');s['attachments']=s['attachments'][:1];r=a.compose(s);s['mass']['parts'][0]['radii']=[v*.8 for v in s['mass']['parts'][0]['radii']];q=a.compose(s)
        self.assertAlmostEqual(q['sockets'][0]['restRadius'],.8*r['sockets'][0]['restRadius'])
        for c,d in zip(r['parts'][-1]['restProgram']['commands'],q['parts'][-1]['restProgram']['commands']):
            self.assertEqual(c['op'],d['op'])
            for i in range(0,len(c['args']),2):
                center=r['parts'][0]['restCenter'];self.assertLess(math.dist([y+.8*(x-y) for x,y in zip(c['args'][i:i+2],center)],d['args'][i:i+2]),1e-12)

    def test_invalid_and_clipped(self):
        for field,value in [('segment',8),('t',float('nan')),('parent','missing'),('layer',8),('width',0),('kind','unknown')]:
            s=a.preset('crystal_slime');s['attachments'][0][field]=value
            with self.assertRaises(ValueError):a.compose(s)
        s=a.preset('crystal_slime');s['attachments'][1]['length']=.68
        with self.assertRaisesRegex(ValueError,'clipped'):a.compose(s)

    def test_socket_normal_and_continuity(self):
        p=a.mass.compose(a.mass.preset('stump'))['parts'][0]
        for i in range(8):
            x,t,n,r=a.socket(p,i,1,False);y,u,v,s=a.socket(p,(i+1)%8,0,False)
            self.assertLess(math.dist(x,y),1e-12);self.assertLess(math.dist(t,u),1e-12)
            self.assertGreater(sum((z-c)*w for z,c,w in zip(x,p['restCenter'],n)),0)

    def test_reproducible(self):
        s=a.preset('stump');r=a.compose(s);q=a.compose(copy.deepcopy(s));self.assertEqual(r,q)
        self.assertEqual(a.mass.raster(r,96)[0].tobytes(),a.mass.raster(q,96)[0].tobytes())


if __name__=='__main__':unittest.main()
