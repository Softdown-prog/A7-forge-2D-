"""Color and persistence evidence for review; never a semantic effect classifier."""
from collections import Counter
from functools import lru_cache
import hashlib
from io import BytesIO
from pathlib import Path

from PIL import Image


class ColorEvidence:
    def __init__(self, source, report, masks, baseline_actions):
        raw = Path(source).read_bytes()
        if hashlib.sha256(raw).hexdigest() != report['sourceSha256']:
            raise ValueError('Source image hash mismatch')
        self.cells = {}
        palette = Counter()
        with Image.open(BytesIO(raw)) as image:
            if image.width*image.height > 16_000_000 or list(image.size) != report['size']:
                raise ValueError('Invalid source image dimensions')
            for frame in report['frames']:
                key = frame['action'],frame['index']
                if key not in masks:
                    continue
                x,y,r,b = frame['box']
                if not 0 <= x < r <= image.width or not 0 <= y < b <= image.height:
                    raise ValueError('Source cell outside image')
                cell = image.crop((x,y,r,b)).convert('RGBA')
                pixels = cell.load()
                colors = {p:tuple(v//16*16+8 for v in pixels[p][:3]) for p in masks[key]}
                self.cells[key] = colors
                if key[0] in baseline_actions:
                    palette.update(colors.values())
        if not palette:
            raise ValueError('Missing baseline colors')
        self.palette_size = len(palette)
        baseline = tuple(sorted(palette))

        @lru_cache(maxsize=4096)
        def unusual(color):
            return all(sum((a-b)**2 for a,b in zip(color,c)) > 40**2 for c in baseline)

        self.unusual = unusual

    def describe(self, key, region, record):
        colors = Counter(self.cells[key][p] for p in region)
        unusual = sum(n for c,n in colors.items() if self.unusual(c))
        ratio = unusual/len(region)
        transient = record['otherTargetOverlap'] <= .15
        # A moving limb can be novel and transient; never discard it on this basis.
        if record['kind'] == 'unanchored-unknown':
            hint = 'alignment-unknown'
        elif record['kind'] == 'detached-novel' and transient and ratio >= .75:
            hint = 'priority-effect-review'
        elif ratio >= .75:
            hint = 'color-novel-review'
        else:
            hint = 'ambiguous'
        return {'unusualPixels':unusual,'unusualFraction':round(ratio,4),
                'palette':[list(c) for c,n in sorted(colors.items(),key=lambda item:(-item[1],item[0]))[:5]],
                'reviewHint':hint}
