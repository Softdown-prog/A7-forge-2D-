import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from visitor_forge_2d.core import region_geometry as g
from visitor_forge_2d import relation_verifier as v


class RelationTests(unittest.TestCase):
    def test_rational_crossing(self):
        r=g.segments([[0,0],[3,3]],[[0,2],[3,0]])
        self.assertEqual(r['points_rational'],[[[6,5],[6,5]]])
        self.assertEqual(r['parameter_a'],[2,5])

    def test_collinear_and_parallel(self):
        self.assertEqual(g.segments([[9,9],[1,1]],[[3,3],[7,7]])['points_rational'],[[[7,1],[7,1]],[[3,1],[3,1]]])
        self.assertEqual(g.segments([[1,1],[3,3]],[[3,3],[5,5]])['kind'],'point')
        self.assertEqual(g.segments([[1,1],[3,3]],[[4,4],[5,5]])['kind'],'collinear_disjoint')
        self.assertEqual(g.segments([[1,1],[3,3]],[[1,2],[3,4]])['kind'],'parallel_disjoint')
        with self.assertRaises(ValueError):g.segments([[1,1],[1,1]],[[2,2],[3,3]])

    def test_circle_classes(self):
        a={'center':[400,400],'radius':100}
        for center,r,kind in [([600,400],100,'tangent'),([450,400],50,'tangent'),([420,400],50,'contained'),([400,400],100,'coincident'),([500,400],100,'cross'),([700,400],100,'disjoint')]:
            self.assertEqual(g.circles(a,{'center':center,'radius':r})['kind'],kind)

    def test_boolean_area_and_empty_region(self):
        a,b=[100,100,500,500],[200,200,300,300]
        for op,wanted in [('union',160000),('intersection',10000),('difference',150000),('xor',150000)]:
            cells=g.region(op,a,b)['cells_grid'];self.assertEqual(sum(map(g.area,cells)),wanted)
            self.assertTrue(all(g.overlap(c,d)==0 for i,c in enumerate(cells) for d in cells[i+1:]))
        self.assertEqual(g.region('intersection',a,[500,100,600,500])['program']['commands'],[])
        self.assertEqual(g.region('xor',a,a)['cells_grid'],[])

    def test_reject_target_and_invalid_grid(self):
        src={'operation':'union','a_rect_grid':[1,1,4,4],'b_rect_grid':[2,2,5,5],'grid':1000}
        with self.assertRaises(ValueError):g.solve({**src,'target':{}})
        with self.assertRaises(ValueError):g.solve({**src,'grid':True})
        with self.assertRaises(ValueError):g.region('union',[1,1,1,4],src['b_rect_grid'])
        with self.assertRaises(ValueError):v.strict('{"a":1,"a":2}')

    def test_corrupt_zip(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'bad.zip';p.write_bytes(b'bad')
            with self.assertRaisesRegex(ValueError,'SHA-256'):v.verify(p)

    @unittest.skipUnless(os.environ.get('A7_RELATION_ARTIFACT'),'official ZIP not supplied')
    def test_official_zip_and_separate_audit(self):
        p=os.environ['A7_RELATION_ARTIFACT']
        with patch.object(g,'solve',wraps=g.solve) as solver:
            r=v.verify(p);self.assertEqual(solver.call_count,200)
        self.assertEqual(r['validation']['passed'],200);self.assertNotIn('train_audit',r)
        with patch.object(g,'solve',wraps=g.solve) as solver:
            r=v.verify(p,audit_train=True);self.assertEqual(solver.call_count,1000)
        self.assertEqual(r['train_audit']['passed'],800);self.assertEqual(r['validation']['passed'],200)
        self.assertEqual(r['unique_inputs'],1000)

    def test_tampered_target_fails(self):
        src={'operation':'union','a_rect_grid':[1,1,4,4],'b_rect_grid':[2,2,5,5],'grid':1000}
        target=g.solve(src);target['cells_grid']=[]
        r=v.evaluate([('union',{'input':src,'target':target,'measurements':{},'sample_id':'fixture'})])
        self.assertEqual(r['failed'],1)


if __name__=='__main__':unittest.main()
