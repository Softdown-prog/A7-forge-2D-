"""Read-only inventory coverage check; no model, renderer or network."""
import csv
from pathlib import Path, PurePosixPath
import subprocess
import sys

ROOT = Path(__file__).resolve().parent.parent
ROOTS = ("art", "definitions", "diagnostics", "examples", "poses", "projects",
         "review", "runtime_preview", "worker_requests")
SCOPES = {"historical", "terrania", "shared_candidate", "legacy_lhs"}
USES = {"review_only", "reference_only", "project_configuration",
        "candidate_only", "example_only"}
KINDS = ["animation_recipe","definition","example_data","example_tool","mask_spec","pose","preview_data","project_contract","project_recipe_or_request","reference_evidence","review_evidence","review_tool","source_art","visual_study","worker_request"]
FIELDS = ["path", "scope", "family", "kind", "use"]


def tracked_paths():
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", *ROOTS], cwd=ROOT)
    return {p for p in raw.decode("utf-8").split("\0")
            if p and not p.endswith(".md") and PurePosixPath(p).name != ".gitignore"}


def check(rows, tracked):
    seen = set()
    errors = []
    for row in rows:
        p = row.get("path", "")
        parts = PurePosixPath(p).parts
        if not parts or parts[0] not in ROOTS or ".." in parts or p != PurePosixPath(p).as_posix():
            errors.append(f"invalid path: {p}")
        if p in seen:
            errors.append(f"duplicate: {p}")
        seen.add(p)
        if (row.get("scope") not in SCOPES or row.get("use") not in USES
                or row.get("kind") not in KINDS or not row.get("family")):
            errors.append(f"invalid classification: {p}")
        if p.startswith("projects/terrania/") and row.get("scope") != "terrania":
            errors.append(f"project scope mismatch: {p}")
        if p.startswith("projects/terrania/references/") and row.get("use") != "reference_only":
            errors.append(f"reference use mismatch: {p}")
    errors.extend(f"unclassified: {p}" for p in sorted(tracked - seen))
    errors.extend(f"not tracked: {p}" for p in sorted(seen - tracked))
    return errors


def main():
    with (ROOT / "asset_catalog/inventory.tsv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        if reader.fieldnames != FIELDS:
            print("invalid inventory header", file=sys.stderr)
            return 1
        rows = list(reader)
    errors = check(rows, tracked_paths())
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print(f"A7_ASSET_INVENTORY_V1: {len(rows)} classified tracked paths")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
