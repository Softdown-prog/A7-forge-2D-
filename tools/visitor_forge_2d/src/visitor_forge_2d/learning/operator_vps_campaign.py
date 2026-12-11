"""Explicit VPS collection and training entrypoint for the controlled operator pilot."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re

from . import dataset_operator as op
from . import operator_experience_corpus as corpus
from . import operator_decision_training as trainer

RESULT = "A7_OPERATOR_VPS_COLLECTION_V1"


def save(path, value):
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(op.canonical(value) + b"\n")
        stream.flush()
        os.fsync(stream.fileno())


def reference(root, path):
    raw = op._read_bounded(path, op.MAX_TRAJECTORY)
    return {"path": path.relative_to(root).as_posix(),
            "sha256": hashlib.sha256(raw).hexdigest()}


def attempt(root, plan, call):
    root.mkdir(mode=0o700)
    save(root / "plan.json", plan)
    journal_path = root / "attempt.jsonl"
    with op.TrajectoryJournal(journal_path) as journal:
        receipt, recipe, png = op.execute(plan, op.validate(plan), call, journal=journal)
    save(root / "recipe.json", recipe)
    save(root / "receipt.json", receipt)
    fd = os.open(root / "candidate.png", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "wb") as stream:
        stream.write(png)
    raw = op._read_bounded(journal_path, op.MAX_TRAJECTORY)
    op.require(op.audit_trajectory(raw, root)["artifacts_verified"], "candidate audit failed")
    return raw


def collect_case(root, case, call, source_kind):
    folder = root / case["id"]
    folder.mkdir(mode=0o700)
    save(folder / "case.json", case)
    before, after = folder / "before", folder / "after"
    raw = attempt(before, case["plan"], call)
    feedback = {"schema": op.FEEDBACK, "journal_sha256": hashlib.sha256(raw).hexdigest(),
                "verdict": "revise", "observations": [case["observation"]],
                "changes": [case["proposed_change"]]}
    criteria = {"schema": op.CRITERIA, "source_journal_sha256": feedback["journal_sha256"],
                "feedback_sha256": op.digest(feedback), "metrics": case["criteria"]}
    # Persist the predeclared action and criteria BEFORE retry. They are generated
    # experiments, not human reviews. Approval is intentionally a separate step.
    save(folder / "feedback.json", feedback)
    save(folder / "criteria.json", criteria)
    record = op.record_feedback(raw, feedback, before)
    save(folder / "feedback-record.json", record)
    retry = attempt(after, record["revision_plan"], call)
    evaluation = op.evaluate_correction(raw, feedback, retry, criteria, before, after)
    save(folder / "comparison.json", evaluation)
    return {"group_id": case["group_id"], "source_kind": source_kind,
            "journal": reference(root, before / "attempt.jsonl"),
            "retry_journal": reference(root, after / "attempt.jsonl"),
            "feedback": reference(root, folder / "feedback.json"),
            "criteria": reference(root, folder / "criteria.json"),
            "artifacts": before.relative_to(root).as_posix(),
            "retry_artifacts": after.relative_to(root).as_posix()}


def collect(root, call, *, source_kind):
    """Fixed campaign, sequential, fail closed; never resume or auto-approve."""
    op.require(source_kind in ("synthetic", "live_claimed"), "invalid source kind")
    campaign = op.prepare_decision_campaign()
    root.mkdir(mode=0o700)
    save(root / "campaign.json", campaign)
    entries = []
    active = None
    try:
        for case in campaign["cases"]:
            active = case["id"]
            entries.append(collect_case(root, case, call, source_kind))
            print("Completed candidate pair:", active, flush=True)
        manifest = {"schema": corpus.MANIFEST, "entries": entries}
        save(root / "manifest.json", manifest)
        inventory = corpus.curate(root, manifest)
        save(root / "inventory.json", inventory)
    except Exception as exc:
        save(root / "collection-result.json",
             {"schema": RESULT, "status": "failed", "completed_pairs": len(entries),
              "active_case": active, "failure_type": type(exc).__name__,
              "training_ready": False, **op.FLAGS})
        raise
    result = {"schema": RESULT, "status": "review_required",
              "completed_pairs": len(entries), "campaign_sha256": op.digest(campaign),
              "inventory_sha256": op.digest(inventory), "counts": inventory["counts"],
              "outcomes": inventory["outcomes"], "training_ready": False, **op.FLAGS}
    save(root / "collection-result.json", result)
    return result



PREFLIGHT = "A7_OPERATOR_VPS_PREFLIGHT_V1"


def preflight(root, call, *, source_kind):
    """Two isolated contract probes; never admitted as campaign training rows."""
    op.require(source_kind in ("synthetic", "live_claimed"), "invalid source kind")
    campaign = op.prepare_decision_campaign()
    cases = []
    for family, action in (("circle", "offset"), ("ellipse", "parameters")):
        cases.append(next(c for c in campaign["cases"]
                          if c["plan"]["layers"][0]["family"] == family
                          and action in c["proposed_change"]["replace"]))
    root.mkdir(mode=0o700)
    results = []
    active = None
    try:
        for case in cases:
            active = case["id"]
            entry = collect_case(root, case, call, source_kind)
            folder = root / active
            evaluation = op.strict_json(op._read_bounded(folder / "comparison.json", op.MAX_JSON))
            receipts = [op.strict_json(op._read_bounded(root / entry[k] / "receipt.json", op.MAX_JSON))
                        for k in ("artifacts", "retry_artifacts")]
            versions = [receipt["dataset_version"] for receipt in receipts]
            results.append({"case_id": active, "family": case["plan"]["layers"][0]["family"],
                            "case_sha256": case["case_sha256"],
                            "technical_outcome": evaluation["technical_outcome"],
                            "metric_outcome": evaluation["metric_outcome"],
                            "metrics": evaluation["metrics"],
                            "versions": versions,
                            "comparison_sha256": op.digest(evaluation)})
    except Exception as exc:
        save(root / "preflight-result.json",
             {"schema": PREFLIGHT, "status": "failed", "source_kind": source_kind,
              "completed_pairs": len(results), "active_case": active,
              "failure_type": type(exc).__name__, "checks": results,
              "collection_authorized": False, "training_eligible": False, **op.FLAGS})
        raise
    versions = {v for row in results for v in row["versions"] if isinstance(v, str) and v}
    same_version = len(versions) == 1 and all(
        isinstance(v, str) and v in versions for row in results for v in row["versions"])
    criteria_met = all(row["technical_outcome"] == "both_completed"
                       and row["metric_outcome"] == "improved"
                       and all(m["after_error"] <= 1e-9 for m in row["metrics"])
                       for row in results)
    # Positive metric outcome and stable announced version are necessary,
    # not proof of renderer identity. Synthetic transport cannot qualify.
    passed = same_version and criteria_met and source_kind == "live_claimed"
    result = {"schema": PREFLIGHT, "status": "passed" if passed else "review_required",
              "source_kind": source_kind, "completed_pairs": len(results),
              "campaign_sha256": op.digest(campaign), "checks": results,
              "same_announced_version": same_version, "criteria_met": criteria_met,
              "collection_authorized": False, "training_eligible": False, **op.FLAGS}
    save(root / "preflight-result.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("preflight", "collect", "train"))
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--inventory-sha")
    parser.add_argument("--review-sha")
    args = parser.parse_args()
    try:
        op.require(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", args.run_id), "invalid run id")
        op.require(args.root.is_absolute() and args.root.is_dir()
                   and not args.root.is_symlink(), "existing private root required")
        root = args.root.resolve() / args.run_id
        if args.operation in ("preflight", "collect"):
            op.require(args.inventory_sha is None and args.review_sha is None,
                       "unexpected training arguments")
            client = op.DatasetClient(os.environ.get("A7_OPERATOR_ORIGIN", ""),
                                      os.environ.get("A7_PANEL_TOKEN", ""))
            if args.operation == "preflight":
                result = preflight(root, client, source_kind="live_claimed")
                print(json.dumps(result))
                return 0 if result["status"] == "passed" else 3
            result = collect(root, client, source_kind="live_claimed")
            print(json.dumps(result))
        else:
            op.require(root.is_dir() and not root.is_symlink(), "missing collection")
            op.require(args.inventory_sha and args.review_sha, "pinned review and inventory required")
            manifest = op.strict_json(op._read_bounded(root / "manifest.json", corpus.MAX_MANIFEST))
            review = op.strict_json(op._read_bounded(root / "review.json", corpus.MAX_MANIFEST))
            model, report = trainer.fit(root, manifest, review, args.inventory_sha, args.review_sha)
            out = root / "decision-pilot"
            out.mkdir(mode=0o700)
            save(out / "model.json", model)
            save(out / "report.json", report)
            print(json.dumps({"model_sha256": report["model_sha256"],
                              "validation": report["validation"], "test_evaluated": False}))
        return 0
    except (ValueError, TypeError, KeyError, OSError, IndexError, AttributeError,
            ImportError, OverflowError, RecursionError) as exc:
        parser.exit(2, "Operator campaign blocked (" + type(exc).__name__ + ")\n")


if __name__ == "__main__":
    raise SystemExit(main())
