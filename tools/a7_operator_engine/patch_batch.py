"""Rank reviewed combinations of local repair rules, never execute a model output."""
import argparse
from contextlib import closing
from itertools import combinations
import json
from pathlib import Path
import sqlite3
import os

from . import supervised_patch as patch
from ..a7_code_learning.network import Network

SCHEMA = "A7_PATCH_BATCH_V1"


def candidates(root, names, checks):
    patch.require(1 <= len(names) <= 5 and len(set(names)) == len(names), "Expected 1-5 distinct files")
    files = patch.snapshot(root)
    changes, sources = {}, {}
    names = sorted(names)
    for name in names:
        single, _, after = patch._prepare(root, name, checks, files)
        changes[name] = {k: single[k] for k in ("path", "before", "after", "rule", "diff")}
        sources[name] = after
    common = dict(schema=SCHEMA, project=str(root.resolve()), snapshot=patch.manifest(files),
                  checks=[patch.syntax_check(n) for n in names] + checks, timeout=20)
    plans = {}
    for size in range(len(names), 0, -1):
        for group in combinations(names, size):
            plan = dict(common, changes=[changes[name] for name in group])
            key = patch.fingerprint(plan)
            plans[key] = dict(plan, approval=key)
    return files, sources, plans


def features(plan):
    suffixes = [Path(edit["path"]).suffix for edit in plan["changes"]]
    continued = sum(any(line.startswith(" ") and line.strip().startswith(("+", "-", "*", "/"))
                        for line in edit["diff"].splitlines()) for edit in plan["changes"])
    return [len(suffixes)/5, continued/5, *(suffixes.count(s)/5 for s in
            (".py", ".ts", ".mts", ".cts", ".c", ".cpp", ".cc", ".cxx"))]


def previous(memory, project):
    if not memory.exists():
        return {}
    with closing(sqlite3.connect(memory.resolve().as_uri() + "?mode=ro", uri=True)) as db:
        rows = db.execute("SELECT approval, features, outcome FROM attempts "
                          "WHERE project=? ORDER BY rowid DESC LIMIT 512", (project,))
        return {key: (json.loads(x), y) for key, x, y in rows}


def remember(memory, report):
    plan = report["plan"]
    if report.get("error") or report["status"] not in ("verified_candidate", "rolled_back"):
        return
    label = "passed" if report["status"] == "verified_candidate" else "rejected"
    if not memory.exists():
        fd = os.open(memory, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
    with closing(sqlite3.connect(memory)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS attempts (approval TEXT PRIMARY KEY, project TEXT, "
                   "features TEXT, outcome TEXT, regressions TEXT, receipt TEXT)")
        db.execute("INSERT OR REPLACE INTO attempts VALUES (?,?,?,?,?,?)",
                   (plan["approval"], plan["project"], json.dumps(features(plan)), label,
                    json.dumps(report["regressions"]), patch.fingerprint(report)))


def rank(plans, history):
    # Exact outcomes take priority. The network only orders untried alternatives.
    model = None
    history = {k: v for k, v in history.items() if len(v[0]) == 10}
    if len(history) >= 4 and {y for _, y in history.values()} == {"passed", "rejected"}:
        model = Network(dict(device="cpu", seed=17, width=10, hidden=8, lr=.12,
                             momentum=.8), ["rejected", "passed"])
        batch = list(history.values())
        for _ in range(100):
            model.update(batch)
    rows = []
    for key, plan in plans.items():
        status = history[key][1] if key in history else "untried"
        score = None
        if model is not None and status == "untried":
            _, probs = model.forward(model.xp.asarray([features(plan)]))
            score = float(probs[0, 1])
        rows.append(dict(approval=key, paths=[c["path"] for c in plan["changes"]],
                         previous=status, score=score))
    return sorted(rows, key=lambda row: (("passed", "untried", "rejected").index(row["previous"]),
                                         -(row["score"] or 0)))


def run(root, names, checks, memory, *, approval=None, output=None):
    patch.require(not memory.is_symlink() and not memory.resolve().is_relative_to(root.resolve()),
                  "Use a private database outside the project")
    files, sources, plans = candidates(root, names, checks)
    history = previous(memory, str(root.resolve()))
    if approval is None:
        full = next(iter(plans.values()))
        return dict(snapshot=full["snapshot"], checks=full["checks"], changes=full["changes"],
                    alternatives=rank(plans, history), examples=len(history))
    patch.require(approval in plans, "Stale or unknown combination")
    patch.require(output is not None and not memory.resolve().is_relative_to(output.resolve()),
                  "Use independent output")
    plan = plans[approval]
    edits = {item["path"]: sources[item["path"]] for item in plan["changes"]}
    report = patch._evaluate(root, plan, files, edits, approval, output)
    remember(memory, report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("memory", type=Path)
    parser.add_argument("checks", type=json.loads)
    parser.add_argument("names", nargs="+")
    parser.add_argument("--approve", dest="approval")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        result = run(**vars(args))
    except (OSError, ValueError, sqlite3.Error) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    if args.approval is not None and result["status"] != "verified_candidate":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
