"""Curate audited A7 correction experiences; no training or automatic labels."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re

from . import dataset_operator as op

MANIFEST = "A7_OPERATOR_EXPERIENCE_MANIFEST_V1"
CORPUS = "A7_OPERATOR_EXPERIENCE_INVENTORY_V1"
SAMPLE = "A7_OPERATOR_EXPERIENCE_SAMPLE_V1"
SPLITS = ("train", "validation", "test")
MAX_MANIFEST = 1024 * 1024
MAX_ENTRIES = 256


def split_for(group):
    """Stable 80/10/10 hash partition by declared related-experience group."""
    op.require(isinstance(group, str) and re.fullmatch(r"[a-z0-9_-]{1,80}", group),
               "invalid group identifier")
    bucket = int(op.digest(["a7-operator-experience-split-v1", group])[:16], 16) % 100
    return "train" if bucket < 80 else "validation" if bucket < 90 else "test"


def _evidence_path(root, relative):
    op.require(isinstance(relative, str) and 0 < len(relative) <= 512,
               "invalid evidence path")
    p = Path(relative)
    op.require(not p.is_absolute() and p.parts and all(x not in (".", "..") for x in p.parts)
               and "\\" not in relative and ":" not in relative, "relative evidence path required")
    current = root
    for part in p.parts:
        current = current / part
        op.require(not current.is_symlink(), "symlink evidence forbidden")
    op.require(current.resolve().is_relative_to(root), "evidence outside root")
    return current


def _read(root, ref, limit):
    op.fields(ref, ("path", "sha256"))
    raw = op._read_bounded(_evidence_path(root, ref["path"]), limit)
    op.require(hashlib.sha256(raw).hexdigest() == op._hash(ref["sha256"]),
               "evidence byte hash mismatch")
    return raw


def _artifact(root, relative):
    return None if relative is None else _evidence_path(root, relative)


def _plan(raw):
    return op.strict_json(raw.split(b"\n", 1)[0])["data"]["plan"]


def _geometry_identity(plan):
    # Ignore prose and layer IDs; preserve layer ordering and all drawing fields.
    return op.digest({"size": plan["size"], "supersample": plan["supersample"],
                      "layers": [{k: v for k, v in layer.items() if k != "id"}
                                 for layer in plan["layers"]]})


def _png_identity(raw):
    terminal = op.strict_json(raw.splitlines()[-1])
    if terminal["event"] == "attempt_finished":
        return terminal["data"]["png_sha256"]
    return None


def curate(root, manifest):
    """Recompute evidence from pinned inputs, not precomputed scores or labels.

    Related attempts must be grouped by the curator. Exact plan, geometry,
    journal and PNG identities cannot cross groups. Near duplicates and
    dishonest source claims need independent review.
    """
    root = Path(root)
    op.require(root.is_dir() and not root.is_symlink(), "invalid evidence root")
    root = root.resolve()
    op.fields(manifest, ("schema", "entries"))
    op.require(manifest["schema"] == MANIFEST, "invalid experience manifest")
    op.require(len(op.canonical(manifest)) <= MAX_MANIFEST, "manifest budget exceeded")
    entries = manifest["entries"]
    op.require(isinstance(entries, list) and 1 <= len(entries) <= MAX_ENTRIES,
               "invalid entry count")
    records = {s: [] for s in SPLITS}
    owners, pairs, groups = {}, set(), set()
    outcomes = {}

    def claim(kind, value, group):
        if value is None:
            return
        key = (kind, value)
        op.require(owners.get(key, group) == group,
                   "related evidence crosses declared groups")
        owners[key] = group

    for entry in entries:
        op.fields(entry, ("group_id", "source_kind", "journal", "retry_journal",
                          "feedback", "criteria", "artifacts", "retry_artifacts"))
        group = entry["group_id"]
        split = split_for(group)
        source_kind = entry["source_kind"]
        op.require(source_kind in ("synthetic", "live_claimed", "unknown"), "invalid source claim")
        raw = _read(root, entry["journal"], op.MAX_TRAJECTORY)
        retry = _read(root, entry["retry_journal"], op.MAX_TRAJECTORY)
        feedback = op.strict_json(_read(root, entry["feedback"], 65536))
        criteria = op.strict_json(_read(root, entry["criteria"], 65536))
        artifacts = _artifact(root, entry["artifacts"])
        retry_artifacts = _artifact(root, entry["retry_artifacts"])
        evaluation = op.evaluate_correction(raw, feedback, retry, criteria,
                                             artifacts, retry_artifacts)
        before, after = _plan(raw), _plan(retry)
        before_sha, after_sha = op.validate(before), op.validate(after)
        # Reject duplicate correction transitions even if recorded by new journals.
        identity = op.digest([_geometry_identity(before), _geometry_identity(after)])
        op.require(identity not in pairs, "duplicate correction transition")
        pairs.add(identity)
        for journal, plan, sha in ((raw, before, before_sha), (retry, after, after_sha)):
            claim("journal", hashlib.sha256(journal).hexdigest(), group)
            claim("plan", sha, group)
            claim("geometry", _geometry_identity(plan), group)
            claim("png", _png_identity(journal), group)
        groups.add(group)
        outcome = evaluation["technical_outcome"] + "/" + evaluation["metric_outcome"]
        outcomes[outcome] = outcomes.get(outcome, 0) + 1
        # Keep observable context separate from proposed action and subsequent results.
        # The retry plan and outcome must never be model inputs at decision time.
        record = {"schema": SAMPLE, "group_id": group, "split": split,
                  "source_kind": source_kind, "source_claim_verified": False,
                  "evidence": entry, "transition_sha256": identity,
                  "source_plan_sha256": before_sha, "retry_plan_sha256": after_sha,
                  "context": {"plan": before, "observations": feedback["observations"],
                              "criteria": criteria["metrics"]},
                  "proposed_action": {"changes": feedback["changes"]},
                  "observed_outcome": evaluation,
                  "curation_status": "quarantine", "training_eligible": False,
                  "target_used": False, **op.FLAGS}
        records[split].append({**record, "sample_sha256": op.digest(record)})
    for split in SPLITS:
        records[split].sort(key=lambda row: row["transition_sha256"])
    counts = {s: len(records[s]) for s in SPLITS}
    return {"schema": CORPUS, "manifest_sha256": op.digest(manifest),
            "partition_policy": "group_hash_80_10_10_v1", "groups": len(groups),
            "counts": counts, "outcomes": outcomes, "samples": records,
            "all_splits_nonempty": all(counts.values()),
            "training_eligible_count": 0, "training_ready": False,
            "near_duplicate_review_required": True, "target_used": False, **op.FLAGS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        manifest = op.strict_json(op._read_bounded(args.manifest, MAX_MANIFEST))
        report = curate(args.root, manifest)
        raw = op.canonical(report) + b"\n"
        fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
        print(json.dumps({"counts": report["counts"], "training_ready": False}))
        return 0
    except (ValueError, OSError, TypeError, KeyError, IndexError, AttributeError,
            OverflowError, RecursionError, ImportError) as exc:
        parser.exit(2, "Experience curation failed (" + type(exc).__name__ + ")\n")


if __name__ == "__main__":
    raise SystemExit(main())
