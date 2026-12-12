import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import adapters
import supervisor as s
from workspace import Workspace, digest


def response(stdout=b"", code=0, reason="completed"):
    return {"stdout": stdout, "stderr": b"", "code": code, "reason": reason}


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.ws = Workspace(Path(self.tmp.name), "task", digest(b"plan"))
        self.ws.create()
        self.policy = s.Policy("sha256:" + "a" * 64, 512, 1.0, 64, 30, 32)
        self.req = {"schema": adapters.SCHEMA, "operation": "python.syntax", "parameters": {"files": ["main.py"]}}
        self.cid = b"b" * 64

    def test_policy_and_argv(self):
        args = s.create_args(adapters.prepare(self.req), self.policy, Path("/private/work"), "test", 1000, 1000)
        for flag in ("--pull=never", "--network=none", "--read-only", "--cap-drop=ALL", "--log-driver=none", "--security-opt=no-new-privileges:true"):
            self.assertIn(flag, args)
        self.assertIn("type=bind,src=/private/work,dst=/work,readonly,bind-recursive=disabled", args)
        self.assertEqual(args[-1], "./main.py")
        with self.assertRaises(ValueError):
            s.create_args(adapters.prepare(self.req), self.policy, Path("/private/work"), "test", 0, 0)
        with self.assertRaises(ValueError):
            s.Policy("latest", 512, 1, 64, 30, 32).validate()
        with self.assertRaises(ValueError):
            s.Policy(self.policy.image_id, 512, float("nan"), 64, 30, 32).validate()

    def test_capture_real_streams(self):
        result = s.capture([sys.executable, "-c", "import sys;print('ok');print('err',file=sys.stderr)"], {}, 5)
        self.assertEqual(result, {"reason":"completed", "code":0, "stdout":b"ok\n", "stderr":b"err\n"})

    def test_capture_real_timeout_and_limit(self):
        result = s.capture([sys.executable, "-c", "import time;time.sleep(10)"], {}, 0.1)
        self.assertEqual(result["reason"], "timed_out")
        result = s.capture([sys.executable, "-c", "print('x'*10000)"], {}, 5, limit=32)
        self.assertEqual(result["reason"], "capture_limit")
        self.assertEqual(len(result["stdout"]), 32)

    def test_reject_unknown_before_docker(self):
        with patch("supervisor.capture") as cap:
            with self.assertRaises(ValueError):
                s.run(dict(self.req, operation="shell.execute"), self.ws, self.policy)
            cap.assert_not_called()

    def invoke(self, results):
        self.assertGreater(os.geteuid(), 0, "run lifecycle tests as non-root")
        with patch("supervisor.capture", side_effect=results) as cap:
            try:
                return s.run(self.req, self.ws, self.policy)
            finally:
                self.calls = [c.args[0] for c in cap.call_args_list]

    def test_lifecycle_success(self):
        report = self.invoke([response(b"null\n"), response(self.cid+b"\n"), response(), response(b'{"Status":"exited","Running":false,"ExitCode":0,"Error":"","OOMKilled":false}'), response(self.cid+b"\n")])
        self.assertEqual(report["outcome"], "check_passed")
        self.assertTrue(report["supervisor"]["cleanup_confirmed"])
        self.assertFalse(report["sandbox_verified"])
        for item in (report["supervisor"]["intent"], report["receipt"]):
            self.assertTrue(self.ws.read(item["section"], item["name"], item["sha256"]))
        self.assertEqual(self.calls[-1][-3:], ["rm", "--force", self.cid.decode()])

    def test_timeout_and_overflow_cleanup(self):
        for reason, outcome in [("timed_out", "timed_out"), ("capture_limit", "unavailable")]:
            report = self.invoke([response(b"{}"), response(self.cid), response(reason=reason, code=None), response(self.cid)])
            self.assertEqual(report["outcome"], outcome)
            self.assertEqual(report["supervisor"]["reason"], reason)
            self.assertEqual(len(self.calls), 4)

    def test_cleanup_failure_blocks_receipt(self):
        with self.assertRaisesRegex(s.Blocked, "removal not confirmed"):
            self.invoke([response(b"null"), response(self.cid), response(reason="timed_out", code=None), response(code=1)])

    def test_creation_uncertain_does_not_retry_or_remove(self):
        with self.assertRaisesRegex(s.Blocked, "creation uncertain"):
            self.invoke([response(b"null"), response(reason="timed_out", code=None)])
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(len(list((self.ws.root / self.ws.task_id / "evidence").glob("*.intent.json"))), 1)
        self.assertEqual(len(list((self.ws.root / self.ws.task_id / "evidence").glob("*.result.json"))), 0)

    def test_state_mismatch_cleanup(self):
        with self.assertRaisesRegex(s.Blocked, "exit state mismatch"):
            self.invoke([response(b"null"), response(self.cid), response(), response(b'{"Status":"running","Running":true,"ExitCode":0,"Error":""}'), response(self.cid)])
        self.assertEqual(self.calls[-1][-3:], ["rm", "--force", self.cid.decode()])

    def test_image_volume_rejected(self):
        with self.assertRaisesRegex(s.Blocked, "declares volumes"):
            self.invoke([response(b'{"/data":{}}')])
        self.assertEqual(len(self.calls), 1)


if __name__ == "__main__":
    unittest.main()
