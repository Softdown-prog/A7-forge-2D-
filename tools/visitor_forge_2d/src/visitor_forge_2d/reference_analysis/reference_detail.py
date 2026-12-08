"""Persist finer reference masks, independent of image availability."""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import zlib

from PIL import Image

SIZE = 64
STRIDE = SIZE * SIZE // 8
CONTRACT = 'A7_REFERENCE_DETAIL_V1'


def frame_key(frame):
    action, index = frame['action'], frame['index']
    if not isinstance(action, str) or not action.isascii() or not action.isidentifier() or type(index) is not int or not 0 <= index < 256:
        raise ValueError('Invalid frame identity')
    return action, index


def keys(frames):
    if not isinstance(frames, list) or not 1 <= len(frames) <= 256:
        raise ValueError('Expected 1..256 frames')
    result = [frame_key(f) for f in frames]
    if len(set(result)) != len(result):
        raise ValueError('Duplicate frame identity')
    return result


def pack(directory):
    directory = Path(directory)
    report = json.loads((directory/'reference.json').read_text(encoding='utf-8'))
    if report['contract'] != 'A7_REFERENCE_REPORT_V1':
        raise ValueError('Expected full reference report')
    frames = report['frames']
    ids = keys(frames)
    data = bytearray()
    for frame, (action,index) in zip(frames, ids, strict=True):
        with Image.open(directory/f'{action}_{index:02}.png') as mask:
            box = frame['box']
            if mask.size != (box[2]-box[0],box[3]-box[1]):
                raise ValueError('Mask dimensions differ from source cell')
            small = mask.convert('L').resize((SIZE,SIZE), Image.Resampling.BOX)
            data.extend(small.point(lambda x:255 if x >= 64 else 0).convert('1',dither=Image.Dither.NONE).tobytes())
    raw = bytes(data)
    return {'contract':CONTRACT, 'sourceSha256':report['sourceSha256'],
            'grid':[SIZE,SIZE], 'encoding':'row-major-msb-zlib-base64',
            'frames':[{'action':a,'index':i} for a,i in ids],
            'maskSha256':hashlib.sha256(raw).hexdigest(),
            'data':base64.b64encode(zlib.compress(raw,9)).decode('ascii')}


def unpack(detail):
    if detail.get('contract') != CONTRACT or detail.get('grid') != [SIZE,SIZE] or detail.get('encoding') != 'row-major-msb-zlib-base64':
        raise ValueError('Unsupported detail contract')
    ids = keys(detail['frames'])
    size = len(ids)*STRIDE
    encoded = detail['data']
    if not isinstance(encoded,str) or len(encoded) > 2*size+1024:
        raise ValueError('Invalid packed mask size')
    stream = zlib.decompressobj()
    raw = stream.decompress(base64.b64decode(encoded,validate=True),size+1)
    if len(raw) != size or not stream.eof or stream.unused_data or stream.unconsumed_tail or hashlib.sha256(raw).hexdigest() != detail['maskSha256']:
        raise ValueError('Packed mask integrity mismatch')
    return {key:{(i%SIZE,i//SIZE) for i in range(SIZE*SIZE)
                 if raw[k*STRIDE+i//8] & (128 >> (i%8))}
            for k,key in enumerate(ids)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory',required=True,type=Path)
    parser.add_argument('--output',required=True,type=Path)
    args = parser.parse_args()
    try:
        result = pack(args.directory)
        with args.output.open('x',encoding='utf-8') as stream:
            json.dump(result,stream,indent=2); stream.write('\n')
    except (ValueError, KeyError, TypeError, OSError, zlib.error) as exc:
        parser.exit(2,str(exc)+'\n')


if __name__ == '__main__':
    main()
