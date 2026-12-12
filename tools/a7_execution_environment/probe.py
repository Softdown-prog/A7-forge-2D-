"""Read-only discovery of installed toolbox versions; no project code execution."""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
from pathlib import Path

SCHEMA = "A7_EXECUTION_CAPABILITIES_V1"
PATH = "/usr/local/go/bin:/usr/local/cargo/bin:/usr/local/bin:/usr/bin:/bin"
# name, fixed argument vector, expected version prefix (or None)
CORE = (
    ("python3", ("--version",), "3.13"),
    ("node", ("--version",), "24"),
    ("npm", ("--version",), None),
    ("pnpm", ("--version",), "10"),
    ("yarn", ("--version",), "1.22"),
    ("tsc", ("--version",), "7.0.2"),
    *((name, ("--version",), None) for name in
      ("tsx", "git", "gh", "jq", "rg", "gcc", "g++", "cmake", "psql", "redis-cli")),
)
LANGUAGES = CORE + (("go", ("version",), "1.26"),
                    ("rustc", ("--version",), "1.97"),
                    ("cargo", ("--version",), None),
                    ("java", ("-version",), "21"),
                    ("ruby", ("--version",), None),
                    ("php", ("--version",), None))
BROWSER = LANGUAGES + (("playwright", ("--version",), "1.56.1"),)
FULL = BROWSER + (("ffmpeg", ("-version",), None),
                  *((name, ("--version",), None) for name in
                    ("bun", "soffice", "pandoc", "qpdf", "tesseract")))
PROFILES = {"core": CORE, "languages": LANGUAGES, "browser": BROWSER, "full": FULL}
VERSION = re.compile(r"(?<![0-9])([0-9]+(?:\.[0-9]+){1,3})(?![0-9])")


def cpu_features():
    """Intersection of Linux CPU flags; unknown on unsupported systems."""
    try:
        with Path("/proc/cpuinfo").open(encoding="ascii", errors="replace") as stream:
            raw = stream.read(2_000_001)
    except OSError:
        return {"avx": None, "avx2": None}
    if len(raw) > 2_000_000:
        return {"avx": None, "avx2": None}
    sets = [set(line.partition(":")[2].split()) for line in raw.splitlines()
            if line.partition(":")[0].strip() == "flags"]
    return {flag: all(flag in flags for flags in sets) if sets else None
            for flag in ("avx", "avx2")}


def check_tool(spec):
    name, args, expected = spec
    result = {"tool": name, "expected_prefix": expected, "version": None}
    binary = shutil.which(name, path=PATH)
    if binary is None:
        return {**result, "status": "missing"}
    # Only execute installed, trusted image tools. Never pass a user command,
    # project path, project environment, credentials or raw output to the report.
    env = {"PATH": PATH, "HOME": "/tmp", "LANG": "C", "LC_ALL": "C",
           "RUSTUP_HOME": "/usr/local/rustup", "CARGO_HOME": "/tmp",
           "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null",
           "NPM_CONFIG_USERCONFIG": "/dev/null", "NPM_CONFIG_UPDATE_NOTIFIER": "false"}
    try:
        proc = subprocess.run([binary, *args], cwd="/", env=env,
                              stdin=subprocess.DEVNULL, capture_output=True,
                              text=True, errors="replace", timeout=5, check=False)
    except subprocess.TimeoutExpired:
        return {**result, "status": "timeout"}
    except OSError:
        return {**result, "status": "error"}
    if proc.returncode != 0:
        return {**result, "status": "error"}
    match = VERSION.search(proc.stdout + "\n" + proc.stderr)
    version = match.group(1) if match else None
    result["version"] = version
    if expected is not None and not (version and
            (version == expected or version.startswith(expected + "."))):
        return {**result, "status": "version_mismatch"}
    return {**result, "status": "available"}


def discover(profile):
    if profile not in PROFILES:
        raise ValueError("unknown toolbox profile")
    tools = [check_tool(spec) for spec in PROFILES[profile]]
    match = all(t["status"] == "available" for t in tools)
    return {"schema": SCHEMA, "profile": profile,
            "status": "profile_matches" if match else "profile_mismatch",
            "tools": tools, "architecture": platform.machine(),
            "cpu_flags": cpu_features(), "non_root": os.geteuid() != 0 if hasattr(os, "geteuid") else None,
            "project_execution_verified": False, "sandbox_verified": False,
            "training_verified": False, "remote_execution_verified": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile", choices=tuple(PROFILES), required=True)
    args = parser.parse_args()
    result = discover(args.profile)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0 if result["status"] == "profile_matches" else 2


if __name__ == "__main__":
    raise SystemExit(main())
