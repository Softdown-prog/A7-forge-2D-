"""A7_OPERATOR_BENCHMARK_V1. Synthetic holdouts, no reference patches at inference."""
import argparse
from collections import Counter
import json
from pathlib import Path
import resource
import time

from ..a7_execution_environment import supervisor
from ..a7_execution_environment.workspace import digest, canonical
from ..a7_operator_engine.alternatives import candidates, rank
from . import campaign, corpus, pilot
from .languages import PROFILES, normalized
from .validation import Validator

SCHEMA = "A7_OPERATOR_BENCHMARK_V1"
# Descriptive observations are supervised on the train families only.
TRAIN = [
    ("python", "def inc(y)\n    return y + 1", "syntax"),
    ("python", "def keep(a):\n    return a * 0", "logic"),
    ("python", "class Marker:\n    pass", "clean"),
    ("typescript", "let count:number = '8';", "type"),
    ("typescript", "function diff(a:number,b:number){return a + b;}", "logic"),
    ("typescript", "interface Shape { width:number }", "clean"),
]
VALIDATION = [("python", "if True\n    print(3)", "syntax"),
              ("typescript", "const list:number[] = ['4'];", "type")]
# The final field is evaluated only by the isolated checker.
TEST = [
    ("python", "def square(x)\n    p = x * x\n    return p", "syntax", "assert square(5)==25"),
    ("python", "def area(a,b):\n    return a + b", "logic", "assert area(3,5)==15"),
    ("python", "def echo(v):\n    return v", "clean", "assert echo(6)==6"),
    ("typescript", "const size:number = '12';\nconst total = size + 1;", "type",
     "if(total!==13) throw Error();"),
    ("typescript", "const times = (x:number,y:number) => x - y;", "logic",
     "if(times(4,5)!==20) throw Error();"),
    ("typescript", "const ok:boolean = true;", "clean", "if(!ok) throw Error();"),
]


def dataset():
    db = corpus.Corpus(":memory:")
    for split, examples in zip(corpus.SPLITS, [TRAIN, VALIDATION, TEST]):
        db.ingest((pilot.sample(lang, split+str(i), split, text,
                                dict(diagnosis=label, tool=PROFILES[lang][1]))
                   for i, (lang, text, label, *_) in enumerate(examples)), pilot.LICENSES)
    return db


def similarity(lang, a, b):
    x, y = (Counter(normalized(lang, t)) for t in (a, b))
    return sum((x & y).values()) / sum((x | y).values())


def select(method, models, lang, src, observations):
    path, text = src[0]
    if method == "rules":
        code = observations["compile"]["diagnostic"]
        label = {"SyntaxError":"syntax", "TS2322":"type"}.get(code)
        if label is None:
            label = "logic" if observations["behavior"]["passed"] is False else "clean"
        return PROFILES[lang][1], label
    if method == "retrieval":
        score, tool, label = max((similarity(lang, text, t), PROFILES[l][1], y)
                                 for l,t,y in TRAIN if l == lang)
        return (tool, label) if score >= .25 else (None, None)
    return tuple(models[t].predict(lang, src, threshold=.35)[0] for t in ("tool", "diagnosis"))


def measure(directory, revision, validator):
    start = time.monotonic()
    cpu = time.process_time()
    db = dataset()
    models = {}
    for task in ("diagnosis", "tool"):
        c = campaign.config(task, ["python", "typescript"], revision, batch=3)
        path, pin = campaign.train(db, directory/task, c, 12)
        models[task] = campaign.restore(path, pin)
    manifest = db.manifest()
    db.db.close()
    cache = {}
    rows = []
    for i, (lang, source, expected, test) in enumerate(TEST):
        filename = "sample." + PROFILES[lang][0]
        original = {filename:source}
        def check(files):
            key = digest(canonical([i, files]))
            if key not in cache:
                # Always run behavior, even when type checking or syntax fails.
                cache[key] = {name:validator.check(lang, files, test=body)
                              for name, body in (("compile",None), ("behavior",test))}
            return {name:r["passed"] for name,r in cache[key].items()}
        before = check(original)
        record = cache[digest(canonical([i, original]))]
        if None in before.values():
            raise RuntimeError("inconclusive baseline")
        for arm in ("rules", "retrieval", "model"):
            decision = time.perf_counter()
            tool, label = select(arm, models, lang, list(original.items()), record)
            options = []
            if tool == PROFILES[lang][1] and label not in ("clean", None):
                for line in range(1, len(source.splitlines())+1):
                    options.extend(candidates(original, filename, label, line))
            elapsed = time.perf_counter()-decision
            comparison = rank(original, options, check, [filename])
            rows.append(dict(case=i, language=lang, arm=arm, tool=tool, category=label,
                             tool_correct=tool == PROFILES[lang][1], diagnosis_correct=label == expected,
                             detected=(label not in (None, "clean")) == (expected != "clean"),
                             expected=expected, abstained=not options,
                             needs_review=expected != "clean" and comparison["decision_required"],
                             decision_seconds=elapsed, comparison=comparison))
    scores = {}
    for arm in ("rules", "retrieval", "model"):
        results = [r for r in rows if r["arm"] == arm]
        candidates_seen = [x for r in results for x in r["comparison"]["candidates"]]
        scores[arm] = dict(n=len(results), **{k:sum(r[k] for r in results) for k in
            ("tool_correct","diagnosis_correct","detected","abstained","needs_review","decision_seconds")},
            valid_abstentions=sum(r["abstained"] and r["expected"]=="clean" for r in results),
            faults=sum(r["expected"]!="clean" for r in results),
            repaired=sum(bool(r["comparison"]["selected"]) for r in results),
            proposed=len(candidates_seen), compiled=sum(r["after"]["compile"] is True for r in candidates_seen),
            behavioral=sum(r["after"]["behavior"] is True for r in candidates_seen),
            regressions=sum(bool(r["regressions"]) for r in candidates_seen))
    return dict(schema=SCHEMA, revision=revision, manifest=manifest, scores=scores, rows=rows,
                evidence=cache, fixtures_sha256=digest(canonical(TEST)), human_interventions=0,
                seconds=time.monotonic()-start, driver_cpu_seconds=time.process_time()-cpu,
                driver_peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("directory", type=Path)
    parser.add_argument("--image", required=True)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--docker", default=supervisor.DOCKER)
    a = parser.parse_args()
    v = Validator(supervisor.Policy(a.image, 768, 1, 64, 60, 32),
                  frozenset(l+"."+k for l in ("python","typescript") for k in ("compile","behavior")),
                  a.docker)
    report = measure(a.directory, a.revision, v)
    campaign.save(a.directory/"report.json", report)
    print(json.dumps({k:v for k,v in report.items() if k not in ("rows","evidence")}))
