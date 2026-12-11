import copy
import tempfile
import unittest
from pathlib import Path
from visitor_forge_2d import asset_graph as a


def intent(category='weapon', family='staff', materials=None):
    return {'schema': a.INTENT, 'category': category, 'family': family, 'view': 'front', 'canvas': [96, 96],
            'requiredMaterials': ['wood'] if materials is None else materials, 'concepts': ['branching']}


def rectangle(x=.2, y=.2, w=.2, h=.4):
    return a.canvas.program([{'op': 'moveTo', 'args': [x, y]}, {'op': 'lineTo', 'args': [x+w, y]},
                             {'op': 'lineTo', 'args': [x+w, y+h]}, {'op': 'lineTo', 'args': [x, y+h]}, {'op': 'closePath', 'args': []}])


def fixture(i):
    return {'schema': a.GRAPH, 'intentSha256': a.digest(i), **a.FLAGS, 'parts': [
        {'id': 'base', 'parent': None, 'relation': None, 'anchor': None, 'joint': None, 'role': 'body',
         'material': i['requiredMaterials'][0], 'pattern': 'plain', 'color': '#886644', 'layer': 2,
         'fillRule': 'evenodd', 'program': rectangle()},
        {'id': 'detail', 'parent': 'base', 'relation': 'contact', 'anchor': [.3, .3], 'joint': None, 'role': 'ornament',
         'material': 'crystal', 'pattern': 'facets', 'color': '#66bbdd', 'layer': 1,
         'fillRule': 'evenodd', 'program': rectangle(.28, .28, .1, .1)}]}


class GraphTests(unittest.TestCase):
    def test_same_contract_across_categories(self):
        for category, family, mat in [('weapon', 'staff', 'wood'), ('clothing', 'robe', 'cloth'),
                                      ('creature', 'beetle', 'chitin'), ('natural_object', 'stump', 'wood'),
                                      ('building', 'gate', 'stone')]:
            i = intent(category, family, [mat]); g = fixture(i)
            self.assertEqual(a.validate(i, g)['parts'], 2)
            self.assertEqual([p['id'] for p in a.paint_plan(i, g)], ['detail', 'base'])
            self.assertFalse(a.validate(i, g)['geometryCertified'])

    def test_input_has_no_target_or_seed(self):
        i = intent()
        for key in ('target', 'seed', 'parts', 'mask'):
            with self.assertRaises(ValueError):
                a.validate_intent({**i, key: {}})
        g = fixture(i); i['family'] = 'sword'
        with self.assertRaisesRegex(ValueError, 'binding'):
            a.validate(i, g)

    def test_hierarchy_and_relation(self):
        i = intent()
        for field, value in [('parent', 'detail'), ('parent', 'missing'), ('id', 'base'), ('layer', 2), ('anchor', None), ('anchor', [2, 0]), ('relation', 'unknown')]:
            g = fixture(i); g['parts'][1][field] = value
            with self.assertRaises(ValueError):
                a.validate(i, g)

    def test_path_bounds_and_cutouts(self):
        i = intent(); g = fixture(i); p = g['parts'][0]['program']
        p['commands'] += rectangle(.25, .3, .1, .1)['commands']
        self.assertEqual(a.validate(i, g)['commands'], 15)
        p['commands'].pop()
        with self.assertRaisesRegex(ValueError, 'unclosed'):
            a.validate(i, g)
        g = fixture(i); g['parts'][0]['program']['commands'][0]['args'][0] = 1.1
        with self.assertRaisesRegex(ValueError, 'outside'):
            a.validate(i, g)

    def test_material_flags_and_budget(self):
        i = intent(); g = fixture(i); g['parts'][0]['material'] = 'stone'
        with self.assertRaisesRegex(ValueError, 'material'):
            a.validate(i, g)
        g = fixture(i); g['trainingApproved'] = True
        with self.assertRaisesRegex(ValueError, 'approval'):
            a.validate(i, g)
        g = fixture(i); g['parts'] *= 33
        with self.assertRaisesRegex(ValueError, 'budget'):
            a.validate(i, g)

    def test_adapter_preserves_paths_and_requires_annotation(self):
        i = intent('creature', 'slime', ['wood']); g = fixture(i)
        parts = [{**{k: p[k] for k in ('id', 'parent', 'layer', 'color')}, 'restProgram': p['program'], 'poseProgram': p['program']} for p in g['parts']]
        result = {'schema': 'A7_ORGANIC_MASS_ATTACHMENTS_RESULT_V1', 'parts': parts, 'artApproved': False, 'runtimePromotion': False, 'learned': False,
                  'sockets': [{'id': 'detail', 'parent': 'base', 'restAnchor': [.29, .3], 'poseAnchor': [.3, .3]}]}
        styles = {p['id']: {k: p[k] for k in ('role', 'material', 'pattern')} for p in g['parts']}
        before = copy.deepcopy(result); out = a.from_mass(i, result, styles)
        self.assertEqual(out, g); self.assertEqual(before, result)
        self.assertEqual(a.from_mass(i, result, styles, pose=False)['parts'][1]['anchor'], [.29, .3])
        with self.assertRaises(ValueError):
            a.from_mass(i, result, {})
        result['sockets'][0]['parent'] = 'missing'
        with self.assertRaises(ValueError):
            a.from_mass(i, result, styles)

    def test_strict_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'test.json'
            for raw in ('{"a":1,"a":2}', '{"a":NaN}'):
                path.write_text(raw)
                with self.assertRaises(ValueError):
                    a.load(path)


if __name__ == '__main__':
    unittest.main()
