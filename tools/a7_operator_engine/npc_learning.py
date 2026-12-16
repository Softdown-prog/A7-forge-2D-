"""CPU-only advisory classifiers. Training data never comes from session logs."""
import json
import re

from ..a7_code_learning.network import Network

# Phase, diagnosis, tool, synthetic training messages, separate probe.
CASES = (
    ("step", "missing_or_unsafe", "inspect_checkout",
     ("Missing handoff", "Invalid handoff directory", "Missing or unsafe handoff",
      "Missing checkout"), "Missing or unsafe input"),
    ("receive", "missing_or_unsafe", "inspect_artifacts",
     ("Missing artifact", "Missing or unsafe manifest", "Missing report",
      "Missing evidence"), "Missing or unsafe artifact"),
    ("stage", "source_changed", "verify_handoff",
     ("Divergent handoff", "Divergent handoff before staging", "Source changed",
      "Divergent recipe"), "Divergent handoff: mira.py"),
    ("receive", "wrong_job", "locate_matching_manifest",
     ("Job mismatch", "Wrong job", "Job mismatch or unsupported manifest",
      "Unrelated job id"), "Job mismatch for supplied kit"),
    ("receive", "integrity_error", "verify_hashes",
     ("Manifest digest mismatch", "Artifact mismatch", "Hash mismatch",
      "Artifact mismatch: report.json"), "Artifact mismatch: aela.png"),
    ("receive", "invalid_evidence", "inspect_artifacts",
     ("Invalid evidence", "Invalid files", "Inconsistent V2 evidence",
      "Invalid sheet"), "Invalid evidence: geometry-preflight.json"),
    ("step", "access_denied", "review_permissions",
     ("Permission denied", "Access denied", "Permission error",
      "Insufficient permissions"), "Permission denied for checkout"),
    ("step", "unknown", "human_review",
     ("Unexpected issue", "Unknown error", "Proposal mismatch",
      "Unsupported action"), "Unknown exception"),
)


def signals(phase, message):
    return {"phase:" + phase} | set(re.findall("[a-z]+", message[:512].lower()))


TRAIN = [(p, s, code, tool) for p, code, tool, texts, _ in CASES for s in texts]
# Both read-only steps can observe the same source errors.
TRAIN += [("step" if p == "stage" else "stage", s, code, tool)
          for p, s, code, tool in TRAIN if p in ("step", "stage")]
TRANSFER = (
    ("step", "Divergent handoff: toren.recipe.json", "source_changed", "verify_handoff"),
    ("receive", "Invalid manifest fields", "invalid_evidence", "inspect_artifacts"),
    ("receive", "Missing output sheet", "missing_or_unsafe", "inspect_artifacts"),
    ("receive", "Access denied by filesystem", "access_denied", "review_permissions"),
    ("stage", "Missing or unsafe file", "missing_or_unsafe", "inspect_checkout"),
    ("receive", "Job mismatch in report", "wrong_job", "locate_matching_manifest"),
    ("receive", "Manifest digest differs", "integrity_error", "verify_hashes"),
    ("step", "unrecognized runtime failure", "unknown", "human_review"),
)
VOCAB = sorted(set.union(*(signals(p, s) for p, s, *_ in TRAIN)))


def vector(phase, message):
    terms = signals(phase, message)
    return [float(word in terms) for word in VOCAB]


def fit(seed=17):
    models = []
    for index in (2, 3):
        labels = sorted({r[index] for r in TRAIN})
        net = Network(dict(device="cpu", seed=seed, width=len(VOCAB), hidden=16,
                           momentum=0.8, lr=0.12), labels)
        batch = [(vector(*r[:2]), r[index]) for r in TRAIN]
        for _ in range(200):
            net.update(batch)
        models.append(net)
    return models


def infer(models, phase, message):
    x = vector(phase, message)
    result = {}
    for name, model in zip(("code", "tool"), models):
        _, probs = model.forward(model.xp.asarray([x]))
        best = int(probs[0].argmax())
        score = float(probs[0, best])
        result[name] = model.labels[best] if sum(x) > 1 and score >= .75 else None
    return result


def advise(state):
    rule = state["diagnosis"]
    candidate = infer(fit(), rule["phase"], state["failure"])
    agree = all(rule[key] == value for key, value in candidate.items())
    return dict(rule=rule, neural=candidate, consensus=agree,
                recommended=rule["tool"] if agree else "human_review", automaticRetry=False)


def evaluate():
    rows = []
    for seed in (17, 31, 53):
        models = fit(seed)
        probes = [(p, msg, c, t) for p, c, t, _, msg in CASES]
        for phase, message, code, tool in probes + list(TRANSFER):
            result = infer(models, phase, message)
            rows.append(dict(seed=seed, transfer=(phase, message, code, tool) in TRANSFER, message=message, codeOK=result["code"] == code,
                             toolOK=result["tool"] == tool, prediction=result,
                             seen=any(vector(phase, message) == vector(*r[:2]) for r in TRAIN)))
    return rows


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
