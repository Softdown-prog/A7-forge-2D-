import subprocess
import unittest
from unittest.mock import patch

import probe


class ProbeTests(unittest.TestCase):
    @patch("probe.shutil.which", return_value="/usr/bin/node")
    @patch("probe.subprocess.run")
    def test_version_and_fixed_invocation(self, run, which):
        run.return_value = subprocess.CompletedProcess([], 0, "v24.1.2\n", "secret output")
        result = probe.check_tool(("node", ("--version",), "24"))
        self.assertEqual(result["status"], "available")
        self.assertEqual(result["version"], "24.1.2")
        self.assertNotIn("secret", str(result))
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["/usr/bin/node", "--version"])
        self.assertEqual(kwargs["cwd"], "/")
        self.assertEqual(kwargs["timeout"], 5)
        self.assertNotIn("GITHUB_TOKEN", kwargs["env"])
        run.return_value.stdout = "v240.1.2"
        self.assertEqual(probe.check_tool(("node", ("--version",), "24"))["status"],
                         "version_mismatch")

    @patch("probe.shutil.which", return_value=None)
    @patch("probe.subprocess.run")
    def test_missing_does_not_execute(self, run, which):
        self.assertEqual(probe.check_tool(probe.CORE[0])["status"], "missing")
        run.assert_not_called()

    @patch("probe.shutil.which", return_value="/usr/bin/python3")
    @patch("probe.subprocess.run", side_effect=subprocess.TimeoutExpired("python3", 5))
    def test_timeout(self, run, which):
        self.assertEqual(probe.check_tool(probe.CORE[0])["status"], "timeout")

    @patch("probe.check_tool")
    def test_profile_report_and_unknown_profile(self, check):
        with self.assertRaises(ValueError):
            probe.discover("shell")
        check.assert_not_called()
        check.side_effect = lambda spec: {"tool": spec[0], "status": "available"}
        report = probe.discover("core")
        self.assertEqual(report["status"], "profile_matches")
        self.assertFalse(report["sandbox_verified"])
        self.assertFalse(report["training_verified"])
        self.assertNotIn("playwright", [t["tool"] for t in report["tools"]])
        check.side_effect = lambda spec: {"tool": spec[0], "status": "missing"}
        self.assertEqual(probe.discover("browser")["status"], "profile_mismatch")

    def test_profiles_are_cumulative(self):
        for a, b in zip(probe.PROFILES.values(), list(probe.PROFILES.values())[1:]):
            self.assertEqual(a, b[:len(a)])
        for specs in probe.PROFILES.values():
            self.assertEqual(len(specs), len({s[0] for s in specs}))


if __name__ == "__main__":
    unittest.main()
