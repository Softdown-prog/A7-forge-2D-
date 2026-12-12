"""Bounded, private compiler observations; never interpret output as instructions."""
import re

SCHEMA = "A7_EXECUTION_DIAGNOSTICS_V1"
TOOLS = ("python.syntax", "typescript.check")
MAX_CAPTURE = 1024 * 1024
MAX_ITEMS = 128
PY_LOCATION = re.compile(r'  File "([^"\r\n]+)", line ([1-9][0-9]{0,8})\s*\Z')
PY_ERROR = re.compile(r"(SyntaxError|IndentationError|TabError)(?::[^\r\n]*)?\Z")
TS_LOCATION = re.compile(r"([^\r\n]+?)\(([1-9][0-9]{0,8}),([1-9][0-9]{0,8})\): error (TS[0-9]{4,5}):.*\Z")
TS_GLOBAL = re.compile(r"error (TS[0-9]{4,5}):.*\Z")
PY_CODES = {"SyntaxError": "syntax", "IndentationError": "indentation", "TabError": "indentation"}
TS_CODES = {"TS1005": "syntax", "TS1109": "syntax", "TS1128": "syntax",
            "TS2322": "type", "TS2345": "type", "TS2339": "type",
            "TS2304": "name", "TS2307": "module", "TS2552": "name"}


def _path(raw, files):
    for prefix in ("/work/", "./"):
        if raw.startswith(prefix):
            raw = raw[len(prefix):]
            break
    return raw if raw in files else None


def _item(code, path, line, column, stream, category):
    return dict(code=code, path=path, line=line, column=column, stream=stream, category=category)


def extract(request, stdout, stderr):
    """Call only on completed, non-OOM failed checks. No raw messages retained."""
    tool = request["operation"]
    if tool not in TOOLS:
        raise ValueError("unsupported diagnostic tool")
    files = set(request["parameters"]["files"])
    for raw in (stdout, stderr):
        if not isinstance(raw, bytes) or len(raw) > MAX_CAPTURE:
            raise ValueError("invalid diagnostic capture")
    items = []
    truncated = False
    if tool == "python.syntax":
        lines = stderr.decode("utf-8", errors="replace").splitlines()
        if lines:
            error = PY_ERROR.fullmatch(lines[-1])
            if error:
                code = error[1]
                for text in reversed(lines[:-1]):
                    location = PY_LOCATION.fullmatch(text)
                    if location:
                        path = _path(location[1], files)
                        if path is not None:
                            items.append(_item(code, path, int(location[2]), None,
                                               "stderr", PY_CODES[code]))
                        # Never attribute an out-of-scope final location to an
                        # earlier frame simply because that frame was requested.
                        break
    else:
        seen = set()
        for stream, raw in (("stdout", stdout), ("stderr", stderr)):
            for text in raw.decode("utf-8", errors="replace").splitlines():
                location = TS_LOCATION.fullmatch(text)
                global_error = TS_GLOBAL.fullmatch(text)
                if location:
                    path = _path(location[1], files)
                    if path is None:
                        continue  # imported or out-of-scope path; do not expose it
                    code, line, col = location[4], int(location[2]), int(location[3])
                elif global_error:
                    code, path, line, col = global_error[1], None, None, None
                else:
                    continue
                key = (code, path, line, col)
                if key in seen:
                    continue
                if len(items) == MAX_ITEMS:
                    truncated = True
                    break
                seen.add(key)
                items.append(_item(code, path, line, col, stream, TS_CODES.get(code, "unclassified")))
            if truncated:
                break
    return {"schema": SCHEMA, "tool": tool, "status": "observed" if items else "unrecognized",
            "items": items, "truncated": truncated, "complete": False}


def validate(doc, request, receipt):
    """Validate metadata against the frozen request; raw logs are not retained."""
    def require(ok):
        if not ok:
            raise ValueError("invalid diagnostics")

    tool = request["operation"]
    require(tool in TOOLS and receipt["operation"] == tool and receipt["outcome"] == "check_failed"
            and receipt["supervisor"]["reason"] == "completed"
            and receipt["supervisor"]["oom_killed"] is False)
    require(type(doc) is dict and set(doc) == {"schema", "tool", "status", "items", "truncated", "complete"})
    require(doc["schema"] == SCHEMA and doc["tool"] == tool and doc["complete"] is False
            and type(doc["truncated"]) is bool and type(doc["items"]) is list
            and len(doc["items"]) <= MAX_ITEMS)
    require(doc["status"] == ("observed" if doc["items"] else "unrecognized"))
    require(not doc["truncated"] or len(doc["items"]) == MAX_ITEMS)
    files = set(request["parameters"]["files"])
    seen = set()
    for item in doc["items"]:
        require(type(item) is dict and set(item) == {"code", "path", "line", "column", "stream", "category"})
        code, path, line, col, stream = (item[k] for k in ("code", "path", "line", "column", "stream"))
        require(isinstance(code, str) and stream in ("stdout", "stderr")
                and receipt["captures"][stream]["bytes"] > 0)
        require(path is None or isinstance(path, str) and path in files)
        def pos(value):
            return type(value) is int and 1 <= value <= 999999999
        if tool == "python.syntax":
            require(code in PY_CODES and item["category"] == PY_CODES[code] and path is not None
                    and pos(line) and col is None and stream == "stderr" and len(doc["items"]) == 1)
        else:
            require(re.fullmatch(r"TS[0-9]{4,5}", code) is not None
                    and item["category"] == TS_CODES.get(code, "unclassified"))
            require((line is None and col is None) if path is None else pos(line) and pos(col))
        key = (code, path, line, col)
        require(key not in seen)
        seen.add(key)
    return doc
