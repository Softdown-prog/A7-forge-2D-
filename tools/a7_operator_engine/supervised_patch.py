"""Local supervised edits for trusted small projects. Never patch the checkout."""
import argparse
import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import stat
import subprocess
import sys
import tempfile

from . import proposals, fault_lab

SCHEMA = "A7_SUPERVISED_PATCH_V1"
SKIP = {".git", "__pycache__", ".venv", "node_modules", ".pytest_cache"}
C_RETURN = re.compile(r"(?m)^[ \t]*return[ \t]+(?:[0-9]+|[a-zA-Z_]\w*)[ \t]*(?=\r?$|})")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(data):
    return sha(json.dumps(data, sort_keys=True, separators=(",", ":")).encode())


def snapshot(root):
    files = {}
    total = 0
    require(root.is_dir(), "Missing project")
    for path in sorted(root.iterdir()):
        if path.name in SKIP:
            continue
        mode = path.lstat().st_mode
        if stat.S_ISDIR(mode):
            for key, value in snapshot(path).items():
                files[path.name + "/" + key] = value
                total += len(value[0])
        else:
            require(stat.S_ISREG(mode), "Unsupported link or special file")
            with path.open("rb") as stream:
                raw = stream.read(8388609)
            total += len(raw)
            files[path.name] = (raw, mode & 0o777)
        require(len(files) <= 2000 and total <= 8388608, "Project exceeds pilot budget")
    return files


def manifest(files):
    return fingerprint({name: [sha(data), mode] for name, (data, mode) in files.items()})


def propose(name, raw):
    require(len(raw) <= proposals.MAX_SOURCE, "Source too large")
    text = raw.decode("utf8")
    suffix = Path(name).suffix
    edit = None
    if suffix == ".py":
        try:
            compile(text, name, "exec")
        except SyntaxError as exc:
            edit = proposals._python(text, dict(code="SyntaxError", line=exc.lineno))
    elif suffix in (".ts", ".mts", ".cts"):
        match = proposals.TS_DECL.fullmatch(text)
        if match:
            edit = proposals.numeric_const_edit(text, match.start("literal") + 1)
    elif suffix in (".c", ".cpp", ".cc", ".cxx"):
        matches = list(C_RETURN.finditer(text))
        if len(matches) == 1:
            end = matches[0].end()
            edit = ("simple_return_semicolon", len(text[:end].encode()), ";")
    require(edit is not None, "No unambiguous repair rule")
    rule, offset, insert = edit
    return rule, raw[:offset] + insert.encode() + raw[offset:]


def syntax_check(name):
    suffix = Path(name).suffix
    if suffix == ".py":
        return [sys.executable, "-I", "-c",
                "import sys;compile(open(sys.argv[1],'rb').read(),sys.argv[1],'exec')", name]
    if suffix in (".ts", ".mts", ".cts"):
        script = fault_lab.TS.replace("'fixture.mts'", "process.argv[1]")
        return ["node", "--no-warnings", "--experimental-vm-modules", "-e", script, name]
    return ["gcc" if suffix == ".c" else "g++", "-fsyntax-only", name]


def _prepare(root, name, checks, files):
    require(name in files and all(proposals.PATH.fullmatch(p) for p in name.split("/")),
            "Unknown source")
    require(isinstance(checks, list) and 1 <= len(checks) <= 16 and all(
        isinstance(cmd, list) and cmd and all(isinstance(arg, str) and arg and "\0" not in arg
                                              for arg in cmd) for cmd in checks), "Invalid checks")
    before = files[name][0]
    rule, after = propose(name, before)
    lines = difflib.unified_diff(before.decode().splitlines(True),
                                 after.decode().splitlines(True), "a/"+name, "b/"+name)
    diff = "".join(line if line.endswith("\n") else line + "\n\\ No newline at end of file\n"
                   for line in lines)
    plan = dict(schema=SCHEMA, project=str(root.resolve()), path=name, rule=rule,
                snapshot=manifest(files), before=sha(before), after=sha(after),
                diff=diff, checks=[syntax_check(name), *checks], timeout=20)
    return dict(plan, approval=fingerprint(plan)), files, after


def prepare(root, name, checks):
    return _prepare(root, name, checks, snapshot(root))


def materialize(root, files):
    for name, (raw, mode) in files.items():
        path = root / name
        path.parent.mkdir(exist_ok=True, parents=True)
        path.write_bytes(raw)
        path.chmod(mode)


def run_check(files, command, timeout):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp) / "project"
        materialize(root, files)
        env = dict(PATH=os.environ["PATH"], HOME=tmp, TMPDIR=tmp, LC_ALL="C",
                   PYTHONDONTWRITEBYTECODE="1", OPENBLAS_NUM_THREADS="1")
        with tempfile.TemporaryFile() as log:
            with subprocess.Popen(command, cwd=root, env=env, start_new_session=True,
                                  stdin=subprocess.DEVNULL, stdout=log, stderr=log) as proc:
                try:
                    code = proc.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    os.killpg(proc.pid, signal.SIGKILL)
                    proc.wait()
                    raise
            log.seek(0)
            output = log.read(65536)
        require(code >= 0 and code not in (126, 127), "Abnormal test exit")
        return dict(exit=code, outputPrefixSha256=sha(output))


def apply(root, name, checks, approval, output):
    plan, files, after = prepare(root, name, checks)
    return _evaluate(root, plan, files, {name: after}, approval, output)


def _evaluate(root, plan, files, replacements, approval, output):
    require(plan["approval"] == approval, "Review changed, stale or missing approval")
    require(not output.resolve().is_relative_to(root.resolve()), "Use independent output")
    output.mkdir(mode=0o700, exist_ok=False)
    report = dict(plan=plan, status="aborted", baseline=[], candidate=[], regressions=[])
    original = files.copy()
    try:
        for cmd in plan["checks"]:
            report["baseline"].append(run_check(files, cmd, plan["timeout"]))
        require(any(r["exit"] for r in report["baseline"]), "No reproduced failure")
        for name, after in replacements.items():
            files[name] = (after, original[name][1])
        for index, cmd in enumerate(plan["checks"]):
            result = run_check(files, cmd, plan["timeout"])
            report["candidate"].append(result)
            if result["exit"] and not report["baseline"][index]["exit"]:
                report["regressions"].append(index)
        require(manifest(snapshot(root)) == plan["snapshot"], "Original changed during checks")
        if any(r["exit"] for r in report["candidate"]):
            report["status"] = "rolled_back"
        else:
            with tempfile.TemporaryDirectory(dir=output) as tmp:
                candidate = Path(tmp) / "tree"
                materialize(candidate, files)
                require(manifest(snapshot(candidate)) == manifest(files), "Copy mismatch")
                candidate.rename(output / "candidate")
            report["status"] = "verified_candidate"
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        report["error"] = type(exc).__name__
        if files != original:
            report["status"] = "rolled_back"
    finally:
        if report["status"] != "verified_candidate":
            files.clear()
            files.update(original)
            require(manifest(files) == plan["snapshot"], "Rollback verification failed")
        report["finalSnapshot"] = manifest(files)
        (output / "receipt.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("name")
    parser.add_argument("checks", type=json.loads, help="Trusted JSON array of command arrays")
    parser.add_argument("--approve")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.approve is None:
            report = prepare(args.root, args.name, args.checks)[0]
        else:
            require(args.output is not None, "Output required")
            report = apply(args.root, args.name, args.checks, args.approve, args.output)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2))
    if args.approve is not None and report["status"] != "verified_candidate":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
