"""Compact, source-bound RGB descriptors of reference frames, without AI."""
import argparse
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import zlib

from PIL import Image

from .reference_detail import SIZE, keys, unpack

CONTRACT = 'A7_REFERENCE_APPEARANCE_V1'


def ordered(mask):
    return sorted(mask, key=lambda p: (p[1], p[0]))


def pack(source, report, detail, action=None):
    masks = unpack(detail)
    raw = Path(source).read_bytes()
    if report.get('contract') != 'A7_REFERENCE_REPORT_V1' or hashlib.sha256(raw).hexdigest() != detail['sourceSha256'] or report.get('sourceSha256') != detail['sourceSha256']:
        raise ValueError('Appearance source mismatch')
    ids = keys(report['frames'])
    if set(ids) != set(masks):
        raise ValueError('Report frame mismatch')
    pixels, frames = [], []
    with Image.open(BytesIO(raw)) as image:
        if image.width*image.height > 16_000_000 or list(image.size) != report['size']:
            raise ValueError('Invalid source dimensions')
        image = image.convert('RGB')
        for key, frame in zip(ids, report['frames'], strict=True):
            if action is not None and key[0] != action:
                continue
            box = frame['box']
            if not (0 <= box[0] < box[2] <= image.width and 0 <= box[1] < box[3] <= image.height):
                raise ValueError('Invalid source box')
            crop = image.crop(box).resize((SIZE,SIZE), Image.Resampling.BOX)
            pixels.extend(crop.getpixel(p) for p in ordered(masks[key]))
            frames.append({'action':key[0],'index':key[1]})
    if not frames or not pixels:
        raise ValueError('No foreground samples')
    # Fit a single palette to the selected frames; no dithering or learned model.
    sample = Image.new('RGB',(len(pixels),1)); sample.putdata(pixels)
    indexed = sample.quantize(colors=16, dither=Image.Dither.NONE)
    palette = (indexed.getpalette()[:48] + [0]*48)[:48]
    data = indexed.tobytes()
    return {'contract':CONTRACT,'sourceSha256':detail['sourceSha256'],
            'maskSha256':detail['maskSha256'],'grid':[SIZE,SIZE],
            'frames':frames,'palette':[palette[i:i+3] for i in range(0,48,3)],
            'encoding':'foreground-palette16-zlib-base64',
            'dataSha256':hashlib.sha256(bytes(palette)+data).hexdigest(),
            'data':base64.b64encode(zlib.compress(data,9)).decode('ascii')}


def unpack_appearance(appearance, detail):
    if appearance.get('contract') != CONTRACT or appearance.get('grid') != [SIZE,SIZE] or appearance.get('encoding') != 'foreground-palette16-zlib-base64' or any(appearance.get(k) != detail.get(k) for k in ('sourceSha256','maskSha256')):
        raise ValueError('Appearance reference mismatch')
    masks = unpack(detail); ids = keys(appearance['frames'])
    if any(key not in masks for key in ids):
        raise ValueError('Unknown appearance frame')
    palette = appearance['palette']
    if not isinstance(palette,list) or len(palette)!=16 or any(not isinstance(rgb,list) or len(rgb)!=3 or any(type(v)!=int or not 0<=v<=255 for v in rgb) for rgb in palette):
        raise ValueError('Invalid appearance palette')
    size = sum(len(masks[key]) for key in ids); encoded = appearance['data']
    if not isinstance(encoded,str) or len(encoded)>2*size+1024:
        raise ValueError('Invalid appearance data size')
    stream = zlib.decompressobj()
    data = stream.decompress(base64.b64decode(encoded,validate=True),size+1)
    if len(data)!=size or not stream.eof or stream.unused_data or stream.unconsumed_tail or hashlib.sha256(bytes(v for rgb in palette for v in rgb)+data).hexdigest()!=appearance['dataSha256'] or any(v>=16 for v in data):
        raise ValueError('Appearance integrity mismatch')
    offset=0; result={}
    for key in ids:
        points=ordered(masks[key]); result[key]={p:tuple(palette[v]) for p,v in zip(points,data[offset:offset+len(points)],strict=True)}
        offset+=len(points)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('source','report','detail','output'):
        p.add_argument('--'+arg,required=True,type=Path)
    p.add_argument('--action')
    a=p.parse_args()
    try:
        read=lambda path:json.loads(path.read_text(encoding='utf-8'))
        result=pack(a.source,read(a.report),read(a.detail),a.action)
        with a.output.open('x',encoding='utf-8') as f:
            json.dump(result,f,indent=2); f.write('\n')
    except (ValueError,KeyError,TypeError,OSError,zlib.error) as exc:
        p.exit(2,str(exc)+'\n')


if __name__=='__main__':
    main()
