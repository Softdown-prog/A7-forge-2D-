import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest

import adapters as a


def request(op, files=None):
    return {"schema": a.SCHEMA, "operation": op, "parameters": {} if files is None else {"files": files}}


class AdapterTests(unittest.TestCase):
    def test_commands(self):
        for op, file in [("python.syntax", "src/main.py"), ("typescript.check", "main.ts"), ("javascript.syntax", "main.mjs"), ("cpp.syntax", "main.cpp")]:
            cmd = a.prepare(request(op, [file]))
            self.assertEqual(cmd["argv"][-1], "./" + file)
            self.assertEqual(cmd["cwd"], "/work")
            self.assertTrue(cmd["sandbox_required"])
            self.assertFalse(cmd["external_write_authorized"])
            self.assertNotIn("GITHUB_TOKEN", cmd["env"])
        self.assertIn("--noEmit", a.prepare(request("typescript.check", ["x.ts"]))["argv"])

    def test_invalid_before_runner(self):
        bad = [request("shell.execute"), request("git.commit"), request("git.head", ["x.py"]), request("python.syntax", []), request("python.syntax", ["x.ts"]), request("python.syntax", ["x.py", "x.py"])]
        bad += [request("python.syntax", [path]) for path in ("../x.py", "-x.py", "/x.py", "x/../y.py", "@x.py", "x\\y.py", "x\n.py", "a//b.py")]
        bad.append({**request("git.head"), "command": "anything"})
        for item in bad:
            with self.subTest(item=item), self.assertRaises(ValueError):
                a.execute(item, lambda cmd: self.fail("runner called"))

    def test_receipts(self):
        def runner(cmd):
            return {"status": "completed", "exit_code": 0, "stdout": b"private log", "stderr": b""}
        result = a.execute(request("python.syntax", ["x.py"]), runner)
        self.assertEqual(result["outcome"], "check_passed")
        self.assertEqual(result["captures"]["stdout"]["sha256"], a.digest(b"private log"))
        self.assertNotIn("private log", str(result))
        self.assertFalse(result["sandbox_verified"])
        for status, code, expected in [("completed", 1, "check_failed"), ("timed_out", None, "timed_out"), ("unavailable", None, "unavailable")]:
            self.assertEqual(a.execute(request("git.head"), lambda _: {"status": status, "exit_code": code, "stdout": b"", "stderr": b""})["outcome"], expected)

    def test_malformed_results(self):
        for result in ({}, {"status": "completed", "exit_code": True, "stdout": b"", "stderr": b""}, {"status": "completed", "exit_code": 0, "stdout": b"x" * (a.MAX_CAPTURE + 1), "stderr": b""}, {"status": "completed", "exit_code": 0, "stdout": b"not a sha", "stderr": b""}):
            with self.assertRaises(ValueError):
                a.execute(request("git.head"), lambda _: result)

    # Trusted local fixtures only; not the production runner or Docker test.
    def fixture(self, op, files, sources):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            for name, source in sources.items():
                (root / name).write_text(source)
            def run(cmd):
                exe = shutil.which(Path(cmd["argv"][0]).name)
                if not exe:
                    self.skipTest("tool not installed")
                env = dict(cmd["env"], PATH=os.environ["PATH"], HOME=tmp)
                proc = subprocess.run([exe, *cmd["argv"][1:]], cwd=root, env=env, capture_output=True, timeout=30)
                return {"status": "completed", "exit_code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
            result = a.execute(request(op, files), run)
            self.assertFalse((root / "executed").exists())
            self.assertEqual(set(p.name for p in root.iterdir()), set(sources))
            return result

    def test_python_valid_invalid_no_execution(self):
        self.assertEqual(self.fixture("python.syntax", ["x.py"], {"x.py": "open('executed','w').close()\n"})["outcome"], "check_passed")
        self.assertEqual(self.fixture("python.syntax", ["x.py"], {"x.py": "def broken(:\n"})["outcome"], "check_failed")

    def test_typescript_valid_invalid(self):
        self.assertEqual(self.fixture("typescript.check", ["x.ts"], {"x.ts": "const x: number = 3;\n"})["outcome"], "check_passed")
        self.assertEqual(self.fixture("typescript.check", ["x.ts"], {"x.ts": "const x: number = 'bad';\n"})["outcome"], "check_failed")

    def test_javascript_valid_invalid(self):
        self.assertEqual(self.fixture("javascript.syntax", ["x.mjs"], {"x.mjs": "throw new Error('must not execute');\n"})["outcome"], "check_passed")
        self.assertEqual(self.fixture("javascript.syntax", ["x.mjs"], {"x.mjs": "const = ;\n"})["outcome"], "check_failed")

    def test_cpp_valid_invalid(self):
        self.assertEqual(self.fixture("cpp.syntax", ["x.cpp"], {"x.cpp": "int main(){return 0;}\n"})["outcome"], "check_passed")
        self.assertEqual(self.fixture("cpp.syntax", ["x.cpp"], {"x.cpp": "int main( {\n"})["outcome"], "check_failed")

    def test_git_revision(self):
        with TemporaryDirectory() as tmp:
            subprocess.run(["git", "init", "-q", tmp], check=True)
            subprocess.run(["git", "-C", tmp, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-qm", "fixture"], check=True)
            def run(cmd):
                proc = subprocess.run(cmd["argv"], cwd=tmp, env=cmd["env"], capture_output=True, timeout=5)
                return {"status": "completed", "exit_code": proc.returncode, "stdout": proc.stdout, "stderr": proc.stderr}
            result = a.execute(request("git.head"), run)
            self.assertEqual(result["outcome"], "observation_completed")
            self.assertEqual(result["git_head"], subprocess.check_output(["git", "-C", tmp, "rev-parse", "HEAD"]).decode().strip())


if __name__ == "__main__":
    unittest.main()
