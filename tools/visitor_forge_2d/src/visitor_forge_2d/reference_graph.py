"""Audit explicit 2D anatomical relations without inventing missing landmarks."""
import argparse
from collections import Counter
import json
from math import hypot, isfinite
from pathlib import Path

from .reference_landmarks import point

CONTRACT = 'A7_REFERENCE_GRAPH_V1'
VISIBLE = ('manual', 'matched', 'reacquired')
UNKNOWN = ('missing', 'ambiguous', 'untracked', 'unobservable')


def name(value):
    if not isinstance(value, str) or not value.isascii() or not value.isidentifier():
        raise ValueError('Invalid graph identifier')
    return value


def number(value, low, high):
    if type(value) not in (int, float) or not low <= value <= high or not isfinite(value):
        raise ValueError('Invalid graph tolerance')
    return value


def index_tracks(tracks):
    result = {}
    items = tracks['tracks']
    if not isinstance(items, list) or not 1 <= len(items) <= 256:
        raise ValueError('Expected 1..256 tracks')
    for track in items:
        key = (name(track['action']), name(track['name']))
        obs = track['observations']
        if key in result or not isinstance(obs, list) or not 1 <= len(obs) <= 256:
            raise ValueError('Invalid or duplicate track')
        frames = {}
        for o in obs:
            i, status = o['index'], o['status']
            if type(i) is not int or not 0 <= i < 256 or i in frames or status not in VISIBLE + UNKNOWN:
                raise ValueError('Invalid or duplicate observation')
            if status in VISIBLE:
                point(o.get('point'))
            elif 'point' in o:
                raise ValueError('Unobserved point cannot contain coordinates')
            frames[i] = o
        result[key] = frames
    return result


def audit(tracks, graph):
    if (tracks.get('contract') != 'A7_REFERENCE_TRACKS_V1' or graph.get('contract') != CONTRACT
            or graph.get('sourceSha256') != tracks.get('sourceSha256')
            or graph.get('grid') != tracks.get('grid') or graph.get('grid') != [64, 64]):
        raise ValueError('Graph reference mismatch')
    indexed = index_tracks(tracks)
    edges = graph['edges']
    if not isinstance(edges, list) or not 1 <= len(edges) <= 128:
        raise ValueError('Expected 1..128 edges')
    relations, seen, suspect, manual_conflicts = [], set(), set(), set()
    actions = sorted({a for a, _ in indexed})
    for edge in edges:
        a, b = name(edge['a']), name(edge['b'])
        pair = tuple(sorted((a, b)))
        if a == b or pair in seen:
            raise ValueError('Duplicate or self edge')
        seen.add(pair)
        lo = number(edge['minRatio'], 0, 1)
        hi = number(edge['maxRatio'], 1, 4)
        slack = number(edge['slack'], 0, 16)
        for action in actions:
            if (action, a) not in indexed or (action, b) not in indexed:
                raise ValueError('Missing edge endpoint in action: '+action)
            left, right = indexed[action, a], indexed[action, b]
            common = sorted(left.keys() & right.keys())
            baseline = next((i for i in common if left[i]['status'] == right[i]['status'] == 'manual'), None)
            if baseline is None:
                raise ValueError('Edge requires shared manual baseline: '+action)
            distance = lambda i: hypot(*(u-v for u,v in zip(left[i]['point'],right[i]['point'])))
            rest = distance(baseline)
            if rest == 0:
                raise ValueError('Zero baseline distance')
            lower, upper = max(0, rest*lo-slack), rest*hi+slack
            frames = []
            for i in sorted(left.keys() | right.keys()):
                x, y = left.get(i), right.get(i)
                if not x or not y or x['status'] not in VISIBLE or y['status'] not in VISIBLE:
                    frames.append({'index':i,'status':'unknown'}); continue
                dist = distance(i)
                status = 'within' if lower <= dist <= upper else 'outside'
                frames.append({'index':i,'status':status,'distance':round(dist,3)})
                if status == 'outside':
                    for n,o in ((a,x),(b,y)):
                        target = manual_conflicts if o['status'] == 'manual' else suspect
                        target.add((action,n,i))
            relations.append({'action':action,'a':a,'b':b,'baselineIndex':baseline,
                              'baselineDistance':round(rest,3),'bounds':[round(lower,3),round(upper,3)],
                              'frames':frames})
    records = lambda values: [{'action':a,'name':n,'index':i} for a,n,i in sorted(values)]
    counts = Counter(f['status'] for r in relations for f in r['frames'])
    automatic = {(a,n,i) for (a,n),frames in indexed.items() for i,o in frames.items()
                 if o['status'] in ('matched','reacquired')}
    return {'contract':'A7_REFERENCE_GRAPH_REPORT_V1','sourceSha256':tracks['sourceSha256'],
            'grid':[64,64],'relations':relations,'edgeChecks':{s:counts[s] for s in ('within','outside','unknown')},
            'automaticCandidates':len(automatic),'suspectAutomatic':records(suspect),
            'manualConflicts':records(manual_conflicts),'notFlaggedAutomatic':len(automatic-suspect),
            'rigInferred':False,'artApproved':False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('tracks','graph','output'):
        parser.add_argument('--'+arg,required=True,type=Path)
    args = parser.parse_args()
    try:
        read = lambda p: json.loads(p.read_text(encoding='utf-8'))
        result = audit(read(args.tracks),read(args.graph))
        with args.output.open('x',encoding='utf-8') as f:
            json.dump(result,f,indent=2); f.write('\n')
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,str(exc)+'\n')


if __name__ == '__main__':
    main()
