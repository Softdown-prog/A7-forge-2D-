"""Source-bound, conservative material color candidates for static references."""
import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
from math import dist
from pathlib import Path
from statistics import median
from PIL import Image, ImageDraw
from .reference_checker import analyze as checker_analyze, model, box_ok


def classify(rgb, prototypes, allowed, radius=22, margin=8):
    ranked = sorted((min(dist(rgb, p) for p in prototypes[name]), name) for name in allowed)
    if not ranked or ranked[0][0] > radius:
        return None
    if len(ranked)>1 and ranked[1][0]-ranked[0][0] < margin:
        return None
    return ranked[0][1]


def analyze(source, layout, checker, policy, output=None):
    digest=sha256(Path(source).read_bytes()).hexdigest()
    if policy.get('contract')!='A7_STATIC_MATERIAL_POLICY_V1' or policy.get('sourceSha256')!=digest:
        raise ValueError('Material policy source mismatch')
    baseline=checker_analyze(source,layout,checker)
    with Image.open(source) as im: image=im.convert('RGB')
    xs,ys,colors,tolerance,_,_,residual=model(image,checker)
    pixels=image.load(); labels=policy['labels']; aliases=policy.get('aliases',{})
    if (not isinstance(labels,list) or not 1<=len(labels)<=32 or len(set(labels))!=len(labels)
            or any(not isinstance(n,str) or not n or len(n)>64 for n in labels)
            or any(n not in labels for n in aliases.values())):
        raise ValueError('Invalid material labels')
    labels=sorted(labels); regions={}; region_map=Image.new('I',image.size)
    for i,part in enumerate(layout['parts'],1):
        allowed=tuple(sorted(set(aliases.get(n,n) for n in part['materials'])))
        if not allowed or any(n not in labels for n in allowed):
            raise ValueError('Unknown part material')
        regions[part['id']]=(i,allowed)
        ImageDraw.Draw(region_map).polygon([tuple(p) for p in part['polygon']],fill=i)
    owner=region_map.load()
    def candidate(x,y):
        p=pixels[x,y]
        return max(p)-min(p)>=8 or (xs[x][1] and ys[y][1] and min(residual(p,c) for c in colors)>tolerance)
    samples=policy['samples']
    if not 1<=len(samples)<=128: raise ValueError('Invalid sample count')
    marked=Image.new('L',image.size); seen=marked.load(); training={n:[] for n in labels}; hold=[]
    for sample in samples:
        name,part,box,split=(sample[k] for k in ('material','part','box','split'))
        if part not in regions or name not in regions[part][1] or split not in ('train','validation') or not box_ok(box,image.size):
            raise ValueError('Invalid material sample')
        x,y,r,b=box
        if (r-x)*(b-y)>4096: raise ValueError('Sample too large')
        points=[]
        for j in range(y,b):
            for i in range(x,r):
                if owner[i,j]!=regions[part][0] or seen[i,j]: raise ValueError('Sample overlap or outside part')
                seen[i,j]=255
                if candidate(i,j): points.append(pixels[i,j])
        if len(points)<4: raise ValueError('Insufficient foreground evidence in sample')
        if split=='train': training[name].append(tuple(round(median(p[k] for p in points)) for k in range(3)))
        else: hold.append((name,points))
    if any(not training[n] or not any(k==n for k,p in hold) for n in labels):
        raise ValueError('Every material requires train and validation samples')
    @lru_cache(maxsize=65536)
    def predict(rgb, allowed): return classify(rgb,training,allowed)
    validation={n:Counter() for n in labels}
    for name,points in hold:
        for rgb in points: validation[name][predict(rgb,tuple(labels)) or 'unknown']+=1
    # Reject a material globally if the authored held-out sample has no majority correct.
    enabled=tuple(n for n in labels if validation[n][n]*2>sum(validation[n].values()))
    palette_ids={n:i+2 for i,n in enumerate(labels)}
    result=Image.new('L',image.size); target=result.load(); counts={n:Counter() for n in regions}
    part_names={i:n for n,(i,a) in regions.items()}
    for y in range(image.height):
        for x in range(image.width):
            idx=owner[x,y]
            if not idx or not candidate(x,y): continue
            part=part_names[idx]; allowed=regions[part][1]
            predicted=predict(pixels[x,y],allowed)
            label=predicted if predicted in enabled else 'unknown'
            counts[part][label]+=1; target[x,y]=palette_ids.get(label,1)
    rows=[]
    for p in baseline['parts']:
        n=p['id']; count=counts[n]; total=p['chromaticPixels']+p['additionalNeutralCandidates']
        if sum(count.values())!=total: raise ValueError('Checker evidence mismatch')
        rows.append({'id':n,'candidatePixels':total,'counts':dict(sorted(count.items()))})
    if output is not None: result.save(output,format='PNG')
    return {'contract':'A7_STATIC_MATERIAL_EVIDENCE_V1','sourceSha256':digest,'paletteIds':palette_ids,
            'prototypes':training,'validation':{n:dict(sorted(c.items())) for n,c in validation.items()},
            'enabledLabels':list(enabled),'parts':rows,'maskMeaning':'0=outside-evidence,1=unknown,2+=color-candidate',
            'materialConfirmed':False,'alphaRestored':False,'artApproved':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('image','layout','checker','policy','output'): p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--mask',type=Path)
    a=p.parse_args(); read=lambda p:json.loads(p.read_text(encoding='utf-8'))
    report=analyze(a.image,read(a.layout),read(a.checker),read(a.policy),a.mask)
    with a.output.open('x',encoding='utf-8') as f: json.dump(report,f,indent=2);f.write('\n')


if __name__=='__main__': main()
