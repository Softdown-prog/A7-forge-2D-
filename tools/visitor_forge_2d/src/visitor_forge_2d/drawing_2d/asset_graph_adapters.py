"""Adapt existing geometry outputs to the shared graph, retaining source evidence."""
import argparse
from copy import deepcopy
import re
from pathlib import Path
from . import asset_graph as a

SCHEMA = 'A7_ASSET_GRAPH_ADAPTATION_V1'
require = a.require


def style_map(styles, ids):
    require(isinstance(styles, dict) and set(styles) == set(ids), 'explicit style for each source part required')
    for s in styles.values():
        a.canvas.fields(s, ('role', 'material', 'pattern', 'color'))


def part(k, parent, anchor, joint, layer, program, style):
    return {'id': k, 'parent': parent, 'relation': 'contact' if parent is not None else None,
            'anchor': deepcopy(anchor), 'joint': joint, 'layer': layer,
            'program': deepcopy(program), 'fillRule': 'evenodd', **deepcopy(style)}


def assembly(intent, source, styles):
    require(intent['view'] == 'front', 'assembly adapter exports only the front paths')
    parts = source['parts']
    ids = [p['id'] for p in parts]
    require(len(ids) == len(set(ids)), 'duplicate source part')
    style_map(styles, ids)
    order = source['front_layer_order']
    require(order == [p['id'] for p in sorted(parts, key=lambda p: p['layer'])], 'front layer mismatch')
    contacts = {c['child']: c for c in source['contacts']}
    require(len(contacts) == len(source['contacts']) and set(contacts) == {p['id'] for p in parts if p['parent'] is not None}, 'contact coverage mismatch')
    out = []
    for p in parts:
        k, parent = p['id'], p['parent']
        c = contacts.get(k)
        if c is not None:
            require(c['parent'] == parent, 'contact parent mismatch')
        out.append(part(k, parent, c['anchor_xy'] if c else None, None, p['layer'], p['front_program'], styles[k]))
    return out


def contours(intent, source, styles, pose):
    # The source is planar and carries no certified camera/view identity.
    require(intent['view'] == 'icon', 'schematic contours require icon view')
    sk = source['skeleton']
    require(sk['schema'] == 'A7_PLANAR_ARTICULATION_V1', 'invalid skeleton schema')
    root = sk['root']; bones = sk['bones']
    joints = sk['posed_joints_xy' if pose else 'rest_joints_xy']
    posed = sk['posed_joints_xy']
    paths = source['posed_parts' if pose else 'rest_parts']
    by_id = {p['id']: (i, p) for i, p in enumerate(paths)}
    expected = {'joint:' + j for j in joints} | {'bone:' + b['id'] for b in bones}
    require(len(by_id) == len(paths) and set(by_id) == expected, 'contour coverage mismatch')
    style_map(styles, expected)
    expected_contacts = {(f"bone:{b['id']}", 'joint:' + j): posed[j] for b in bones for j in (b['parent'], b['id'])}
    contacts = {(c['tube'], c['joint']): c['anchor_xy'] for c in source['posed_contacts']}
    require(len(contacts) == len(source['posed_contacts']) and contacts == expected_contacts, 'contour contact mismatch')
    require(root in joints and len(joints) == len(bones)+1, 'invalid skeleton size')
    out = []
    def emit(k, parent, anchor, joint, kind, joint_ids):
        layer, p = by_id[k]
        require(p['kind'] == kind and p['joint_ids'] == joint_ids, 'contour identity mismatch')
        out.append(part(k.replace(':', '_'), parent, anchor, joint, layer, p['program'], styles[k]))
    emit('joint:'+root, None, None, root, 'joint_disk', [root])
    seen = {root}
    for b in bones:
        j, parent = b['id'], b['parent']
        require(parent in seen and j not in seen and j in joints, 'invalid bone hierarchy')
        emit('bone:'+j, 'joint_'+parent, joints[parent], j, 'bone_tube', [parent, j])
        emit('joint:'+j, 'bone_'+j, joints[j], j, 'joint_disk', [j])
        seen.add(j)
    return out


def adapt(intent, source, styles, revision, expected_sha, *, pose=True):
    """Keep the complete original in a receipt, never in the model input."""
    key = a.validate_intent(intent)
    require(isinstance(revision, str) and re.fullmatch('[0-9a-f]{40}', revision), 'invalid source revision')
    require(isinstance(source, dict) and a.digest(source) == expected_sha, 'source hash mismatch')
    require(type(pose) is bool, 'invalid pose selector')
    kind = source.get('schema')
    if kind == 'A7_SEMANTIC_ASSEMBLY_V1':
        require(pose, 'assembly has no rest pose selector')
        parts = assembly(intent, source, styles)
    elif kind == 'A7_ARTICULATED_CONTOURS_V1':
        parts = contours(intent, source, styles, pose)
    else:
        raise ValueError('unsupported source contract')
    graph = {'schema': a.GRAPH, 'intentSha256': key, 'parts': parts, **a.FLAGS}
    metrics = a.validate(intent, graph)
    return {'schema': SCHEMA, 'sourceSchema': kind, 'sourceRevision': revision,
            'sourceSha256': expected_sha, 'source': deepcopy(source), 'styles': deepcopy(styles),
            'intent': deepcopy(intent), 'graph': graph, 'graphSha256': metrics['graphSha256'],
            'pose': pose, 'geometryCertified': False, **a.FLAGS}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('intent', 'source', 'styles', 'revision', 'source-sha', 'output'):
        p.add_argument('--'+name, required=True)
    p.add_argument('--rest', action='store_true')
    args = p.parse_args()
    try:
        receipt = adapt(a.load(args.intent), a.load(args.source), a.load(args.styles), args.revision, args.source_sha, pose=not args.rest)
        with Path(args.output).open('xb') as stream:
            stream.write(a.canonical(receipt)+b'\n')
    except (ValueError, TypeError, KeyError, OSError, ArithmeticError) as exc:
        p.exit(2, str(exc)+'\n')


if __name__ == '__main__':
    main()
