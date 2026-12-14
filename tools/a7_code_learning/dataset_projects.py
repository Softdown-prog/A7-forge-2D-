"""Original two-file project families; one-file repair with full project context."""
from dataclasses import dataclass

from ..a7_execution_environment.workspace import canonical, digest, require
from ..a7_operator_engine.protocol import positive
from . import corpus
from .languages import PROFILES

FAMILIES = (('train', 'invoice'), ('validation', 'eligibility'), ('test', 'series'))


@dataclass(frozen=True)
class Project:
    language: str
    split: str
    family: str
    index: int
    clean: tuple
    broken_import: tuple
    broken_logic: tuple
    test: str


def projects(variants):
    positive(variants)
    for lang in ('python', 'typescript'):
        ext = PROFILES[lang][0]
        for split, family in FAMILIES:
            for i in range(variants):
                k = i+2
                if family == 'invoice':
                    mod, fn = 'rates', 'scale'
                    py = f'def scale(x):\n    return x * {k}\n'
                    ts = f'export function scale(x: number): number {{ return x * {k}; }}\n'
                    py_entry = 'from rates import scale as compute\n\ndef invoice(x):\n    return compute(x) + 1\n'
                    ts_entry = "import { scale as compute } from './rates';\nfunction invoice(x: number): number { return compute(x) + 1; }\n"
                    mutation = ('x *', 'x +')
                    cases = [(f'invoice({x})', x*k+1) for x in (0, -3, 5)]
                elif family == 'eligibility':
                    mod, fn = 'thresholds', 'accepts'
                    py = f'def accepts(x):\n    if x >= {k}:\n        return True\n    return False\n'
                    ts = f'export function accepts(x: number): boolean {{\n    if (x >= {k}) return true;\n    return false;\n}}\n'
                    py_entry = 'from thresholds import accepts as compute\n\ndef count(items):\n    return sum(1 for x in items if compute(x))\n'
                    ts_entry = "import { accepts as compute } from './thresholds';\nfunction count(items: number[]): number { return items.filter(compute).length; }\n"
                    mutation = ('x >=', 'x >')
                    cases = [('count([])', 0), (f'count([{k-1},{k},{k+1}])', 2)]
                else:
                    mod, fn = 'series', 'total'
                    py = f'def total(n):\n    acc = {i}\n    for j in range(n):\n        acc += j\n    return acc\n'
                    ts = f'export function total(n: number): number {{\n    let acc = {i};\n    for (let j=0; j<n; j++) {{ acc += j; }}\n    return acc;\n}}\n'
                    py_entry = 'from series import total as compute\n\ndef summarize(n):\n    return [compute(j) for j in range(n)]\n'
                    ts_entry = "import { total as compute } from './series';\nfunction summarize(n: number): number[] {\n    return Array.from({length:n}, (_, j) => compute(j));\n}\n"
                    mutation = ('acc +=', 'acc -=')
                    cases = [(f'summarize({n})', [i+j*(j-1)//2 for j in range(n)]) for n in (0, 1, 5)]
                dependency = py if lang == 'python' else ts
                entry = py_entry if lang == 'python' else ts_entry
                entry_path, dep_path = 'main.'+ext, mod+'.'+ext
                require(entry.count(fn+' as compute') == 1 and dependency.count(mutation[0]) == 1,
                        'ambiguous project mutation')
                clean = ((entry_path, entry), (dep_path, dependency))
                broken_import = ((entry_path, entry.replace(fn+' as compute', 'missing as compute', 1)), clean[1])
                broken_logic = (clean[0], (dep_path, dependency.replace(*mutation, 1)))
                if lang == 'python':
                    test = '\n'.join(f'assert {call} == {answer!r}' for call, answer in cases)
                else:
                    import json
                    test = '\n'.join(f"if (JSON.stringify({call}) !== JSON.stringify({json.dumps(answer)})) throw Error('oracle');"
                                     for call, answer in cases)
                yield Project(lang, split, f'{lang}-project-{family}', i, clean, broken_import, broken_logic, test)


def _check(validator, project, sources, *, behavior, passed):
    kwargs = dict(test=project.test, project_entry=sources[0][0]) if behavior else {}
    report = validator.check(project.language, dict(sources), **kwargs)
    require(report['passed'] is passed and report['reason'] == 'completed' and report['removed'] is True,
            'unexpected project verification')
    return report


def records(validator, variants, revision, approval):
    """Called by the forge after its administrative review validation."""
    review = dict(reviewer=approval['reviewer'], approved=True)
    for p in projects(variants):
        clean = [_check(validator, p, p.clean, behavior=False, passed=True),
                 _check(validator, p, p.clean, behavior=True, passed=True)]
        for category, sources in (('clean', p.clean), ('import', p.broken_import), ('logic', p.broken_logic)):
            if category == 'clean':
                reports = clean
            else:
                compile_pass = category == 'logic' or p.language == 'python'
                reports = [_check(validator, p, sources, behavior=False, passed=compile_pass)]
                if compile_pass:
                    reports.append(_check(validator, p, sources, behavior=True, passed=False))
                if category == 'import':
                    require(reports[-1]['diagnostic'] == ('ImportError' if p.language == 'python' else 'TS2305'),
                            'unexpected import diagnostic')
            evidence = dict(schema='A7_CODE_FORGE_PROJECT_EVIDENCE_V1', family=p.family, index=p.index,
                            category=category, test=p.test, reference=clean, observed=reports,
                            sources_sha256=digest(canonical(dict(sources))))
            artifacts = {f'source{j}':corpus.artifact('input', path, text)
                         for j,(path,text) in enumerate(sources)}
            inputs = list(artifacts)
            labels = dict(classification='valid' if category == 'clean' else 'invalid',
                          diagnosis=category, tool=PROFILES[p.language][1])
            for key, label in labels.items():
                artifacts[key] = corpus.artifact('target', 'label/'+key, label)
            targets = {key:key for key in labels}
            if category != 'clean':
                changed = [(path, text) for path,text in p.clean if dict(sources)[path] != text]
                require(len(changed) == 1, 'one-file repair only')
                path, text = changed[0]
                artifacts['patch'] = corpus.artifact('target', path, text)
                targets['patch'] = 'patch'
                evidence['repair_path'] = path
            row = corpus.seal(dict(schema=corpus.SCHEMA, sample_id=f'{p.family}-{p.index}-{category}',
                origin='a7://code-forge/projects/v1/'+p.family, project_family=p.family,
                revision=revision, path=sources[0][0], license=approval['license'], license_evidence=approval['license_evidence'],
                language=p.language, category=category, artifacts=artifacts,
                validation=dict(tool='code-forge-project-v1', version='1', image=reports[0]['image'],
                                policy='compile-project-behavior-v1', outcome='observed', evidence=digest(canonical(evidence))),
                privacy_review=review, approval=review, group_id=p.family, split=p.split, inputs=inputs, targets=targets))
            yield row, evidence
