"""Measure explicitly annotated 2D structural paths and surfaces, without inferring depth."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from PIL import Image, ImageDraw
from .reference_checker import analyze as checker_analyze, model


def measure(source, layout, checker, annotations, preview=None):
    digest = sha256(Path(source).read_bytes()).hexdigest()
    if (annotations.get('contract') != 'A7_STATIC_STRUCTURE_LAYOUT_V1' or
            annotations.get('sourceSha256') != digest):
        raise ValueError('Structure/source mismatch')
    baseline = checker_analyze(source, layout, checker)
    with Image.open(source) as im:
        image = im.convert('RGB')
    xs, ys, colors, tolerance, _, _, residual = model(image, checker)
    pix = image.load()
    parts = {p['id']: p for p in layout['parts']}
    owner = Image.new('I', image.size)
    indices = {n: i for i, n in enumerate(parts, 1)}
    for n, part in parts.items():
        ImageDraw.Draw(owner).polygon([tuple(p) for p in part['polygon']], fill=indices[n])
    features = annotations['features']
    if not isinstance(features, list) or not 1 <= len(features) <= 128:
        raise ValueError('Invalid feature count')
    seen = set(); rows = []; budget = 0
    review = image.copy(); overlay = ImageDraw.Draw(review)
    for f in features:
        name, part, kind, points = (f[k] for k in ('id','part','kind','points'))
        role = f['role']
        if (not isinstance(name,str) or not name or len(name)>64 or name in seen or part not in parts or
                not isinstance(role,str) or not role or len(role)>64 or kind not in ('path','surface') or
                not isinstance(points,list) or not (2 if kind=='path' else 3)<=len(points)<=128 or
                any(not isinstance(p,list) or len(p)!=2 or any(type(v) is not int or not 0<=v<s for v,s in zip(p,image.size)) for p in points)):
            raise ValueError('Invalid structural feature')
        seen.add(name)
        width=f.get('width',1)
        if type(width) is not int or not 1<=width<=64 or (kind=='surface' and 'width' in f):
            raise ValueError('Invalid path width')
        if len({tuple(p) for p in points})!=len(points):
            raise ValueError('Repeated feature point')
        xx,yy=zip(*points); pad=width if kind=='path' else 0
        x,y,r,b=max(0,min(xx)-pad),max(0,min(yy)-pad),min(image.width,max(xx)+pad+1),min(image.height,max(yy)+pad+1)
        budget+=(r-x)*(b-y)
        if budget>16_000_000: raise ValueError('Structural pixel budget exceeded')
        region=Image.new('L',(r-x,b-y)); draw=ImageDraw.Draw(region)
        local=[(u-x,v-y) for u,v in points]
        if kind=='path': draw.line(local,fill=255,width=width,joint='curve')
        else: draw.polygon(local,fill=255)
        bounds=region.getbbox(); counts=Counter(); mask=region.load(); owners=owner.load()
        for j in range(y,b):
            for i in range(x,r):
                if not mask[i-x,j-y]: continue
                if owners[i,j]!=indices[part]: raise ValueError('Feature outside declared part: '+name)
                p=pix[i,j]
                if max(p)-min(p)>=8: counts['chromatic']+=1
                elif xs[i][1] and ys[j][1] and min(residual(p,c) for c in colors)>tolerance: counts['neutral']+=1
                else: counts['unresolved']+=1
        total=sum(counts.values())
        if not total: raise ValueError('Empty feature')
        row={'id':name,'part':part,'kind':kind,'role':role,'bounds':[bounds[0]+x,bounds[1]+y,bounds[2]+x,bounds[3]+y],
             'pixels':total,'chromaticPixels':counts['chromatic'],'neutralCandidates':counts['neutral'],
             'unresolvedPixels':counts['unresolved'],'candidateFraction':round((counts['chromatic']+counts['neutral'])/total,4)}
        if kind=='path':
            row.update(projectedLength=round(sum(dist(a,b) for a,b in zip(points,points[1:])),2),authoredWidth=width)
            overlay.line([tuple(p) for p in points],fill=(250,190,40),width=2)
        else: overlay.line([tuple(p) for p in points+[points[0]]],fill=(80,210,230),width=2)
        rows.append(row)
    if preview is not None: review.save(preview)
    return {'contract':'A7_STATIC_STRUCTURE_EVIDENCE_V1','sourceSha256':baseline['sourceSha256'],'features':rows,
            'coordinates':'source-image-pixels','overlapAllowed':True,'rolesAuthored':True,
            'depthInferred':False,'materialConfirmed':False,'artApproved':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('image','layout','checker','annotations','output'): p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--preview',type=Path)
    a=p.parse_args(); read=lambda p:json.loads(p.read_text(encoding='utf-8'))
    report=measure(a.image,read(a.layout),read(a.checker),read(a.annotations),a.preview)
    with a.output.open('x',encoding='utf-8') as f: json.dump(report,f,indent=2); f.write('\n')


if __name__=='__main__': main()
