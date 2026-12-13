"""Untrusted, in-memory hypotheses. No execution, installation or edits to originals."""
import difflib
import re

from ..a7_execution_environment.workspace import digest, canonical, require
from . import proposals


def variants(files, path, problem, line, *, symbols=(), modules=()):
    """One localized fault. Symbol/module suggestions come from a trusted project index."""
    text = files[path]
    rows = text.splitlines(keepends=True)
    require(type(line) is int and 1 <= line <= len(rows), "unknown line")
    current = rows[line-1]
    py = path.endswith(".py")
    require(py or path.endswith(".ts"), "unsupported source")
    if problem == "syntax":
        if py:
            match = proposals._python(text, dict(code="SyntaxError", line=line))
            if match:
                yield "colon", current.rstrip() + ":" + current[len(current.rstrip()):]
        elif (m := re.search(r"(:\s*number\s+)(\d+);", current)):
            yield "assign", current[:m.start(2)] + "= " + current[m.start(2):]
        if current.strip() in (")", "}", "]"):
            yield "unmatched", ""
    elif problem == "indentation" and py and line > 1 and rows[line-2].rstrip().endswith(":"):
        previous = rows[line-2]
        yield "indent", " "*(len(previous)-len(previous.lstrip())+4)+current.lstrip()
    elif problem in ("name", "module", "import", "dependency"):
        options = modules if problem in ("module", "dependency") else symbols
        for token in re.finditer(r"[A-Za-z_]\w*", current):
            word = token[0]
            if word not in options and len(word) > 2:
                for name in difflib.get_close_matches(word, options, n=3, cutoff=.75):
                    if name.isidentifier():
                        yield "spelling", current[:token.start()] + name + current[token.end():]
    elif problem == "type":
        for match in re.finditer(r"""(['"])([0-9]+)\1""", current):
            yield "numeric", current[:match.start()] + match[2] + current[match.end():]
    elif problem == "arguments":
        m = re.search(r"\((\w+),\s*\1\)", current)
        if m:
            yield "duplicate_arg", current[:m.start()]+"("+m[1]+")"+current[m.end():]
    elif problem in ("logic", "function", "class", "structure"):
        for match in re.finditer(r"(?<=\s)([+\-*/]|<=?|>=?)(?=\s)", current):
            for op in ("+-*/" if match[0] in "+-*/" else ["<", "<=", ">", ">="]):
                if op != match[0]:
                    yield "operator", current[:match.start()] + op + current[match.end():]


def candidates(files, path, problem, line, **options):
    lines = files[path].splitlines(keepends=True)
    seen = set()
    for strategy, value in variants(files, path, problem, line, **options):
        proposed = lines[:line-1] + [value] + lines[line:]
        result = dict(files, **{path: "".join(proposed)})
        sha = digest(canonical(result))
        if sha not in seen and result != files:
            seen.add(sha)
            yield strategy, result


def rename(files, authorized_paths, old, new):
    """Lexical refactoring proposal. Exact path allowlist and human review required."""
    require(old.isidentifier() and new.isidentifier() and old != new and new != "any", "bad rename")
    result = files.copy()
    for path in authorized_paths:
        require(path.endswith((".py", ".ts")) and not re.search(r"\b"+new+r"\b", files[path]),
                "unsafe rename")
        result[path] = re.sub(r"\b"+old+r"\b", new, files[path])
    return result


def rank(original, proposals_iter, check, editable):
    """Same independent checks for every candidate. No partial success is selected."""
    before = check(original.copy())
    require(before and all(type(x) is bool or x is None for x in before.values()), "invalid baseline")
    reports = []
    for method, files in proposals_iter:
        require(files.keys() == original.keys(), "changed file set")
        delta = [p for p in files if original[p] != files[p]]
        require(delta and set(delta) <= set(editable), "protected file")
        after = check(files.copy())
        require(after.keys() == before.keys() and all(type(x) is bool or x is None
                                                     for x in after.values()), "changed criteria")
        regressions = [k for k in before if before[k] is True and after[k] is False]
        eligible = (False in before.values() and None not in before.values()
                    and all(v is True for v in after.values()))
        reports.append(dict(method=method, sha256=digest(canonical(files)), changed=delta,
                            after=after, regressions=regressions, eligible=eligible))
    order = sorted((r for r in reports if r["eligible"]), key=lambda r: (len(r["changed"]),r["sha256"]))
    return dict(before=before, candidates=reports, selected=order[0]["sha256"] if order else None,
                decision_required=len(order) != 1, write_authorized=False)
