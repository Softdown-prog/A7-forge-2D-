"""Typed command adapters. The injected supervisor owns process isolation."""
import hashlib
import json
import re

SCHEMA = "A7_EXECUTION_TOOL_REQUEST_V1"
REPORT = "A7_EXECUTION_TOOL_RESULT_V1"
PATH = "/usr/local/go/bin:/usr/local/cargo/bin:/usr/local/bin:/usr/bin:/bin"
COMPONENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}\Z")
MAX_CAPTURE = 1024 * 1024  # receipt interface, not a process memory/time limit
PY_CHECK = ("import sys; from pathlib import Path; "
            "[compile(Path(p).read_bytes(),p,'exec') for p in sys.argv[1:]]")
SPECS = {
    "python.syntax": ("/usr/local/bin/python3", ("-I", "-B", "-c", PY_CHECK), (".py",), 128),
    "typescript.check": ("/usr/local/bin/tsc", ("--noEmit", "--strict", "--pretty", "false", "--target", "ES2022", "--module", "ESNext", "--moduleResolution", "bundler"), (".ts", ".tsx", ".mts", ".cts"), 128),
    "javascript.syntax": ("/usr/local/bin/node", ("--check",), (".js", ".mjs", ".cjs"), 1),
    "cpp.syntax": ("/usr/bin/g++", ("-std=c++17", "-fsyntax-only"), (".cpp", ".cc", ".cxx"), 128),
    "git.head": ("/usr/bin/git", ("--no-optional-locks", "rev-parse", "--verify", "HEAD"), (), 0),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def fingerprint(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def prepare(request):
    """No I/O; only build argv for an allowlisted operation in /work."""
    require(isinstance(request, dict) and set(request) == {"schema", "operation", "parameters"}, "invalid request fields")
    require(request["schema"] == SCHEMA, "invalid request schema")
    op = request["operation"]
    require(isinstance(op, str) and op in SPECS, "unknown operation")
    exe, flags, extensions, count = SPECS[op]
    params = request["parameters"]
    require(isinstance(params, dict) and set(params) == ({"files"} if count else set()), "invalid parameters")
    files = params.get("files", [])
    require(isinstance(files, list) and (1 <= len(files) <= count if count else not files), "invalid file count")
    for path in files:
        require(isinstance(path, str) and len(path) <= 1024 and all(COMPONENT.fullmatch(p) for p in path.split("/")) and path.endswith(extensions), "invalid source path")
    require(len(set(files)) == len(files), "duplicate source path")
    return {"argv": [exe, *flags, *("./" + p for p in files)], "cwd": "/work", "env": {
        "PATH": PATH, "HOME": "/tmp", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
        "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
        "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
        "NPM_CONFIG_USERCONFIG": "/dev/null", "NPM_CONFIG_UPDATE_NOTIFIER": "false",
    }, "network_required": False, "sandbox_required": True, "external_write_authorized": False}


def execute(request, runner):
    """Runner is trusted infrastructure, not a parameter of an untrusted plan.

    It must enforce isolation, resource policy, output bounds and process cleanup.
    This function never launches a host process and does not verify the sandbox.
    """
    command = prepare(request)
    request_sha = fingerprint(request)
    command_sha = fingerprint(command)
    result = runner(command)
    require(isinstance(result, dict) and set(result) == {"status", "exit_code", "stdout", "stderr"}, "invalid runner result")
    status, code = result["status"], result["exit_code"]
    require(status in ("completed", "timed_out", "unavailable"), "invalid runner status")
    require((type(code) is int if status == "completed" else code is None), "invalid exit code")
    captures = {}
    for key in ("stdout", "stderr"):
        raw = result[key]
        require(isinstance(raw, bytes) and len(raw) <= MAX_CAPTURE, "invalid capture")
        captures[key] = {"sha256": digest(raw), "bytes": len(raw)}
    op = request["operation"]
    passed = status == "completed" and code == 0
    head = None
    if op == "git.head" and passed:
        raw = result["stdout"].strip()
        require(re.fullmatch(rb"[a-f0-9]{40}|[a-f0-9]{64}", raw), "invalid git revision")
        head = raw.decode("ascii")
    outcome = ("observation_completed" if op == "git.head" else "check_passed") if passed else ("check_failed" if status == "completed" else status)
    return {"schema": REPORT, "operation": op, "request_sha256": request_sha,
            "command_sha256": command_sha, "outcome": outcome, "exit_code": code,
            "captures": captures, "git_head": head, "sandbox_verified": False,
            "project_tests_verified": False, "training_verified": False,
            "external_write_authorized": False}
