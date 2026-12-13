"""Regression for fixture identity; run only constant synthetic source files."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from tools.a7_operator_engine.tests.fixture import DockerFixture, IMAGE, CID


def create(root, task_id, label=None):
    work = root / task_id / "work"
    return ["docker", "--config", "unused", "--host", "unused", "create",
            "--label", "com.softdown.a7.task=" + (task_id if label is None else label),
            "--mount", f"type=bind,src={work},dst=/work,readonly,bind-recursive=disabled",
            "--entrypoint", "/usr/local/bin/python3", IMAGE, "-I", "-B", "-c",
            "from pathlib import Path;compile(Path('main.py').read_bytes(),'main.py','exec')"]


class FixtureBindingTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        for name, raw in (("pilot", b"def f()\n    pass\n"),
                          ("candidate", b"def f():\n    pass\n")):
            path = self.root / name / "work"
            path.mkdir(parents=True)
            (path / "main.py").write_bytes(raw)

    def test_distinct_workspaces_use_real_compiler(self):
        for name, valid in (("pilot", False), ("candidate", True)):
            with self.subTest(task=name):
                fixture = DockerFixture(self.root, task_id=name)
                self.assertEqual(fixture(create(self.root, name), {}, 10)["stdout"], CID)
                result = fixture(["docker", "--config", "unused", "--host", "unused",
                                  "start", "--attach", CID.decode()], {}, 10)
                self.assertEqual(result["code"] == 0, valid)
                self.assertEqual(fixture.calls, ["python3"])
        self.assertEqual((self.root / "pilot/work/main.py").read_bytes(), b"def f()\n    pass\n")

    def test_wrong_mount_or_label_refused_before_dispatch(self):
        fixture = DockerFixture(self.root, task_id="candidate")
        for argv in (create(self.root, "pilot", label="candidate"),
                     create(self.root, "candidate", label="pilot"),
                     create(self.root, "pilot")):
            with self.assertRaisesRegex(AssertionError, "task or mount mismatch"):
                fixture(argv, {}, 10)
        self.assertEqual(fixture.calls, [])
