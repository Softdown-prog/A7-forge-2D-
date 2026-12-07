"""Conservative graph-guided refinement of missing 2D observations."""
import argparse
import copy
import json
from math import hypot
from pathlib import Path
import zlib

from .reference_appearance import unpack_appearance
from .reference_graph import audit, index_tracks, VISIBLE
from .reference_match import candidates
from .reference_landmarks import track


def choose(before, after, center, constraints):
    """Filter appearance hypotheses by visible neighbors; never synthesize points."""
    if not constraints:
        return None
    scores, reason = candidates(before, after, center, 4, 5)
    if reason:
        return None
    allowed = [(s,x,y) for s,x,y in scores if all(
        lo <= hypot(x-p[0], y-p[1]) <= hi for p,lo,hi in constraints)]
    if not allowed:
        return None
    score,x,y = allowed[0]
    other = max((s for s,a,b in allowed[1:] if max(abs(a-x),abs(b-y))>1), default=0)
    if score < .80 or score-other < .055:
        return None
    return {'point':[x,y], 'score':round(score,4), 'margin':round(score-other,4)}


def refine(detail, appearance, tracks, graph):
    if tracks.get('sourceSha256') != detail.get('sourceSha256') or tracks.get('grid') != detail.get('grid'):
        raise ValueError('Track reference mismatch')
    before = audit(tracks, graph)
    indexed = index_tracks(tracks)
    colors = unpack_appearance(appearance, detail)
    suspect = {(o['action'],o['name'],o['index']) for o in before['suspectAutomatic']+before['manualConflicts']}
    links = {}
    for relation in before['relations']:
        action,a,b = (relation[k] for k in ('action','a','b'))
        for n,neighbor in ((a,b),(b,a)):
            links.setdefault((action,n),[]).append((neighbor,*relation['bounds']))

    def constraints(action, name, index):
        result = []
        for neighbor,lo,hi in links.get((action,name),[]):
            o = indexed[action,neighbor].get(index)
            if o and o['status'] in VISIBLE and (action,neighbor,index) not in suspect:
                result.append((o['point'],lo,hi))
        return result

    output = copy.deepcopy(tracks)
    proposed = {}
    for t in output['tracks']:
        action,name = t['action'],t['name']
        anchor = None
        for o in sorted(t['observations'],key=lambda v:v['index']):
            i = o['index']
            if o['status'] in VISIBLE:
                anchor = o if (action,name,i) not in suspect else None
                continue
            if o['status'] == 'unobservable':
                anchor = None
                continue
            if anchor is None or not 1 <= i-anchor['index'] <= 3:
                continue
            j = anchor['index']
            if (action,j) not in colors or (action,i) not in colors:
                raise ValueError('Missing appearance frame')
            a,b = colors[action,j], colors[action,i]
            p = tuple(anchor['point'])
            if p not in a:
                raise ValueError('Track anchor outside foreground')
            c = constraints(action,name,i)
            reverse_c = constraints(action,name,j)
            proposal = choose(a,b,p,c)
            if proposal is None:
                continue
            reverse = choose(b,a,tuple(proposal['point']),reverse_c)
            if reverse is None or max(abs(u-v) for u,v in zip(reverse['point'],p))>1:
                continue
            key = (action,name,i)
            proposed[key] = (o,copy.deepcopy(o))
            o.clear(); o.update(index=i,status='reacquired' if i-j>1 else 'matched',
                                anchorIndex=j,matchMethod='graph-guided',
                                graphNeighbors=len(c),reversePoint=reverse['point'],**proposal)
    # Check simultaneous proposals together; roll back any conflicting proposal.
    checked = audit(output,graph)
    conflicts = {(o['action'],o['name'],o['index']) for o in checked['suspectAutomatic']}
    rejected = proposed.keys() & conflicts
    for key in rejected:
        o,original = proposed[key]
        o.clear(); o.update(original)
    final = audit(output,graph)
    output['guidance'] = {'contract':'A7_REFERENCE_GUIDANCE_V1',
                          'proposed':len(proposed),'rejected':len(rejected),
                          'added':len(proposed)-len(rejected),
                          'before':before['edgeChecks'],'after':final['edgeChecks']}
    output['rigInferred'] = False
    output['artApproved'] = False
    return output


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for arg in ('detail','annotations','appearance','graph','output'):
        p.add_argument('--'+arg,required=True,type=Path)
    args = p.parse_args()
    try:
        read = lambda path: json.loads(path.read_text(encoding='utf-8'))
        detail,ann,app,graph = map(read,(args.detail,args.annotations,args.appearance,args.graph))
        result = refine(detail,app,track(detail,ann,app,max_gap=2),graph)
        with args.output.open('x',encoding='utf-8') as f:
            json.dump(result,f,indent=2); f.write('\n')
    except (ValueError,KeyError,TypeError,OSError,zlib.error) as exc:
        p.exit(2,str(exc)+'\n')


if __name__ == '__main__':
    main()
