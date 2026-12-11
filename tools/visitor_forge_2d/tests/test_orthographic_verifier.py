import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from visitor_forge_2d import orthographic_geometry as g, orthographic_verifier as v


class ProjectionTests(unittest.TestCase):
    def source(self, family='box'):
        return {'operation':'construct_and_project','family':family,'dimensions':{'width':.4,'depth':.3,'height':.5,**({'top_scale':.5} if family=='frustum' else {})},'camera':{'yaw':.4,'elevation':.5,'scale':1.}}

    def test_all_families(self):
        for family in g.FAMILIES:
            out,m=g.solve(self.source(family));self.assertGreater(m['mesh_volume'],0);self.assertGreater(m['silhouette_area'],0)
            self.assertEqual(len(out['depth']),m['vertex_count']);self.assertEqual(len(out['visible_faces']),m['visible_face_count'])

    def test_box_volume_and_top_view(self):
        src=self.source();src['camera']={'yaw':0.,'elevation':g.math.pi/2,'scale':1.}
        out,m=g.solve(src);self.assertAlmostEqual(m['mesh_volume'],.06);self.assertAlmostEqual(m['silhouette_area'],.12);self.assertEqual(m['visible_face_count'],1)

    def test_invalid_inputs(self):
        src=self.source()
        with self.assertRaises(ValueError):g.solve({**src,'target':{}})
        with self.assertRaises(ValueError):g.solve({**src,'dimensions':{**src['dimensions'],'height':0}})
        with self.assertRaises(ValueError):g.solve({**src,'camera':{**src['camera'],'scale':float('nan')}})
        with self.assertRaises(ValueError):g.orient([[0,0,0],[1,0,0],[0,1,0]],[[0,1,2]])

    def test_tampered_target(self):
        src=self.source();out,metrics=g.solve(src);out['depth'][0]+=.1
        with patch.object(g,'solve',wraps=g.solve) as solver:
            report=v.evaluate([{'input':src,'target':out,'measurements':metrics,'sample_id':'fixture'}])
        solver.assert_called_once_with(src);self.assertEqual(report['failed'],1)

    def test_corrupt_zip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'bad.zip';path.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError,'SHA-256'):v.verify(path)

    @unittest.skipUnless(os.environ.get('A7_VOLUME_ARTIFACT'),'official ZIP not supplied')
    def test_official_zip(self):
        path=os.environ['A7_VOLUME_ARTIFACT']
        with patch.object(g,'solve',wraps=g.solve) as solver:
            report=v.verify(path);self.assertEqual(solver.call_count,200)
        self.assertEqual(report['validation']['passed'],200);self.assertNotIn('train_audit',report)
        report=v.verify(path,audit_train=True);self.assertEqual(report['train_audit']['passed'],800);self.assertEqual(report['validation']['passed'],200);self.assertEqual(report['unique_inputs'],1000)
