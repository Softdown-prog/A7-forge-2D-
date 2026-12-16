"""Opt-in, single-use Docker checks on private copies. No project shell or writable bind."""
from dataclasses import dataclass
import os
from pathlib import Path
import re
import tempfile
import time
import uuid

from ..a7_execution_environment import adapters, supervisor
from ..a7_execution_environment.workspace import canonical, digest, require
from .languages import PROFILES, diagnostic
from .dataset_pascal import with_oracle
from .project_checks import project_command
from .web_checks import WEB_CHECK
from .framework_checks import ANGULAR_CHECK

# Dedicated tool images must be reviewed independently. No automatic grants.
COMMANDS = {
    "swift": ("/usr/bin/swiftc", "-swift-version", "5", "-module-cache-path", "/tmp/a7_swift_cache", "-typecheck"),
    "assembly": ("/usr/bin/as", "--64", "--fatal-warnings", "-o", "/tmp/a7_sample.o"),
    "lua": ("/usr/bin/luac5.4", "-p"),
    "bash": ("/bin/bash", "--noprofile", "--norc", "-n"),
    "pascal": ("/usr/bin/fpc", "-FE/tmp", "-FU/tmp", "-o/tmp/a7_pascal"),
    "c": ("/usr/bin/gcc", "-std=c17", "-fsyntax-only"),
    "rust": ("/usr/bin/rustc", "--crate-type=lib", "--emit=metadata", "-o", "/tmp/item.rmeta"),
    "go": ("/usr/local/go/bin/go", "tool", "compile", "-o", "/tmp/item.o"),
    "java": ("/usr/bin/javac", "-proc:none", "-d", "/tmp"),
    "csharp": ("/usr/bin/mcs", "-target:library", "-out:/tmp/item.dll"),
    "php": ("/usr/bin/php", "-n", "-l"),
    "ruby": ("/usr/bin/ruby", "--disable-gems", "-c"),
    "sql": ("/usr/local/bin/python3", "-I", "-B", "-c",
            "import sqlite3,sys,pathlib; sqlite3.connect(':memory:').execute('EXPLAIN '+pathlib.Path(sys.argv[1]).read_text())"),
}
TS_RUN = """const ts=require('/usr/local/typescript/lib/typescript.js');
const text=require('fs').readFileSync(process.argv[1],'utf8');
const js=ts.transpileModule(text,{compilerOptions:{target:ts.ScriptTarget.ES2022}}).outputText;
new Function(js)();"""


# Only the generated Go main prints these markers. Preserve build and
# runtime failures separately from an observed mismatch.
BEHAVIOR = {
    "swift": '/usr/bin/swiftc -swift-version 5 -module-cache-path /tmp/a7_swift_cache "$1" -o /tmp/a7_swift || exit 1; exec /tmp/a7_swift',
    "assembly": '/usr/bin/as --64 --fatal-warnings -o /tmp/a7_sample.o "$1" || exit 1; '
                '/usr/bin/ld -m elf_x86_64 -z noexecstack -o /tmp/a7_asm /tmp/a7_sample.o || exit 1; exec /tmp/a7_asm',
    "pascal": '/usr/bin/fpc -FE/tmp -FU/tmp -o/tmp/a7_pascal "$1" || exit 1; exec /tmp/a7_pascal',
    "csharp": '/usr/bin/mcs -out:/tmp/check.exe "$1" && exec /usr/bin/mono /tmp/check.exe',
    "php": 'exec /usr/bin/php -n "$1"',
    "ruby": 'exec /usr/bin/ruby --disable-gems "$1"',
    "rust": '/usr/bin/rustc --crate-name sample "$1" -o /tmp/a7_check && exec /tmp/a7_check',
    "java": '/usr/bin/javac -proc:none -d /tmp "$1" && exec /usr/bin/java -cp /tmp Oracle',
    "go": ('GOTOOLCHAIN=local GOPROXY=off CGO_ENABLED=0 /usr/local/go/bin/go build '
           '-p 1 -o /tmp/a7_check "$1" || exit 1; '
           'result=$(/tmp/a7_check 2>&1) || exit 1; '
           'case "$result" in ok) exit 0;; mismatch) exit 42;; *) exit 1;; esac'),
}


