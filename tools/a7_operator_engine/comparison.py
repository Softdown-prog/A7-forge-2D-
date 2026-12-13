"""Compare audited final check outcomes; never treat missing evidence as success."""

SCHEMA = "A7_OPERATOR_REPAIR_COMPARISON_V1"
FAILURES = {"syntax_failed", "type_check_failed", "compilation_failed"}


def _kind(row):
    if row is None:
        return "not_measured"
    if row["classification"] == "accepted" and row["outcome"] in ("check_passed", "observation_completed"):
        return "passed"
    if row["classification"] in FAILURES and row["outcome"] == "check_failed":
        return "failed"
    return "inconclusive"


def compare(steps, target, before, after):
    """Inputs must be latest, independently audited rows from equivalent plans."""
    if target not in steps or not set(before) <= set(steps) or not set(after) <= set(steps):
        raise ValueError("unknown comparison step")
    if _kind(before.get(target)) != "failed":
        raise ValueError("target failure not observed")
    rows = []
    for name in steps:
        a, b = before.get(name), after.get(name)
        x, y = _kind(a), _kind(b)
        if (x, y) == ("passed", "failed"):
            status = "regression"
        elif (x, y) == ("failed", "passed"):
            status = "resolved"
        elif (x, y) == ("passed", "passed"):
            status = "preserved"
        elif (x, y) == ("failed", "failed"):
            status = "still_failing"
        elif y == "failed":
            status = "unpaired_failure"
        else:
            status = "unpaired_or_inconclusive"
        rows.append({"step": name, "before": x, "after": y, "status": status,
                     "before_receipt_sha256": a["receipt_sha256"] if a else None,
                     "after_receipt_sha256": b["receipt_sha256"] if b else None})
    target_resolved = _kind(after.get(target)) == "passed"
    regressions = [r["step"] for r in rows if r["status"] == "regression"]
    failures = [r["step"] for r in rows if r["after"] == "failed"]
    coverage = all(r["before"] in ("passed", "failed") and r["after"] in ("passed", "failed") for r in rows)
    if regressions:
        status = "regression"
    elif failures:
        status = "candidate_failed"
    elif not target_resolved or not all(r["after"] == "passed" for r in rows):
        status = "inconclusive"
    elif not coverage:
        status = "improved_partial_coverage"
    else:
        status = "improved_checks"
    return {"schema": SCHEMA, "status": status, "target_step": target,
            "target_check_resolved": target_resolved, "full_pair_coverage": coverage,
            "regressions": regressions, "candidate_failed_steps": failures, "steps": rows,
            "correction_verified": False, "project_tests_verified": False,
            "sandbox_verified": False, "training_approved": False,
            "publication_authorized": False}
