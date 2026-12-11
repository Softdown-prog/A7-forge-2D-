import math
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from visitor_forge_2d import planar_articulation as g, articulation_verifier as v


class ArticulationTests(unittest.TestCase):
    def source(self, family='humanoid'):
        ids=[j[0] for j in g.LAYOUTS[family][1:]]
        return {'operation':'pose_planar_skeleton','family':family,'scale':.4,'bone_length_multipliers':dict.fromkeys(ids,1.),'joint_delta_rad':dict.fromkeys(ids,0.)}

    def test_all_families_and_lengths(self):
        for f in g.FAMILIES:
            src=self.source(f);src['joint_delta_rad']={k:.1 for k in src['joint_delta_rad']}
            target,m=g.solve(src)
            self.assertEqual(m['joints'],m['bones']+1)
            self.assertLess(m['max_length_error'],g.EPS)
            self.assertEqual(len(target['pose_program']['commands']),2*m['bones'])
            for b in target['bones']:
                self.assertAlmostEqual(math.dist(target['rest_joints_xy'][b['parent']],target['rest_joints_xy'][b['id']]),b['length'])

    def test_parent_rotation_propagates_only_to_descendants(self):
        src=self.source();a,_=g.solve(src);src['joint_delta_rad']['chest']=.18;b,_=g.solve(src)
        for joint in ('head','arm_left_3','arm_right_3'):
            self.assertNotEqual(a['posed_joints_xy'][joint],b['posed_joints_xy'][joint])
        for joint in ('root','leg_left_3','leg_right_3'):
            self.assertEqual(a['posed_joints_xy'][joint],b['posed_joints_xy'][joint])

    def test_invalid_request(self):
        src=self.source()
        with self.assertRaises(ValueError):g.solve({**src,'target':{}})
        with self.assertRaises(ValueError):g.solve({**src,'scale':True})
        with self.assertRaises(ValueError):g.solve({**src,'joint_delta_rad':{}})
        src['joint_delta_rad']['chest']=.19
        with self.assertRaises(ValueError):g.solve(src)

    def test_tampered_target(self):
        src=self.source();target,metrics=g.solve(src);target['posed_joints_xy']['head'][0]+=.1
        with patch.object(g,'solve',wraps=g.solve) as solver:
            report=v.evaluate([{'input':src,'target':target,'measurements':metrics,'sample_id':'fixture'}])
        solver.assert_called_once_with(src);self.assertEqual(report['failed'],1)

    def test_bad_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'bad.zip';p.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError,'SHA-256'):v.verify(p)

    @unittest.skipUnless(os.environ.get('A7_ARTICULATION_ARTIFACT'),'official ZIP not supplied')
    def test_official_zip(self):
        p=os.environ['A7_ARTICULATION_ARTIFACT']
        with patch.object(g,'solve',wraps=g.solve) as solver:
            r=v.verify(p);self.assertEqual(solver.call_count,200)
        self.assertEqual(r['validation']['passed'],200);self.assertNotIn('train_audit',r)
        r=v.verify(p,audit_train=True);self.assertEqual(r['train_audit']['passed'],800);self.assertEqual(r['validation']['passed'],200);self.assertEqual(r['unique_inputs'],1000)
