"""Synthetic multilingual corpus forge; no training."""
import argparse
import hashlib
import json
import os
from pathlib import Path

from ..a7_execution_environment.workspace import canonical, digest, require
from ..a7_operator_engine.protocol import fields, identifier, positive
from . import corpus, dataset_projects, dataset_chains, dataset_project5, dataset_javascript, dataset_c, dataset_cpp
from . import dataset_multilang, dataset_extra, dataset_pascal, dataset_shell, dataset_lua, dataset_web, dataset_native
from . import dataset_angular, dataset_flask_jinja, dataset_node_rest
from .languages import PROFILES
from .dataset_families import Program, EXTRA_FAMILIES, additional_programs
from .dataset_advanced import ADVANCED_FAMILIES, advanced_programs

SCHEMA = "A7_CODE_FORGE_BATCH_V1"
FAMILIES = (("train", "affine"), ("validation", "floor"), ("test", "triangle"))


SINGLE = {**dict.fromkeys(dataset_native.TEMPLATES, dataset_native), **dict.fromkeys(dataset_web.TEMPLATES, dataset_web), "lua": dataset_lua, **dict.fromkeys(dataset_shell.TEMPLATES, dataset_shell), "pascal": dataset_pascal, "javascript": dataset_javascript, "c": dataset_c, "cpp": dataset_cpp,
          **dict.fromkeys(dataset_extra.TEMPLATES, dataset_extra),
          **dict.fromkeys(dataset_multilang.TEMPLATES, dataset_multilang)}
FRAMEWORKS = {"angular": "typescript", "flask": "python", "jinja2": "python",
              "nodejs": "javascript", "rest-api": "javascript"}
FRAMEWORK_GENERATORS = {**dict.fromkeys(dataset_angular.TEMPLATES, dataset_angular),
                        **dict.fromkeys(dataset_flask_jinja.TEMPLATES, dataset_flask_jinja),
                        **dict.fromkeys(dataset_node_rest.TEMPLATES, dataset_node_rest)}
PROFILES_FORGE = ("pilot", "expanded", "advanced", "projects", "chains", "project5", *SINGLE, *FRAMEWORK_GENERATORS)
SYNTAX = {"swift": "error:", "assembly": "Error:", "html": "A7HtmlSyntax:", "css": "A7CssSyntax:", "lua": "<name>", "bash": "syntax error", "powershell": "A7ParserError:", "pascal": "Fatal: Syntax error", "csharp": "CS1525", "php": "Parse error", "ruby": "syntax error", "sql": "syntax error",
          "python": "SyntaxError", "javascript": "SyntaxError", "typescript": "TS1005",
          "rust": "error", "go": "syntax error", "java": "error:", "c": "error:", "cpp": "error:"}


def programs(variants, profile="pilot"):
    require(profile in PROFILES_FORGE, "unknown forge profile")
    positive(variants)
    if profile in FRAMEWORK_GENERATORS:
        yield from FRAMEWORK_GENERATORS[profile].programs(variants, profile)
        return
    if SINGLE.get(profile) in (dataset_multilang, dataset_extra, dataset_shell, dataset_web, dataset_native):
        yield from SINGLE[profile].programs(variants, profile)
        return
    if profile in SINGLE:
        yield from SINGLE[profile].programs(variants)
        return
    if profile == "projects":
        yield from dataset_projects.projects(variants)
        return
    if profile == "project5":
        yield from dataset_project5.projects(variants)
        return
    if profile == "chains":
        yield from dataset_chains.chains(variants)
        return
    for lang in ("python", "typescript"):
        for split, family in FAMILIES:
            for i in range(variants):
                k = i + 2
                if family == "affine":
                    name, values = "affine", (-3, 0, 4)
                    py = f"def affine(x):\n    return x * {k} + {i}\n"
                    ts = f"function affine(x: number): number {{\n    return x * {k} + {i};\n}}\n"
                    mutation = ("x *", "x +")
                    expected = lambda x: x * k + i
                elif family == "floor":
                    name, values = "floor_value", (k-2, k, k+3)
                    py = f"def floor_value(x):\n    if x < {k}:\n        return {k}\n    return x\n"
                    ts = f"function floor_value(x: number): number {{\n    if (x < {k}) {{ return {k}; }}\n    return x;\n}}\n"
                    mutation = ("x <", "x >")
                    expected = lambda x: max(x, k)
                else:
                    name, values = "triangle", (0, 1, 4)
                    py = f"def triangle(n):\n    total = {i}\n    for j in range(n):\n        total += j\n    return total\n"
                    ts = f"function triangle(n: number): number {{\n    let total = {i};\n    for (let j = 0; j < n; j++) {{ total += j; }}\n    return total;\n}}\n"
                    mutation = ("total +=", "total -=")
                    expected = lambda x: i + x*(x-1)//2
                clean = py if lang == "python" else ts
                syntax = clean.replace("):\n", ")\n", 1) if lang == "python" else clean.rstrip()[:-1] + "\n"
                logic = clean.replace(*mutation, 1)
                if lang == "python":
                    test = "\n".join(f"assert {name}({x}) == {expected(x)}" for x in values)
                else:
                    test = "\n".join(f"if ({name}({x}) !== {expected(x)}) throw Error('oracle');" for x in values)
                yield Program(lang, split, f"{lang}-{family}", i, clean, syntax, logic, test)

    if profile in ("expanded", "advanced"):
        yield from additional_programs(variants)
    if profile == "advanced":
        yield from advanced_programs(variants)


