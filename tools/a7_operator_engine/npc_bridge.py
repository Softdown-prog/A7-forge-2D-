"""Supervised CH V2 outbox and evidence checks. No external dispatch."""
from hashlib import sha256
import json
from pathlib import Path

from . import npc_operator as op


def diagnose(error, phase):
    message = str(error)
    if isinstance(error, PermissionError):
        code, tool = "access_denied", "review_permissions"
    elif isinstance(error, FileNotFoundError) or message.startswith(("Missing", "Invalid handoff")):
        code, tool = "missing_or_unsafe", "inspect_checkout" if phase != "receive" else "inspect_artifacts"
    elif message.startswith("Divergent handoff"):
        code, tool = "source_changed", "verify_handoff"
    elif message.startswith("Job mismatch"):
        code, tool = "wrong_job", "locate_matching_manifest"
    elif message.startswith(("Manifest digest", "Artifact mismatch")):
        code, tool = "integrity_error", "verify_hashes"
    elif phase == "receive":
        code, tool = "invalid_evidence", "inspect_artifacts"
    else:
        code, tool = "unknown", "human_review"
    return dict(phase=phase, code=code, tool=tool, automaticRetry=False)


def recommend(state):
    if state.get("diagnosis"):
        return state["diagnosis"]
    if state["status"] == "blocked":
        return diagnose(ValueError(state["failure"]), "step")
    if state["pending"]:
        action = state["pending"][0]["action"]
        return dict(tool={"inspect": "inspect_handoff", "prepare": "prepare_request"}[action])
    jobs = state.get("outbox", {})
    for row in state["done"]:
        if row["action"] == "prepare" and row["asset"] not in jobs:
            return dict(tool="stage", asset=row["asset"])
    for asset, job in jobs.items():
        if "review" not in job:
            return dict(tool="receive", asset=asset, jobId=job["request"]["jobId"])
    flagged = {asset: job["review"]["flags"] for asset, job in jobs.items()
               if job["review"]["flags"]}
    if flagged:
        return dict(tool="review_flagged_views", flags=flagged)
    return dict(tool="human_review")


def stage(state, asset):
    prepared = next((r for r in state["done"] if r["action"] == "prepare"
                     and r["asset"] == asset), None)
    if not prepared or asset in state.get("outbox", {}):
        raise ValueError("Expected one unstaged preparation")
    fresh = op.plan(op.train(), "preparar pedido", asset, state["root"])
    if fresh != prepared["receipt"]:
        raise ValueError("Divergent handoff before staging")
    job = asset + ".a7." + state["sessionId"]
    request = dict(fresh["candidate"], jobId=job)
    state.setdefault("outbox", {})[asset] = dict(request=request, pins=fresh["sha256"],
                                               filename=job + ".job.json")


def receive(job, folder, pin):
    request = job["request"]
    asset = request["assetId"]
    if "review" in job:
        raise ValueError("Already reviewed")
    path = Path(folder) / "artifact-manifest.json"
    if path.is_symlink() or not path.is_file():
        raise ValueError("Missing or unsafe manifest")
    with path.open("rb") as stream:
        raw = stream.read(262145)
    if len(raw) > 262144 or sha256(raw).hexdigest() != pin:
        raise ValueError("Manifest digest mismatch")
    manifest = json.loads(raw)
    expected = dict(contract="CH_TERRANIA_ARTIFACT_V2", layoutVersion=2,
                    promotion="candidate-not-approved", assetId=asset,
                    kitCommit=request["kitCommit"], jobId=request["jobId"])
    if not isinstance(manifest, dict) or any(manifest.get(k) != v for k, v in expected.items()):
        raise ValueError("Job mismatch or unsupported manifest")
    files = manifest["files"]
    if not isinstance(files, list) or not all(isinstance(item, dict) for item in files):
        raise ValueError("Invalid files")
    index = {item["path"]: item for item in files}
    if len(index) != len(files):
        raise ValueError("Duplicate manifest entry")
    for name in ("report.json", "geometry-preflight.json", "visual-audit.json", asset + ".png"):
        item = index[name]
        source = path.parent / name
        if source.is_symlink() or not source.is_file():
            raise ValueError("Missing or unsafe artifact")
        with source.open("rb") as stream:
            data = stream.read(350001)
        if (len(data) > 350000 or item["bytes"] != len(data)
                or item["sha256"] != sha256(data).hexdigest()):
            raise ValueError("Artifact mismatch: " + name)
    review = op.review(folder, asset, index["report.json"]["sha256"])
    job["review"] = dict(review, manifestSha256=pin, reportSha256=index["report.json"]["sha256"])
