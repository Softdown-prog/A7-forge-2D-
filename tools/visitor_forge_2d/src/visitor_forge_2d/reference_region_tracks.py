"""Mutual, unambiguous geometric terminal correspondences in aligned cells."""
from math import dist, isfinite


def candidates(frame):
    x,y,r,b = frame['bounds']
    w,h = frame['grid']
    if not (0 < w <= 128 and 0 < h <= 128 and x < r and y < b):
        raise ValueError('Invalid crop geometry')
    def cell(p):
        u,v = p
        if not (0 <= u < w and 0 <= v < h):
            raise ValueError('Point outside crop grid')
        return [x+(u+.5)*(r-x)/w, y+(v+.5)*(b-y)/h]
    result = []
    for i,branch in enumerate(frame['components'][0]['terminalCandidates']):
        if branch['attachment'] not in ('core','junction'):
            continue
        path = [cell(p) for p in branch['path']]
        if len(path)<2 or branch['path'][0]!=branch['tip'] or branch['path'][-1]!=branch['base']:
            raise ValueError('Invalid terminal path')
        length = sum(dist(a,b) for a,b in zip(path,path[1:]))
        if length <= 0:
            raise ValueError('Degenerate terminal path')
        result.append({'candidate':i,'tip':path[0],'base':path[-1],'length':length})
    return result


def pair(before, after, gate, margin):
    costs = {}
    for i,a in enumerate(before):
        for j,b in enumerate(after):
            tip,base = dist(a['tip'],b['tip']),dist(a['base'],b['base'])
            ratio = b['length']/a['length']
            if max(tip,base)<=gate and .5<=ratio<=2:
                costs[i,j] = (tip+base)/2 + abs(a['length']-b['length'])/4
    def unique(options):
        ranked = sorted(options)
        if not ranked or (len(ranked)>1 and ranked[1][0]-ranked[0][0]<margin):
            return None
        return ranked[0][1]
    forward = {i:unique((cost,j) for (ii,j),cost in costs.items() if ii==i) for i in range(len(before))}
    reverse = {j:unique((cost,i) for (i,jj),cost in costs.items() if jj==j) for j in range(len(after))}
    return [(i,j,costs[i,j]) for i,j in forward.items() if j is not None and reverse[j]==i]


def analyze(report, *, aligned=False, max_motion=12, margin=1.5):
    if aligned is not True or report.get('contract') != 'A7_REFERENCE_REGIONS_V1':
        raise ValueError('Aligned region report required')
    if not (isfinite(max_motion) and 1<=max_motion<=32 and isfinite(margin) and .5<=margin<=8):
        raise ValueError('Invalid matching policy')
    frames = report['frames']
    if not 1<=len(frames)<=256:
        raise ValueError('Invalid frame count')
    ids = [(f['action'],f['index']) for f in frames]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate frame identity')
    output=[]; previous=None; next_id=0; matches=0; possible=0
    for f in sorted(frames,key=lambda f:(f['action'],f['index'])):
        values = candidates(f)
        if len(values)>256:
            raise ValueError('Too many terminal candidates')
        linked={}; gate=None
        if previous and previous[0]['action']==f['action'] and previous[0]['index']+1==f['index']:
            old,prior,prior_ids = previous
            extent = max(old['bounds'][2]-old['bounds'][0],old['bounds'][3]-old['bounds'][1],
                         f['bounds'][2]-f['bounds'][0],f['bounds'][3]-f['bounds'][1])
            gate=min(max_motion,max(2,extent*.12))
            possible+=len(prior)
            for i,j,cost in pair(prior,values,gate,margin):
                linked[j]=(prior_ids[i],prior[i]['candidate'],round(cost,3))
            matches+=len(linked)
        tracks=[]; current_ids=[]
        for j,v in enumerate(values):
            if j in linked:
                track,prior_candidate,cost=linked[j]
                evidence={'status':'matched-candidate','previousCandidate':prior_candidate,'cost':cost}
            else:
                track=next_id; next_id+=1
                evidence={'status':'unmatched' if gate is not None else 'seed'}
            current_ids.append(track)
            tracks.append({**v,'track':track,**evidence})
        output.append({'action':f['action'],'index':f['index'],'motionGate':gate,'candidates':tracks})
        previous=(f,values,current_ids)
    return {'contract':'A7_REFERENCE_REGION_TRACKS_V1','sourceSha256':report['sourceSha256'],
            'coordinateSpace':'cell-relative-pixels','maxMotionPixels':max_motion,'margin':margin,
            'matchedTransitions':matches,'eligiblePreviousCandidates':possible,'tracksStarted':next_id,
            'frames':output,'rigInferred':False,'semanticLabelsInferred':False,'artApproved':False}
