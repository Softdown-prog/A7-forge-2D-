"""Validation only. Import the generator from the frozen git archive."""
from collections import Counter
from contextlib import closing
from dataclasses import asdict
import json
import os
from pathlib import Path
import sqlite3
import sys

if __name__ == "__main__":
    sys.path.insert(0, str(Path.cwd()))

from tools.a7_code_learning import campaign, corpus, dataset_forge, languages, validation
from tools.a7_execution_environment import supervisor
from tools.a7_execution_environment.workspace import canonical, digest, require

REV = "36360d7a82ea3e6322cbd0f9a7e89d17ffd2f4c9"
LANGS = ("python", "typescript")


class Resume:
    def __init__(self, db, runner, binding):
        self.db, self.runner, self.binding = db, runner, binding
        self.count = self.reused = 0
        db.execute("CREATE TABLE IF NOT EXISTS checks (id TEXT PRIMARY KEY, raw BLOB, hash TEXT)")

    def check(self, language, sources, *, test=None):
        key = digest(canonical([self.binding, language, sources, test]))
        saved = self.db.execute("SELECT raw,hash FROM checks WHERE id=?", (key,)).fetchone()
        if saved:
            raw, checksum = saved
            require(digest(key.encode()+raw) == checksum, "Corrupt receipt")
            report = corpus.decode(raw)
            self.reused += 1
        else:
            report = self.runner.check(language, sources, test=test)
        data = dict(sources)
        if test is not None:
            data[next(iter(data))] += "\n" + test
        require(report["reason"] == "completed" and report["removed"] is True
                and report["image"] == self.runner.policy.image_id
                and report["input_sha256"] == digest(canonical(data))
                and report["capability"] == language + (".behavior" if test is not None else ".compile")
                and type(report["exit_code"]) is int
                and report["passed"] is (report["exit_code"] == 0), "Invalid receipt")
        if not saved:
            raw = canonical(report)
            with self.db:
                self.db.execute("INSERT INTO checks VALUES (?,?,?)", (key, raw, digest(key.encode()+raw)))
        self.count += 1
        if self.count % 250 == 0:
            print(f"Checks: {self.count}/16800, reused: {self.reused}", flush=True)
        return report


def main():
    import numpy as np
    base = Path(os.environ["D"])
    work = Path.cwd().parent
    require(os.environ["REV"] == REV and work.parent == base, "Unexpected workspace")
    require(Path(dataset_forge.__file__).resolve().is_relative_to(Path.cwd()), "Generator path")
    approval = corpus.decode(Path(os.environ["APPROVAL_JSON"]).read_bytes())
    require(sys.version_info >= (3, 11) and np.dot(np.arange(3.), np.arange(3.)) == 5, "CPU probe")
    languages._typescript("const x: number = 1;")
    flags = next(s.split(":")[1].split() for s in Path("/proc/cpuinfo").read_text().splitlines()
                 if s.startswith("flags"))
    cpu = dict(avx="avx" in flags, avx2="avx2" in flags, sse42="sse4_2" in flags,
               numpy=np.__version__, python=sys.version.split()[0])
    policy = supervisor.Policy(os.environ["IMAGE_ID"], 768, 1, 64, 60, 32)
    policy.validate()
    runner = validation.Validator(policy, frozenset(l+"."+t for l in LANGS for t in ("compile","behavior")))
    binding = digest(canonical([REV, asdict(policy), approval, digest(Path(__file__).read_bytes())]))
    batch = work / "batch"
    with closing(sqlite3.connect(base / "receipts.sqlite")) as db:
        cache = Resume(db, runner, binding)
        result = dataset_forge.export(batch, cache, 112, REV, approval, profile="advanced")
        require(cache.count == 16800, "Missing checks")
    finish(base, work, batch, result, policy, cache, cpu)


def finish(base, work, batch, result, policy, cache, cpu):
    pin = result["sha256"]
    m = campaign.load(batch / "manifest.json", pin)
    require(m["revision"] == REV and m["profile"] == "advanced" and m["variants"] == 112
            and m["training_started"] is False and m["promoted"] is False, "Batch mismatch")
    for name in ("samples", "evidence"):
        require(digest((batch / (name+".jsonl")).read_bytes()) == m[name+"_sha256"], "File hash")
    counts, families = Counter(), {}
    with (batch/"samples.jsonl").open("rb") as src, (batch/"evidence.jsonl").open("rb") as proofs:
        for line, proof in zip(src, proofs, strict=True):
            row = corpus.decode(line)
            corpus.validate(row, m["licenses"])
            require(row["inputs"] == ["source"] and row["validation"]["evidence"] == digest(proof)
                    and row["validation"]["image"] == policy.image_id, "Evidence mismatch")
            family = row["project_family"].split("-", 1)[1]
            require(families.setdefault(family, row["split"]) == row["split"], "Family leakage")
            counts[row["language"], row["split"], row["category"]] += 1
    require(len(families) == 15 and counts == Counter({(l,s,c):560 for l in LANGS
            for s in corpus.SPLITS for c in ("clean","syntax","logic")}), "Incomplete batch")
    (work/"licenses.json").write_bytes(canonical(m["licenses"]))
    (work/"config.json").write_bytes(canonical(campaign.config("diagnosis", list(LANGS), REV)))
    ready = dict(directory=str(work), revision=REV, image=policy.image_id, cpu=cpu,
                 counts={"/".join(k):v for k,v in counts.items()}, checks=cache.count,
                 reused=cache.reused, manifest_payload=pin, manifest_file=digest((batch/"manifest.json").read_bytes()),
                 samples=m["samples_sha256"], evidence=m["evidence_sha256"])
    (work/"result.json").write_bytes(canonical(ready))
    os.link(work/"result.json", base/"READY.json")
    print(json.dumps(dict(validated=sum(counts.values()), checks=cache.count, reused=cache.reused)))


if __name__ == "__main__":
    main()
