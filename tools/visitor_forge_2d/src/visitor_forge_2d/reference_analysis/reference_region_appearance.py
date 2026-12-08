"""Review-only appearance recovery of unmatched geometric terminal transitions."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
from math import dist, floor
from pathlib import Path

from PIL import Image

from .reference_region_tracks import analyze as geometry, candidates


def patch_descriptor(cell, mask, point):
    x,y = map(floor,point)
    colors = [cell.getpixel((u,v))[:3] for v in range(max(0,y-2),min(cell.height,y+3))
              for u in range(max(0,x-2),min(cell.width,x+3)) if mask.getpixel((u,v)) >= 128]
    if len(colors)<6:
        return None
    mean = tuple(sum(c[i] for c in colors)/len(colors) for i in range(3))
    histogram = Counter(tuple(v//64 for v in c) for c in colors)
    return mean,{k:n/len(colors) for k,n in histogram.items()}


def appearance_distance(a,b):
    if a is None or b is None or any(x is None or y is None for x,y in zip(a,b,strict=True)):
        return None
    scores=[]
    for (m,h),(n,k) in zip(a,b,strict=True):
        color = dist(m,n)/(255*3**.5)
        texture = sum(abs(h.get(p,0)-k.get(p,0)) for p in h.keys()|k.keys())/2
        scores.append(.65*color+.35*texture)
    return max(scores)


def recover_pairs(before, after, gate, occupied_before, occupied_after):
    # Include already matched candidates among competitors: do not manufacture
    # uniqueness simply by removing the best alternative from the search.
    costs={}
    for i,a in enumerate(before):
        for j,b in enumerate(after):
            if max(dist(a['tip'],b['tip']),dist(a['base'],b['base']))>gate or not .5<=b['length']/a['length']<=2:
                continue
            score=appearance_distance(a['descriptor'],b['descriptor'])
            costs[i,j]=score
    def unique(options):
        options=list(options)
        if not options or any(cost is None for cost,_ in options):
            return None
        ranked=sorted(options)
        if ranked[0][0]>.22 or (len(ranked)>1 and ranked[1][0]-ranked[0][0]<.12):
            return None
        # Require actual competition resolved by appearance, not a lone pair.
        return ranked[0][1]
    forward={i:unique((s,j) for (ii,j),s in costs.items() if ii==i) for i in range(len(before))}
    reverse={j:unique((s,i) for (i,jj),s in costs.items() if jj==j) for j in range(len(after))}
    return [(i,j,round(costs[i,j],4)) for i,j in forward.items() if j is not None and reverse[j]==i
            and i not in occupied_before and j not in occupied_after
            and (sum(ii==i for ii,jj in costs)>1 or sum(jj==j for ii,jj in costs)>1)]


def analyze(source, directory, report, regions, *, aligned=False):
    if report.get('contract')!='A7_REFERENCE_REPORT_V1' or report['sourceSha256']!=regions.get('sourceSha256'):
        raise ValueError('Reference and region source mismatch')
    baseline=geometry(regions,aligned=aligned)
    raw=Path(source).read_bytes()
    if sha256(raw).hexdigest()!=report['sourceSha256']:
        raise ValueError('Source image hash mismatch')
    frames={(f['action'],f['index']):f for f in report['frames']}
    shapes={(f['action'],f['index']):f for f in regions['frames']}
    if len(frames)!=len(report['frames']) or frames.keys()!=shapes.keys():
        raise ValueError('Frame identity mismatch')
    previous=None; recoveries=[]; missing=0; total=0
    with Image.open(BytesIO(raw)) as image:
        if image.width*image.height>16_000_000 or list(image.size)!=report['size']:
            raise ValueError('Invalid image dimensions')
        for current in baseline['frames']:
            key=current['action'],current['index']; frame=frames[key]; shape=shapes[key]
            x,y,r,b=frame['box']
            if not (0<=x<r<=image.width and 0<=y<b<=image.height and max(r-x,b-y)<=512):
                raise ValueError('Invalid source cell')
            cell=image.crop((x,y,r,b)).convert('RGB')
            with Image.open(Path(directory)/f'{key[0]}_{key[1]:02}.png') as mask:
                if mask.mode!='L' or mask.size!=cell.size or list(mask.getbbox() or ())!=shape['bounds'] or frame['bounds']!=shape['bounds']:
                    raise ValueError('Mask geometry mismatch')
                values=candidates(shape)
                for v in values:
                    v['descriptor']=[patch_descriptor(cell,mask,v['tip']),patch_descriptor(cell,mask,v['base'])]
                    total+=1; missing+=any(p is None for p in v['descriptor'])
            if previous is not None and current['motionGate'] is not None:
                old,prior=previous
                occupied_before={v['previousCandidate'] for v in current['candidates'] if v['status']=='matched-candidate'}
                occupied_after={v['candidate'] for v in current['candidates'] if v['status']=='matched-candidate'}
                for i,j,cost in recover_pairs(prior,values,current['motionGate'],
                    {i for i,v in enumerate(prior) if v['candidate'] in occupied_before},
                    {j for j,v in enumerate(values) if v['candidate'] in occupied_after}):
                    recoveries.append({'action':key[0],'previousIndex':old['index'],'index':key[1],
                        'previousCandidate':prior[i]['candidate'],'candidate':values[j]['candidate'],'appearanceDistance':cost})
            previous=current,values
    return {'contract':'A7_REFERENCE_REGION_APPEARANCE_V1','sourceSha256':report['sourceSha256'],
            'baselineMatches':baseline['matchedTransitions'],'eligiblePreviousCandidates':baseline['eligiblePreviousCandidates'],
            'describedCandidates':total,'missingDescriptors':missing,'recoveredCandidates':len(recoveries),
            'recoveries':recoveries,'baselineUnchanged':True,'semanticLabelsInferred':False,'rigInferred':False,'artApproved':False}