# The final line is JSON supplied by the validator, never executable SQL.
SQL_CHECK = """import json, pathlib, sqlite3, sys
query, expected = pathlib.Path(sys.argv[1]).read_text().rsplit(chr(10), 1)
db = sqlite3.connect(':memory:')
db.execute('PRAGMA query_only=ON')
rows = [list(row) for row in db.execute(query)]
sys.exit(0 if rows == json.loads(expected) else 42)
"""


def command(language, files, behavior=False, project=False, *, framework=None):
    ext, tool, *_ = PROFILES[language]
    require(files and all(p.endswith("."+ext) and all(adapters.COMPONENT.fullmatch(x)
            for x in p.split("/")) for p in files), "invalid compiler input")
    if framework is not None:
        require(framework == "angular" and language == "typescript" and not project
                and list(files) == ["sample.ts"], "unsupported framework validation")
        return ["/usr/local/bin/node", "-e", ANGULAR_CHECK,
                "behavior" if behavior else "compile", "./sample.ts"]
    if language in ("swift", "assembly"):
        require(not project and len(files) == 1, "single native source required")
    if language in ("html", "css"):
        require(not project and len(files) == 1, "single web source required")
        return ["/usr/local/bin/python3", "-I", "-B", "-c", WEB_CHECK, language,
                "behavior" if behavior else "syntax", "./"+files[0]]
    if behavior:
        if language == "lua":
            require(len(files) == 1, "single Lua source required")
            return ["/usr/bin/lua5.4", "-E", "./"+files[0]]
        if language == "bash":
            require(len(files) == 1, "single Bash source required")
            return ["/bin/bash", "--noprofile", "--norc", "./"+files[0]]
        if language == "powershell":
            require(len(files) == 1, "single PowerShell source required")
            return ["/usr/bin/pwsh", "-NoLogo", "-NoProfile", "-NonInteractive", "-File", "./"+files[0]]
        if language == "sql":
            require(len(files) == 1, "single SQL source required")
            return ["/usr/local/bin/python3", "-I", "-B", "-c", SQL_CHECK, "./"+files[0]]
        require(language in ("python", "typescript", "javascript", "c", "cpp", *BEHAVIOR) and len(files) == 1, "unsupported behavior")
        if language in BEHAVIOR:
            return ["/bin/sh", "-c", BEHAVIOR[language], "a7-validate", "./"+files[0]]
        if language == "cpp":
            return ["/bin/sh", "-c",
                    '/usr/bin/g++ -std=c++17 -O0 -Wall -Wextra -Werror "$1" -o /tmp/a7_check '
                    '&& exec /tmp/a7_check', "a7-cpp-validate", "./"+files[0]]
        if language == "c":
            # Built-in synthetic C17 only; compile and execute in the same sandbox.
            # Executable is in container tmpfs. Never compile or execute on the host.
            source = "./"+files[0]
            return ["/bin/sh", "-c",
                    '/usr/bin/gcc -std=c17 -O0 -Wall -Wextra -Werror "$1" -o /tmp/a7_check && exec /tmp/a7_check',
                    "a7-c-validate", source]
        return (["/usr/local/bin/python3", "-I", "-B", "./"+files[0]] if language == "python"
                else ["/usr/local/bin/node", "./"+files[0]] if language == "javascript"
                else ["/usr/local/bin/node", "-e", TS_RUN, "./"+files[0]])
    if project:
        require(language == "typescript", "unsupported config")
        return ["/usr/local/bin/tsc", "--project", "./tsconfig.json", "--noEmit", "--pretty", "false"]
    if language == "powershell":
        require(len(files) == 1, "single PowerShell source required")
        # ParseFile diagnoses syntax without executing the supplied source.
        source = "./"+files[0]
        script = ("$t=$null; $e=$null; "
                  "[System.Management.Automation.Language.Parser]::ParseFile('"+source+"',[ref]$t,[ref]$e) | Out-Null; "
                  "if ($e.Count -gt 0) { [Console]::Error.WriteLine('A7ParserError: ' + $e[0].Message); exit 1 }; exit 0")
        return ["/usr/bin/pwsh", "-NoLogo", "-NoProfile", "-NonInteractive", "-Command", script]
    if tool in adapters.SPECS:
        return adapters.prepare(dict(schema=adapters.SCHEMA, operation=tool,
                                     parameters={"files":files}))["argv"]
    require(len(files) == 1, "single source required")
    return [*COMMANDS[language], "./"+files[0]]


