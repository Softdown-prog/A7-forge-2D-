"""Inspect an existing raw mixed ZIP without extracting it."""
from collections import defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import zipfile


def audit(rows):
    targets, families, patterns = (defaultdict(set) for _ in range(3))
    for r in rows:
        q, a, s = r['input'], r['target'], r['split']
        targets[q].add(a)
        families[r['family']].add(s)
        patterns[re.sub('[0-9]+', '#', q+'\0'+a)].add(s)
    return [len(rows), len(families), sum(map(len,targets.values())), len(patterns),
            len(targets), sum(len(v)>1 for v in targets.values()),
            sum(len(targets[r['input']])>1 for r in rows),
            sum(len(v)>1 for v in families.values()), sum(len(v)>1 for v in patterns.values())]


def read(path):
    with zipfile.ZipFile(path) as z:
        name, = [n for n in z.namelist() if n.endswith('/manifest.json')]
        info = json.loads(z.read(name))
        for s in ('train','validation','test'):
            meta = info['splits'][s]
            raw = z.read(name.removesuffix('manifest.json') + meta['file'])
            if sha256(raw).hexdigest() != meta['sha256']:
                raise ValueError(s)
            rows = [json.loads(line) for line in gzip.decompress(raw).splitlines()]
            if len(rows) != meta['count'] or any(r['split'] != s for r in rows):
                raise ValueError(s)
            yield from rows


if __name__ == '__main__':
    records = list(read(Path(sys.argv[1])))
    print('perfil linhas famílias pares padrões entradas ambíguas afetadas famílias_cruzadas padrões_cruzados')
    print('total', *audit(records))
    for track in sorted({r['track'] for r in records}):
        print(track,*audit([r for r in records if r['track']==track]))
