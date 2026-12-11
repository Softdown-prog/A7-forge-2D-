"""CPU pilot: learn a correction field, not parameter values or artistic quality."""
import argparse
import hashlib
from collections import Counter
import json
import math
import os
from pathlib import Path

from . import dataset_operator as op
from . import operator_experience_corpus as corpus

REVIEW = "A7_OPERATOR_DECISION_REVIEW_V1"
MODEL = "A7_OPERATOR_DECISION_MODEL_V1"
REPORT = "A7_OPERATOR_DECISION_TRAINING_V1"
ACTIONS = ("offset", "opacity", "parameters", "style", "visible")
MIN_ROWS = {"train": 16, "validation": 6, "test": 6}
MIN_GROUPS = {"train": 8, "validation": 3, "test": 3}
RULES = {"geometry": "parameters", "placement": "offset", "paint": "style",
         "visibility": "visible"}
ATTESTATIONS = ("source_checked", "criteria_predeclared", "groups_reviewed",
                "comparison_reviewed")
MARGIN = .10


def features(context, layer_id):
    """Only facts available before the decision. No retry, hashes, IDs or prose."""
    op.fields(context, ("plan", "observations", "criteria"))
    plan = context["plan"]
    op.validate(plan)
    matches = [l for l in plan["layers"] if l["id"] == layer_id]
    op.require(len(matches) == 1, "unknown decision layer")
    observations = context["observations"]
    op.require(isinstance(observations, list) and observations
               and all(o["layer_id"] == layer_id for o in observations),
               "pilot requires explicit single-layer observations")
    categories = sorted({o["category"] for o in observations})
    op.require(len(categories) == 1 and categories[0] in op.REVIEW_CATEGORIES,
               "pilot requires one observation category")
    layer = matches[0]
    family = layer["family"]
    op.require(family in {f for _, f, _ in op.ROUTES}, "unknown family")
    metrics = sorted({m["metric"] for m in context["criteria"]})
    op.require(set(metrics) <= op.IMAGE_METRICS, "unknown criterion")
    return (family, categories[0], ",".join(metrics) or "none",
            "visible" if layer["visible"] else "hidden",
            "single" if len(plan["layers"]) == 1 else "multiple")


def _examples(inventory, review):
    """Explicit, hash-bound curator assertions; not cryptographic reviewer identity."""
    op.fields(review, ("schema", "inventory_sha256", "reviewer", "entries"))
    op.require(review["schema"] == REVIEW and review["inventory_sha256"] == op.digest(inventory),
               "review inventory mismatch")
    reviewer = review["reviewer"]
    op.require(isinstance(reviewer, str) and 0 < len(reviewer.strip()) <= 128,
               "explicit reviewer required")
    by_hash = {row["sample_sha256"]: row for split in corpus.SPLITS
               for row in inventory["samples"][split]}
    entries = review["entries"]
    op.require(isinstance(entries, list) and 1 <= len(entries) <= len(by_hash),
               "invalid review size")
    selected = {split: [] for split in corpus.SPLITS}
    seen = set()
    for entry in entries:
        op.fields(entry, ("sample_sha256", "decision", "note", *ATTESTATIONS))
        sha = op._hash(entry["sample_sha256"])
        op.require(sha in by_hash and sha not in seen, "unknown or duplicate reviewed sample")
        seen.add(sha)
        op.require(entry["decision"] in ("approve", "reject")
                   and isinstance(entry["note"], str) and 0 < len(entry["note"].strip()) <= 1000
                   and all(type(entry[k]) is bool for k in ATTESTATIONS), "invalid review")
        if entry["decision"] == "reject":
            continue
        row = by_hash[sha]
        result = row["observed_outcome"]
        op.require(all(entry[k] is True for k in ATTESTATIONS)
                   and row["source_kind"] == "live_claimed"
                   and result["technical_outcome"] == "both_completed"
                   and result["metric_outcome"] == "improved",
                   "approved sample lacks required evidence/review")
        changes = row["proposed_action"]["changes"]
        op.require(len(changes) == 1 and len(changes[0]["replace"]) == 1,
                   "pilot accepts only one layer and one correction field")
        action = next(iter(changes[0]["replace"]))
        op.require(action in ACTIONS, "unsupported action")
        selected[row["split"]].append({"features": features(row["context"], changes[0]["layer_id"]),
                                       "action": action, "group": row["group_id"],
                                       "sample_sha256": sha})
    for split in corpus.SPLITS:
        rows = selected[split]
        op.require(len(rows) >= MIN_ROWS[split]
                   and len({r["group"] for r in rows}) >= MIN_GROUPS[split],
                   "insufficient reviewed independent groups or rows: " + split)
    return selected


