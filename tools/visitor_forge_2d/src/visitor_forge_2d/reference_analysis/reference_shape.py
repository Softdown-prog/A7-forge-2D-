"""Deterministic silhouette boundary and topology hints from reference signatures."""
import argparse
import json
from pathlib import Path

SIZE = 24
NEIGHBORS = ((0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1))


def decode(value):
    if not isinstance(value, str) or len(value) != 144 or any(c not in '0123456789abcdef' for c in value):
        raise ValueError('Expected a lowercase 144-digit mask24Hex')
    bits = f'{int(value, 16):0576b}'
    return {(i % SIZE, i // SIZE) for i, b in enumerate(bits) if b == '1'}


def encode(points):
    bits = ''.join('1' if (x,y) in points else '0' for y in range(SIZE) for x in range(SIZE))
    return f'{int(bits,2):0144x}'


def neighbors(point, pixels):
    x,y = point
    return [int((x+dx,y+dy) in pixels) for dx,dy in NEIGHBORS]


def thin(pixels):
    """Zhang-Suen thinning on a zero-padded grid; not an anatomical rig."""
    pixels = set(pixels)
    while True:
        changed = False
        for phase in (0,1):
            remove = set()
            for p in pixels:
                n = neighbors(p,pixels)
                if not 2 <= sum(n) <= 6 or sum(a==0 and b==1 for a,b in zip(n,n[1:]+n[:1])) != 1:
                    continue
                triples = ((0,2,4),(2,4,6)) if phase == 0 else ((0,2,6),(0,4,6))
                if all(not all(n[i] for i in t) for t in triples):
                    remove.add(p)
            # A complete 2x2 component can disappear in a single subiteration.
            # Preserve one deterministic representative of any vanishing component.
            pending = set(remove)
            while pending:
                seed = pending.pop(); component = {seed}; stack = [seed]
                touches_survivor = False
                while stack:
                    x,y = stack.pop()
                    for dx,dy in NEIGHBORS:
                        q = (x+dx,y+dy)
                        if q in pending:
                            pending.remove(q); component.add(q); stack.append(q)
                        elif q in pixels and q not in remove:
                            touches_survivor = True
                if not touches_survivor:
                    remove.discard(min(component, key=lambda p:(p[1],p[0])))
            pixels.difference_update(remove)
            changed |= bool(remove)
        if not changed:
            return pixels


def describe(signature):
    pixels = decode(signature)
    boundary = {p for p in pixels if not all(neighbors(p,pixels)[i] for i in (0,2,4,6))}
    skeleton = thin(pixels)
    endpoints = sorted((p for p in skeleton if sum(neighbors(p,skeleton)) == 1), key=lambda p:(p[1],p[0]))
    junctions = sorted((p for p in skeleton if sum(neighbors(p,skeleton)) >= 3), key=lambda p:(p[1],p[0]))
    centroid = [round(sum(p[i] for p in pixels)/len(pixels),3) for i in (0,1)] if pixels else None
    return {'occupiedCells':len(pixels),'centroid':centroid,'boundary24Hex':encode(boundary),
            'skeleton24Hex':encode(skeleton),'endpoints':[list(p) for p in endpoints],
            'junctionCandidates':[list(p) for p in junctions]}


def analyze(report):
    if report.get('contract') not in ('A7_REFERENCE_REPORT_V1','A7_REFERENCE_SUMMARY_V1'):
        raise ValueError('Unsupported reference contract')
    frames = report.get('frames')
    if not isinstance(frames,list) or not 1 <= len(frames) <= 256:
        raise ValueError('Expected 1..256 frames')
    seen = set(); results = []
    for frame in frames:
        action,index = frame['action'],frame['index']
        if not isinstance(action,str) or not action.isascii() or not action.isidentifier() or type(index) is not int or not 0 <= index < 256 or (action,index) in seen:
            raise ValueError('Invalid or duplicate frame ID')
        seen.add((action,index))
        if 'mask24Hex' not in frame:
            raise ValueError(f'Missing signature for {action}:{index}')
        results.append({'action':action,'index':index,**describe(frame['mask24Hex'])})
    return {'contract':'A7_REFERENCE_SHAPE_V1','sourceSha256':report['sourceSha256'],
            'grid':[SIZE,SIZE],'coordinateSpace':'cell-relative-grid','frames':results,
            'rigInferred':False,'artApproved':False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--report',required=True,type=Path)
    p.add_argument('--output',required=True,type=Path)
    a = p.parse_args()
    try:
        result = analyze(json.loads(a.report.read_text(encoding='utf-8')))
        with a.output.open('x',encoding='utf-8') as stream:
            json.dump(result,stream,indent=2); stream.write('\n')
    except (ValueError,KeyError,TypeError,OSError) as exc:
        p.exit(2,str(exc)+'\n')


if __name__ == '__main__':
    main()
