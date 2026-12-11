"""A7 Operator V1: explicit, bounded authoring through Dataset Forge API v1."""
import argparse
import base64
import hashlib
import io
import json
import os
from pathlib import Path
import re
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler, ProxyHandler

PLAN = "A7_DATASET_OPERATOR_PLAN_V1"
GEOMETRY = "A7_GEOMETRY_OPERATION_V1"
COMPOSITION = "A7_FOUNDATION_COMPOSITION_V1"
PREVIEW = "A7_FOUNDATION_COMPOSITION_PREVIEW_V1"
PROGRAM = "A7_CANVAS_GEOMETRY_V1"
CAPABILITIES = "/api/v1/capabilities"
AUTHOR = "/api/v1/geometry-operation"
RENDER = "/api/v1/foundation-composition-preview"
MAX_JSON = 4 * 1024 * 1024
FLAGS = {"art_approved": False, "training_approved": False, "runtime_promotion": False}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def strict_json(raw):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, "duplicate JSON field")
            result[k] = v
        return result
    def invalid(_):
        raise ValueError("nonfinite JSON")
    require(len(raw) <= MAX_JSON, "JSON budget exceeded")
    return json.loads(raw, object_pairs_hook=pairs, parse_constant=invalid)


def fields(value, keys):
    require(isinstance(value, dict) and set(value) == set(keys), "unexpected fields")


