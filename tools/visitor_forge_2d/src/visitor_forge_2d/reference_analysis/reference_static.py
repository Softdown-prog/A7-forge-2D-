"""Static decorative asset references: explicit grouping, no inferred rig or depth."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops


def point(p, size):
    return (isinstance(p, list) and len(p) == 2 and
            all(type(v) is int and 0 <= v < s for v, s in zip(p, size)))


def identifier(value):
    return isinstance(value, str) and 0 < len(value) <= 64 and value.isascii() and all(c.isalnum() or c in '-_' for c in value)


def signature(mask):
    # Fit the longest side to 32; preserve proportions and center padding.
    w,h = mask.size
    scale = 32/max(w,h)
    small = mask.resize((max(1,round(w*scale)),max(1,round(h*scale))), Image.Resampling.BOX)
    grid = Image.new('L',(32,32)); grid.paste(small,((32-small.width)//2,(32-small.height)//2))
    bits = ''.join('1' if p >= 64 else '0' for p in grid.getdata())
    return format(int(bits,2),'0256x')


def analyze(source, layout):
    raw = Path(source).read_bytes()
    digest = sha256(raw).hexdigest()
    if layout.get('contract') != 'A7_STATIC_REFERENCE_LAYOUT_V1' or layout.get('sourceSha256') != digest:
        raise ValueError('Static layout/source mismatch')
    with Image.open(source) as original:
        if original.width*original.height > 16_000_000 or list(original.size) != layout.get('size'):
            raise ValueError('Invalid source dimensions')
        image = original.convert('RGBA')
    mode = layout.get('background')
    if mode not in ('alpha','opaque-chroma-review'):
        raise ValueError('Explicit background policy required')
    if mode == 'alpha' and image.getchannel('A').getextrema()[0] == 255:
        raise ValueError('Alpha mode requires actual transparency')
    parts = layout['parts']; objects = layout['objects']
    if not 1 <= len(parts) <= 128 or not 1 <= len(objects) <= 128:
        raise ValueError('Invalid part/object count')
    records = {}; masks = {}; claimed = Image.new('L',image.size)
    for part in parts:
        name = part['id']; polygon = part['polygon']; anchor = part['anchor']
        if not identifier(name) or name in records or not 3 <= len(polygon) <= 128 or not all(point(p,image.size) for p in polygon) or not point(anchor,image.size):
            raise ValueError('Invalid part geometry')
        xs,ys = zip(*polygon); box = (min(xs),min(ys),max(xs)+1,max(ys)+1)
        roi = Image.new('L',(box[2]-box[0],box[3]-box[1])); ImageDraw.Draw(roi).polygon([(x-box[0],y-box[1]) for x,y in polygon],fill=255)
        if not (box[0]<=anchor[0]<box[2] and box[1]<=anchor[1]<box[3]) or not roi.getpixel((anchor[0]-box[0],anchor[1]-box[1])):
            raise ValueError('Anchor outside part region')
        if ImageChops.multiply(roi,claimed.crop(box)).getbbox():
            raise ValueError('Part regions overlap')
        claimed.paste(255,box,roi)
        crop = image.crop(box); evidence = Image.new('L',roi.size); colors=Counter(); values=[]
        for keep,(r,g,b,a) in zip(roi.getdata(),crop.getdata(),strict=True):
            # On an opaque flattened preview, neutral pixels are unresolved,
            # not confirmed transparent. No alpha restoration is claimed.
            present = bool(keep and (a>0 if mode=='alpha' else max(r,g,b)-min(r,g,b)>=8))
            values.append(255 if present else 0)
            if present:
                colors[tuple(v//16*16+8 for v in (r,g,b))]+=1
        evidence.putdata(values)
        if not evidence.getbbox():
            raise ValueError('No foreground evidence in '+name)
        masks[name]=(box,evidence)
        records[name]={'id':name,'box':list(box),'anchor':anchor,'materials':part.get('materials',[]),
                       'regionPixels':roi.histogram()[255],'evidencePixels':evidence.histogram()[255],
                       'mask32Hex':signature(evidence),'palette':[list(c) for c,n in sorted(colors.items(),key=lambda kv:(-kv[1],kv[0]))[:6]]}
    assemblies=[]; seen=set(); assigned=set()
    for obj in objects:
        name=obj['id']; members=obj['parts']; anchor=obj['anchor']
        if not identifier(name) or name in seen or not members or len(set(members))!=len(members) or any(p not in records or p in assigned for p in members) or not point(anchor,image.size):
            raise ValueError('Invalid object assembly')
        seen.add(name); assigned.update(members)
        boxes=[masks[p][0] for p in members]
        box=(min(b[0] for b in boxes),min(b[1] for b in boxes),max(b[2] for b in boxes),max(b[3] for b in boxes))
        if not box[0]<=anchor[0]<box[2] or not box[1]<=anchor[1]<box[3]:
            raise ValueError('Assembly anchor outside bounds')
        mask=Image.new('L',(box[2]-box[0],box[3]-box[1]))
        for p in members:
            b,m=masks[p]; mask.paste(m,(b[0]-box[0],b[1]-box[1]),m)
        assemblies.append({'id':name,'parts':members,'box':list(box),'anchor':anchor,'nativeSize':list(mask.size),'mask32Hex':signature(mask)})
    if assigned!=set(records):
        raise ValueError('Unassigned parts')
    return {'contract':'A7_STATIC_REFERENCE_V1','sourceSha256':digest,'size':list(image.size),'background':mode,
            'maskMeaning':'source-alpha-support' if mode=='alpha' else 'chromatic-evidence-only',
            'parts':list(records.values()),'objects':assemblies,'semanticLabelsInferred':False,'rigInferred':False,'depthInferred':False,'artApproved':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('image','layout','output'):
        p.add_argument('--'+arg,required=True,type=Path)
    a=p.parse_args()
    result=analyze(a.image,json.loads(a.layout.read_text()))
    with a.output.open('x',encoding='utf-8') as f:
        json.dump(result,f,indent=2); f.write('\n')


if __name__=='__main__':
    main()
