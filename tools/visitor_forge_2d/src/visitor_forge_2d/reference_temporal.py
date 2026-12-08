"""Temporal novelty evidence in explicitly aligned reference cells; never remove pixels."""
from pathlib import Path

from PIL import Image, ImageFilter

from .reference_detail import keys
from .reference_effect_evidence import ColorEvidence
from .reference_regions import components


def foreground(mask):
    w,_ = mask.size
    return {(i%w,i//w) for i,v in enumerate(mask.tobytes()) if v >= 128}


def analyze(directory, report, *, baseline_actions, target_action, aligned=False, tolerance=3, min_area=8, source=None):
    if aligned is not True:
        raise ValueError('Explicit shared cell alignment required')
    if (not isinstance(baseline_actions,(list,tuple)) or not baseline_actions or
            any(not isinstance(a,str) for a in baseline_actions) or
            len(set(baseline_actions)) != len(baseline_actions) or target_action in baseline_actions or
            type(tolerance) is not int or not 0 <= tolerance <= 8 or
            type(min_area) is not int or not 1 <= min_area <= 1024):
        raise ValueError('Invalid temporal policy')
    if report.get('contract') != 'A7_REFERENCE_REPORT_V1':
        raise ValueError('Expected full reference report')
    ids = keys(report['frames']); masks = {}; size = None
    for frame,(action,index) in zip(report['frames'],ids,strict=True):
        if action not in baseline_actions and action != target_action:
            continue
        with Image.open(Path(directory)/f'{action}_{index:02}.png') as mask:
            x,y,r,b = frame['box']
            if (mask.mode != 'L' or mask.size != (r-x,b-y) or
                    max(mask.size)>512 or not frame['bounds'] or mask.getbbox() != tuple(frame['bounds'])):
                raise ValueError('Invalid aligned mask geometry')
            if size is None:
                size = mask.size
            if mask.size != size:
                raise ValueError('Aligned cells must have equal dimensions')
            if (len(masks)+1)*size[0]*size[1]>4_194_304:
                raise ValueError('Temporal input exceeds pixel budget')
            masks[action,index] = foreground(mask)
            if not masks[action,index]:
                raise ValueError('Empty aligned mask')
    if any(sum(a==action for a,i in masks)<2 for action in baseline_actions):
        raise ValueError('At least two frames per baseline action required')
    targets = {k:v for k,v in masks.items() if k[0]==target_action}
    if len(targets)<2:
        raise ValueError('At least two target frames required')
    color = ColorEvidence(source, report, masks, baseline_actions) if source is not None else None
    base = set().union(*(v for k,v in masks.items() if k[0] in baseline_actions))
    envelope = Image.new('L',size)
    for p in base:
        envelope.putpixel(p,255)
    if tolerance:
        envelope = envelope.filter(ImageFilter.MaxFilter(2*tolerance+1))
    support = foreground(envelope)
    results = []
    for (action,index),points in sorted(targets.items()):
        overlap = points & support
        novel = points - support
        other = set().union(*(v for k,v in targets.items() if k!=(action,index)))
        records = []; ignored = 0
        for group in components(points):
            for region in components(group & novel):
                if len(region)<min_area:
                    ignored += len(region); continue
                xs,ys = zip(*region)
                kind = ('unanchored-unknown' if not overlap else
                        'attached-novel' if group & support else 'detached-novel')
                record = {'kind':kind,'pixels':len(region),
                                'bounds':[min(xs),min(ys),max(xs)+1,max(ys)+1],
                                'otherTargetOverlap':round(len(region & other)/len(region),4)}
                if color is not None:
                    record['colorEvidence'] = color.describe((action,index),region,record)
                records.append(record)
        results.append({'action':action,'index':index,'foregroundPixels':len(points),
                        'baselineSupportedPixels':len(overlap),'novelPixels':len(novel),
                        'smallNovelPixels':ignored,'regions':records})
    result = {'contract':'A7_REFERENCE_TEMPORAL_V1','sourceSha256':report['sourceSha256'],
            'grid':list(size),'coordinateSpace':'cell-relative-pixels','baselineActions':list(baseline_actions),
            'targetAction':target_action,'tolerancePixels':tolerance,'minRegionPixels':min_area,
            'baselineFrames':len(masks)-len(targets),'baselineEnvelopePixels':len(support),
            'frames':results,'effectsConfirmed':False,'masksModified':False,
            'rigInferred':False,'artApproved':False}
    if color is not None:
        result['colorPolicy'] = {'contract':'A7_REFERENCE_EFFECT_EVIDENCE_V1','rgbQuantization':16,
                                 'rgbDistanceThreshold':40,'baselinePaletteSize':color.palette_size,
                                 'priorityMinUnusualFraction':.75,'priorityMaxOtherOverlap':.15,
                                 'semanticEffectsConfirmed':False}
    return result
