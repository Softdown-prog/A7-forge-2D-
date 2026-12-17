"""Read-only, fail-closed inventory of pinned Forge batches for mixed pretraining."""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from . import corpus, curriculum, dataset_forge
from .forge_training import _manifest

SCHEMA = "A7_MIXED_COVERAGE_V1"
# The generator's expanded and advanced profiles include the earlier families.
# Loading them together repeats examples instead of adding useful coverage.
SUPERSEDES = {"pilot": ("expanded", "advanced"), "expanded": ("advanced",)}
LINE_LIMIT = 2 * 1024 * 1024


def _stream(path, expected, each=None):
    digest = sha256()
    count = 0
    with path.open("rb") as stream:
        while raw := stream.readline(LINE_LIMIT + 1):
            if len(raw) > LINE_LIMIT or not raw.endswith(b"\n"):
                raise ValueError(f"invalid or oversized JSONL row: {path.name}")
            digest.update(raw)
            count += 1
            if each is not None:
                each(corpus.decode(raw))
    if digest.hexdigest() != expected:
        raise ValueError(f"content hash mismatch: {path.name}")
    return count


def expected_pairs(profile):
    if profile == "project5":
        return {(p.split, "python") for p in dataset_forge.programs(1, profile)}
    return {(p.split, p.language) for p in dataset_forge.programs(1, profile)}


def _inspect(directory, pin, declared_profile):
    directory = Path(directory)
    m = _manifest(directory, pin)
    profile = m.get("profile", "pilot")
    if profile != declared_profile:
        raise ValueError(f"receipt profile is {profile}, expected {declared_profile}")
    pairs = expected_pairs(profile)
    rows, clean = Counter(), Counter()

    def add(row):
        split, language = row["split"], row["language"]
        if (split, language) not in pairs or row["revision"] != m["revision"]:
            raise ValueError("unexpected split, language or revision")
        rows[split] += 1
        if (row["category"] == "clean" and "classification" in row["targets"]
                and corpus.target(row, "classification") == "valid" and corpus.inputs(row)):
            clean[split, language] += 1

    count = _stream(directory/"samples.jsonl", m["samples_sha256"], add)
    if _stream(directory/"evidence.jsonl", m["evidence_sha256"]) != count:
        raise ValueError("sample and evidence counts differ")
    if any(rows[s] != m["splits"][s]["count"] for s in corpus.SPLITS):
        raise ValueError("split count differs from manifest")
    if set(clean) != pairs:
        absent = sorted(f"{s}/{l}" for s, l in pairs - set(clean))
        raise ValueError("no valid clean samples for " + ", ".join(absent))
    return {
        "pin": pin, "revision": m["revision"], "records_by_split": dict(rows),
        "clean_examples": {s: {l: clean[s, l] for ss, l in sorted(clean) if ss == s}
                           for s in corpus.SPLITS},
    }


def audit(batches):
    """Accept explicit reviewed pins only; report coverage without starting training."""
    found, errors, seen = {}, {}, set()
    for profile, directory, pin in batches:
        if profile not in dataset_forge.PROFILES_FORGE:
            errors[profile] = "unknown Forge profile"
        elif profile in seen:
            errors[profile] = "multiple receipts for profile; choose one reviewed batch"
        else:
            seen.add(profile)
            try:
                found[profile] = _inspect(directory, pin, profile)
            except (OSError, ValueError, KeyError, TypeError) as e:
                errors[profile] = f"{type(e).__name__}: {e}"
    for smaller, broader in SUPERSEDES.items():
        if smaller in found and any(p in found for p in broader):
            errors[smaller] = "overlapping nested profile; keep the broadest batch only"
    for key in found:
        if found[key]["pin"] in {v["pin"] for k, v in found.items() if k != key}:
            errors[key] = "duplicate batch pin"
    profiles = {}
    for p in dataset_forge.PROFILES_FORGE:
        if p in errors:
            profiles[p] = {"state": "blocked", "reason": errors[p]}
        elif p in found:
            profiles[p] = {"state": "verified", **found[p]}
        else:
            covering = next((q for q in reversed(SUPERSEDES.get(p, ()))
                             if q in found and q not in errors), None)
            profiles[p] = ({"state": "covered_by", "profile": covering} if covering
                           else {"state": "missing"})
    missing = [p for p, item in profiles.items() if item["state"] == "missing"]
    return {
        "schema": SCHEMA, "code_profiles": profiles, "errors": errors, "missing": missing,
        "status": "ready_for_training_readiness" if not errors and not missing else "blocked",
        "instruction_stage": {"profiles": sorted(curriculum.PROFILES),
                              "status": "separate_gate_required"},
        "training_started": False, "promoted": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", nargs=3, action="append", default=[],
                        metavar=("PROFILE", "DIR", "TRUSTED_PIN"))
    result = audit(parser.parse_args().batch)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["status"] == "ready_for_training_readiness" else 2


if __name__ == "__main__":
    raise SystemExit(main())