def _fit_counts(rows):
    """Categorical naive Bayes with Laplace smoothing, CPU/stdlib only."""
    prior = Counter(r["action"] for r in rows)
    op.require(len(prior) >= 2, "need at least two action classes")
    # Each observed class needs examples from independent groups.
    for action in prior:
        op.require(len({r["group"] for r in rows if r["action"] == action}) >= 2,
                   "action lacks independent groups")
    vocab = [sorted({r["features"][i] for r in rows}) for i in range(5)]
    counts = {a: [dict(Counter(r["features"][i] for r in rows if r["action"] == a))
                  for i in range(5)] for a in sorted(prior)}
    return {"class_counts": dict(sorted(prior.items())), "vocab": vocab, "counts": counts}


def _predict(stats, x):
    prior, vocab, counts = stats["class_counts"], stats["vocab"], stats["counts"]
    # Abstain for unseen contexts or features, rather than silently choose a default.
    if len(x) != 5 or any(value not in v for value, v in zip(x, vocab)):
        return {"action": None, "reason": "unseen_feature", "scores": {}}
    scores = {}
    for action, n in prior.items():
        score = math.log((n+1)/(sum(prior.values())+len(prior)))
        for i, value in enumerate(x):
            score += math.log((counts[action][i].get(value, 0)+1)/(n+len(vocab[i])))
        scores[action] = score
    maximum = max(scores.values())
    weights = {a: math.exp(s-maximum) for a, s in scores.items()}
    total = sum(weights.values())
    scores = {a: w/total for a, w in weights.items()}
    ranked = sorted(scores, key=lambda a: (-scores[a], a))
    best = ranked[0]
    if scores[best]-scores[ranked[1]] < MARGIN:
        return {"action": None, "reason": "low_margin", "scores": scores}
    return {"action": best, "reason": "proposed", "scores": scores}


def _metrics(rows, predict):
    decisions = [predict(r["features"]) for r in rows]
    chosen = sum(a is not None for a in decisions)
    correct = sum(a == r["action"] for a, r in zip(decisions, rows))
    return {"rows": len(rows), "chosen": chosen, "correct": correct,
            "coverage": chosen/len(rows), "accuracy_all": correct/len(rows),
            "accuracy_chosen": correct/chosen if chosen else None}


def fit(root, manifest, review, expected_inventory_sha, expected_review_sha):
    """Reaudit original evidence; use train only to fit, validation only to score."""
    inventory = corpus.curate(root, manifest)
    op.require(op.digest(inventory) == op._hash(expected_inventory_sha)
               and op.digest(review) == op._hash(expected_review_sha), "pinned input mismatch")
    selected = _examples(inventory, review)
    train, val = selected["train"], selected["validation"]
    stats = _fit_counts(train)
    majority = min(stats["class_counts"], key=lambda a: (-stats["class_counts"][a], a))
    model = {"schema": MODEL, "algorithm": "categorical_naive_bayes_v1",
             "inventory_sha256": expected_inventory_sha, "review_sha256": expected_review_sha,
             "trainer_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
             "train_samples": sorted(r["sample_sha256"] for r in train),
             "stats": stats, "margin": MARGIN, "automatic_execution": False,
             "reviewer_identity_verified": False, **op.FLAGS}
    report = {"schema": REPORT, "model_sha256": op.digest(model),
              "counts": {s: len(selected[s]) for s in corpus.SPLITS},
              "groups": {s: len({r["group"] for r in selected[s]}) for s in corpus.SPLITS},
              "validation": {"learned": _metrics(val, lambda x: _predict(stats, x)["action"]),
                             "majority": _metrics(val, lambda x: majority),
                             "fixed_rules": _metrics(val, lambda x: RULES.get(x[1]))},
              "test_evaluated": False, "promotion_authorized": False,
              "reviewer_identity_verified": False, "artistic_improvement_verified": False,
              "target_used": False, **op.FLAGS}
    return model, report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "manifest", "review", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    for key in ("inventory-sha", "review-sha"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    try:
        manifest = op.strict_json(op._read_bounded(args.manifest, corpus.MAX_MANIFEST))
        review = op.strict_json(op._read_bounded(args.review, corpus.MAX_MANIFEST))
        model, report = fit(args.root, manifest, review, args.inventory_sha, args.review_sha)
        args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
        for name, value in (("model.json", model), ("report.json", report)):
            fd = os.open(args.output / name, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(op.canonical(value) + b"\n")
        print(json.dumps(report["validation"]))
        return 0
    except (ValueError, TypeError, KeyError, OSError, IndexError, AttributeError,
            RecursionError, OverflowError, ImportError) as exc:
        parser.exit(2, "Decision training blocked (" + type(exc).__name__ + ")\n")


if __name__ == "__main__":
    raise SystemExit(main())
