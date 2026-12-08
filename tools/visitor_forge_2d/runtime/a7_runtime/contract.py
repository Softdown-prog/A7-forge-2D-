"""Versioned request format shared by the CLI, Actions and the runtime."""

import json
import re

MAX_REQUEST = 2048
PRESETS = {
    "generate": {"lhs-vending", "orb"},
    "spritesheet": {"orb"},
    "masks": {"pirate"},
    "vectorize": {"knight"},
    "import-plan": {"terrania"},
    "search": {"terrania-local", "terrania-db"},
}
KEY = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}")
JOB_ID = re.compile(r"[0-9a-f]{32}")
SHA = re.compile(r"[0-9a-f]{40}")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")


class Rejected(ValueError):
    pass


def dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def unique_fields(pairs):
    fields = {}
    for name, value in pairs:
        if name in fields:
            raise Rejected("duplicate field")
        fields[name] = value
    return fields


def load(raw, maximum=MAX_REQUEST):
    if len(raw) > maximum:
        raise Rejected("request too large")
    try:
        return json.loads(raw, object_pairs_hook=unique_fields)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise Rejected("invalid JSON") from exc


def validate(request):
    if type(request) is not dict or not {"version", "key", "operation", "preset"} <= request.keys():
        raise Rejected("invalid request fields")
    search = request["operation"] == "search"
    allowed = {"version", "key", "operation", "preset"}
    if search:
        allowed |= {"query", "limit"}
    if request.keys() - allowed:
        raise Rejected("unexpected request fields")
    version, key, operation, preset = (request[name] for name in ("version", "key", "operation", "preset"))
    if type(version) is not int or version != 1 or not isinstance(key, str) or not KEY.fullmatch(key):
        raise Rejected("invalid version or idempotency key")
    if not isinstance(operation, str) or not isinstance(preset, str) or preset not in PRESETS.get(operation, set()):
        raise Rejected("operation or preset not allowed")
    if not search:
        return dict(request)
    query, limit = request.get("query"), request.get("limit", 10)
    if (not isinstance(query, str) or not 1 <= len(query) <= 120 or
            not any(char.isalnum() for char in query) or
            any(not (char.isalnum() or char in " -") for char in query)):
        raise Rejected("search query must contain letters, numbers, spaces or hyphens")
    if type(limit) is not int or not 1 <= limit <= 20:
        raise Rejected("search limit must be an integer from 1 to 20")
    return {**request, "query": " ".join(query.split()), "limit": limit}
