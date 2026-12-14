"""Three-module synthetic projects with independently necessary two-file repairs."""
from dataclasses import dataclass
import json

from ..a7_execution_environment.workspace import canonical, digest, require
from ..a7_operator_engine.protocol import positive
from . import corpus
from .dataset_projects import _check
from .languages import PROFILES

FAMILIES = (("train", "charge"), ("validation", "selection"), ("test", "display"))


@dataclass(frozen=True)
class Chain:
    language: str
    split: str
    family: str
    index: int
    clean: tuple
    broken: tuple
    test: str


def chains(variants):
    positive(variants)
    for lang in ("python", "typescript"):
        for split, family in FAMILIES:
            for i in range(variants):
                k = i + 2
                if family == "charge":
                    names = ("main", "billing", "rates")
                    py = ("from billing import subtotal\n\ndef charge(n):\n    return subtotal(n) * 2\n",
                          f"from rates import unit_rate\n\ndef subtotal(n):\n    return unit_rate(n) + {k}\n",
                          f"def unit_rate(n):\n    return n * {k}\n")
                    ts = ("import {subtotal} from './billing';\nfunction charge(n: number): number { return subtotal(n) * 2; }\n",
                          f"import {{unit_rate}} from './rates';\nexport function subtotal(n: number): number {{ return unit_rate(n) + {k}; }}\n",
                          f"export function unit_rate(n: number): number {{ return n * {k}; }}\n")
                    edits = ((f"+ {k}", f"- {k}"), (f"* {k}", f"+ {k}"))
                    cases = [(f"charge({n})", 2*(n*k+k)) for n in (0, -3, 5)]
                elif family == "selection":
                    names = ("main", "selection", "criteria")
                    py = ("from selection import selected\n\ndef count(items):\n    return len(selected(items))\n",
                          "from criteria import allowed\n\ndef selected(items):\n    return [x for x in items if allowed(x)]\n",
                          f"def allowed(x):\n    return x >= {k}\n")
                    ts = ("import {selected} from './selection';\nfunction count(items: number[]): number { return selected(items).length; }\n",
                          "import {allowed} from './criteria';\nexport function selected(items: number[]): number[] { return items.filter(x => allowed(x)); }\n",
                          f"export function allowed(x: number): boolean {{ return x >= {k}; }}\n")
                    edits = (("if allowed(x)", "if not allowed(x)") if lang == "python" else ("=> allowed(x)", "=> !allowed(x)"),
                             (">=", ">"))
                    cases = [("count([])", 0), (f"count([{k-1},{k},{k+1},{k+2}])", 3), (f"count([{k}])", 1)]
                else:
                    names = ("main", "formatting", "decoration")
                    py = ("from formatting import pair\n\ndef display(a, b):\n    return '[' + pair(a,b) + ']'\n",
                          "from decoration import decorate\n\ndef pair(a,b):\n    return ':'.join([decorate(a), decorate(b)])\n",
                          f"def decorate(word):\n    return word.upper() + '{k}'\n")
                    ts = ("import {pair} from './formatting';\nfunction display(a: string,b: string): string { return '[' + pair(a,b) + ']'; }\n",
                          "import {decorate} from './decoration';\nexport function pair(a: string,b: string): string { return [decorate(a),decorate(b)].join(':'); }\n",
                          f"export function decorate(word: string): string {{ return word.toUpperCase() + '{k}'; }}\n")
                    edits = (("':'", "'|'"), (".upper()", ".lower()") if lang == "python" else (".toUpperCase()", ".toLowerCase()"))
                    cases = [(f"display({json.dumps(a)},{json.dumps(b)})", f"[{a.upper()}{k}:{b.upper()}{k}]") for a,b in (("ab","Cd"),("","x"))]
                texts = py if lang == "python" else ts
                ext = PROFILES[lang][0]
                clean = tuple((name+"."+ext, text) for name,text in zip(names,texts))
                broken = [clean[0]]
                for (path,text),(old,new) in zip(clean[1:],edits):
                    require(text.count(old) == 1, "ambiguous chain mutation")
                    broken.append((path,text.replace(old,new,1)))
                if lang == "python":
                    test = "\n".join(f"assert {call} == {answer!r}" for call,answer in cases)
                else:
                    test = "\n".join(f"if ({call} !== {json.dumps(answer)}) throw Error('oracle');" for call,answer in cases)
                yield Chain(lang,split,f"{lang}-chain-{family}",i,clean,tuple(broken),test)


def repair_bundle(project):
    """Evidence-only replacement set, not a neural target or write authorization."""
    before = dict(project.broken)
    edits = [dict(path=path,before_sha256=digest(before[path].encode()),
                  after_sha256=digest(text.encode()),text=text)
             for path,text in project.clean if before[path] != text]
    require(len(edits) == 2, "two independent changes required")
    return dict(schema="A7_CODE_FORGE_MULTI_REPAIR_V1", edits=edits)


def records(validator, variants, revision, approval):
    review = dict(reviewer=approval["reviewer"], approved=True)
    for p in chains(variants):
        reference = [_check(validator,p,p.clean,behavior=False,passed=True),
                     _check(validator,p,p.clean,behavior=True,passed=True)]
        failed = [_check(validator,p,p.broken,behavior=False,passed=True),
                  _check(validator,p,p.broken,behavior=True,passed=False)]
        partials = []
        for path,text in p.clean[1:]:
            partial = tuple((name,text if name == path else src) for name,src in p.broken)
            proof = _check(validator,p,partial,behavior=True,passed=False)
            partials.append(dict(repaired_path=path,sources_sha256=digest(canonical(dict(partial))),observed=proof))
        for category,sources,observed in (("clean",p.clean,reference),("multi_logic",p.broken,failed)):
            evidence = dict(schema="A7_CODE_FORGE_CHAIN_EVIDENCE_V1",family=p.family,index=p.index,
                            category=category,test=p.test,reference=reference,observed=observed,
                            sources_sha256=digest(canonical(dict(sources))))
            if category != "clean":
                evidence.update(repair=repair_bundle(p),partial_repairs=partials)
            artifacts = {f"source{j}":corpus.artifact("input",path,text) for j,(path,text) in enumerate(sources)}
            inputs = list(artifacts)
            labels = dict(classification="valid" if category == "clean" else "invalid",diagnosis=category,tool=PROFILES[p.language][1])
            artifacts.update({key:corpus.artifact("target","label/"+key,value) for key,value in labels.items()})
            row = corpus.seal(dict(schema=corpus.SCHEMA,sample_id=f"{p.family}-{p.index}-{category}",
                origin="a7://code-forge/chains/v1/"+p.family,project_family=p.family,revision=revision,path=sources[0][0],
                license=approval["license"],license_evidence=approval["license_evidence"],language=p.language,category=category,
                artifacts=artifacts,validation=dict(tool="code-forge-chain-v1",version="1",image=observed[0]["image"],
                policy="compile-project-partials-v1",outcome="observed",evidence=digest(canonical(evidence))),
                privacy_review=review,approval=review,group_id=p.family,split=p.split,inputs=inputs,targets={key:key for key in labels}))
            yield row,evidence
