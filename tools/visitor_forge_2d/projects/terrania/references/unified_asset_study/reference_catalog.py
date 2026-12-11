"""Validate reference-only catalog and summarize shared visual concepts (stdlib)."""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

FIELDS = ['id', 'category', 'group', 'source', 'sha256', 'features']
FEATURES = frozenset('mass articulation wood foliage branching wrap boundary_attachment tapered_curve layering chitin viscous stone crystal facets metal wear ornament scales pattern translucent emission cutout orb pendant cloth folds leather rim relief emblem core trail particles opacity_gradient'.split())
CATEGORIES = frozenset(('creature', 'natural_object', 'weapon', 'clothing', 'armor', 'effect'))
TOKEN = re.compile(r'[a-z][a-z0-9_]{0,63}\Z')
SOURCE = re.compile(r'[A-Za-z0-9_-]{1,100}\.(?:jpg|png)\Z')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read_catalog(path):
    with Path(path).open(encoding='utf-8', newline='') as stream:
        reader = csv.DictReader(stream, delimiter='\t')
        require(reader.fieldnames == FIELDS, 'catalog fields')
        seen = {k: set() for k in ('id', 'source', 'sha256')}
        rows = []
        for row in reader:
            require(set(row) == set(FIELDS) and all(isinstance(v, str) and v for v in row.values()), 'malformed row')
            require(TOKEN.fullmatch(row['id']) and TOKEN.fullmatch(row['group']), 'invalid identity')
            require(row['category'] in CATEGORIES and SOURCE.fullmatch(row['source']), 'invalid category or source')
            require(re.fullmatch(r'[0-9a-f]{64}', row['sha256']), 'invalid digest')
            for k, values in seen.items():
                require(row[k] not in values, 'duplicate ' + k)
                values.add(row[k])
            tags = row['features'].split(',')
            require(len(tags) == len(set(tags)) and set(tags) <= FEATURES, 'invalid features')
            rows.append({**row, 'features': tags})
            require(len(rows) <= 10000, 'catalog too large')
    require(rows, 'empty catalog')
    return rows


def verify_sources(rows, root):
    root = Path(root).resolve(strict=True)
    for row in rows:
        p = root / row['source']
        require(p.is_file() and not p.is_symlink() and p.resolve().parent == root, 'missing or unsafe source: ' + row['source'])
        require(p.stat().st_size <= 32 * 1024**2, 'source too large')
        with p.open('rb') as stream:
            h = hashlib.sha256()
            for chunk in iter(lambda: stream.read(65536), b''):
                h.update(chunk)
        require(h.hexdigest() == row['sha256'], 'source digest mismatch: ' + row['source'])
    return len(rows)


def summarize(rows):
    coverage = defaultdict(Counter)
    for row in rows:
        for feature in row['features']:
            coverage[feature][row['category']] += 1
    return {'schema': 'A7_REFERENCE_CONCEPT_COVERAGE_V1', 'references': len(rows),
            'categories': dict(Counter(r['category'] for r in rows)),
            'features': {k: dict(v) for k, v in sorted(coverage.items())},
            'cross_category_features': sorted(k for k, v in coverage.items() if len(v) > 1),
            'trainingApproved': False, 'artApproved': False, 'runtimePromotion': False,
            'annotationKind': 'manual_visual_hypothesis', 'split': 'reference_only'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--catalog', type=Path, default=Path(__file__).with_name('catalog.tsv'))
    parser.add_argument('--sources', type=Path)
    args = parser.parse_args()
    rows = read_catalog(args.catalog)
    report = summarize(rows)
    report['catalogSha256'] = hashlib.sha256(args.catalog.read_bytes()).hexdigest()
    report['verifiedSources'] = verify_sources(rows, args.sources) if args.sources else 0
    print(json.dumps(report, sort_keys=True, indent=2))


if __name__ == '__main__':
    main()
