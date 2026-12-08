"""Static sheet ingestion using calibrated background chromaticity, not recovered alpha."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from PIL import Image, ImageDraw


def box_ok(box, size):
    return (isinstance(box, list) and len(box)==4 and all(type(v) is int for v in box)
            and 0<=box[0]<box[2]<=size[0] and 0<=box[1]<box[3]<=size[1])


def overlaps(a,b):
    return max(a[0],b[0])<min(a[2],b[2]) and max(a[1],b[1])<min(a[3],b[3])


def chroma(p):
    return p[0]-p[1],p[2]-p[1]


def signature(mask):
    w,h=mask.size; scale=32/max(w,h)
    small=mask.resize((max(1,round(w*scale)),max(1,round(h*scale))),Image.Resampling.BOX)
    grid=Image.new('L',(32,32)); grid.paste(small,((32-small.width)//2,(32-small.height)//2))
    return format(int(''.join('1' if p>=64 else '0' for p in grid.getdata()),2),'0256x')


def analyze(source,layout,preview=None):
    digest=sha256(Path(source).read_bytes()).hexdigest()
    if layout.get('contract')!='A7_STATIC_GRID_LAYOUT_V1' or layout.get('sourceSha256')!=digest:
        raise ValueError('Grid source mismatch')
    with Image.open(source) as original:
        if original.width*original.height>16_000_000 or list(original.size)!=layout.get('size'):
            raise ValueError('Invalid source dimensions')
        if original.convert('RGBA').getchannel('A').getextrema()!=(255,255):
            raise ValueError('Expected opaque source')
        image=original.convert('RGB')
    train,hold=layout['calibrationBoxes'],layout['validationBoxes']
    cells=layout['objects']
    if not 1<=len(cells)<=128: raise ValueError('Invalid object count')
    if not 1<=len(train)<=16 or not 1<=len(hold)<=16: raise ValueError('Invalid calibration count')
    boxes=[*train,*hold]; seen=set()
    for c in cells:
        name=c['id']; group=c['category']; anchor=c['anchor']; box=c['box']
        if (not isinstance(name,str) or not name or len(name)>64 or name in seen or
                not isinstance(group,str) or not group or len(group)>64 or not box_ok(box,image.size) or
                not isinstance(anchor,list) or len(anchor)!=2 or any(type(v)is not int for v in anchor) or
                not box[0]<=anchor[0]<box[2] or not box[1]<=anchor[1]<box[3]):
            raise ValueError('Invalid object cell')
        seen.add(name); boxes.append(box)
    if any(not box_ok(b,image.size) for b in boxes) or any(overlaps(a,b) for i,a in enumerate(boxes) for b in boxes[i+1:]):
        raise ValueError('Invalid or overlapping regions')
    def samples(boxes):
        if sum((r-x)*(b-y) for x,y,r,b in boxes)>1_000_000: raise ValueError('Calibration budget exceeded')
        values=[chroma(p) for b in boxes for p in image.crop(b).getdata()]
        if len(values)<32: raise ValueError('Insufficient background samples')
        return values
    values=samples(train); center=tuple(round(median(v[i] for v in values)) for i in range(2))
    def deviation(v): return max(abs(a-b) for a,b in zip(v,center))
    errors=sorted(map(deviation,values)); tolerance=max(5,errors[int(.99*(len(errors)-1))]+2)
    if tolerance>20: raise ValueError('Calibration too noisy')
    checks=samples(hold); agreement=sum(deviation(v)<=tolerance for v in checks)/len(checks)
    if agreement<.95: raise ValueError('Background validation failed')
    rows=[]; review=Image.new('RGB',image.size); drawing=ImageDraw.Draw(review)
    for cell in cells:
        box=cell['box']; crop=image.crop(box); mask=Image.new('L',crop.size); colors=Counter(); bits=[]
        for p in crop.getdata():
            keep=deviation(chroma(p))>tolerance; bits.append(255 if keep else 0)
            if keep: colors[tuple(v//16*16+8 for v in p)]+=1
        mask.putdata(bits); bounds=mask.getbbox(); count=sum(colors.values())
        if not bounds: raise ValueError('Empty candidate cell: '+cell['id'])
        x,y,r,b=box; a,c,d,e=bounds
        rows.append({'id':cell['id'],'category':cell['category'],'box':box,'anchor':cell['anchor'],
                     'candidateBounds':[x+a,y+c,x+d,y+e],'candidatePixels':count,
                     'cellPixels':crop.width*crop.height,'touchesCellEdge':a==0 or c==0 or d==crop.width or e==crop.height,
                     'mask32Hex':signature(mask.crop(bounds)),
                     'palette':[list(p) for p,n in sorted(colors.items(),key=lambda kv:(-kv[1],kv[0]))[:6]]})
        review.paste(crop,(x,y),mask); drawing.rectangle((x,y,r-1,b-1),outline=(70,130,160))
    if preview is not None: review.save(preview)
    return {'contract':'A7_STATIC_GRID_EVIDENCE_V1','sourceSha256':digest,'size':list(image.size),
            'backgroundChroma':list(center),'tolerance':tolerance,'validationAgreement':round(agreement,6),
            'objects':rows,'maskMeaning':'background-chroma-deviation-only','alphaRestored':False,
            'depthInferred':False,'artApproved':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('image','layout','output'): p.add_argument('--'+k,required=True,type=Path)
    p.add_argument('--preview',type=Path)
    a=p.parse_args(); result=analyze(a.image,json.loads(a.layout.read_text(encoding='utf-8')),a.preview)
    with a.output.open('x',encoding='utf-8') as f: json.dump(result,f,indent=2);f.write('\n')


if __name__=='__main__': main()
