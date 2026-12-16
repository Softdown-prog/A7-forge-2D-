"""Read-only projections for Painel. No Docker access or training imports."""
from datetime import datetime, timezone
import fcntl
from functools import lru_cache
import hashlib
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re

REV = "36360d7a82ea3e6322cbd0f9a7e89d17ffd2f4c9"
NAME = "advanced-112-" + REV
TOTAL = 16800


def stamp(path):
    return datetime.fromtimestamp(path.stat().st_mtime, timezone.utc).isoformat(timespec="milliseconds")


def locked(base):
    try:
        with (base / ".lock").open("rb") as stream:
            fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        return True
    except FileNotFoundError:
        pass
    return False


def progress(base):
    log = base / "progress.log"
    if not log.exists():
        return []
    with log.open("rb") as stream:
        stream.seek(max(0, os.fstat(stream.fileno()).st_size - 4096))
        lines = stream.read(4096).splitlines()
    done = 0
    for line in lines:
        match = re.fullmatch(rb"Checks: (\d{1,5})/16800, reused: (\d{1,5})", line)
        if match and int(match[2]) <= int(match[1]) <= TOTAL:
            done = int(match[1])
    state = "failed" if lines[-1:] == [b"failed"] else "running" if locked(base) else "interrupted"
    return [job(state, done, stamp(log))]


def job(state, done, updated):
    return dict(id=NAME, request=dict(operation="generate", parameters=dict(name=NAME)),
                status=state, phase="generate" if state == "running" else state,
                done=done, total=TOTAL, updated_at=updated,
                finished_at=None if state == "running" else updated)


def signature(path):
    st = path.stat()
    if not path.is_file() or path.is_symlink():
        raise ValueError("Invalid file")
    return st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


@lru_cache(maxsize=8)
def checksum(path, identity):
    with path.open("rb") as stream:
        value = hashlib.file_digest(stream, "sha256").hexdigest()
    if signature(path) != identity:
        raise ValueError("Changed during verification")
    return value


def ready(base):
    marker = base / "READY.json"
    if signature(marker)[1] > 65536:
        raise ValueError("Invalid marker")
    data = json.loads(marker.read_bytes())
    work = Path(data["directory"])
    if (work.parent != base or work.is_symlink() or not re.fullmatch(r"attempt\.[A-Za-z0-9]+", work.name)
            or (work/"batch").is_symlink() or data["revision"] != REV or data["checks"] != TOTAL):
        raise ValueError("Wrong batch")
    batch = work / "batch"
    for key, name in (("manifest_file", "manifest.json"), ("samples", "samples.jsonl"),
                      ("evidence", "evidence.jsonl")):
        path = batch / name
        if checksum(path, signature(path)) != data[key]:
            raise ValueError("Hash mismatch")
    doc = json.loads((batch/"manifest.json").read_bytes())
    m = doc["payload"]
    raw = json.dumps(m, sort_keys=True, separators=(",", ":"), allow_nan=False).encode() + b"\n"
    splits = ("train", "validation", "test")
    counts = {f"{lang}/{part}/{kind}": 560 for lang in ("python", "typescript")
              for part in splits for kind in ("clean", "syntax", "logic")}
    if not (hashlib.sha256(raw).hexdigest() == doc["sha256"] == data["manifest_payload"]
            and m["schema"] == "A7_CODE_FORGE_BATCH_V1" and m["revision"] == REV
            and m["profile"] == "advanced" and m["variants"] == 112
            and m["training_started"] is False and m["promoted"] is False
            and m["samples_sha256"] == data["samples"] and m["evidence_sha256"] == data["evidence"]
            and data["counts"] == counts and all(m["splits"][k]["count"] == 3360 for k in splits)):
        raise ValueError("Unexpected metadata")
    return dict(id=NAME, status="ready", kind="code", metadata_sha256=data["manifest_file"],
                completed_at=stamp(marker), splits={k: dict(count=3360) for k in splits})


def project(base):
    if base.is_symlink():
        raise ValueError("Unexpected link")
    catalog = dict(datasets=[], runs=[], invalid=[])
    if not (base / "READY.json").exists():
        return progress(base), catalog
    try:
        dataset = ready(base)
    except (ValueError, TypeError, KeyError, OSError, OverflowError):
        catalog["invalid"].append(NAME)
        return [job("failed", 0, stamp(base / "READY.json"))], catalog
    catalog["datasets"].append(dataset)
    return [job("completed", TOTAL, dataset["completed_at"])], catalog


def handler(base, token):
    if not re.fullmatch(r"[!-~]{32,256}", token):
        raise ValueError("Configure a private token")
    expected = ("Bearer " + token).encode()

    class ReadOnly(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            if not hmac.compare_digest(self.headers.get("Authorization", "").encode(), expected):
                return self.send_error(401)
            routes = {"/api/v1/jobs": 0, "/api/v1/catalog": 1}
            if self.path not in routes:
                return self.send_error(404)
            try:
                body = json.dumps(project(base)[routes[self.path]]).encode()
            except (ValueError, OSError):
                return self.send_error(503)
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
    return ReadOnly


if __name__ == "__main__":
    root = Path(os.environ["A7_OPERATOR_ROOT"]).resolve(strict=True)
    api = handler(root / NAME, os.environ["PANEL_ASSET_FORGE_TOKEN"])
    with ThreadingHTTPServer(("127.0.0.1", 8786), api) as server:
        server.serve_forever()