def _check(validator, program, source, *, behavior, passed, profile="pilot"):
    path = "sample." + PROFILES[program.language][0]
    options = {"framework": "angular"} if profile == "angular" else {}
    report = validator.check(program.language, {path: source}, test=program.test if behavior else None, **options)
    require(report["passed"] is passed and report["reason"] == "completed"
            and report["removed"] is True, "inconclusive or unexpected verification")
    if (profile in FRAMEWORKS or program.language in ("cpp", "pascal", "lua", "html", "css", "swift", "assembly", *dataset_shell.TEMPLATES, *dataset_multilang.TEMPLATES, *dataset_extra.TEMPLATES)) and behavior and not passed:
        require(report.get("exit_code") == 42, f"expected {program.language} oracle failure")
    return report


def records(validator, variants, revision, approval, *, profile="pilot"):
    """Yield reviewed examples only after observed independent check outcomes."""
    fields(approval, ("reviewer", "license", "license_evidence"))
    identifier(approval["reviewer"])
    require(all(isinstance(approval[k], str) and approval[k].strip()
                for k in ("license", "license_evidence")), "license review required")
    if profile == "projects":
        yield from dataset_projects.records(validator, variants, revision, approval)
        return
    if profile == "project5":
        yield from dataset_project5.records(validator, variants, revision, approval)
        return
    if profile == "chains":
        yield from dataset_chains.records(validator, variants, revision, approval)
        return
    review = dict(reviewer=approval["reviewer"], approved=True)
    framework_options = {"profile": profile} if profile in FRAMEWORKS else {}
    for program in programs(variants, profile):
        ext, tool, *_ = PROFILES[program.language]
        path = "sample." + ext
        clean = [_check(validator, program, program.clean, behavior=False, passed=True, **framework_options),
                 _check(validator, program, program.clean, behavior=True, passed=True, **framework_options)]
        for category, text in (("clean", program.clean), ("syntax", program.syntax), ("logic", program.logic)):
            reports = clean if category == "clean" else [_check(validator, program, text, behavior=False,
                                                                   passed=category == "logic", **framework_options)]
            if category == "syntax":
                wanted = (SYNTAX[program.language], "NG5002") if profile == "angular" else (SYNTAX[program.language],)
                require(reports[0]["diagnostic"] in wanted,
                        "unexpected syntax diagnostic")
            if category == "logic":
                reports.append(_check(validator, program, text, behavior=True, passed=False, **framework_options))
            evidence = dict(schema="A7_CODE_FORGE_EVIDENCE_V1", family=program.family, index=program.index,
                            category=category, test=program.test, reference=clean, observed=reports)
            if profile in FRAMEWORKS:
                evidence["forge_profile"] = profile
            labels = dict(classification="valid" if category == "clean" else "invalid", diagnosis=category, tool=tool)
            if category != "clean":
                labels["patch"] = program.clean
            artifacts = {"source": corpus.artifact("input", path, text)}
            artifacts.update({k: corpus.artifact("target", "label/"+k, v) for k,v in labels.items()})
            row = corpus.seal(dict(schema=corpus.SCHEMA, sample_id=f"{program.family}-{program.index}-{category}",
                origin="a7://code-forge/v1/"+program.family, project_family=program.family,
                revision=revision, path=path, license=approval["license"], license_evidence=approval["license_evidence"],
                language=program.language, category=category, artifacts=artifacts,
                validation=dict(tool="code-forge-v1", version="1", image=reports[0]["image"], policy="compile-behavior-v1",
                                outcome="observed", evidence=digest(canonical(evidence))),
                privacy_review=review, approval=review, group_id=program.family, split=program.split,
                inputs=["source"], targets={k:k for k in labels}))
            yield row, evidence


