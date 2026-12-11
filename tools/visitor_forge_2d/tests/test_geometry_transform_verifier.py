import copy
import math
import tempfile
import unittest
from pathlib import Path
try:
    from visitor_forge_2d import geometry_transform_verifier as v
except ModuleNotFoundError:
    import geometry_transform_verifier as v


def fixture(root):
    cfg={'schema':'A7_TRANSFORM_REQUEST_V1','train_seeds':[1],'validation_seeds':[2],'per_family_per_seed':1}
    meta={'schema':'A7_TRANSFORM_CORPUS_V1','protocol':'seed_group_in_domain','families':list(v.FAMILIES),'request':cfg,'request_sha256':v.digest(v.canonical(cfg)),'splits':{},'count':20,'rgb_rendered':False,'png_written':False,'official_test_accessed':False,'exact_duplicates_checked':True,**v.FLAGS}
    for split,g in [('train',1),('validation',2)]:
        x=.30+.01*g;points=[[x,.30],[x+.15,.30],[x,.45]]
        params={'translate':{'offset':[.05,.02]},'rotate':{'angle':.3,'pivot':[.5,.5]},'uniform_scale':{'scale':1.2,'pivot':[.5,.5]},'anisotropic_scale':{'scale':[1.1,.8],'pivot':[.5,.5]},'reflect':{'axis_angle':.4,'pivot':[.5,.5]},'shear':{'shear_x':.2,'pivot':[.5,.5]},'compose':{'first':[1,0,0,1,.1,0],'second':[.8,0,0,.8,.1,.1]},'inverse':{'matrix':[1,0,.1,1,0,0]}}
        rows=[]
        for f in v.FAMILIES:
            if f.endswith('_split'):
                cp=points if f=='quadratic_split' else points+[[.65,.65]]
                src={'operation':f,'control_points':cp,'t':.35}
            else:src={'operation':f,'source':v.program(points),'parameters':params[f]}
            target=v.solve(src);rows.append({'schema':'A7_TRANSFORM_SAMPLE_V1','sample_id':v.digest(v.canonical({'input':src,'target':target})),'input':src,'target':target,'measurements':{},'provenance':{'source':'original_analytic_formula','seed_group':g,'index':0},'split':split,**v.FLAGS})
        raw=b''.join(v.canonical(row)+b'\n' for row in rows);(root/(split+'.jsonl')).write_bytes(raw);meta['splits'][split]={'path':split+'.jsonl','count':10,'per_family':1,'sha256':v.digest(raw)}
    raw=v.canonical(meta)+b'\n';(root/'corpus.json').write_bytes(raw);return v.digest(raw)


class TransformTests(unittest.TestCase):
    def test_order_and_inverse(self):
        a=[1,0,0,1,.1,.2];b=[2,0,0,3,0,0];p=[.2,.3]
        self.assertLessEqual(v.compare(v.apply(v.multiply(b,a),p),[.6,1.5]),v.EPS)
        self.assertLessEqual(v.compare(v.apply(v.invert(v.multiply(b,a)),v.apply(v.multiply(b,a),p)),p),v.EPS)
        with self.assertRaisesRegex(ValueError,'singular'):v.invert([1,2,2,4,0,0])

    def test_rotation_and_reflection(self):
        self.assertLessEqual(v.compare(v.apply(v.matrix('rotate',{'angle':math.pi/2,'pivot':[.5,.5]}),[.7,.5]),[.5,.7]),v.EPS)
        self.assertLessEqual(v.compare(v.apply(v.matrix('reflect',{'axis_angle':0,'pivot':[.5,.5]}),[.7,.6]),[.7,.4]),v.EPS)

    def test_bezier_shape_and_join(self):
        for pts in ([[.2,.4],[.4,.8],[.7,.2]],[[.2,.4],[.4,.8],[.6,.2],[.8,.5]]):
            t=.35;l,r=v.subdivide(pts,t);self.assertEqual(l[-1],r[0])
            def bez(p,u):
                n=len(p)-1;return [sum(math.comb(n,i)*(1-u)**(n-i)*u**i*x[j] for i,x in enumerate(p)) for j in (0,1)]
            for u in (0,.2,.5,1):
                self.assertLessEqual(v.compare(bez(l,u),bez(pts,t*u)),v.EPS)
                self.assertLessEqual(v.compare(bez(r,u),bez(pts,t+(1-t)*u)),v.EPS)

    def test_corpus_all_families_and_hash(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);h=fixture(root);r=v.verify(root,h);self.assertEqual(r['passed'],20)
            self.assertFalse(r['targetUsedForSolve']);self.assertFalse(r['trainingPerformed'])
            with self.assertRaisesRegex(ValueError,'corpus hash'):v.verify(root,'0'*64)
            with (root/'validation.jsonl').open('ab') as f:f.write(b'\n')
            with self.assertRaisesRegex(ValueError,'manifest hash'):v.verify(root,h)

    def changed(self,root,duplicate=False):
        meta=v.strict((root/'corpus.json').read_bytes());rows=[v.strict(x) for x in (root/'validation.jsonl').read_bytes().splitlines()]
        if duplicate:
            old=v.strict((root/'train.jsonl').read_bytes().splitlines()[0]);rows[0]['input']=old['input'];rows[0]['target']=old['target']
        else:rows[0]['target']['matrix'][4]+=.001
        rows[0]['sample_id']=v.digest(v.canonical({'input':rows[0]['input'],'target':rows[0]['target']}));raw=b''.join(v.canonical(x)+b'\n' for x in rows);(root/'validation.jsonl').write_bytes(raw);meta['splits']['validation']['sha256']=v.digest(raw);raw=v.canonical(meta)+b'\n';(root/'corpus.json').write_bytes(raw);return v.digest(raw)

    def test_target_tampering_does_not_change_prediction(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);fixture(root);h=self.changed(root);r=v.verify(root,h);self.assertEqual(r['passed'],19);self.assertEqual(r['splits']['validation']['families']['translate']['errors']['numeric mismatch'],1)

    def test_duplicate_across_splits(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);fixture(root);h=self.changed(root,True)
            with self.assertRaisesRegex(ValueError,'duplicate'):v.verify(root,h)

    def test_reject_target_in_input(self):
        with self.assertRaisesRegex(ValueError,'invalid fields'):v.solve({'operation':'quadratic_split','control_points':[[.2,.4],[.4,.8],[.7,.2]],'t':.5,'target':{}})


if __name__=='__main__':unittest.main()
