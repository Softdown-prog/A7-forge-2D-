import os
import unittest
from unittest.mock import patch
from visitor_forge_2d import semantic_assembly as g, assembly_verifier as v


class AssemblyTests(unittest.TestCase):
    def source(self,family):
        return {'operation':'construct_semantic_assembly','family':family,'dimensions':{'width':.5,'height':.6,'depth':.1},'camera':{'yaw':.2,'elevation':.4,'scale':.8},'detail_scale':.9}

    def test_front_without_projection(self):
        with patch.object(g,'project_mesh',side_effect=AssertionError('must not project')):
            for family in g.FAMILIES:
                parts,contacts,probes=g.front(family,.5,.6,.9)
                self.assertEqual(len(contacts),len(parts)-1)
                self.assertTrue(all(item['front_program']['commands'][-1]['op']=='closePath' for item,_ in parts))

    def test_assemblies_and_openings(self):
        for family in g.FAMILIES:
            out,m=g.solve(self.source(family));self.assertEqual(m['contacts'],m['parts']-1)
            self.assertGreater(m['sum_part_volumes'],0)
            for q in out['opening_probes_xy']:
                self.assertTrue(all(not g.contains(p['front_outline_xy'],q) for p in out['parts']))
        self.assertEqual(len(g.solve(self.source('arch'))[0]['opening_probes_xy']),3)
        self.assertEqual(len(g.solve(self.source('bridge'))[0]['opening_probes_xy']),2)

    def test_invalid_and_disconnected(self):
        with self.assertRaises(ValueError):g.solve({**self.source('house'),'target':{}})
        with self.assertRaises(ValueError):g.front('house',.5,.6,1.1)
        bad=[('root',None,[10,10,20,20],None,False),('child','root',[50,50,60,60],[55,55],False)]
        with patch.dict(g.LAYOUTS,{'bad':bad}):
            with self.assertRaisesRegex(ValueError,'disconnected'):g.front('bad',.5,.6,1.)

    def test_target_tampering(self):
        src=self.source('sword');target,metrics=g.solve(src);target['contacts'][0]['anchor_xyz'][0]+=.1
        with patch.object(g,'solve',wraps=g.solve) as solver:
            report=v.evaluate([{'input':src,'target':target,'measurements':metrics,'sample_id':'fixture'}])
        solver.assert_called_once_with(src);self.assertEqual(report['failed'],1)

    @unittest.skipUnless(os.environ.get('A7_ASSEMBLY_ARTIFACT'),'official ZIP not supplied')
    def test_official_zip(self):
        p=os.environ['A7_ASSEMBLY_ARTIFACT']
        with patch.object(g,'solve',wraps=g.solve) as solver:
            report=v.verify(p);self.assertEqual(solver.call_count,200)
        self.assertEqual(report['validation']['passed'],200);self.assertNotIn('train_audit',report)
        report=v.verify(p,audit_train=True);self.assertEqual(report['validation']['passed'],200);self.assertEqual(report['train_audit']['passed'],800)
        self.assertEqual(report['unique_inputs'],1000)
