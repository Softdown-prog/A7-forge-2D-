"""Compare the original 17-creature capture with each explicit overlay intervention."""
import argparse
import json
from pathlib import Path

from PIL import Image
from visitor_forge_2d.reference_layers import compare
from south_batch import EXPECTED


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def audit(original, variant, mode, *, baseline_mode='original'):
    rows = []
    a,b = load(original/'capture.json'),load(variant/'capture.json')
    if a.get('captureMode') != baseline_mode or b.get('captureMode') != mode:
        raise ValueError('Capture mode mismatch')
    if not a.get('sourceCommit') or a['sourceCommit'] != b.get('sourceCommit'):
        raise ValueError('Capture source revision mismatch')
    if tuple(a['expected']) != EXPECTED or tuple(b['expected']) != EXPECTED:
        raise ValueError('Catalogue mismatch')
    for manifest in (a,b):
        if tuple(r['id'] for r in manifest['results']) != EXPECTED or any(
                r['status'] != 'captured' or r['edgeFrames'] or r['blankFrames'] for r in manifest['results']):
            raise ValueError('Incomplete or invalid capture')
    for kind in EXPECTED:
        layout=load(original/(kind+'.layout.json'))
        if layout != load(variant/(kind+'.layout.json')) or len(layout['frames']) != 12:
            raise ValueError('Paired layout mismatch')
        with Image.open(original/(kind+'.png')) as first, Image.open(variant/(kind+'.png')) as second:
            for f in layout['frames']:
                result=compare(first,second,tuple(f['box']),threshold=layout.get('threshold',30),
                               min_area=layout.get('minArea',12),inset=layout.get('inset',3))
                rows.append({'id':kind,'action':f['action'],'index':f['index'],**result})
    return {'mode':mode,'baselineMode':baseline_mode,'frames':rows,
            'changedFrames':sum(r['changedRgbaPixels']>0 for r in rows),
            'attackFramesChanged':sum(r['action']=='attack' and r['changedRgbaPixels']>0 for r in rows),
            'attackWithoutTerminalsBefore':sum(r['action']=='attack' and not r['originalGeometry']['mainTerminalCandidates'] for r in rows),
            'attackWithoutTerminalsAfter':sum(r['action']=='attack' and not r['variantGeometry']['mainTerminalCandidates'] for r in rows),
            'emptyVariantSkeletons':sum(not r['variantGeometry']['skeletonCells'] for r in rows),
            'nonAttackChanged':sum(r['action']!='attack' and r['changedRgbaPixels']>0 for r in rows)}


LOCAL_FX_CREATURES = frozenset({'mire-hydra','sand-goblin','desert-orc','dune-rat'})


def scope_violations(rows):
    return [{'id':r['id'],'action':r['action'],'index':r['index']}
            for r in rows if r['changedRgbaPixels'] and
            (r['action'] != 'attack' or r['id'] not in LOCAL_FX_CREATURES)]


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('original','no_ring','no_shadow','output'):
        p.add_argument(name,type=Path)
    p.add_argument('--no-local-fx',type=Path)
    a=p.parse_args()
    results=[audit(a.original,a.no_ring,'no-cast-ring'),audit(a.original,a.no_shadow,'no-shadow')]
    if a.no_local_fx is not None:
        local = audit(a.no_ring,a.no_local_fx,'no-ring-local-fx',baseline_mode='no-cast-ring')
        local['scopeViolations'] = scope_violations(local['frames'])
        local['changedCreatures'] = sorted({r['id'] for r in local['frames'] if r['changedRgbaPixels']})
        results.append(local)
    report={'contract':'A7_SOURCE_LAYER_COMPARISON_V1','creatures':len(EXPECTED),
            'comparisons':results,'completeEffectLayer':False,'bodyOnlyConfirmed':False,
            'rigInferred':False,'artApproved':False}
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('x',encoding='utf-8') as stream:
        json.dump(report,stream,indent=2); stream.write('\n')
    for row in results:
        print(json.dumps({k:v for k,v in row.items() if k!='frames'}))
    if any(not r['changedFrames'] or r['emptyVariantSkeletons'] for r in results) or results[0]['nonAttackChanged'] or any(r.get('scopeViolations') for r in results):
        raise SystemExit('Layer comparison invariants failed; inspect report')


if __name__=='__main__':
    main()
