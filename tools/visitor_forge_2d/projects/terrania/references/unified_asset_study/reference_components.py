"""Review-only component regions, not segmentation or recovered drawing recipes."""
import argparse
import csv
from pathlib import Path
from reference_catalog import read_catalog, require, verify_sources, TOKEN

FIELDS = ['reference_id', 'component_id', 'role', 'feature', 'x0', 'y0', 'x1', 'y1']
ROLES = frozenset('inset border ornament emblem panel attachment core trail particle_region'.split())


def read_regions(path, rows):
    refs = {r['id']: r for r in rows}
    regions = []
    seen = set()
    with Path(path).open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        require(reader.fieldnames == FIELDS, 'region fields')
        for row in reader:
            require(set(row) == set(FIELDS) and all(isinstance(v, str) and v for v in row.values()), 'malformed region')
            ref, part = row['reference_id'], row['component_id']
            require(ref in refs and TOKEN.fullmatch(part) and (ref, part) not in seen, 'invalid region identity')
            require(row['role'] in ROLES and row['feature'] in refs[ref]['features'], 'invalid region annotation')
            box = [int(row[k]) for k in FIELDS[-4:]]
            require(0 <= box[0] < box[2] <= 1000 and 0 <= box[1] < box[3] <= 1000, 'invalid region bounds')
            seen.add((ref, part))
            regions.append({'reference_id': ref, 'component_id': part, 'role': row['role'], 'feature': row['feature'], 'box': box})
            require(len(regions) <= 10000, 'region budget')
    require(regions, 'empty regions')
    return regions


def export_regions(rows, regions, sources, output):
    from PIL import Image
    refs = {r['id']: r for r in rows}
    verify_sources([refs[k] for k in sorted({r['reference_id'] for r in regions})], sources)
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    for region in regions:
        ref, part = region['reference_id'], region['component_id']
        with Image.open(Path(sources) / refs[ref]['source']) as im:
            w, h = im.size
            require(w*h <= 8_000_000, 'image pixel budget')
            x0, y0, x1, y1 = region['box']
            box = (x0*w//1000, y0*h//1000, (x1*w+999)//1000, (y1*h+999)//1000)
            im.crop(box).convert('RGB').save(output / (ref+'--'+part+'.png'))
    return len(regions)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--catalog', type=Path, default=Path(__file__).with_name('catalog.tsv'))
    p.add_argument('--regions', type=Path, default=Path(__file__).with_name('components.tsv'))
    p.add_argument('--sources', type=Path, required=True)
    p.add_argument('--output', type=Path, required=True)
    args = p.parse_args()
    rows = read_catalog(args.catalog)
    regions = read_regions(args.regions, rows)
    print(f'Exported {export_regions(rows, regions, args.sources, args.output)} review-only crops; trainingApproved=false')


if __name__ == '__main__':
    main()