def validate(plan):
    fields(plan, ("schema", "intent", "size", "supersample", "layers"))
    require(plan["schema"] == PLAN, "invalid operator plan")
    require(isinstance(plan["intent"], str) and 0 < len(plan["intent"].strip()) <= 512,
            "explicit intent required")
    require(type(plan["size"]) is int and 32 <= plan["size"] <= 256, "invalid pilot size")
    require(type(plan["supersample"]) is int and plan["supersample"] in (1, 2, 4),
            "invalid supersample")
    require(isinstance(plan["layers"], list) and 1 <= len(plan["layers"]) <= 16,
            "invalid layer budget")
    ids = set()
    for layer in plan["layers"]:
        fields(layer, ("id", "family", "parameters", "style", "offset", "opacity", "visible"))
        ident = layer["id"]
        require(isinstance(ident, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", ident)
                and ident not in ids, "invalid layer id")
        ids.add(ident)
        require(isinstance(layer["family"], str) and isinstance(layer["parameters"], dict),
                "invalid geometry source")
        fields(layer["style"], ("fill", "stroke", "stroke_width"))
        for key in ("fill", "stroke"):
            color = layer["style"][key]
            require(color is None or (isinstance(color, list) and len(color) == 4
                    and all(type(c) is int and 0 <= c <= 255 for c in color) and color[3] > 0),
                    "invalid RGBA paint")
        width = layer["style"]["stroke_width"]
        require(type(width) in (float, int) and 0 <= width <= plan["size"], "invalid stroke")
        require((layer["style"]["stroke"] is None and width == 0) or
                (layer["style"]["stroke"] is not None and width >= .25), "stroke mismatch")
        require(layer["style"]["fill"] is not None or layer["style"]["stroke"] is not None,
                "paint required")
        offset = layer["offset"]
        require(isinstance(offset, list) and len(offset) == 2 and all(
            type(v) in (int, float) and -1 <= v <= 1 for v in offset), "invalid offset")
        require(type(layer["opacity"]) in (int, float) and 0 <= layer["opacity"] <= 1
                and type(layer["visible"]) is bool, "invalid layer visibility")
    require(len(canonical(plan)) <= 65536, "plan budget exceeded")
    return digest(plan)


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class DatasetClient:
    """Explicit origin and token; never follows redirects or environment proxies."""
    def __init__(self, origin, token):
        u = urlsplit(origin)
        require(u.scheme in ("http", "https") and u.hostname and not u.username
                and not u.password and u.path in ("", "/") and not u.query and not u.fragment,
                "expected explicit API origin")
        require(u.scheme == "https" or u.hostname in ("localhost", "127.0.0.1", "::1"),
                "remote API requires HTTPS")
        require(isinstance(token, str) and len(token) >= 24
                and all(33 <= ord(c) <= 126 for c in token), "invalid API token")
        self.origin = origin.rstrip("/")
        self.token = token
        self.opener = build_opener(ProxyHandler({}), NoRedirect())

    def __call__(self, endpoint, payload=None):
        require(endpoint in (CAPABILITIES, AUTHOR, RENDER), "endpoint not permitted")
        require((endpoint == CAPABILITIES) == (payload is None), "unexpected request method")
        req = Request(self.origin + endpoint, data=None if payload is None else canonical(payload),
                      headers={"Authorization": "Bearer " + self.token,
                               "Content-Type": "application/json", "Accept": "application/json"})
        with self.opener.open(req, timeout=20) as response:
            require(response.headers.get_content_type() == "application/json", "not JSON")
            return strict_json(response.read(MAX_JSON + 1))


def execute(plan, expected_sha, call):
    """Run a frozen plan; returns receipt, editable recipe and verified PNG bytes.
    Transport is injectable for offline tests. No retry, learning or promotion.
    """
    require(validate(plan) == expected_sha, "plan hash mismatch")
    plan = strict_json(canonical(plan))
    trace = []
    def invoke(endpoint, payload=None):
        response = call(endpoint, payload)
        require(isinstance(response, dict), "invalid API response")
        require(len(canonical(response)) <= MAX_JSON, "response budget exceeded")
        trace.append({"endpoint": endpoint, "request_sha256": digest(payload),
                      "response_sha256": digest(response)})
        return response

    cap = invoke(CAPABILITIES)
    require(cap.get("api_version") == 1 and cap.get("automatic_promotion") is False,
            "incompatible API")
    geo, comp = cap["geometry_authoring"], cap["foundation_composition"]
    require(geo["schema"] == GEOMETRY and geo["endpoint"] == AUTHOR and geo["raster"] is False
            and comp["schema"] == COMPOSITION and comp["resultSchema"] == PREVIEW
            and comp["endpoint"] == RENDER and comp["persistent"] is False
            and geo["foundation"]["program"] == PROGRAM, "incompatible capabilities")
    supported = geo["foundation"]["families"]
    require(comp["sizeRange"][0] <= plan["size"] <= comp["sizeRange"][1]
            and plan["supersample"] in comp["supersamples"], "unsupported render settings")
    # Check ALL layers before issuing any authoring call.
    for layer in plan["layers"]:
        family = layer["family"]
        require(family in supported and family in comp["families"]
                and set(layer["parameters"]) == set(supported[family]), "unsupported family/parameters")
    layers = []
    for layer in plan["layers"]:
        source = {"family": layer["family"], "parameters": layer["parameters"]}
        response = invoke(AUTHOR, {"schema": GEOMETRY, "kernel": "foundation", "source": source})
        require(response.get("schema") == GEOMETRY and response.get("kernel") == "foundation"
                and all(response.get(k) is False for k in ("art_approved", "training_approved")),
                "invalid authoring response")
        result = response["result"]
        program = result["program"]
        require(result["family"] == layer["family"] and program.get("schema") == PROGRAM
                and result["program_sha256"] == digest(program), "invalid program receipt")
        layers.append({**{k: v for k, v in layer.items() if k != "parameters"}, "program": program})
    recipe = {"schema": COMPOSITION, "size": plan["size"],
              "supersample": plan["supersample"], "layers": layers}
    preview = invoke(RENDER, recipe)
    require(preview.get("schema") == PREVIEW and preview.get("status") == "review_required"
            and all(preview.get(k) is False for k in FLAGS)
            and preview.get("recipe_sha256") == digest(recipe)
            and canonical(preview.get("recipe")) == canonical(recipe), "invalid preview receipt")
    image = preview["image"]
    require(image["media_type"] == "image/png", "unexpected image format")
    raw = base64.b64decode(image["png_base64"], validate=True)
    require(len(raw) == image["bytes"] and hashlib.sha256(raw).hexdigest() == image["sha256"],
            "image integrity mismatch")
    from PIL import Image
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format == "PNG" and im.mode == "RGBA"
                and im.size == (plan["size"], plan["size"]), "invalid PNG dimensions/mode")
        im.load()
        require(im.getchannel("A").getbbox() is not None, "empty candidate")
    receipt = {"schema": "A7_DATASET_OPERATOR_RECEIPT_V1", "status": "review_required",
               "mode": "explicit_plan", "dataset_version": cap.get("version"),
               "plan_sha256": expected_sha, "recipe_sha256": digest(recipe),
               "png_sha256": image["sha256"], "trace": trace,
               "learned_policy": False, "target_used": False, **FLAGS}
    return receipt, recipe, raw


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    run = sub.add_parser("execute")
    for command in (check, run):
        command.add_argument("--plan", type=Path, required=True)
    run.add_argument("--plan-sha", required=True)
    run.add_argument("--origin", required=True)
    run.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        with args.plan.open("rb") as stream:
            plan = strict_json(stream.read(MAX_JSON + 1))
        sha = validate(plan)
        if args.command == "check":
            print(sha)
            return 0
        require(sha == args.plan_sha, "plan hash mismatch")
        require(not args.output.exists(), "output already exists")
        client = DatasetClient(args.origin, os.environ.get("A7_PANEL_TOKEN", ""))
        receipt, recipe, raw = execute(plan, sha, client)
        args.output.mkdir(parents=True, exist_ok=False)
        for name, value in (("plan.json", plan), ("recipe.json", recipe), ("receipt.json", receipt)):
            (args.output / name).write_bytes(canonical(value) + b"\n")
        (args.output / "candidate.png").write_bytes(raw)
        print(json.dumps({"status": receipt["status"], "png_sha256": receipt["png_sha256"]}))
        return 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, IndexError) as exc:
        # Never print request headers, credentials or arbitrary remote errors.
        parser.exit(2, "Operator failed (" + type(exc).__name__ + ")\n")


if __name__ == "__main__":
    raise SystemExit(main())
