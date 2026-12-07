"""Deterministic reference-sheet measurements; no AI, no inferred 3D rig."""
import argparse
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
from statistics import median
from PIL import Image


def extract_frame(image, box, threshold=30, min_area=12, inset=3):
    crop = image.crop(box).convert('RGBA')
    w, h = crop.size
    pixels = list(crop.getdata())
    border = [pixels[y*w+x] for y in range(h) for x in range(w)
              if (x in (inset, w-inset-1) or y in (inset, h-inset-1))
              and inset <= x < w-inset and inset <= y < h-inset]
    alpha = any(p[3] < 128 for p in pixels)
    background = [round(median(p[i] for p in border)) for i in range(3)]
    candidates = {y*w+x for y in range(inset, h-inset) for x in range(inset, w-inset)
                  if pixels[y*w+x][3] >= 128 and (alpha or
                  sum((pixels[y*w+x][i]-background[i])**2 for i in range(3)) >= threshold**2)}
    keep = set()
    while candidates:
        start = candidates.pop()
        queue = deque([start]); component = [start]
        while queue:
            n = queue.popleft(); x, y = n%w, n//w
            for dx, dy in ((-1,0),(1,0),(0,-1),(0,1)):
                xx, yy = x+dx, y+dy
                k = yy*w+xx
                if 0 <= xx < w and 0 <= yy < h and k in candidates:
                    candidates.remove(k); queue.append(k); component.append(k)
        if len(component) >= min_area:
            keep.update(component)
    mask = Image.new('L', (w,h)); mask.putdata([255 if i in keep else 0 for i in range(w*h)])
    bounds = mask.getbbox()
    colors = Counter(tuple((v//16)*16+8 for v in pixels[i][:3]) for i in keep)
    palette = [list(c) for c, _ in sorted(colors.items(), key=lambda kv:(-kv[1],kv[0]))[:8]]
    # A compact, cell-relative occupancy signature is not the full-resolution mask.
    small = mask.resize((24,24), Image.Resampling.BOX)
    bits = ''.join('1' if p >= 64 else '0' for p in small.getdata())
    signature = format(int(bits,2), '0144x')
    return {'box':list(box),'bounds':list(bounds) if bounds else None,'pixels':len(keep),
            'background':None if alpha else background,'palette':palette,'mask24Hex':signature}, mask


def extract(source, layout, output):
    source = Path(source); output = Path(output)
    if output.exists():
        raise ValueError('Output must not exist')
    raw = source.read_bytes()
    with Image.open(source) as img:
        if img.width*img.height > 16_000_000:
            raise ValueError('Image exceeds 16 million pixels')
        img = img.convert('RGBA')
    if layout.get('contract') != 'A7_REFERENCE_LAYOUT_V1':
        raise ValueError('Unsupported layout contract')
    threshold, min_area, inset = (layout.get(k,d) for k,d in [('threshold',30),('minArea',12),('inset',3)])
    if any(type(v) is not int for v in (threshold,min_area,inset)) or not (1<=threshold<=442 and 1<=min_area<=10000 and 0<=inset<=32):
        raise ValueError('Invalid segmentation parameters')
    frames = layout['frames']
    if not isinstance(frames,list) or not 1<=len(frames)<=256:
        raise ValueError('Expected 1..256 frames')
    keys=set(); prepared=[]
    for entry in frames:
        action, index, box=entry['action'], entry['index'], entry['box']
        if not isinstance(action,str) or not action.isascii() or not action.isidentifier() or type(index) is not int or not 0<=index<256 or (action,index) in keys:
            raise ValueError('Invalid or duplicate frame ID')
        if not isinstance(box,list) or len(box)!=4 or any(type(v) is not int for v in box):
            raise ValueError('Invalid box')
        x0,y0,x1,y1=box
        if not (0<=x0<x1<=img.width and 0<=y0<y1<=img.height and x1-x0>2*inset and y1-y0>2*inset):
            raise ValueError('Box outside image or too small')
        keys.add((action,index)); prepared.append((action,index,box))
    output.mkdir(parents=True)
    (output/'source.image').write_bytes(raw)
    (output/'layout.json').write_text(json.dumps(layout,indent=2)+'\n',encoding='utf-8')
    report={'contract':'A7_REFERENCE_REPORT_V1','sourceSha256':hashlib.sha256(raw).hexdigest(),
            'size':list(img.size),'segmentation':{'threshold':threshold,'minArea':min_area,'inset':inset},
            'frames':[],'rigInferred':False,'artApproved':False}
    for action,index,box in prepared:
        record,mask=extract_frame(img,box,threshold,min_area,inset)
        filename=f'{action}_{index:02}.png'; mask.save(output/filename)
        report['frames'].append({'action':action,'index':index,'mask':filename,**record})
    (output/'reference.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image',required=True,type=Path)
    parser.add_argument('--layout',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args=parser.parse_args()
    try:
        result=extract(args.image,json.loads(args.layout.read_text(encoding='utf-8')),args.output)
    except (ValueError,KeyError,TypeError,OSError) as exc:
        parser.exit(2,str(exc)+'\n')
    print(json.dumps({'contract':result['contract'],'frames':len(result['frames']),'sourceSha256':result['sourceSha256']}))


if __name__=='__main__':
    main()
