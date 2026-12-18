"""Build a raw candidate only. No validators, training or remote calls."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import argparse
import gzip
import json
import re
import zipfile

from .. import dataset_forge as forge

ROOT = Path(__file__).parent
SPLITS = ('train', 'validation', 'test')


def lines(name):
    for line in (ROOT / (name + '.txt')).read_text(encoding='utf8').splitlines():
        fields = line.split('|')
        yield [re.sub(r'\\(n|\\|x7c)', lambda m: {'n': '\n', 'x7c': '|', '\\': '\\'}[m[1]], v)
               for v in fields]


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True) + '\n').encode()


def render(src):
    return src if isinstance(src, str) else json.dumps(dict(src), ensure_ascii=False, indent=2)


def repairs():
    rules = {}
    for names, request in lines('requisitos'):
        split, *keys = names.split()
        for key in keys:
            if key in rules:
                raise ValueError(key)
            rules[key] = split, keys[0], request
    seen = set()
    for profile in forge.PROFILES_FORGE:
        for x in forge.programs(1, profile):
            if x.family in seen:
                continue  # pilot and expanded are subsets of advanced
            seen.add(x.family)
            lang = getattr(x, 'language', 'python')
            split, group, req = rules.get(x.family) or rules[x.family.split('-', 1)[1]]
            faulty = x.broken_logic if profile == 'projects' else (
                x.broken if profile in ('chains','project5') else x.logic)
            if faulty == x.clean:
                raise ValueError(x.family)
            form = 'o código' if isinstance(x.clean, str) else 'um objeto JSON de nomes e conteúdos completos dos arquivos'
            prompt = f'Corrija em {lang} ({profile}). {req} Preserve o restante. Devolva apenas {form}.\n{render(faulty)}'
            check = x.oracle if profile == 'project5' else x.test
            yield split, profile, lang, group, prompt, render(x.clean), dict(
                kind='forge', source_family=x.family, oracle=check)


def rows():
    for track, file in [('portugues','conversas'), ('matematica','matematica')]:
        for s, f, q, a, goal in lines(file):
            yield s, track, 'pt-BR', track+'-'+f, q, a, dict(kind=track, criterion=goal)
    for s, lang, f, q, a, goal in lines('autoria'):
        language = 'powershell' if lang == 'windows' else lang
        track = 'advanced' if lang in ('python','typescript') else lang
        yield s, track, language, f, f'Em {language}. {q}', a, dict(kind='behavior', criterion=goal)
    yield from repairs()
    for s, lang, f, q, a, cases in [
        ('validation','python','runs','Defina blocos(xs) para contar grupos consecutivos de valores iguais. A lista vazia tem zero grupos.',
         'def blocos(xs):\n    return sum(i == 0 or x != xs[i-1] for i, x in enumerate(xs))',
         [[[],0],[[1,1,2,1],3],[[0,0],1]]),
        ('test','python','parenteses','Defina valido(s) para reconhecer parênteses balanceados. Ignore outros caracteres. A string vazia é válida.',
         'def valido(s):\n    n = 0\n    for c in s:\n        n += (c == "(") - (c == ")")\n        if n < 0:\n            return False\n    return n == 0',
         [['',True],[')(',False],['a(b(c))',True],['(()',False]]),
        ('test','javascript','intercalar','Implemente alternar(a,b) para intercalar dois arrays a partir de a, sem mutação. Anexe a sobra do maior.',
         'function alternar(a,b) {\n  const out = [];\n  for(let i=0;i<Math.max(a.length,b.length);i++){\n    if(i<a.length) out.push(a[i]);\n    if(i<b.length) out.push(b[i]);\n  }\n  return out;\n}',
         [[[[],[1]],[1]],[[[0,2],[1]],[0,1,2]],[[[1],[2,3]],[1,2,3]]])]:
        yield s, 'advanced' if lang=='python' else lang, lang, f, f'Em {lang}. {q}', a, dict(kind='cases', cases=cases)


def build():
    data = defaultdict(list)
    criteria = []
    prompts = set()
    owners = {}
    counts = defaultdict(list)
    for s, track, lang, f, q, a, check in rows():
        stage = track if track in ('portugues','matematica') else 'programacao'
        key = ' '.join(q.casefold().split())
        shape = re.sub('[0-9]+', '#', key)
        if key in prompts or not a.strip() or s not in SPLITS:
            raise ValueError(q)
        prompts.add(key)
        for group in [('family',f),('shape',shape)]:
            if owners.setdefault(group,s) != s:
                raise ValueError(group)
        uid = sha256(encode([q,a])).hexdigest()
        data[s].append(dict(id=uid, stage=stage, split=s, track=track,
                            language=lang, family=f, input=q, target=a))
        criteria.append(dict(id=uid, split=s, **check))
        for k in (stage, stage+'/'+lang, 'perfil/'+track):
            counts[k].append((s,f))
    for p in (*forge.PROFILES_FORGE, 'windows'):
        if set(s for s,_ in counts['perfil/'+p]) != set(SPLITS):
            raise ValueError(p)
    summary = {k:[len(v),len(set(f for _,f in v)),*[sum(s==t for s,_ in v) for t in SPLITS]]
               for k,v in sorted(counts.items())}
    files = {}
    manifest = dict(schema='A7_RAW_MIXED_INSTRUCTIONS_V1', total=len(prompts),
                    profiles=sorted({x['track'] for r in data.values() for x in r}),
                    checks='raw, sem homologação', splits={}, counts=summary,
                    columns=['rows','families',*SPLITS])
    for s in SPLITS:
        name = s+'.jsonl.gz'
        raw = gzip.compress(b''.join(map(encode,data[s])),mtime=0)
        files[name] = raw
        manifest['splits'][s] = dict(file=name,count=len(data[s]),bytes=len(raw),sha256=sha256(raw).hexdigest())
    blind = [dict(id=r['id'], stage=r['stage'], language=r['language'], input=r['input'])
             for r in data['test']]
    files['perguntas-teste.jsonl'] = b''.join(map(encode,blind))
    files['criterios.jsonl'] = b''.join(map(encode,criteria))
    files['manifest.json'] = encode(manifest)
    return files, summary


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('output',type=Path)
    args = parser.parse_args()
    files, summary = build()
    with zipfile.ZipFile(args.output,'x') as z:
        for name, raw in files.items():
            z.writestr(zipfile.ZipInfo('a7-diverso-v1/'+name),raw,compress_type=zipfile.ZIP_DEFLATED)
    for k,v in summary.items():
        print(k,*v)
