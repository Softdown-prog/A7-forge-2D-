"""Reproducible synthetic operational corpus. No sessions, assets or credentials."""
import argparse
from collections import Counter
from contextlib import ExitStack
from hashlib import sha256, blake2s
from itertools import product
import json
from pathlib import Path
import random
import re

from . import npc_learning as ml

SCHEMA = "A7_NPC_OPERATIONS_V1"
# Eight disjoint phrasings per family. The final two are held out globally.
FAMILIES = (
    ("missing_or_unsafe", "inspect_checkout", ("inspect", "prepare", "stage"),
     ("Missing handoff", "Invalid handoff directory", "Missing recipe file",
      "Unsafe checkout path", "Missing source directory", "Unsafe handoff link",
      "Source file missing from checkout", "Cannot find required handoff directory")),
    ("missing_or_unsafe", "inspect_artifacts", ("receive",),
     ("Missing artifact", "Unsafe evidence path", "Missing manifest file",
      "Missing report", "Missing geometry preflight", "Unsafe sheet link",
      "Artifact directory missing", "Cannot find required output manifest")),
    ("source_changed", "verify_handoff", ("inspect", "prepare", "stage"),
     ("Divergent handoff", "Source changed", "Recipe integrity mismatch",
      "Handoff hash changed", "Divergent recipe bytes", "Wrapper digest changed",
      "Source digest differs from pin", "Handoff no longer matches recorded hash")),
    ("wrong_job", "locate_matching_manifest", ("receive",),
     ("Job mismatch", "Wrong job id", "Unrelated job manifest", "Wrong kit commit",
      "Job asset mismatch", "Request id mismatch", "Manifest references another job",
      "Returned job belongs to another asset")),
    ("integrity_error", "verify_hashes", ("receive",),
     ("Artifact mismatch", "Manifest digest mismatch", "Artifact hash differs",
      "Report digest mismatch", "Sheet bytes mismatch", "Invalid artifact checksum",
      "Manifest hash differs from pin", "Checksum disagreement on received report")),
    ("invalid_evidence", "inspect_artifacts", ("receive",),
     ("Invalid evidence", "Invalid files", "Inconsistent V2 evidence",
      "Invalid sheet format", "Duplicate manifest entry", "Invalid pose layout",
      "Unexpected layout in evidence", "Sheet dimensions violate expected format")),
    ("access_denied", "review_permissions", ("inspect", "prepare", "stage", "receive"),
     ("Permission denied", "Access denied", "Permission error", "Insufficient permissions",
      "Filesystem access forbidden", "Read permission denied", "Access refused by filesystem",
      "User lacks permission to read")),
    ("unknown", "human_review", ("inspect", "prepare", "stage"),
     ("Unknown error", "Unexpected issue", "Proposal mismatch", "Unsupported action",
      "Unhandled exception", "Unexpected runtime failure", "Unrecognized exception",
      "Runtime failed without details")),
)
FLAGS = ("priorRecovery", "samePins", "sameAsset", "sameFailure", "consensus")
# Additional wording reserved after the initial imbalanced pilot.
TRANSFER = ("Required source path unavailable", "Output file not found",
            "Recipe modified since initial inspection", "Job identifier does not match",
            "Computed digest differs from expected value", "Malformed candidate sheet",
            "Read operation not permitted", "Unexpected state in worker")
SPLITS = ("train", "validation", "test", "transfer")
TARGETS = ("code", "tool", "recovery")


def records():
    for (code, tool, actions, messages), extra in zip(FAMILIES, TRANSFER, strict=True):
        for i, message in enumerate((*messages, extra)):
            split = "train" if i < 6 else SPLITS[i - 5]
            for action in actions:
                phase = "step" if action in ("inspect", "prepare") else action
                for flags in product((False, True), repeat=len(FLAGS)):
                    observation = dict(phase=phase, action=action, message=message,
                                       **dict(zip(FLAGS, flags)))
                    eligible = action == "inspect" and code in ("missing_or_unsafe", "source_changed")
                    recovery = "human_review"
                    if eligible:
                        recovery = "request_reinspection" if all(flags) else "check_history"
                    yield dict(schema=SCHEMA, split=split, observation=observation,
                               target=dict(code=code, tool=tool, recovery=recovery))


