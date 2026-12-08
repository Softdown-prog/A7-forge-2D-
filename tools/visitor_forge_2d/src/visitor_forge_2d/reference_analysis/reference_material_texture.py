"""Sample-level color/texture comparison; diagnostic only, never a material mask."""
import argparse
from collections import Counter
from math import dist, sqrt
import json
from pathlib import Path
from PIL import Image
from .reference_checker import model
from .reference_materials import analyze as validate_materials


def describe(points):
    """Use only supported pixels and adjacent pairs within one declared patch."""
    if len(points)<4:
        return None
    rgb=tuple(sum(p[i] for p in points.values())/len(points)/255 for i in range(3))
    lum={k:sum(p)/765 for k,p in points.items()}
    mean=sum(lum.values())/len(lum)
    spread=sqrt(sum((v-mean)**2 for v in lum.values())/len(lum))
    gradients=[]
    for dx,dy in ((1,0),(0,1)):
        edges=[abs(v-lum[x+dx,y+dy]) for (x,y),v in lum.items() if (x+dx,y+dy) in lum]
        if len(edges)<2:
            return None
        gradients.append(sum(edges)/len(edges))
    return {'color':rgb,'texture':(spread,*gradients),'pixels':len(points)}


def score(a,b,texture):
    color=dist(a['color'],b['color'])/sqrt(3)
    if not texture:
        return color
    # Fixed weighting, not tuned against held-out rectangles.
    return .6*color+.4*dist(a['texture'],b['texture'])/sqrt(3)


def predict(value, prototypes, *, texture):
    if value is None or any(not values for values in prototypes.values()):
        return 'unknown'
    ranked=sorted((min(score(value,p,texture) for p in values),name) for name,values in prototypes.items())
    if not ranked or ranked[0][0]>.22 or (len(ranked)>1 and ranked[1][0]-ranked[0][0]<.04):
        return 'unknown'
    return ranked[0][1]


def analyze(source,layout,checker,policy):
    # Reuse all existing source, ROI, sample-overlap and split validation.
    baseline=validate_materials(source,layout,checker,policy)
    with Image.open(source) as im: image=im.convert('RGB')
    xs,ys,colors,tolerance,_,_,residual=model(image,checker)
    pixels=image.load(); prototypes={n:[] for n in sorted(policy['labels'])}; held=[]; missing=Counter()
    for index,s in enumerate(policy['samples']):
        x,y,r,b=s['box']; points={}
        for j in range(y,b):
            for i in range(x,r):
                p=pixels[i,j]
                if max(p)-min(p)>=8 or (xs[i][1] and ys[j][1] and min(residual(p,c) for c in colors)>tolerance):
                    points[i,j]=p
        value=describe(points)
        if value is None: missing[s['split']]+=1
        if s['split']=='train':
            if value is not None: prototypes[s['material']].append(value)
        else: held.append((index,s['material'],value))
    rows=[{'sample':i,'expected':label,'descriptorAvailable':v is not None,
           'colorOnly':predict(v,prototypes,texture=False),'colorTexture':predict(v,prototypes,texture=True)}
          for i,label,v in held]
    def metrics(key):
        return {'correct':sum(r[key]==r['expected'] for r in rows),
                'unknown':sum(r[key]=='unknown' for r in rows),
                'wrong':sum(r[key] not in ('unknown',r['expected']) for r in rows)}
    return {'contract':'A7_STATIC_MATERIAL_TEXTURE_AUDIT_V1','sourceSha256':baseline['sourceSha256'],
            'trainingSamples':sum(len(v) for v in prototypes.values()),'missingDescriptors':dict(missing),
            'validationSamples':len(rows),'rows':rows,'colorOnly':metrics('colorOnly'),
            'colorTexture':metrics('colorTexture'),'candidatePixels':sum(p['candidatePixels'] for p in baseline['parts']),
            'materialMasksChanged':False,'materialConfirmed':False,'artApproved':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('image','layout','checker','policy','output'): p.add_argument('--'+k,required=True,type=Path)
    a=p.parse_args(); read=lambda path:json.loads(path.read_text(encoding='utf-8'))
    result=analyze(a.image,read(a.layout),read(a.checker),read(a.policy))
    with a.output.open('x',encoding='utf-8') as stream: json.dump(result,stream,indent=2);stream.write('\n')


if __name__=='__main__': main()
