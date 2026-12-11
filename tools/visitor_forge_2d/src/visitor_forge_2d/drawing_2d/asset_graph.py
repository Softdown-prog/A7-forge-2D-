"""Experimental shared intent/part graph for editable 2D asset prediction."""
import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
from .core import canvas_geometry as canvas

INTENT = 'A7_ASSET_INTENT_V1'
GRAPH = 'A7_ASSET_PART_GRAPH_V1'
CATEGORIES = frozenset('creature character mount weapon armor clothing vegetation natural_object object building terrain effect scene'.split())
VIEWS = frozenset('front back left right three_quarter top icon'.split())
RELATIONS = frozenset('part_of contact overlay hinge wrap pendant suspended'.split())
TOKEN = re.compile(r'[a-z][a-z0-9_]{0,63}\Z')
FLAGS = {'trainingApproved': False, 'artApproved': False, 'runtimePromotion': False}
require = canvas.require


def token(x):
    require(isinstance(x, str) and TOKEN.fullmatch(x), 'invalid semantic token')


def tokens(xs):
    require(isinstance(xs, list) and len(xs) <= 16, 'invalid token list')
    for x in xs:
        token(x)
    require(len(set(xs)) == len(xs), 'duplicate token')


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def validate_intent(intent):
    canvas.fields(intent, ('schema', 'category', 'family', 'view', 'canvas', 'requiredMaterials', 'concepts'))
    require(intent['schema'] == INTENT and isinstance(intent['category'], str) and intent['category'] in CATEGORIES, 'invalid intent category')
    token(intent['family'])
    require(isinstance(intent['view'], str) and intent['view'] in VIEWS, 'invalid view')
    size = intent['canvas']
    require(isinstance(size, list) and len(size) == 2 and all(type(x) is int and 16 <= x <= 512 for x in size), 'invalid canvas')
    tokens(intent['requiredMaterials']); tokens(intent['concepts'])
    return digest(intent)


def closed_program(program):
    commands = canvas.validate_program(program)
    active = False
    segments = 0
    for c in commands:
        require(all(0 <= x <= 1 for x in c['args']), 'control outside canvas')
        op = c['op']
        if op == 'moveTo':
            require(not active, 'unclosed subpath'); active = True; segments = 0
        elif op == 'closePath':
            require(active and segments >= 2, 'incomplete subpath'); active = False
        else:
            require(active, 'missing moveTo'); segments += 1
    require(not active, 'unclosed subpath')
    return len(commands)


def validate(intent, graph):
    key = validate_intent(intent)
    canvas.fields(graph, ('schema', 'intentSha256', 'parts', *FLAGS))
    require(graph['schema'] == GRAPH and graph['intentSha256'] == key, 'intent binding mismatch')
    require(all(graph[k] is v for k, v in FLAGS.items()), 'approval flags must be false')
    parts = graph['parts']
    require(isinstance(parts, list) and 1 <= len(parts) <= 64, 'part budget')
    ids = set(); layers = set(); materials = set(); total = 0
    for p in parts:
        canvas.fields(p, ('id', 'parent', 'relation', 'anchor', 'joint', 'role', 'material', 'pattern', 'color', 'layer', 'fillRule', 'program'))
        for k in ('id', 'role', 'material', 'pattern'):
            token(p[k])
        require(p['id'] not in ids, 'duplicate part')
        if p['parent'] is None:
            require(p['relation'] is None and p['anchor'] is None, 'root relation')
        else:
            token(p['parent'])
            require(p['parent'] in ids and isinstance(p['relation'], str) and p['relation'] in RELATIONS, 'invalid parent or relation')
            if p['anchor'] is not None:
                require(all(0 <= x <= 1 for x in canvas.vector(p['anchor'], 2)), 'anchor outside canvas')
            require(p['relation'] == 'part_of' or p['anchor'] is not None, 'relation needs anchor')
        if p['joint'] is not None:
            token(p['joint'])
        layer = p['layer']
        require(type(layer) is int and 0 <= layer < 64 and layer not in layers, 'invalid layer')
        require(isinstance(p['color'], str) and re.fullmatch(r'#[0-9a-fA-F]{6}', p['color']), 'invalid RGB')
        require(p['fillRule'] == 'evenodd', 'unsupported fill rule')
        total += closed_program(p['program'])
        require(total <= 8192, 'command budget')
        ids.add(p['id']); layers.add(layer); materials.add(p['material'])
    require(set(intent['requiredMaterials']) <= materials, 'required material absent')
    return {'parts': len(parts), 'commands': total, 'materials': sorted(materials), 'graphSha256': digest(graph), 'geometryCertified': False, **FLAGS}


def from_mass(intent, result, styles, *, pose=True):
    """Adapt P0/P1 outputs, not a new generator; material/role/pattern are explicit annotations."""
    require(result.get('schema') in ('A7_ORGANIC_MASS_RESULT_V1', 'A7_ORGANIC_MASS_ATTACHMENTS_RESULT_V1'), 'unsupported mass result')
    require(all(result.get(k) is False for k in ('artApproved', 'runtimePromotion', 'learned')), 'unexpected mass flags')
    require(type(pose) is bool, 'invalid pose selector')
    source = result['parts']; sockets = result.get('sockets', [])
    require(isinstance(styles, dict) and set(styles) == {p['id'] for p in source}, 'explicit style required for each part')
    by_id = {s['id']: s for s in sockets}
    require(len(by_id) == len(sockets) and set(by_id) <= set(styles), 'invalid sockets')
    parts = []
    for p in source:
        style = styles[p['id']]; canvas.fields(style, ('role', 'material', 'pattern'))
        socket = by_id.get(p['id']); anchor = None
        if socket is not None:
            require(socket['parent'] == p['parent'] and p['parent'] is not None, 'socket parent mismatch')
            anchor = deepcopy(socket['poseAnchor' if pose else 'restAnchor'])
            require(anchor is not None, 'missing socket anchor')
        parts.append({'id': p['id'], 'parent': p['parent'], 'relation': 'contact' if socket else ('part_of' if p['parent'] is not None else None),
                      'anchor': anchor, 'joint': p.get('joint'), **style, 'color': p['color'], 'layer': p['layer'],
                      'fillRule': 'evenodd', 'program': deepcopy(p['poseProgram' if pose else 'restProgram'])})
    graph = {'schema': GRAPH, 'intentSha256': validate_intent(intent), 'parts': parts, **FLAGS}
    validate(intent, graph)
    return graph


def paint_plan(intent, graph):
    """Renderer-neutral ordered paths; metadata is not a contact or art certificate."""
    validate(intent, graph)
    return [{'id': p['id'], 'program': deepcopy(p['program']), 'fillRule': p['fillRule'], 'color': p['color']} for p in sorted(graph['parts'], key=lambda p: p['layer'])]


def load(path):
    path = Path(path)
    require(path.is_file() and path.stat().st_size <= 2*1024**2, 'invalid JSON file')
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, 'duplicate JSON key'); result[k] = v
        return result
    def bad(value):
        raise ValueError('invalid JSON number: ' + value)
    return json.loads(path.read_bytes(), object_pairs_hook=pairs, parse_constant=bad)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--intent', required=True); p.add_argument('--graph', required=True)
    args = p.parse_args()
    try:
        print(json.dumps(validate(load(args.intent), load(args.graph)), sort_keys=True, indent=2))
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        p.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
