"""Held-out evaluation of a frozen operator decision pilot; no policy updates."""
import argparse
from collections import Counter, defaultdict
import json
import os
from pathlib import Path

from . import dataset_operator as op
from . import operator_decision_training as trainer
from . import operator_experience_corpus as corpus

SCHEMA = "A7_OPERATOR_DECISION_HOLDOUT_V1"
PROTOCOL = {"name": "fixed_holdout_v1", "minimum_coverage": .80,
            "required_accuracy_gain": .05, "require_all_test_classes_seen": True,
            "require_no_macro_accuracy_regression": True}


def score(rows, stats):
    """Compare the same held-out inputs for each policy; abstentions count as errors."""
    op.require(bool(rows), "empty holdout")
    prior = stats["class_counts"]
    majority = min(prior, key=lambda a: (-prior[a], a))
    predictions = {
        "learned": [trainer._predict(stats, r["features"])["action"] for r in rows],
        "majority": [majority for _ in rows],
        "fixed_rules": [trainer.RULES.get(r["features"][1]) for r in rows],
    }
    labels = sorted({r["action"] for r in rows})
    counts = Counter(r["action"] for r in rows)
    results = {}
    for name, pred in predictions.items():
        correct = sum(p == r["action"] for p, r in zip(pred, rows))
        chosen = sum(p is not None for p in pred)
        matrix = {label: {a: 0 for a in (*trainer.ACTIONS, "abstain")} for label in labels}
        for p, row in zip(pred, rows):
            matrix[row["action"]][p if p is not None else "abstain"] += 1
        recalls = {a: matrix[a][a]/counts[a] for a in labels}
        results[name] = {"rows": len(rows), "chosen": chosen, "correct": correct,
                         "coverage": chosen/len(rows), "accuracy_all": correct/len(rows),
                         "accuracy_chosen": correct/chosen if chosen else None,
                         "macro_recall": sum(recalls.values())/len(labels),
                         "recall_by_action": recalls, "confusion": matrix}
    group_comparisons = {}
    for baseline in ("majority", "fixed_rules"):
        deltas = defaultdict(int)
        for row, learned, other in zip(rows, predictions["learned"], predictions[baseline]):
            deltas[row["group"]] += int(learned == row["action"]) - int(other == row["action"])
        group_comparisons[baseline] = {"wins": sum(v > 0 for v in deltas.values()),
                                       "ties": sum(v == 0 for v in deltas.values()),
                                       "losses": sum(v < 0 for v in deltas.values())}
    return {"policies": results, "groups": len({r["group"] for r in rows}),
            "class_counts": dict(sorted(counts.items())),
            "unseen_actions": sorted(set(labels) - set(prior)),
            "group_comparisons": group_comparisons}


def assess(validation, test):
    """Fixed descriptive gates, not statistical significance or release authorization."""
    reasons = []
    for split, result in (("validation", validation), ("test", test)):
        policies = result["policies"]
        learned = policies["learned"]
        if learned["coverage"] < PROTOCOL["minimum_coverage"]:
            reasons.append(split + ":low_coverage")
        if result["unseen_actions"]:
            reasons.append(split + ":unseen_action")
        for name in ("majority", "fixed_rules"):
            if 1 - policies[name]["accuracy_all"] + 1e-12 < PROTOCOL["required_accuracy_gain"]:
                reasons.append(split + ":insufficient_headroom_vs_" + name)
            if learned["accuracy_all"] - policies[name]["accuracy_all"] + 1e-12 < PROTOCOL["required_accuracy_gain"]:
                reasons.append(split + ":insufficient_gain_vs_" + name)
            if learned["macro_recall"] + 1e-12 < policies[name]["macro_recall"]:
                reasons.append(split + ":macro_recall_regression_vs_" + name)
    return {"status": "review_candidate" if not reasons else "not_demonstrated",
            "reasons": reasons}


def evaluate(root, manifest, review, model, training_report, *, inventory_sha,
             review_sha, model_sha, report_sha):
    """Reaudit all evidence and verify the frozen training artifacts by reconstruction.

    The reconstruction uses only training rows for counts. It does not change
    the saved model; neither validation nor test is used to fit or tune it.
    """
    op.require(op.digest(model) == op._hash(model_sha)
               and op.digest(training_report) == op._hash(report_sha),
               "frozen checkpoint/report hash mismatch")
    expected_model, expected_report = trainer.fit(root, manifest, review, inventory_sha, review_sha)
    op.require(op.canonical(expected_model) == op.canonical(model)
               and op.canonical(expected_report) == op.canonical(training_report),
               "checkpoint or report does not reproduce from pinned training rows")
    inventory = corpus.curate(root, manifest)
    op.require(op.digest(inventory) == inventory_sha, "inventory changed during evaluation")
    selected = trainer._examples(inventory, review)
    validation = score(selected["validation"], model["stats"])
    test = score(selected["test"], model["stats"])
    # Exact split identities are bound without publishing plans, notes or images.
    return {"schema": SCHEMA, "protocol": dict(PROTOCOL),
            "protocol_sha256": op.digest(PROTOCOL), "model_sha256": model_sha,
            "training_report_sha256": report_sha, "inventory_sha256": inventory_sha,
            "review_sha256": review_sha,
            "split_sha256": {s: op.digest(sorted(r["sample_sha256"] for r in selected[s]))
                             for s in corpus.SPLITS},
            "validation": validation, "test": test, "assessment": assess(validation, test),
            "test_evaluated": True, "model_updated": False,
            "statistical_significance_established": False,
            "artistic_improvement_verified": False, "promotion_authorized": False,
            "target_used": False, **op.FLAGS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ("root", "manifest", "review", "model", "report", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    for key in ("inventory-sha", "review-sha", "model-sha", "report-sha"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    try:
        op.require(not args.output.exists(), "evaluation output already exists")
        def load(path):
            return op.strict_json(op._read_bounded(path, corpus.MAX_MANIFEST))
        report = evaluate(args.root, load(args.manifest), load(args.review),
                          load(args.model), load(args.report), inventory_sha=args.inventory_sha,
                          review_sha=args.review_sha, model_sha=args.model_sha,
                          report_sha=args.report_sha)
        fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as stream:
            stream.write(op.canonical(report) + b"\n")
        print(json.dumps({"assessment": report["assessment"],
                          "test_evaluated": True, "promotion_authorized": False}))
        return 0
    except (ValueError, TypeError, KeyError, OSError, IndexError, AttributeError,
            RecursionError, OverflowError, ImportError) as exc:
        parser.exit(2, "Holdout evaluation blocked (" + type(exc).__name__ + ")\n")


if __name__ == "__main__":
    raise SystemExit(main())
