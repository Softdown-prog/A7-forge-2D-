import copy
import unittest
from visitor_forge_2d import asset_graph_adapters as ad
from test_asset_graph import intent, rectangle

REV = 'a'*40
STYLE = {'role': 'body', 'material': 'wood', 'pattern': 'plain', 'color': '#886644'}


def assembly():
    return {'schema': 'A7_SEMANTIC_ASSEMBLY_V1', 'parts': [
        {'id': 'shaft', 'parent': None, 'layer': 0, 'front_program': rectangle(), 'projection': {'retained': True}},
        {'id': 'gem', 'parent': 'shaft', 'layer': 1, 'front_program': rectangle(.3,.3,.1,.1)}],
        'contacts': [{'child': 'gem', 'parent': 'shaft', 'anchor_xy': [.3,.3]}], 'front_layer_order': ['shaft','gem'], 'opening_probes_xy': []}


def contour():
    paths = [{'id': k, 'kind': kind, 'joint_ids': ids, 'program': rectangle()} for k,kind,ids in [
        ('bone:tip','bone_tube',['root','tip']), ('joint:root','joint_disk',['root']), ('joint:tip','joint_disk',['tip'])]]
    return {'schema': 'A7_ARTICULATED_CONTOURS_V1', 'skeleton': {'schema': 'A7_PLANAR_ARTICULATION_V1', 'root': 'root',
        'bones': [{'id': 'tip', 'parent': 'root'}], 'rest_joints_xy': {'root': [.3,.3], 'tip': [.4,.4]},
        'posed_joints_xy': {'root': [.3,.3], 'tip': [.45,.4]}}, 'rest_parts': copy.deepcopy(paths), 'posed_parts': paths,
        'posed_contacts': [{'tube': 'bone:tip', 'joint': 'joint:root', 'anchor_xy': [.3,.3]}, {'tube': 'bone:tip', 'joint': 'joint:tip', 'anchor_xy': [.45,.4]}]}


class AdapterTests(unittest.TestCase):
    def convert(self, source, *, pose=True, view=None):
        i = intent(); i['view'] = view or ('front' if 'parts' in source else 'icon')
        styles = {p['id']: dict(STYLE) for p in source.get('parts', source.get('posed_parts', []))}
        return ad.adapt(i, source, styles, REV, ad.a.digest(source), pose=pose)

    def test_assembly_lossless_evidence(self):
        s = assembly(); before = copy.deepcopy(s); r = self.convert(s)
        self.assertEqual(s, before); self.assertEqual(r['source'], s)
        self.assertEqual(r['sourceSha256'], ad.a.digest(s)); self.assertEqual(r['graphSha256'], ad.a.digest(r['graph']))
        self.assertEqual([p['program'] for p in r['graph']['parts']], [p['front_program'] for p in s['parts']])
        self.assertEqual(r['graph']['parts'][1]['anchor'], [.3,.3]); self.assertFalse(r['geometryCertified'])
        r['graph']['parts'][0]['program']['commands'][0]['args'][0] = .9
        self.assertEqual(s, before)

    def test_contour_hierarchy_and_original_paint_order(self):
        s = contour(); r = self.convert(s)
        self.assertEqual([p['id'] for p in r['graph']['parts']], ['joint_root','bone_tip','joint_tip'])
        self.assertEqual([p['id'] for p in ad.a.paint_plan(r['intent'],r['graph'])], ['bone_tip','joint_root','joint_tip'])
        self.assertEqual(r['graph']['parts'][-1]['anchor'], [.45,.4])
        self.assertEqual(self.convert(s,pose=False)['graph']['parts'][-1]['anchor'], [.4,.4])

    def test_invalid_views_and_contacts(self):
        for s, view in [(assembly(),'left'),(contour(),'front')]:
            with self.assertRaises(ValueError): self.convert(s,view=view)
        s = assembly(); s['contacts'][0]['parent'] = 'gem'
        with self.assertRaises(ValueError): self.convert(s)
        s = contour(); s['posed_contacts'].pop()
        with self.assertRaises(ValueError): self.convert(s)

    def test_hash_style_and_revision(self):
        s = assembly(); i = intent(); styles = {p['id']: STYLE for p in s['parts']}
        for rev, sha, st in [(REV,'0'*64,styles),('main',ad.a.digest(s),styles),(REV,ad.a.digest(s),{})]:
            with self.assertRaises(ValueError): ad.adapt(i,s,st,rev,sha)


if __name__ == '__main__':
    unittest.main()
