"""Checkerboard-aware review evidence, not alpha reconstruction."""
import argparse
from hashlib import sha256
import json
from math import floor, isfinite
from pathlib import Path
from statistics import median
from PIL import Image, ImageDraw, ImageChops


def box_ok(box, size):
    return (isinstance(box, list) and len(box) == 4 and all(type(v) is int for v in box)
            and 0 <= box[0] < box[2] <= size[0] and 0 <= box[1] < box[3] <= size[1])


def axis(value, period, origin, margin):
    t = (value + .5 - origin) / period
    tile = floor(t)
    return tile, min(t-tile, tile+1-t)*period >= margin


def model(image, policy):
    if policy.get('contract') != 'A7_CHECKER_POLICY_V1':
        raise ValueError('Unsupported checker policy')
    periods, origin, margin = policy['period'], policy['origin'], policy['boundaryMargin']
    if (len(periods)!=2 or len(origin)!=2 or not all(isinstance(v,(int,float)) and isfinite(v) for v in [*periods,*origin,margin])
            or not all(4<=p<=128 for p in periods) or not 0<=margin<min(periods)/2):
        raise ValueError('Invalid checker geometry')
    xs=[axis(x,periods[0],origin[0],margin) for x in range(image.width)]
    ys=[axis(y,periods[1],origin[1],margin) for y in range(image.height)]
    pix=image.load()
    def samples(boxes):
        if not 1<=len(boxes)<=16 or any(not box_ok(b,image.size) for b in boxes):
            raise ValueError('Invalid calibration boxes')
        if sum((r-x)*(b-y) for x,y,r,b in boxes)>1_000_000:
            raise ValueError('Calibration pixel budget exceeded')
        out=[[],[]]
        for x,y,r,b in boxes:
            for j in range(y,b):
                ty,iy=ys[j]
                if not iy: continue
                for i in range(x,r):
                    tx,ix=xs[i]
                    if ix: out[(tx+ty)%2].append(pix[i,j])
        if min(map(len,out))<32: raise ValueError('Insufficient checker samples')
        return out
    train,hold=policy['calibrationBoxes'],policy['validationBoxes']
    if any(max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3]) for a in train for b in hold):
        raise ValueError('Calibration and validation overlap')
    training=samples(train)
    colors=[tuple(round(median(p[i] for p in group)) for i in range(3)) for group in training]
    def residual(p,c): return max(abs(a-b) for a,b in zip(p,c))
    if residual(*colors)<40: raise ValueError('Insufficient checker contrast')
    errors=sorted(residual(p,colors[k]) for k,group in enumerate(training) for p in group)
    tolerance=max(12,errors[int(.95*(len(errors)-1))]+6)
    if tolerance>32: raise ValueError('Calibration too noisy')
    validation=samples(hold)
    agreement=[sum(min(residual(p,c) for c in colors)<=tolerance for p in group)/len(group) for group in validation]
    phase_agreement=[sum(residual(p,colors[k])<=tolerance for p in group)/len(group) for k,group in enumerate(validation)]
    if min(agreement)<.9: raise ValueError('Checker validation failed')
    return xs,ys,colors,tolerance,agreement,phase_agreement,residual


def analyze(source, layout, policy, output=None):
    raw=Path(source).read_bytes(); digest=sha256(raw).hexdigest()
    if (layout.get('contract')!='A7_STATIC_REFERENCE_LAYOUT_V1' or layout.get('background')!='opaque-chroma-review'
            or layout.get('sourceSha256')!=digest or policy.get('sourceSha256')!=digest):
        raise ValueError('Source or layout mismatch')
    with Image.open(source) as im:
        if im.width*im.height>16_000_000 or list(im.size)!=layout['size'] or im.convert('RGBA').getchannel('A').getextrema()!=(255,255):
            raise ValueError('Expected bounded opaque source')
        image=im.convert('RGB')
    xs,ys,colors,tolerance,agreement,phase_agreement,residual=model(image,policy)
    claimed=Image.new('L',image.size); pix=image.load(); rows=[]; ids=set()
    if not 1<=len(layout['parts'])<=128: raise ValueError('Invalid part count')
    # Calibration regions are explicitly empty and must not intersect authored ROIs.
    excluded=Image.new('L',image.size); draw=ImageDraw.Draw(excluded)
    for x,y,r,b in policy['calibrationBoxes']+policy['validationBoxes']:
        draw.rectangle((x,y,r-1,b-1),fill=255)
    review=Image.new('RGB',image.size)
    for part in layout['parts']:
        name=part['id']; polygon=part['polygon']
        if (not isinstance(name,str) or name in ids or not 3<=len(polygon)<=128 or
                any(len(p)!=2 or any(type(v)is not int or not 0<=v<s for v,s in zip(p,image.size)) for p in polygon)):
            raise ValueError('Invalid part')
        ids.add(name); xx,yy=zip(*polygon); x,y,r,b=min(xx),min(yy),max(xx)+1,max(yy)+1
        box=(x,y,r,b); roi=Image.new('L',(r-x,b-y)); ImageDraw.Draw(roi).polygon([(u-x,v-y) for u,v in polygon],fill=255)
        if ImageChops.multiply(roi,claimed.crop(box)).getbbox() or ImageChops.multiply(roi,excluded.crop(box)).getbbox():
            raise ValueError('Overlapping part or calibration region')
        claimed.paste(255,box,roi); counts=[0,0,0,0]; values=[]; region=roi.load()
        for j in range(y,b):
            ty,iy=ys[j]
            for i in range(x,r):
                if not region[i-x,j-y]: values.append((0,0,0)); continue
                p=pix[i,j]; tx,ix=xs[i]; chroma=max(p)-min(p)>=8
                # Preserve chromatic evidence, add neutral deviations only away from grid boundaries.
                if chroma: k=0
                elif ix and iy and min(residual(p,c) for c in colors)>tolerance: k=1
                elif ix and iy: k=2
                else: k=3
                counts[k]+=1; values.append(((70,190,120),(245,175,40),(35,40,48),(90,95,105))[k])
        layer=Image.new('RGB',roi.size); layer.putdata(values); review.paste(layer,box,roi)
        rows.append({'id':name,'regionPixels':sum(counts),'chromaticPixels':counts[0],'additionalNeutralCandidates':counts[1],
                     'checkerCompatiblePixels':counts[2],'unresolvedBoundaryPixels':counts[3]})
    if output is not None: review.save(output)
    return {'contract':'A7_STATIC_CHECKER_EVIDENCE_V1','sourceSha256':digest,'colors':[list(c) for c in colors],
            'tolerance':tolerance,'validationAgreement':[round(v,4) for v in agreement],
            'phaseAgreement':[round(v,4) for v in phase_agreement],'parts':rows,
            'alphaRestored':False,'artApproved':False,'depthInferred':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('image','layout','policy','output'): p.add_argument('--'+arg,required=True,type=Path)
    p.add_argument('--review',type=Path)
    a=p.parse_args(); report=analyze(a.image,json.loads(a.layout.read_text()),json.loads(a.policy.read_text()),a.review)
    with a.output.open('x',encoding='utf-8') as f: json.dump(report,f,indent=2);f.write('\n')


if __name__=='__main__': main()
