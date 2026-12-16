"""Controlled fault injection against private copies of pinned CH inputs."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from . import npc_session as ns, npc_learning as ml
from .npc_dataset import encode

SCHEMA = "A7_NPC_EXPERIENCE_V1"
ARCHIVE = "b4436c2a8269f5b89bdf59cf13a2a7adcc60906c04ca63c15f8cf7166b9629a3"


def check(condition, reason):
    if not condition:
        raise ValueError(reason)


def read(path, limit=65536):
    check(path.is_file() and not path.is_symlink(), "Expected regular input")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    check(len(data) <= limit, "Oversize input")
    return data


def inputs(root, asset):
    check(asset in ns.ctx.op.PINS, "Unknown NPC")
    folder = Path(root) / "tools/terrania/handoffs" / asset
    files = {}
    for name, pin in ns.ctx.op.PINS[asset].items():
        data = read(folder / name)
        check(sha256(data).hexdigest() == pin, "Untrusted source")
        files[name] = data
    return files


def episode(files, asset, name, fault, action):
    check(asset in ns.ctx.op.PINS and set(files) == set(ns.ctx.op.PINS[asset])
          and name in files, "Unexpected input name")
    check(fault in ("missing", "changed") and action in ("inspect", "stage"), "Invalid experiment")
    with TemporaryDirectory() as tmp:
        root = Path(tmp)
        folder = root / "tools/terrania/handoffs" / asset
        folder.mkdir(parents=True)
        for filename, raw in files.items():
            (folder / filename).write_bytes(raw)
        path = folder / name
        db = root / "lab.db"
        stage = action == "stage"
        state = ns.session(db, "start", root=root, asset=asset,
                           turns=["preparar pedido"] if stage else ["ver ficha", "ver ficha"])

        def run(command):
            nonlocal state
            state = ns.session(db, command, asset=asset, expected=state["token"])

        run("step")
        check(len(state["done"]) == 1, "Clean control failed")
        baseline = state["done"][0]
        if fault == "missing":
            path.unlink()
        else:
            path.write_bytes(files[name] + b"\n")
        damaged = sha256(path.read_bytes()).hexdigest() if path.exists() else None
        operation = "stage" if stage else "step"
        blocked = "bridge_blocked" if stage else "blocked"
        expected = "missing_or_unsafe" if fault == "missing" else "source_changed"
        tool = "inspect_checkout" if fault == "missing" else "verify_handoff"
        failures = []
        for attempt in range(2):
            if attempt and not stage:
                run("replan")
            run(operation)
            check(state["status"] == blocked and state["done"] == [baseline]
                  and not state.get("outbox"), "Expected block without side effects")
            diagnosis = state["diagnosis"]
            check((diagnosis["code"], diagnosis["tool"]) == (expected, tool), "Wrong routing")
            failures.append(dict(revision=state["revision"], status=blocked,
                                 message=state["failure"], diagnosis=diagnosis))
        check(failures[0]["message"] == failures[1]["message"], "Unstable failure")
        path.write_bytes(files[name])
        if not stage:
            run("replan")
        run(operation)
        check(state["status"] == "complete" and state["done"][0] == baseline,
              "Recovery incomplete")
        pins = ns.ctx.op.PINS[asset]
        if stage:
            receipt = ns.session(db, "request", asset=asset)
            check(receipt == dict(baseline["receipt"]["candidate"],
                                  jobId=asset + ".a7." + state["sessionId"]), "Bad request")
            check(state["outbox"][asset]["pins"] == pins, "Wrong staged inputs")
        else:
            receipt = state["done"][-1]["receipt"]
            check(len(state["done"]) == 2 and receipt == baseline["receipt"], "Bad inspection")
        saved = ns.session(db, "status")
        check(saved == state, "Receipt did not persist")
        return dict(schema=SCHEMA, asset=asset, action=action, filename=name, fault=fault,
                    original=pins[name], damaged=damaged, restored=sha256(path.read_bytes()).hexdigest(),
                    observation=dict(phase=operation, message=failures[0]["message"]),
                    attempts=failures, repair="restore_pinned_copy", status="verified",
                    receipt=ns.digest(receipt), revision=state["revision"])


def archived(folder, name, fault):
    allowed = ("report.json", "geometry-preflight.json", "visual-audit.json", "aela.png")
    check(name in allowed and fault in ("missing", "changed"), "Invalid archive case")
    request = dict(assetId="aela", kitCommit=ns.ctx.op.KIT, jobId="aela.npc-v2.001")
    with TemporaryDirectory() as tmp:
        target = Path(tmp)
        for item in (*allowed, "artifact-manifest.json"):
            (target / item).write_bytes(read(Path(folder) / item, 350000))
        def inspect():
            job = dict(request=request)
            ns.bridge.receive(job, target, ARCHIVE)
            return job["review"]
        control = inspect()
        path = target / name
        original = path.read_bytes()
        if fault == "missing":
            path.unlink()
        else:
            path.write_bytes(original[:-1])
        damaged = sha256(path.read_bytes()).hexdigest() if path.exists() else None
        failures = []
        for _ in range(2):
            try:
                inspect()
            except ValueError as error:
                diagnosis = ns.bridge.diagnose(error, "receive")
                expected = ("missing_or_unsafe", "inspect_artifacts") if fault == "missing" else (
                    "integrity_error", "verify_hashes")
                check((diagnosis["code"], diagnosis["tool"]) == expected, "Unexpected archive failure")
                failures.append(dict(message=str(error), diagnosis=diagnosis, status="rejected"))
            else:
                raise ValueError("Damaged artifact accepted")
        path.write_bytes(original)
        result = inspect()
        check(result == control and result["reviewRequired"], "Archive recovery mismatch")
        return dict(schema=SCHEMA, asset="aela", action="receive", filename=name, fault=fault,
                    original=sha256(original).hexdigest(), damaged=damaged,
                    restored=sha256(path.read_bytes()).hexdigest(), attempts=failures,
                    observation=dict(phase="receive", message=failures[0]["message"]),
                    repair="restore_pinned_copy", status="verified", receipt=ns.digest(result))


def collect(root, destination, archive=None, assets=None):
    dest = Path(destination)
    selected = sorted(ns.ctx.op.PINS if assets is None else assets)
    check(selected and len(set(selected)) == len(selected), "Expected unique NPCs")
    sources = {a: inputs(root, a) for a in selected}
    dest.mkdir(mode=0o700, exist_ok=False)
    pending = dest / "episodes.partial"
    counts, vectors, hashes = Counter(), set(), sha256()
    with pending.open("xb") as out:
        def save(row):
            raw = encode(row)
            out.write(raw)
            hashes.update(raw)
            counts[row["action"]] += 1
            vectors.add(tuple(ml.vector(**row["observation"])))
        for asset, files in sources.items():
            for name in sorted(files):
                for fault in ("missing", "changed"):
                    for action in ("inspect", "stage"):
                        save(episode(files, asset, name, fault, action))
        if archive:
            for name in ("report.json", "geometry-preflight.json", "visual-audit.json", "aela.png"):
                for fault in ("missing", "changed"):
                    save(archived(archive, name, fault))
    manifest = dict(schema=SCHEMA, controlled=True, assets=len(selected), verified=sum(counts.values()),
                    byAction=counts, legacyVectors=len(vectors), sha256=hashes.hexdigest())
    pending.rename(dest / "episodes.jsonl")
    (dest / "manifest.json").write_bytes(encode(manifest))
    return manifest


def evaluate(directory):
    """Frozen CPU probe. Never use attempt diagnostics or repair evidence as features."""
    root = Path(directory)
    manifest = json.loads((root / "manifest.json").read_bytes())
    raw = (root / "episodes.jsonl").read_bytes()
    check(manifest["schema"] == SCHEMA and sha256(raw).hexdigest() == manifest["sha256"],
          "Manifest mismatch")
    models = ml.fit()
    scores = Counter()
    distinct = set()
    for line in raw.splitlines():
        row = json.loads(line)
        check(row["schema"] == SCHEMA and row["original"] == row["restored"]
              and row["original"] != row["damaged"] and len(row["attempts"]) == 2
              and row["status"] == "verified", "Incomplete episode")
        obs = row["observation"]
        expected = row["attempts"][0]["diagnosis"]
        prediction = ml.infer(models, **obs)
        distinct.add(tuple(ml.vector(**obs)))
        scores["total"] += 1
        for key in ("code", "tool"):
            scores[key + "Correct"] += int(prediction[key] == expected[key])
            scores[key + "Abstained"] += int(prediction[key] is None)
    check(scores["total"] == manifest["verified"] and len(distinct) == manifest["legacyVectors"],
          "Count mismatch")
    return dict(scores, distinctVectors=len(distinct), seed=17)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    manifest = collect(args.root, args.destination, args.archive)
    scores = evaluate(args.destination)
    (args.destination / "evaluation.json").write_bytes(encode(scores))
    print(json.dumps(dict(manifest=manifest, evaluation=scores), indent=2))
