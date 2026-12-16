"""Closed local experiments. Never compile or run user-supplied source."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

from .npc_dataset import encode
from .npc_operator import PINS

SCHEMA = "A7_FAULT_LAB_V1"
RUNTIME = "c165435c20500cfa9ba4b91270bcd7e21895fa274d857b827b61d22d801c7f62"
SHEET = "a00e751dc915a0521c412645de52c692a72bcbbd44794b005728e7cf65547fea"
LANGS = ("python", "typescript", "c", "cpp")
TOOLS = dict(syntax="repair_syntax", dependency="restore_dependency",
             recipe="restore_recipe", geometry="restore_registry", animation="restore_walk")
SPLITS = ("train", "train", "held_candidate", "held_candidate")
SYNTAX = {
    "python": ("def walk():\n    return 1\n", ((":", ""), ("()", "("), ("    ", ""), ("1", "1 +"))),
    "typescript": ("function walk(): number { return 1; }",
                   (("()", "("), ("}", ""), ("number", ""), ("1", "1 +"))),
    "c": ("int walk(void) { return 1; }", ((";", ""), (")", ""), ("}", ""), ("1", "1 +"))),
    "cpp": ("constexpr int walk() { return 1; }", ((";", ""), (")", ""), ("}", ""), ("1", "1 +"))),
}
MUTATIONS = {
    "recipe": (("contract", "obsolete"), ("studioPreset", "other"),
               ("render.samples", 1), ("render.resolution", 1)),
    "geometry": (("registry.footX", 0), ("stage.box", 0),
                 ("registry.shadowRadius", 99), ("registry.footY", 0)),
}
TS = """const fs=require('node:fs'), vm=require('node:vm');
const source=fs.readFileSync('fixture.mts','utf8');
const js=require('node:module').stripTypeScriptTypes(source);
new vm.SourceTextModule(js);
"""
CHECK = """import json,sys
sys.path.insert(0,'.')
from runtime_contract import validate_recipe
validate_recipe(json.load(open('recipe.json')))
"""


def require(ok, why):
    if not ok:
        raise ValueError(why)


def digest(data):
    return sha256(data).hexdigest()


def sources(root, archive):
    folder = Path(root) / "tools/terrania"
    runtime = (folder / "runtime_contract.py").read_bytes().rstrip() + b"\n"
    recipe = (folder / "handoffs/aela/aela.recipe.json").read_bytes()
    sheet = (Path(archive) / "aela.png").read_bytes()
    require(digest(runtime) == RUNTIME and digest(sheet) == SHEET and
            digest(recipe) == PINS["aela"]["aela.recipe.json"], "Unrecognized CH input")
    return runtime, recipe, sheet


def cases():
    for lang in LANGS:
        for kind in ("syntax", "dependency"):
            for n in range(4):
                yield lang, kind, n
    for kind in (*MUTATIONS, "animation"):
        for n in range(4):
            yield "ch", kind, n


def fixture(lang, kind, n, pins):
    if kind in MUTATIONS:
        key, value = MUTATIONS[kind][n]
        modified = json.loads(pins[1])
        owner, _, field = key.rpartition(".")
        (modified[owner] if owner else modified)[field] = value
        return {"runtime_contract.py": pins[0]}, "recipe.json", pins[1], encode(modified)
    if kind == "animation":
        from io import BytesIO
        from PIL import Image
        with Image.open(BytesIO(pins[2])) as sheet:
            hashes = [[digest(sheet.crop((96*x, 96*y, 96*x+96, 96*y+96)).tobytes())
                       for x in range(6)] for y in range(4)]
        clean = encode(hashes)
        hashes[n] = [hashes[n][0]] * 6
        return {}, "walk.json", clean, encode(hashes)
    ext = dict(python="py", typescript="mts", c="c", cpp="cpp")[lang]
    name = "fixture." + ext
    if kind == "syntax":
        clean, changes = SYNTAX[lang]
        old, new = changes[n]
        return {}, name, clean.encode(), clean.replace(old, new, 1).encode()
    module = ("palette", "skeleton", "timing", "pivot")[n]
    if lang == "python":
        dep, src, content = module+".py", "import " + module, "value=1"
    elif lang == "typescript":
        dep, src, content = module+".mts", f'import "./{module}.mts";', "export const v:number=1;"
    else:
        dep, src, content = module+".h", f'#include "{module}.h"', "#define VALUE 1"
    return {name: src.encode()}, dep, content.encode(), None


def probe(folder, lang, kind):
    if kind == "animation":
        frames = json.loads((folder / "walk.json").read_bytes())
        for view, row in enumerate(frames):
            if len(set(row)) < 4:
                return f"Frozen walk in view {view}"
        return ""
    if lang == "ch":
        cmd = [sys.executable, "-I", "-B", "-c", CHECK]
    elif lang == "python":
        code = ("import sys; sys.path.insert(0,'.'); import fixture" if kind == "dependency"
                else "compile(open('fixture.py').read(),'fixture.py','exec')")
        cmd = [sys.executable, "-I", "-B", "-S", "-c", code]
    elif lang == "typescript":
        cmd = ["node", "--no-warnings", "--experimental-vm-modules", "-e", TS]
        if kind == "dependency":
            cmd = ["node", "--no-warnings", "fixture.mts"]
    else:
        cmd = (["gcc", "-std=c17", "fixture.c"] if lang == "c" else
               ["g++", "-std=c++17", "fixture.cpp"]) + ["-fsyntax-only", "-nostdinc"]
    result = subprocess.run(cmd, cwd=folder, timeout=12, capture_output=True,
                            env={"PATH": os.environ["PATH"], "LC_ALL": "C"})
    if result.returncode == 0:
        return ""
    lines = result.stderr.decode(errors="replace").splitlines()
    markers = {"dependency": ("ModuleNotFoundError:", "Error [ERR_MODULE_NOT_FOUND]", "fatal error:"),
               "syntax": ("SyntaxError", "IndentationError", "error:")}
    for line in lines:
        if any(m in line for m in markers.get(kind, ("ValueError:",))):
            return line.replace(str(folder), "<work>")[:240]
    raise RuntimeError("Unexpected checker failure: " + str(lines[-2:]))


def experiment(case, pins):
    lang, kind, n = case
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        base, name, clean, broken = fixture(lang, kind, n, pins)
        for filename, content in base.items():
            (folder / filename).write_bytes(content)
        target = folder / name
        target.write_bytes(clean)
        require(not probe(folder, lang, kind), "Invalid control")
        if broken is None:
            target.unlink()
        else:
            target.write_bytes(broken)
        errors = [probe(folder, lang, kind) for _ in range(2)]
        require(errors[0] and errors[0] == errors[1], "Unexpected failure pattern")
        target.write_bytes(clean)
        require(not probe(folder, lang, kind), "Correction failed")
        return dict(schema=SCHEMA, case=list(case), split=SPLITS[n],
                    observation=dict(language=lang, diagnostic=errors[0]),
                    target=dict(failure=kind, correction=TOOLS[kind]),
                    evidence=dict(control=digest(clean), broken=digest(broken) if broken else None,
                                  attempts=errors, restored=digest(target.read_bytes()), passed=True))


def collect(root, archive, destination, limit=None):
    pins = sources(root, archive)
    dest = Path(destination)
    dest.mkdir(mode=0o700, exist_ok=True)
    require(limit is None or limit > 0, "Invalid limit")
    fingerprint = digest(Path(__file__).read_bytes() + b"".join(pins))
    db = sqlite3.connect(dest / "progress.sqlite")
    try:
        db.execute("CREATE TABLE IF NOT EXISTS episodes(id INTEGER PRIMARY KEY, version TEXT, data BLOB, checksum TEXT)")
        resumed = 0
        made = 0
        rows = []
        for i, case in enumerate(cases()):
            with db:
                db.execute("BEGIN IMMEDIATE")
                existing = db.execute("SELECT version,data,checksum FROM episodes WHERE id=?", (i,)).fetchone()
                if existing:
                    version, raw, checksum = existing
                    require(version == fingerprint and digest(raw) == checksum and
                            json.loads(raw)["case"] == list(case), "Checkpoint mismatch")
                    resumed += 1
                else:
                    if made == limit:
                        return dict(complete=False, resumed=resumed, created=made)
                    raw = encode(experiment(case, pins))
                    db.execute("INSERT INTO episodes VALUES (?,?,?,?)", (i, fingerprint, raw, digest(raw)))
                    made += 1
                rows.append(raw)
        payload = b"".join(rows)
        manifest = dict(schema=SCHEMA, total=len(rows), version=fingerprint, sha256=digest(payload))
        for name, data in (("episodes.jsonl", payload), ("manifest.json", encode(manifest))):
            path = dest / name
            if path.exists():
                require(path.read_bytes() == data, "Existing output differs")
            else:
                with path.open("xb") as stream:
                    stream.write(data)
        return dict(complete=True, resumed=resumed, created=made)
    finally:
        db.close()


def tokens(obs):
    return {obs["language"], *re.findall("[a-z0-9_]+", obs["diagnostic"].lower())}


def learn(destination, seed=17):
    """Predict repair categories only. Never run code from dataset rows."""
    from ..a7_code_learning.network import Network
    root = Path(destination)
    payload = (root / "episodes.jsonl").read_bytes()
    manifest = json.loads((root / "manifest.json").read_bytes())
    require(manifest["schema"] == SCHEMA and digest(payload) == manifest["sha256"],
            "Unverified batch")
    rows = [json.loads(line) for line in payload.splitlines()]
    require(len(rows) == manifest["total"] == len(list(cases())), "Incomplete batch")
    train, held = [], []
    for row, case in zip(rows, cases()):
        ev = row["evidence"]
        require(row["case"] == list(case) and row["schema"] == SCHEMA and
                ev["passed"] is True and ev["control"] == ev["restored"] != ev["broken"]
                and ev["attempts"] == [row["observation"]["diagnostic"]] * 2
                and row["target"]["correction"] == TOOLS[case[1]], "Unverified correction")
        (train if case[2] < 2 else held).append(row)
    vocab = sorted(set.union(*(tokens(r["observation"]) for r in train)))

    def vector(row):
        active = tokens(row["observation"])
        return tuple(float(t in active) for t in vocab)

    def label(row):
        return row["target"]["correction"]

    unique = {}
    for row in train:
        require(unique.setdefault(vector(row), label(row)) == label(row), "Conflicting labels")
    net = Network(dict(device="cpu", width=len(vocab), hidden=16, seed=seed,
                       momentum=.8, lr=.12), sorted(set(unique.values())))
    for _ in range(200):
        net.update(list(unique.items()))
    seen = set(unique)
    predictions = []
    for row in held:
        x = vector(row)
        if x in seen:
            continue
        seen.add(x)
        _, prob = net.forward(net.xp.asarray([x]))
        best = int(prob[0].argmax())
        guess = net.labels[best] if prob[0, best] >= .75 else None
        predictions.append(dict(case=row["case"], expected=label(row), proposed=guess))
    return dict(seed=seed, trainingVectors=len(unique), evaluated=len(predictions),
                excluded=len(held)-len(predictions), predictions=predictions,
                correct=sum(r["expected"] == r["proposed"] for r in predictions),
                abstained=sum(r["proposed"] is None for r in predictions))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--limit", type=int)
    args = parser.parse_args()
    state = collect(**vars(args))
    if state["complete"]:
        state["evaluation"] = [learn(args.destination, seed) for seed in (17, 31, 53)]
    print(json.dumps(state, indent=2))


if __name__ == "__main__":
    main()
