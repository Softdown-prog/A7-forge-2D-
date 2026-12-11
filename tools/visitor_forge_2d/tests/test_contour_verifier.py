import math
import unittest
from unittest.mock import patch
from visitor_forge_2d import anatomical_contours as g, contour_verifier as v


class ContourTests(unittest.TestCase):
    def source(self,family='humanoid'):
        ids=[j[0] for j in g.rig.LAYOUTS[family]]
        return {'operation':'construct_articulated_contours','family':family,'scale':.4,'bone_length_multipliers':dict.fromkeys(ids[1:],1.),'joint_delta_rad':dict.fromkeys(ids[1:],0.),'joint_width_multipliers':dict.fromkeys(ids,.25)}

    def test_all_families(self):
        for f in g.FAMILIES:
            target,m=g.solve(self.source(f));sk=target['skeleton'];self.assertEqual(m['closed_parts'],2*m['bones']+1);self.assertEqual(m['contacts'],2*m['bones']);self.assertEqual(m['posed_cubics'],10*m['bones']+4)
            for p,q in zip(target['rest_parts'],target['posed_parts']):
                self.assertEqual(p['id'],q['id'])
                self.assertLessEqual(v.delta(p,q),g.EPS)
            for c in target['posed_contacts']:
                self.assertEqual(c['anchor_xy'],sk['posed_joints_xy'][c['joint'][6:]])

    def test_caps_and_tangents(self):
        for a,b in (([.3,.4],[.7,.4]),([.5,.2],[.5,.8]),([.7,.7],[.3,.3])):
            p=g.tube(a,b,.04,.06)['commands'];self.assertEqual(len(p),8);self.assertLess(math.dist(p[0]['args'],p[-2]['args'][-2:]),g.EPS)
            for i,c in enumerate(p[1:-1]):
                e=c['args'][-2:];a=[x-y for x,y in zip(e,c['args'][2:4])];b=[x-y for x,y in zip(p[1+(i+1)%6]['args'][:2],e)]
                self.assertAlmostEqual(a[0]*b[1]-a[1]*b[0],0);self.assertGreater(sum(x*y for x,y in zip(a,b)),0)

    def test_invalid_geometry(self):
        with self.assertRaises(ValueError):g.tube([.5,.5],[.5,.5],.01,.01)
        with self.assertRaises(ValueError):g.tube([.5,.5],[.6,.5],.06,.01)
        with self.assertRaises(ValueError):g.disk([.99,.5],.03)
        src=self.source();src['joint_width_multipliers']['root']=0
        with self.assertRaises(ValueError):g.solve(src)
        with self.assertRaises(ValueError):g.solve({**self.source(),'target':{}})

    def test_pose_changes_contours_not_radii(self):
        src=self.source();a,_=g.solve(src);src['joint_delta_rad']['chest']=.18;b,_=g.solve(src)
        self.assertEqual(a['joint_radii'],b['joint_radii']);self.assertEqual(a['rest_parts'],b['rest_parts']);self.assertNotEqual(a['posed_parts'],b['posed_parts'])

    def test_target_tamper(self):
        src=self.source();target,m=g.solve(src);target['posed_parts'][0]['program']['commands'][1]['args'][0]+=.1;s=v.stats()['humanoid']
        with patch.object(g,'solve',wraps=g.solve) as solver:
            v.evaluate_row({'input':src,'target':target,'measurements':m,'sample_id':'fixture'},s)
        solver.assert_called_once_with(src);self.assertEqual(s['failed'],1)


if __name__=='__main__':unittest.main()