def export(directory, validator, variants, revision, approval, *, profile="pilot"):
    """A new private batch; only a final manifest marks completion. Never train here."""
    from .campaign import save
    positive(variants)
    require(profile in PROFILES_FORGE, "unknown forge profile")
    directory = Path(directory)
    directory.mkdir(mode=0o700)
    db = corpus.Corpus("")
    licenses = {approval["license"]: [approval["license_evidence"]]}
    hashes = [hashlib.sha256(), hashlib.sha256()]
    try:
        with (directory/"samples.jsonl").open("xb") as samples, (directory/"evidence.jsonl").open("xb") as evidence:
            for row, proof in records(validator, variants, revision, approval, profile=profile):
                db.ingest([row], licenses)
                for stream, sha, doc in zip((samples, evidence), hashes, (row, proof)):
                    raw = canonical(doc)
                    stream.write(raw)
                    sha.update(raw)
            for stream in (samples, evidence):
                stream.flush()
                os.fsync(stream.fileno())
        manifest = dict(schema=SCHEMA, revision=revision, variants=variants, splits=db.manifest(),
                        samples_sha256=hashes[0].hexdigest(), evidence_sha256=hashes[1].hexdigest(),
                        licenses=licenses, training_started=False, promoted=False)
        if profile != "pilot":
            manifest["profile"] = profile
        families = len(FAMILIES)
        if profile in ("expanded", "advanced"):
            families += len(EXTRA_FAMILIES)
        if profile == "advanced":
            families += len(ADVANCED_FAMILIES)
        if profile == "projects":
            families = len(dataset_projects.FAMILIES)
        if profile in FRAMEWORK_GENERATORS:
            families = len(FRAMEWORK_GENERATORS[profile].TEMPLATES[profile])
        elif profile in dataset_native.TEMPLATES:
            families = len(dataset_native.TEMPLATES[profile])
        elif profile in dataset_web.TEMPLATES:
            families = len(dataset_web.TEMPLATES[profile])
        elif profile in SINGLE:
            families = len(SINGLE[profile].FAMILIES)
        expected = variants * (3 if profile in SINGLE or profile in FRAMEWORK_GENERATORS else 6) * families
        if profile == "project5":
            expected = variants * 2 * len(dataset_project5.FAMILIES)
        if profile == "chains":
            expected = variants * 2 * 2 * len(dataset_chains.FAMILIES)
        require(sum(x["count"] for x in manifest["splits"].values()) == expected, "incomplete batch")
        pin = save(directory/"manifest.json", manifest)
        return dict(manifest=manifest, sha256=pin)
    finally:
        db.db.close()


def main():
    from ..a7_execution_environment.supervisor import Policy, DOCKER
    from .validation import Validator
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory", type=Path)
    p.add_argument("--variants", type=int, required=True)
    p.add_argument("--profile", choices=PROFILES_FORGE, default="pilot")
    p.add_argument("--allow-project-behavior", action="store_true",
                   help="explicitly permit isolated execution with local project imports")
    p.add_argument("--revision", required=True)
    p.add_argument("--approval", type=Path, required=True)
    p.add_argument("--image", required=True)
    p.add_argument("--docker", default=DOCKER)
    p.add_argument("--memory-mib", type=int, required=True)
    p.add_argument("--cpus", type=float, required=True)
    p.add_argument("--pids", type=int, required=True)
    p.add_argument("--tmpfs-mib", type=int, required=True)
    p.add_argument("--timeout", type=float, required=True)
    a = p.parse_args()
    policy = Policy(a.image, a.memory_mib, a.cpus, a.pids, a.timeout, a.tmpfs_mib)
    policy.validate()
    multi = a.profile in ("projects", "chains", "project5")
    if multi != a.allow_project_behavior:
        p.error("profiles projects, chains and project5 require --allow-project-behavior; other profiles do not use it")
    capabilities = ("compile", "project_behavior") if multi else ("compile", "behavior")
    validator_key = "angular" if a.profile == "angular" else FRAMEWORKS.get(a.profile, a.profile)
    languages = (validator_key,) if a.profile in SINGLE or a.profile in FRAMEWORK_GENERATORS else ("python", "typescript")
    if a.profile == "project5":
        languages = ("python",)
    validator = Validator(policy, frozenset(l+"."+k for l in languages for k in capabilities), a.docker)
    print(json.dumps(export(a.directory, validator, a.variants, a.revision,
                            corpus.decode(a.approval.read_bytes()), profile=a.profile), allow_nan=False))


if __name__ == "__main__":
    main()
