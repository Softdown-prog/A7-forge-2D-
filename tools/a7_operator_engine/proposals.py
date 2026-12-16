"""Deterministic, non-writing repair hypotheses; not learned code generation."""
import hashlib
import io
import re
import tokenize

SCHEMA = "A7_OPERATOR_REPAIR_PROPOSAL_V1"
MAX_SOURCE = 256 * 1024
CONTEXT = "A7_OPERATOR_DIAGNOSTIC_CONTEXT_V1"
SHA = re.compile(r"[a-f0-9]{64}\Z")
PATH = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}\Z")
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
PY_HEADER = re.compile(r"[ \t]*def " + IDENT + r"\([ \t]*(?:" + IDENT + r"(?:[ \t]*,[ \t]*" + IDENT + r")*)?[ \t]*\)[ \t]*\Z")
TS_DECL = re.compile(r"[ \t]*const " + IDENT + r"[ \t]*:[ \t]*number[ \t]+(?P<literal>[0-9]+);[ \t]*(?:\r?\n)?\Z")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def target(context):
    """Identify a single observed, scoped diagnostic, or abstain."""
    _require(context["schema"] == CONTEXT, "wrong context schema")
    for key in ("plan_sha256", "snapshot_sha256", "receipt_sha256", "experience_sha256"):
        _require(isinstance(context[key], str) and SHA.fullmatch(context[key]), "missing context binding")
    doc = context["diagnostics"]
    if context["status"] != "observed" or context["outcome"] != "check_failed" or not doc:
        return None
    if doc["tool"] != context["tool"] or doc["truncated"] or len(doc["items"]) != 1:
        return None
    item = doc["items"][0]
    path = item["path"]
    if path is None:
        return None
    _require(isinstance(path, str) and len(path) <= 1024 and
             all(PATH.fullmatch(p) for p in path.split("/")), "unsafe source path")
    return item


def _python(text, item):
    if item["code"] != "SyntaxError":
        return None
    lines = text.splitlines(keepends=True)
    line = item["line"]
    if type(line) is not int or not 1 <= line < len(lines):
        return None
    header = lines[line - 1].rstrip("\r\n")
    if not PY_HEADER.fullmatch(header):
        return None
    # Require a standalone logical statement, not text inside a string or
    # continuation. Only simple ASCII parameter lists are supported.
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except (tokenize.TokenError, IndentationError, SyntaxError):
        return None
    logical = []
    current = []
    for token in tokens:
        if token.type == tokenize.NEWLINE:
            logical.append(current)
            current = []
        elif token.type not in (tokenize.INDENT, tokenize.DEDENT, tokenize.NL,
                                tokenize.COMMENT, tokenize.ENDMARKER):
            current.append(token)
    if not any(group and group[0].string == "def" and group[0].start[0] == line
               and group[-1].string == ")" and all(t.start[0] == t.end[0] == line for t in group)
               for group in logical):
        return None
    indent = len(header) - len(header.lstrip(" \t"))
    body = lines[line].rstrip("\r\n")
    if not body.strip() or body.lstrip().startswith("#") or len(body) - len(body.lstrip(" \t")) <= indent:
        return None
    offset = len("".join(lines[:line - 1]).encode("utf-8")) + len(header.rstrip(" \t").encode("utf-8"))
    return "python.simple_def_missing_colon.v1", offset, ":"


def _typescript(text, item):
    # Whole-file single declaration: no ambiguity with comments, template
    # strings, surrounding control flow or an inferred semantic conversion.
    if item["code"] != "TS1005" or item["line"] != 1:
        return None
    return numeric_const_edit(text, item["column"])


def numeric_const_edit(text, column):
    match = TS_DECL.fullmatch(text)
    if not match or column != match.start("literal") + 1:
        return None
    return "typescript.simple_numeric_const_missing_equals.v1", match.start("literal"), "= "


def propose(context, source=None):
    """Pure baseline. Caller must bind source to the audited snapshot separately."""
    item = target(context)
    result = {"schema": SCHEMA, "method": "deterministic_rules", "status": "abstained",
              "reason": "no_single_scoped_diagnostic", "task_id": context["task_id"],
              "plan_sha256": context["plan_sha256"], "snapshot_sha256": context["snapshot_sha256"],
              "receipt_sha256": context["receipt_sha256"], "experience_sha256": context["experience_sha256"],
              "run": context["run"], "tool": context["tool"], "candidate": None,
              "snapshot_verified": False, "correction_verified": False,
              "patch_authorized": False, "training_approved": False}
    if item is None:
        return result
    _require(isinstance(source, bytes), "source bytes required")
    if len(source) > MAX_SOURCE:
        result["reason"] = "source_exceeds_rule_budget"
        return result
    try:
        text = source.decode("utf-8", errors="strict")
    except UnicodeDecodeError:
        result["reason"] = "unsupported_encoding"
        return result
    # Refuse control characters and bare CR; byte offsets remain unambiguous.
    if any(ord(c) < 32 and c not in "\r\n\t" for c in text) or "\r" in text.replace("\r\n", ""):
        result["reason"] = "unsupported_source_format"
        return result
    rule = None
    if context["tool"] == "python.syntax" and item["path"].endswith(".py"):
        rule = _python(text, item)
    elif context["tool"] == "typescript.check" and item["path"].endswith((".ts", ".mts", ".cts", ".tsx")):
        rule = _typescript(text, item)
    if rule is None:
        result["reason"] = "no_matching_rule"
        return result
    name, offset, insertion = rule
    changed = source[:offset] + insertion.encode("ascii") + source[offset:]
    result.update(status="proposed", reason="rule_match", candidate={
        "rule": name, "path": item["path"], "code": item["code"],
        "before_sha256": _sha(source), "after_sha256": _sha(changed),
        "edits": [{"start_byte": offset, "end_byte": offset, "insert": insertion}],
    })
    return result
