import fcntl
from hashlib import sha256
from http.client import HTTPConnection
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Thread
import unittest

from . import panel


def fixture(base):
    work = base / "attempt.fixture"
    batch = work / "batch"
    batch.mkdir(parents=True)
    metadata = dict(schema="A7_CODE_FORGE_BATCH_V1", revision=panel.REV, profile="advanced",
                    variants=112, training_started=False, promoted=False,
                    splits={s: {"count": 3360} for s in ("train", "validation", "test")})
    ready = dict(directory=str(work), revision=panel.REV, checks=16800,
                 counts={f"{lang}/{s}/{k}": 560 for lang in ("python", "typescript")
                         for s in metadata["splits"] for k in ("clean", "syntax", "logic")})
    for name in ("samples", "evidence"):
        raw = b"test fixture only " + name.encode()
        (batch / (name+".jsonl")).write_bytes(raw)
        ready[name] = metadata[name+"_sha256"] = sha256(raw).hexdigest()
    canonical = json.dumps(metadata, sort_keys=True, separators=(",", ":")) + "\n"
    ready["manifest_payload"] = sha256(canonical.encode()).hexdigest()
    raw = json.dumps(dict(payload=metadata, sha256=ready["manifest_payload"])).encode()
    (batch / "manifest.json").write_bytes(raw)
    ready["manifest_file"] = sha256(raw).hexdigest()
    (base / "READY.json").write_text(json.dumps(ready))
    return batch


class PanelTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)

    def test_states(self):
        self.assertEqual(panel.project(self.base)[0], [])
        log = self.base / "progress.log"
        with (self.base / ".lock").open("wb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            log.write_text("Checks: 500/16800, reused: 10\nsecret\n")
            jobs, catalog = panel.project(self.base)
            self.assertEqual(jobs[0]["done"], 500)
            self.assertEqual(jobs[0]["status"], "running")
            self.assertNotIn("secret", str(jobs))
            self.assertFalse(catalog["datasets"])
        self.assertEqual(panel.project(self.base)[0][0]["status"], "interrupted")
        log.write_text("failed\n")
        self.assertEqual(panel.project(self.base)[0][0]["status"], "failed")

    def test_recheck_after_change(self):
        batch = fixture(self.base)
        jobs, catalog = panel.project(self.base)
        self.assertEqual(jobs[0]["status"], "completed")
        self.assertEqual(catalog["datasets"][0]["splits"]["test"]["count"], 3360)
        self.assertNotIn(str(self.base), str(catalog))
        (batch / "samples.jsonl").write_bytes(b"modified")
        jobs, catalog = panel.project(self.base)
        self.assertEqual(jobs[0]["status"], "failed")
        self.assertFalse(catalog["datasets"])
        self.assertEqual(catalog["invalid"], [panel.NAME])

    def test_invalid_marker(self):
        (self.base / "READY.json").write_text("{}")
        self.assertFalse(panel.project(self.base)[1]["datasets"])

    def test_read_only_http(self):
        token = "x"*32
        with panel.ThreadingHTTPServer(("127.0.0.1", 0), panel.handler(self.base, token)) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                for method, path, auth, expected in (
                        ("GET", "jobs", "", 401), ("GET", "jobs", token, 200),
                        ("GET", "catalog", token, 200), ("POST", "jobs", token, 501),
                        ("GET", "READY.json", token, 404)):
                    conn = HTTPConnection(*server.server_address, timeout=3)
                    conn.request(method, "/api/v1/"+path, headers={"Authorization":"Bearer "+auth})
                    response = conn.getresponse()
                    self.assertEqual(response.status, expected)
                    response.read()
                    conn.close()
            finally:
                server.shutdown()
                worker.join()

    def test_preflight_private(self):
        from unittest.mock import patch
        from . import preflight
        approval = self.base / "approval.json"
        approval.write_text(json.dumps(dict(reviewer="lab", license="fixture", license_evidence="private-value")))
        env = dict(A7_OPERATOR_ROOT=str(self.base), APPROVAL_JSON=str(approval), IMAGE_ID="sha256:"+"a"*64)
        with patch.dict(preflight.os.environ, env), patch.object(preflight, "command", return_value=True):
            result = preflight.inspect()
            self.assertTrue(result["checks"]["review_format"])
            self.assertEqual(result["state"], "not_started")
            self.assertNotIn("private-value", str(result))
            self.assertNotIn(str(self.base), str(result))
            approval.write_text("{}")
            self.assertIn("review_format", preflight.inspect()["missing"])