def features(obs):
    # Fixed hashing avoids fitting a vocabulary on reserved messages.
    terms = sorted(ml.signals(obs["phase"], obs["message"]) | {"action:" + obs["action"]})
    indices = {int.from_bytes(blake2s(t.encode(), digest_size=4).digest(), "big") % 256
               for t in terms}
    return tuple(sorted(indices)) + tuple(256+i for i, key in enumerate(FLAGS) if obs[key])


def encode(row):
    return (json.dumps(row, sort_keys=True, separators=(",", ":")) + "\n").encode()


def generate(destination):
    destination = Path(destination)
    counts = {s: {k: Counter() for k in TARGETS} for s in SPLITS}
    messages, vectors, legacy = {}, set(), set()
    hashes = {s: sha256() for s in SPLITS}
    destination.mkdir(mode=0o700, exist_ok=False)
    with ExitStack() as stack:
        files = {s: stack.enter_context((destination / (s + ".jsonl")).open("xb")) for s in SPLITS}
        for row in records():
            split, obs = row["split"], row["observation"]
            signature = features(obs)
            if signature in vectors or messages.setdefault(obs["message"], split) != split:
                raise ValueError("Duplicate vector or split leakage")
            vectors.add(signature)
            legacy.add(tuple(ml.vector(obs["phase"], obs["message"])))
            for field, value in row["target"].items():
                counts[split][field][value] += 1
            raw = encode(row)
            hashes[split].update(raw)
            files[split].write(raw)
    report = dict(schema=SCHEMA, synthetic=True, rows=len(vectors), messages=len(messages),
                  legacyVectors=len(legacy), distinctVectors=len(vectors), distribution=counts,
                  sha256={s: h.hexdigest() for s, h in hashes.items()})
    (destination / "manifest.json").write_bytes(encode(report))
    return report


def load(directory):
    root = Path(directory)
    manifest = json.loads((root / "manifest.json").read_bytes())
    if manifest["schema"] != SCHEMA:
        raise ValueError("Unexpected dataset")
    groups = {s: [] for s in SPLITS}
    for row in records():
        groups[row["split"]].append(row)
    for s, rows in groups.items():
        raw = (root / (s + ".jsonl")).read_bytes()
        if sha256(raw).hexdigest() != manifest["sha256"][s] or raw != b"".join(map(encode, rows)):
            raise ValueError("Noncanonical dataset: " + s)
        groups[s] = [json.loads(line) for line in raw.splitlines()]
    return groups


def benchmark(directory, seed=17):
    import numpy as np
    groups = load(directory)
    inputs = {}
    for split, rows in groups.items():
        x = np.zeros((len(rows), 256 + len(FLAGS)))
        for i, row in enumerate(rows):
            x[i, list(features(row["observation"]))] = 1
        inputs[split] = x
    result = {}
    for name in (*TARGETS, "recovery_balanced"):
        field = name.removesuffix("_balanced")
        labels = [r["target"][field] for r in groups["train"]]
        freq = Counter(labels)
        net = ml.Network(dict(device="cpu", seed=seed, width=inputs["train"].shape[1],
                              hidden=24, lr=.08, momentum=.8), sorted(freq))
        rng = random.Random(seed)
        indices = list(range(len(labels)))
        buckets = [[i for i, y in enumerate(labels) if y == k] for k in sorted(freq)]
        for _ in range(12):
            if name == "recovery_balanced":
                # Same number of gradient steps as the ordinary run.
                indices = [rng.choice(buckets[i % len(buckets)]) for i in range(len(labels))]
            rng.shuffle(indices)
            for start in range(0, len(indices), 64):
                net.update([(inputs["train"][i], labels[i]) for i in indices[start:start+64]])
        result[name] = {}
        for split in SPLITS[1:]:
            truth = [r["target"][field] for r in groups[split]]
            _, probs = net.forward(inputs[split])
            predictions = [net.labels[i] for i in probs.argmax(axis=1)]
            pairs = Counter(zip(truth, predictions))
            result[name][split] = dict(total=len(truth), correct=sum(pairs[k,k] for k in freq),
                majority=truth.count(freq.most_common(1)[0][0]),
                confusion={a: {b: pairs[a,b] for b in freq} for a in freq})
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("generate", "benchmark"))
    parser.add_argument("directory", type=Path)
    parser.add_argument("--seed", type=int, default=17, help="benchmark initialization only")
    args = parser.parse_args()
    report = generate(args.directory) if args.operation == "generate" else benchmark(args.directory, args.seed)
    print(json.dumps(report, indent=2))