@dataclass(frozen=True)
class Validator:
    """Construct in trusted code only. Never deserialize authority from a sample."""
    policy: supervisor.Policy
    allowed: frozenset
    docker: str = supervisor.DOCKER

    def check(self, language, sources, *, test=None, tsconfig=None, project_entry=None, framework=None):
        self.policy.validate()
        require(project_entry is None or (test is not None and tsconfig is None),
                "project entry requires a behavior test")
        require(framework is None or (framework == "angular" and language == "typescript"
                and project_entry is None and tsconfig is None), "invalid framework check")
        capability = (framework or language) + (".project_behavior" if project_entry is not None else
                                 ".behavior" if test is not None else
                                 ".project" if tsconfig is not None else ".compile")
        require(capability in self.allowed, "check not granted")
        require(test is None or tsconfig is None, "ambiguous check")
        data = dict(sources)
        argv = (project_command(language, list(data), project_entry) if project_entry is not None
                else command(language, list(data), test is not None, tsconfig is not None, framework=framework))
        if tsconfig is not None:
            # Admin chooses a strict, closed project config, never plugins or extends.
            require(tsconfig in ("ES2020", "ES2022"), "unsupported TS project")
            data["tsconfig.json"] = canonical(dict(files=list(data), compilerOptions=dict(
                strict=True, noEmit=True, types=[], target=tsconfig, module="ESNext"))).decode()
        if test is not None:
            path = next(iter(data))
            data[path] = with_oracle(data[path], test) if language == "pascal" else data[path] + "\n" + test
        name = "a7-eval-" + uuid.uuid4().hex
        with tempfile.TemporaryDirectory(prefix="a7-eval-") as folder:
            work = Path(folder) / "work"
            work.mkdir(mode=0o700)
            for path, text in data.items():
                dest = work/path
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_text(text, encoding="utf8")
            cmd = {"argv":argv, "env":{"PATH":adapters.PATH, "HOME":"/tmp", "LANG":"C.UTF-8"}}
            args = supervisor.create_args(cmd, self.policy, work, name, os.geteuid(), os.getegid())
            env = {"PATH":"/usr/bin:/bin", "LANG":"C", "HOME":folder}
            def docker(tail, timeout=30):
                return supervisor.capture([self.docker, "--config", folder, "--host",
                                           supervisor.HOST, *tail], env, timeout)
            image = docker(["image","inspect","--format","{{json .Config.Volumes}}",self.policy.image_id])
            require(image["code"] == 0 and image["stdout"].strip() in (b"null", b"{}"), "unsafe image")
            start = time.monotonic()
            created = docker(args)
            cid = created["stdout"].strip().decode("ascii")
            if created["code"] != 0 or not re.fullmatch("[a-f0-9]{64}", cid):
                raise supervisor.Blocked("reconcile " + name)
            try:
                observed = docker(["start","--attach",cid], self.policy.timeout_seconds)
                reason = observed["reason"]
                status = None
                if reason == "completed":
                    state = docker(["inspect","--format","{{json .State}}",cid])
                    import json
                    details = json.loads(state["stdout"])
                    require(state["code"] == 0 and details["Status"] == "exited"
                            and details["Running"] is False and not details["Error"]
                            and type(details["ExitCode"]) is int and details["ExitCode"] == observed["code"]
                            and type(details["OOMKilled"]) is bool, "invalid container exit")
                    if details["OOMKilled"]:
                        reason = "oom"
                    else:
                        status = observed["code"] == 0
            finally:
                removed = docker(["rm","--force",cid])
                if removed["code"] != 0 or removed["stdout"].strip() != cid.encode():
                    raise supervisor.Blocked("reconcile " + cid)
            streams = observed["stdout"] + observed["stderr"]
            output = streams.decode(errors="replace")
            issue = diagnostic(language, output) if status is False else None
            if framework == "angular" and status is False and re.search(r"\bNG5002\b", output):
                issue = "NG5002"
            return dict(capability=capability, passed=status, reason=reason, exit_code=observed["code"],
                        input_sha256=digest(canonical(data)), output_sha256=digest(streams),
                        diagnostic=issue,
                        image=self.policy.image_id, seconds=time.monotonic()-start, removed=True)
