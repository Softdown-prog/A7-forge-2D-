"""A7 Operator V1: explicit, bounded authoring through Dataset Forge API v1."""
import argparse
import base64
import hashlib
import io
import json
import math
import os
from pathlib import Path
from time import monotonic_ns
from contextlib import nullcontext
from urllib.error import HTTPError, URLError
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
GRAPHICS = "A7_GRAPHICS_SCENE_V1"
ATTACHMENT = "A7_GRAPHICS_ATTACHMENT_V1"
GRAPHICS_RENDER = "/api/v1/graphics-preview"
ATTACHMENT_RENDER = "/api/v1/graphics-attachment-preview"
MAX_GRAPHICS_RESPONSE = 10 * 1024 * 1024  # 1024² RGBA base64 plus recipe and source
MAX_JSON = 4 * 1024 * 1024
FLAGS = {"art_approved": False, "training_approved": False, "runtime_promotion": False}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def strict_json(raw, *, limit=MAX_JSON):
    def pairs(items):
        result = {}
        for k, v in items:
            require(k not in result, "duplicate JSON field")
            result[k] = v
        return result
    def invalid(_):
        raise ValueError("nonfinite JSON")
    require(len(raw) <= limit, "JSON budget exceeded")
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
        require(endpoint in (CAPABILITIES, AUTHOR, RENDER, GRAPHICS_RENDER, ATTACHMENT_RENDER), "endpoint not permitted")
        require((endpoint == CAPABILITIES) == (payload is None), "unexpected request method")
        req = Request(self.origin + endpoint, data=None if payload is None else canonical(payload),
                      headers={"Authorization": "Bearer " + self.token,
                               "Content-Type": "application/json", "Accept": "application/json"})
        with self.opener.open(req, timeout=20) as response:
            require(response.headers.get_content_type() == "application/json", "not JSON")
            limit = MAX_GRAPHICS_RESPONSE if endpoint in (GRAPHICS_RENDER, ATTACHMENT_RENDER) else MAX_JSON
            return strict_json(response.read(limit + 1), limit=limit)


def _verified_png(preview, size):
    image = preview["image"]
    require(image["media_type"] == "image/png", "unexpected image format")
    raw = base64.b64decode(image["png_base64"], validate=True)
    require(len(raw) == image["bytes"] and hashlib.sha256(raw).hexdigest() == image["sha256"],
            "image integrity mismatch")
    from PIL import Image
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format == "PNG" and im.mode == "RGBA"
                and im.size == (size, size), "invalid PNG dimensions/mode")
        im.load()
        require(im.getchannel("A").getbbox() is not None, "empty candidate")
    return raw


def check_graphics(request):
    """Check the local envelope. The Dataset validates native path and paint semantics."""
    require(isinstance(request, dict) and request.get("schema") in (GRAPHICS, ATTACHMENT),
            "expected graphics scene or attachment")
    require(len(canonical(request)) <= 1024 * 1024, "graphics request exceeds panel budget")
    scene = request
    if request["schema"] == ATTACHMENT:
        fields(request, ("schema", "scene", "parent_layers", "child_layers", "socket", "plug", "pose"))
        scene = request["scene"]
    fields(scene, ("schema", "size", "layers"))
    require(scene["schema"] == GRAPHICS and type(scene["size"]) is int
            and 32 <= scene["size"] <= 1024 and isinstance(scene["layers"], list)
            and 1 <= len(scene["layers"]) <= 128, "invalid graphics scene")
    return digest(request)


def execute_graphics(request, expected_sha, call):
    """Keep Studio requests separate from Foundation plans and trajectory training."""
    require(check_graphics(request) == expected_sha, "graphics request hash mismatch")
    frozen = strict_json(canonical(request))
    mounted = frozen["schema"] == ATTACHMENT
    scene = frozen["scene"] if mounted else frozen
    endpoint = ATTACHMENT_RENDER if mounted else GRAPHICS_RENDER
    caps = call(CAPABILITIES, None)
    core = caps["graphics_core"]
    require(caps.get("api_version") == 1 and caps.get("automatic_promotion") is False
            and core.get("schema") == GRAPHICS and core.get("persistent") is False
            and core.get("training") is False and core.get("endpoint") == GRAPHICS_RENDER,
            "incompatible graphics capabilities")
    if mounted:
        require(core.get("attachmentEndpoint") == endpoint and core.get("attachmentSchema") == ATTACHMENT
                and core.get("editableAttachment") is True, "editable attachment unavailable")
    paths = any(layer["kind"] == "path" for layer in scene["layers"])
    if paths:
        require(core.get("pathBackendAvailable") is True and core.get("pathBackend") == "skia-cpu"
                and bool(core.get("skiaVersion")), "Skia unavailable")
    preview = call(endpoint, strict_json(canonical(frozen)))
    recipe = preview["recipe"]
    require(preview.get("schema") == "A7_GRAPHICS_PREVIEW_V1"
            and preview.get("status") == "review_required" and all(preview.get(k) is False for k in FLAGS)
            and preview.get("backend") == ("skia-cpu+pillow" if paths else "foundation-pillow")
            and preview.get("skia_version") == (core.get("skiaVersion") if paths else None)
            and recipe.get("schema") == GRAPHICS and recipe["size"] == scene["size"]
            and check_graphics(recipe) == preview.get("recipe_sha256"), "invalid graphics receipt")
    if mounted:
        attachment = preview["attachment"]
        anchor = attachment["anchor"]
        require(attachment.get("schema") == ATTACHMENT and attachment.get("request_sha256") == expected_sha
                and canonical(attachment["request"]) == canonical(frozen)
                and isinstance(anchor, list) and len(anchor) == 2
                and all(type(v) in (int, float) and -2 <= v <= 3 for v in anchor),
                "invalid attachment receipt")
        pose = frozen["pose"]
        sx, sy = frozen["socket"]
        px, py = pose.get("pivot", frozen["socket"])
        tx, ty = pose["translation"]
        angle = math.radians(pose["rotation_deg"] % 360)
        c, s = math.cos(angle), math.sin(angle)
        expected = (px+tx+c*(sx-px)-s*(sy-py), py+ty+s*(sx-px)+c*(sy-py))
        require(math.dist(anchor, expected) <= 1e-9, "attachment anchor mismatch")
        moving = set(frozen["parent_layers"] + frozen["child_layers"])
        for old, new in zip(scene["layers"], recipe["layers"], strict=True):
            require(old["id"] == new["id"] and old["kind"] == new["kind"]
                    and (old["id"] in moving or canonical(old) == canonical(new)),
                    "changed layer order or unrelated layer")
    else:
        require(canonical(recipe) == canonical(frozen), "changed graphics scene")
    raw = _verified_png(preview, scene["size"])
    receipt = {"schema": "A7_OPERATOR_GRAPHICS_RECEIPT_V1", "status": "review_required",
               "endpoint": endpoint, "dataset_version": caps["version"], "capabilities_sha256": digest(caps),
               "backend": preview["backend"], "skia_version": preview["skia_version"],
               "request_sha256": expected_sha, "recipe_sha256": digest(recipe),
               "png_sha256": preview["image"]["sha256"], "anchor": anchor if mounted else None,
               "learned_policy": False, "training_eligible": False, **FLAGS}
    return receipt, recipe, raw


JOURNAL = "A7_OPERATOR_TRAJECTORY_EVENT_V1"
MAX_EVENT = 131072


class TrajectoryJournal:
    """One opt-in append-only JSONL attempt; never resumes or overwrites."""

    def __init__(self, path):
        self.path = Path(path)
        self.stream = None
        self.seq = 0
        self.previous = None
        self.start = None

    def __enter__(self):
        # Exclusive creation, private permissions even with a permissive umask.
        fd = os.open(self.path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        self.stream = os.fdopen(fd, "wb")
        self.start = monotonic_ns()
        return self

    def __exit__(self, *_):
        self.stream.close()

    def __call__(self, event, data):
        row = {"schema": JOURNAL, "sequence": self.seq,
               "previous_sha256": self.previous, "event": event,
               "elapsed_ns": monotonic_ns() - self.start, "data": data,
               "training_approved": False}
        sha = digest(row)
        raw = canonical({**row, "event_sha256": sha}) + b"\n"
        require(len(raw) <= MAX_EVENT, "trajectory event exceeds budget")
        self.stream.write(raw)
        self.stream.flush()
        os.fsync(self.stream.fileno())
        self.previous = sha
        self.seq += 1


def failure_kind(exc):
    # Do not persist arbitrary exception text, URLs, headers, or remote bodies.
    if isinstance(exc, HTTPError):
        return "http_error"
    if isinstance(exc, (URLError, TimeoutError, ConnectionError)):
        return "transport_error"
    if isinstance(exc, ImportError):
        return "dependency_unavailable"
    if isinstance(exc, OSError):
        return "io_or_image_error"
    if isinstance(exc, (ValueError, TypeError, KeyError, IndexError, AttributeError,
                        OverflowError, RecursionError)):
        return "contract_rejected"
    return "unexpected_error"


def execute(plan, expected_sha, call, *, journal=None):
    """Preserve the original return contract; optionally persist an attempt."""
    require(validate(plan) == expected_sha, "plan hash mismatch")
    frozen = strict_json(canonical(plan))
    state = {"phase": "plan_validated"}

    def emit(event, **data):
        if journal is not None:
            journal(event, data)

    def phase(name, **data):
        state.update(phase=name)
        emit("phase", phase=name, **data)

    emit("attempt_started", plan_sha256=expected_sha, plan=frozen,
         learned_policy=False, target_used=False)
    try:
        receipt, recipe, raw = _execute(frozen, expected_sha, call, emit, phase)
    except Exception as exc:
        emit("attempt_failed", phase=state["phase"], failure=failure_kind(exc),
             plan_sha256=expected_sha, **FLAGS)
        raise
    emit("attempt_finished", status="review_required", plan_sha256=expected_sha,
         recipe_sha256=receipt["recipe_sha256"], png_sha256=receipt["png_sha256"],
         **FLAGS)
    return receipt, recipe, raw


def _execute(plan, expected_sha, call, emit, phase):
    """Run a frozen plan; returns receipt, editable recipe and verified PNG bytes.
    Transport is injectable for offline tests. No retry, learning or promotion.
    """
    trace = []
    def invoke(endpoint, payload=None):
        ordinal = len(trace)
        emit("tool_started", ordinal=ordinal, endpoint=endpoint, request_sha256=digest(payload))
        response = call(endpoint, payload)
        require(isinstance(response, dict), "invalid API response")
        require(len(canonical(response)) <= MAX_JSON, "response budget exceeded")
        trace.append({"endpoint": endpoint, "request_sha256": digest(payload),
                      "response_sha256": digest(response)})
        emit("tool_returned", ordinal=ordinal, **trace[-1])
        return response

    phase("capabilities")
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
    emit("capabilities_verified", families=sorted({l["family"] for l in plan["layers"]}),
         size=plan["size"], supersample=plan["supersample"])
    layers = []
    for layer in plan["layers"]:
        phase("author_layer", layer_id=layer["id"], family=layer["family"])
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
        emit("layer_verified", layer_id=layer["id"], family=layer["family"],
             program_sha256=result["program_sha256"])
    recipe = {"schema": COMPOSITION, "size": plan["size"],
              "supersample": plan["supersample"], "layers": layers}
    phase("render", recipe_sha256=digest(recipe))
    preview = invoke(RENDER, recipe)
    phase("verify_preview")
    require(preview.get("schema") == PREVIEW and preview.get("status") == "review_required"
            and all(preview.get(k) is False for k in FLAGS)
            and preview.get("recipe_sha256") == digest(recipe)
            and canonical(preview.get("recipe")) == canonical(recipe), "invalid preview receipt")
    raw = _verified_png(preview, plan["size"])
    image = preview["image"]
    emit("preview_verified", size=plan["size"], png_sha256=image["sha256"],
         png_bytes=len(raw), recipe_sha256=digest(recipe))
    receipt = {"schema": "A7_DATASET_OPERATOR_RECEIPT_V1", "status": "review_required",
               "mode": "explicit_plan", "dataset_version": cap.get("version"),
               "plan_sha256": expected_sha, "recipe_sha256": digest(recipe),
               "png_sha256": image["sha256"], "trace": trace,
               "learned_policy": False, "target_used": False, **FLAGS}
    return receipt, recipe, raw



FOUNDATION_JOB = "A7_OPERATOR_FOUNDATION_JOB_V1"


def prepare_foundation(job, model_raw, expected_model_sha):
    """Use the existing fitted distribution for unspecified geometry only.

    The caller chooses family, paint, layer order and placement. No policy
    training or inference of intent; no sampling of explicit parameters.
    """
    from . import foundation_geometry_training as trainer

    fields(job, ("schema", "intent", "size", "supersample", "layers", "seed"))
    require(job["schema"] == FOUNDATION_JOB, "invalid foundation job")
    require(type(job["seed"]) is int and 0 <= job["seed"] < 2**64, "invalid seed")
    require(isinstance(job["layers"], list) and 1 <= len(job["layers"]) <= 16,
            "invalid layer budget")
    require(isinstance(model_raw, bytes) and len(model_raw) <= 65536
            and hashlib.sha256(model_raw).hexdigest() == expected_model_sha,
            "foundation model hash mismatch")
    model = trainer.checked_model(strict_json(model_raw))
    job = strict_json(canonical(job))
    plan = {k: job[k] for k in ("intent", "size", "supersample", "layers")}
    plan["schema"] = PLAN
    decisions = []
    # Validate the complete layer envelope before invoking the sampler.
    for layer in plan["layers"]:
        fields(layer, ("id", "family", "parameters", "style", "offset", "opacity", "visible"))
        require(isinstance(layer["family"], str), "invalid family")
        if layer["parameters"] is None:
            require(layer["family"] in trainer.SUPPORTED, "family not learned")
        else:
            require(isinstance(layer["parameters"], dict), "invalid explicit parameters")
    require(any(layer["parameters"] is None for layer in plan["layers"]),
            "at least one learned layer required")
    # Keep the original job immutable: plan owns its own layers.
    plan = strict_json(canonical(plan))
    for i, layer in enumerate(plan["layers"]):
        family = layer["family"]
        if layer["parameters"] is not None:
            decisions.append({"id": layer["id"], "source": "explicit"})
            continue
        # Independent stable seeds; duplicate IDs are still refused by validate().
        seed = int(digest([job["seed"], layer["id"], i])[:16], 16)
        program = next(trainer.sample_programs(model, family, 1, seed, method="learned"))
        trainer.validate(family, program)
        a = program["commands"][0]["args"]
        if family == "circle":
            params = {"center": a[:2], "radius": a[2]}
        elif family == "ellipse":
            params = {"center": a[:2], "radii": a[2:4], "angle": a[4]}
        elif family == "rectangle":
            params = {"origin": a[:2], "width": a[2], "height": a[3]}
        elif family == "cubic":
            b = program["commands"][1]["args"]
            params = {"control_points": [a, b[:2], b[2:4], b[4:6]]}
        else:
            raise ValueError("unsupported learned adapter")
        layer["parameters"] = params
        decisions.append({"id": layer["id"], "source": "foundation_distribution",
                          "seed": seed, "program_sha256": digest(program)})
    sha = validate(plan)
    report = {"schema": "A7_OPERATOR_FOUNDATION_PREPARATION_V1",
              "job_sha256": digest(job), "model_sha256": expected_model_sha,
              "trainer_sha256": model["trainerSha256"],
              "plan_sha256": sha, "decisions": decisions,
              "learned_tool_selection": False, "target_used": False, **FLAGS}
    return plan, report



GOAL = "A7_OPERATOR_GEOMETRIC_GOAL_V1"
# Deterministic policy baseline: topology requirements -> authoring family.
# Match the complete descriptor. Never silently ignore an extra requirement.
ROUTES = (
    ({"topology": "point"}, "point", ("position",)),
    ({"topology": "open", "boundary": "linear", "segments": 1}, "segment", ("start", "end")),
    ({"topology": "open", "boundary": "linear", "segments": "multiple"}, "polyline", ("vertices",)),
    ({"topology": "open", "boundary": "bezier", "degree": 2}, "quadratic", ("control_points",)),
    ({"topology": "open", "boundary": "bezier", "degree": 3}, "cubic", ("control_points",)),
    ({"topology": "closed", "boundary": "elliptic", "axes": "equal"}, "circle", ("center", "radius")),
    ({"topology": "closed", "boundary": "elliptic", "axes": "independent"}, "ellipse",
     ("center", "radii", "angle")),
    ({"topology": "closed", "boundary": "linear", "corners": 4, "right_angles": True},
     "rectangle", ("origin", "width", "height")),
    ({"topology": "closed", "boundary": "linear", "corners": 3}, "triangle", ("vertices",)),
    ({"topology": "closed", "boundary": "linear", "regular": True, "corners": "5-10"},
     "regular_polygon", ("center", "radius", "angle", "sides")),
)
LEARNED_FAMILIES = frozenset(("circle", "ellipse", "rectangle", "cubic"))


def prepare_goal(goal, model_raw=None, expected_model_sha=None):
    """Resolve topology and source of geometry; baseline, not a learned policy.

    All exact parameters are preserved, unknown/partial goals fail closed.
    The goal cannot supply tool names, endpoints, or arbitrary actions.
    """
    fields(goal, ("schema", "intent", "size", "supersample", "seed", "layers"))
    require(goal["schema"] == GOAL, "invalid geometric goal")
    require(type(goal["seed"]) is int and 0 <= goal["seed"] < 2**64, "invalid seed")
    require(isinstance(goal["layers"], list) and 1 <= len(goal["layers"]) <= 16,
            "invalid layer budget")
    require(len(canonical(goal)) <= 65536, "goal budget exceeded")
    goal = strict_json(canonical(goal))
    job = {k: goal[k] for k in ("intent", "size", "supersample", "seed")}
    job.update(schema=FOUNDATION_JOB, layers=[])
    routing = []
    for layer in goal["layers"]:
        fields(layer, ("id", "shape", "parameters", "style", "offset", "opacity", "visible"))
        shape = layer["shape"]
        require(isinstance(shape, dict), "shape requirements must be structured")
        matches = [(family, keys) for descriptor, family, keys in ROUTES
                   if canonical(descriptor) == canonical(shape)]
        require(len(matches) == 1, "unsupported or incomplete shape requirements")
        family, keys = matches[0]
        params = layer["parameters"]
        if params is None:
            require(family in LEARNED_FAMILIES, "no learned geometry for selected family")
            source = "foundation_distribution"
        else:
            fields(params, keys)
            # The descriptor must agree with the actual topology. Keep the
            # same cardinalities as Dataset Forge's foundation authoring API.
            if family == "regular_polygon":
                require(type(params["sides"]) is int and 5 <= params["sides"] <= 10,
                        "regular polygon requires 5..10 sides")
            elif family == "polyline":
                require(isinstance(params["vertices"], list) and 3 <= len(params["vertices"]) <= 6,
                        "polyline requires 3..6 vertices")
            elif family in ("quadratic", "cubic", "triangle"):
                key = "vertices" if family == "triangle" else "control_points"
                count = 4 if family == "cubic" else 3
                require(isinstance(params[key], list) and len(params[key]) == count,
                        "invalid topology cardinality")
            source = "explicit"
        # Paint requirements must not be silently changed for open paths.
        fields(layer["style"], ("fill", "stroke", "stroke_width"))
        if shape["topology"] in ("open", "point"):
            require(layer["style"]["fill"] is None and layer["style"]["stroke"] is not None,
                    "open geometry requires stroke and no fill")
        job["layers"].append({**{k: v for k, v in layer.items() if k != "shape"}, "family": family})
        routing.append({"id": layer["id"], "requirements": shape, "family": family,
                        "parameter_source": source, "authoring_tool": AUTHOR})
    needs_model = any(x["parameter_source"] == "foundation_distribution" for x in routing)
    preparation = None
    if needs_model:
        require(model_raw is not None and expected_model_sha is not None, "pinned model required")
        plan, preparation = prepare_foundation(job, model_raw, expected_model_sha)
    else:
        require(model_raw is None and expected_model_sha is None, "model not needed for exact goal")
        plan = {k: job[k] for k in ("intent", "size", "supersample", "layers")}
        plan["schema"] = PLAN
        validate(plan)
    report = {"schema": "A7_OPERATOR_GOAL_ROUTING_V1", "goal_sha256": digest(goal),
              "plan_sha256": validate(plan), "policy": "topology_rules_v1",
              "learned_tool_selection": False, "routes": routing,
              "render_tool": RENDER, "preparation": preparation, "target_used": False, **FLAGS}
    return plan, report



AUDIT = "A7_OPERATOR_TRAJECTORY_AUDIT_V1"
MAX_TRAJECTORY = 2 * 1024 * 1024
FAILURES = frozenset(("http_error", "transport_error", "dependency_unavailable",
                     "io_or_image_error", "contract_rejected", "unexpected_error"))


def _hash(value):
    require(isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value),
            "invalid digest")
    return value


def _read_bounded(path, limit):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), "expected regular input file")
    with path.open("rb") as stream:
        raw = stream.read(limit + 1)
    require(len(raw) <= limit, "input exceeds audit budget")
    return raw


def audit_trajectory(raw, artifacts=None):
    """Verify a V1 journal as a legal execution prefix, never as a training label.

    A valid chain is not proof that the calls occurred. Optionally cross-check
    saved candidate files, without contacting the Dataset or writing anything.
    """
    require(isinstance(raw, bytes) and len(raw) <= MAX_TRAJECTORY, "invalid journal size")
    # A torn final line is not a complete event. Never repair or accept it as success.
    lines = raw.split(b"\n")
    torn = bool(lines.pop())
    require(len(lines) <= 100, "too many events")
    rows = []
    prev, elapsed = None, -1
    for i, line in enumerate(lines):
        require(0 < len(line) < MAX_EVENT, "invalid event size")
        row = strict_json(line)
        fields(row, ("schema", "sequence", "previous_sha256", "event",
                     "elapsed_ns", "data", "training_approved", "event_sha256"))
        require(row["schema"] == JOURNAL and type(row["sequence"]) is int
                and row["sequence"] == i and row["previous_sha256"] == prev
                and row["training_approved"] is False
                and type(row["elapsed_ns"]) is int and row["elapsed_ns"] >= max(elapsed, 0)
                and isinstance(row["data"], dict), "invalid journal chain")
        prev = _hash(row["event_sha256"])
        require(prev == digest({k: v for k, v in row.items() if k != "event_sha256"}),
                "event digest mismatch")
        elapsed = row["elapsed_ns"]
        rows.append(row)

    result = {"schema": AUDIT, "journal_sha256": hashlib.sha256(raw).hexdigest(),
              "last_event_sha256": prev, "events": len(rows), "status": "incomplete",
              "plan_sha256": None, "phase": None, "failure": None,
              "verified_layers": 0, "tool_calls": 0, "artifacts_verified": False,
              "torn_tail": torn, "training_eligible": False, "target_used": False, **FLAGS}
    if not rows:
        require(artifacts is None, "no candidate can be verified for an empty journal")
        return result
    first = rows[0]
    require(first["event"] == "attempt_started", "missing attempt start")
    data = first["data"]
    fields(data, ("plan_sha256", "plan", "learned_policy", "target_used"))
    plan = data["plan"]
    sha = validate(plan)
    require(data["plan_sha256"] == sha and data["learned_policy"] is False
            and data["target_used"] is False, "invalid attempt start")
    result.update(plan_sha256=sha, phase="plan_validated")
    expected = []
    ordinal = 0

    def step(event, **data):
        expected.append((event, data))

    def tool(endpoint, request_sha):
        nonlocal ordinal
        step("tool_started", ordinal=ordinal, endpoint=endpoint, request_sha256=request_sha)
        step("tool_returned", ordinal=ordinal, endpoint=endpoint,
             request_sha256=request_sha, response_sha256=None)
        ordinal += 1

    step("phase", phase="capabilities")
    tool(CAPABILITIES, digest(None))
    step("capabilities_verified", families=sorted({l["family"] for l in plan["layers"]}),
         size=plan["size"], supersample=plan["supersample"])
    for layer in plan["layers"]:
        step("phase", phase="author_layer", layer_id=layer["id"], family=layer["family"])
        tool(AUTHOR, digest({"schema": GEOMETRY, "kernel": "foundation",
                            "source": {"family": layer["family"], "parameters": layer["parameters"]}}))
        step("layer_verified", layer_id=layer["id"], family=layer["family"], program_sha256=None)
    step("phase", phase="render", recipe_sha256=None)
    tool(RENDER, None)
    step("phase", phase="verify_preview")
    step("preview_verified", size=plan["size"], png_sha256=None, png_bytes=None, recipe_sha256=None)
    step("attempt_finished", status="review_required", plan_sha256=sha,
         recipe_sha256=None, png_sha256=None, **FLAGS)

    recipe_sha, png_sha, png_bytes = None, None, None
    verified_programs, returned = [], []
    cursor = 0
    for row in rows[1:]:
        event, data = row["event"], row["data"]
        require(result["status"] == "incomplete", "event after terminal")
        if event == "attempt_failed":
            fields(data, ("phase", "failure", "plan_sha256", *FLAGS))
            require(data["phase"] == result["phase"] and data["failure"] in FAILURES
                    and data["plan_sha256"] == sha
                    and all(data[k] is False for k in FLAGS), "invalid failure terminal")
            result.update(status="failed", failure=data["failure"])
            continue
        require(cursor < len(expected), "unexpected extra event")
        name, spec = expected[cursor]
        require(event == name, "unexpected event order")
        fields(data, spec)
        for k, v in spec.items():
            if v is None and k.endswith("_sha256"):
                _hash(data[k])
            elif v is None and k == "png_bytes":
                require(type(data[k]) is int and 0 < data[k] <= MAX_JSON, "invalid PNG length")
            else:
                # Canonical comparison distinguishes booleans from integers.
                require(canonical(data[k]) == canonical(v), "event data mismatch")
        cursor += 1
        if event == "phase":
            result["phase"] = data["phase"]
            if data["phase"] == "render":
                recipe_sha = data["recipe_sha256"]
        elif event in ("tool_started", "tool_returned"):
            if data["endpoint"] == RENDER:
                require(data["request_sha256"] == recipe_sha, "render request mismatch")
            if event == "tool_started":
                result["tool_calls"] += 1
            else:
                returned.append({k: v for k, v in data.items() if k != "ordinal"})
        elif event == "layer_verified":
            verified_programs.append(data["program_sha256"])
            result["verified_layers"] += 1
        elif event == "preview_verified":
            require(data["recipe_sha256"] == recipe_sha, "preview recipe mismatch")
            png_sha, png_bytes = data["png_sha256"], data["png_bytes"]
        elif event == "attempt_finished":
            require(data["recipe_sha256"] == recipe_sha and data["png_sha256"] == png_sha,
                    "terminal digest mismatch")
            result["status"] = "review_required"

    if torn:
        require(result["status"] == "incomplete", "data after terminal")
    if artifacts is not None:
        require(result["status"] == "review_required", "candidate requires successful terminal")
        root = Path(artifacts)
        require(root.is_dir() and not root.is_symlink(), "invalid candidate directory")
        saved_plan = strict_json(_read_bounded(root / "plan.json", MAX_JSON))
        recipe = strict_json(_read_bounded(root / "recipe.json", MAX_JSON))
        receipt = strict_json(_read_bounded(root / "receipt.json", MAX_JSON))
        png = _read_bounded(root / "candidate.png", MAX_JSON)
        require(canonical(saved_plan) == canonical(plan) and digest(recipe) == recipe_sha,
                "saved plan/recipe mismatch")
        fields(recipe, ("schema", "size", "supersample", "layers"))
        require(recipe["schema"] == COMPOSITION and recipe["size"] == plan["size"]
                and recipe["supersample"] == plan["supersample"]
                and isinstance(recipe["layers"], list) and len(recipe["layers"]) == len(plan["layers"]),
                "invalid saved recipe")
        for layer, source, program_sha in zip(recipe["layers"], plan["layers"], verified_programs):
            fields(layer, (set(source) - {"parameters"}) | {"program"})
            require(canonical({k: v for k, v in layer.items() if k != "program"}) ==
                    canonical({k: v for k, v in source.items() if k != "parameters"})
                    and digest(layer["program"]) == program_sha, "saved layer mismatch")
        require(receipt.get("schema") == "A7_DATASET_OPERATOR_RECEIPT_V1"
                and receipt.get("status") == "review_required" and receipt.get("mode") == "explicit_plan"
                and receipt.get("learned_policy") is False and receipt.get("target_used") is False
                and receipt.get("plan_sha256") == sha and receipt.get("recipe_sha256") == recipe_sha
                and receipt.get("png_sha256") == png_sha and receipt.get("trace") == returned
                and all(receipt.get(k) is False for k in FLAGS), "saved receipt mismatch")
        require(len(png) == png_bytes and hashlib.sha256(png).hexdigest() == png_sha,
                "saved PNG mismatch")
        from PIL import Image
        with Image.open(io.BytesIO(png)) as im:
            require(im.format == "PNG" and im.mode == "RGBA"
                    and im.size == (plan["size"], plan["size"]), "invalid saved PNG")
            im.load()
            require(im.getchannel("A").getbbox() is not None, "empty saved candidate")
        result["artifacts_verified"] = True
    return result



FEEDBACK = "A7_OPERATOR_FEEDBACK_V1"
FEEDBACK_RECORD = "A7_OPERATOR_FEEDBACK_RECORD_V1"
CORRECTION = "A7_OPERATOR_CORRECTION_PAIR_V1"
REVIEW_CATEGORIES = frozenset(("geometry", "placement", "paint", "visibility",
                               "composition", "technical", "other"))


def record_feedback(raw, feedback, artifacts=None):
    """Bind explicit reviewer observations and a proposed patch to audited evidence.

    No inferred reward, automatic approval, network access or model mutation.
    A proposed revision is a new plan, never an edit of the original attempt.
    """
    audit = audit_trajectory(raw, artifacts)
    require(audit["status"] in ("failed", "review_required"), "completed attempt required")
    require(audit["status"] == "failed" or audit["artifacts_verified"],
            "visual review requires verified candidate files")
    fields(feedback, ("schema", "journal_sha256", "verdict", "observations", "changes"))
    require(feedback["schema"] == FEEDBACK and feedback["journal_sha256"] == audit["journal_sha256"],
            "feedback source mismatch")
    require(len(canonical(feedback)) <= 65536, "feedback budget exceeded")
    feedback = strict_json(canonical(feedback))
    verdict = feedback["verdict"]
    require(verdict in ("accept", "revise", "reject"), "invalid verdict")
    require(audit["status"] != "failed" or verdict != "accept", "failed attempt cannot be accepted")
    plan = strict_json(raw.split(b"\n", 1)[0])["data"]["plan"]
    original = strict_json(canonical(plan))
    layers = {l["id"]: l for l in plan["layers"]}
    observations = feedback["observations"]
    require(isinstance(observations, list) and 1 <= len(observations) <= 32,
            "explicit observations required")
    for obs in observations:
        fields(obs, ("layer_id", "category", "note"))
        require(obs["layer_id"] is None or (isinstance(obs["layer_id"], str)
                and obs["layer_id"] in layers), "unknown observation layer")
        require(obs["category"] in REVIEW_CATEGORIES, "invalid observation category")
        require(isinstance(obs["note"], str) and 0 < len(obs["note"].strip()) <= 1000,
                "invalid observation note")
        if audit["status"] == "failed":
            require(obs["category"] == "technical", "failed attempt supports technical feedback only")
    changes = feedback["changes"]
    require(isinstance(changes, list) and len(changes) <= 16
            and bool(changes) == (verdict == "revise"), "revision requires explicit changes")
    seen = set()
    allowed = {"parameters", "style", "offset", "opacity", "visible"}
    for change in changes:
        fields(change, ("layer_id", "replace"))
        ident, patch = change["layer_id"], change["replace"]
        require(isinstance(ident, str) and ident in layers and ident not in seen,
                "invalid or duplicate correction layer")
        seen.add(ident)
        require(isinstance(patch, dict) and patch and set(patch) <= allowed,
                "unsupported correction fields")
        layer = layers[ident]
        require(any(canonical(layer[k]) != canonical(v) for k, v in patch.items()),
                "no-op correction")
        layer.update(patch)
        # Family remains fixed; exact parameter key contract is checked here.
        keys = next((keys for _, family, keys in ROUTES if family == layer["family"]), None)
        require(keys is not None, "unsupported correction family")
        fields(layer["parameters"], keys)
        if layer["family"] in ("point", "segment", "polyline", "quadratic", "cubic"):
            require(layer["style"]["fill"] is None and layer["style"]["stroke"] is not None,
                    "open geometry requires stroke and no fill")
    revised = plan if verdict == "revise" else None
    revised_sha = validate(revised) if revised is not None else None
    require(revised_sha is None or revised_sha != audit["plan_sha256"], "no-op revision")
    record = {"schema": FEEDBACK_RECORD, "source_journal_sha256": audit["journal_sha256"],
              "source_plan_sha256": audit["plan_sha256"], "source_audit_sha256": digest(audit),
              "source_status": audit["status"], "source_artifacts_verified": audit["artifacts_verified"],
              "feedback_sha256": digest(feedback), "feedback": feedback,
              "revision_plan_sha256": revised_sha, "original_plan": original,
              "revision_plan": revised, "reviewer_claim": "explicit_unverified",
              "training_eligible": False, "target_used": False, **FLAGS}
    return record


def link_correction(raw, feedback, retry_raw, artifacts=None, retry_artifacts=None):
    """Recompute the original feedback and verify a new attempt of exactly that revision."""
    record = record_feedback(raw, feedback, artifacts)
    require(record["revision_plan_sha256"] is not None, "revision feedback required")
    retry = audit_trajectory(retry_raw, retry_artifacts)
    require(retry["status"] in ("failed", "review_required"), "completed retry required")
    require(retry["journal_sha256"] != record["source_journal_sha256"]
            and retry["plan_sha256"] == record["revision_plan_sha256"], "retry plan mismatch")
    require(retry["status"] == "failed" or retry["artifacts_verified"],
            "retry candidate files required")
    return {"schema": CORRECTION, "feedback_record_sha256": digest(record),
            "source_journal_sha256": record["source_journal_sha256"],
            "source_plan_sha256": record["source_plan_sha256"],
            "retry_journal_sha256": retry["journal_sha256"],
            "retry_plan_sha256": retry["plan_sha256"], "retry_audit_sha256": digest(retry),
            "source_status": record["source_status"], "retry_status": retry["status"],
            "retry_artifacts_verified": retry["artifacts_verified"],
            "improvement_verified": False, "training_eligible": False,
            "target_used": False, **FLAGS}



COMPARISON = "A7_OPERATOR_CORRECTION_EVALUATION_V1"
CRITERIA = "A7_OPERATOR_CORRECTION_CRITERIA_V1"
IMAGE_METRICS = frozenset(("alpha_coverage", "alpha_mean", "bbox_center_x",
                           "bbox_center_y", "bbox_width", "bbox_height"))


def _candidate_metrics(raw, artifacts):
    """Read the same PNG bound to the audited terminal, not a replacement image."""
    from PIL import Image
    terminal = strict_json(raw.splitlines()[-1])["data"]
    png = _read_bounded(Path(artifacts) / "candidate.png", MAX_JSON)
    require(hashlib.sha256(png).hexdigest() == terminal["png_sha256"], "candidate changed")
    with Image.open(io.BytesIO(png)) as im:
        require(im.format == "PNG" and im.mode == "RGBA", "invalid comparison image")
        im.load()
        alpha = im.getchannel("A")
        w, h = im.size
        bounds = alpha.getbbox()
        require(bounds is not None, "empty comparison image")
        x0, y0, x1, y1 = bounds
        hist = alpha.histogram()
        metrics = {"alpha_coverage": (w*h-hist[0])/(w*h),
                   "alpha_mean": sum(i*n for i, n in enumerate(hist))/(255*w*h),
                   "bbox_center_x": (x0+x1)/(2*w), "bbox_center_y": (y0+y1)/(2*h),
                   "bbox_width": (x1-x0)/w, "bbox_height": (y1-y0)/h}
        # Premultiplied RGB makes invisible RGB irrelevant to visual differences.
        data = im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
        pixels = [(r*a, g*a, b*a, a*255) for r, g, b, a in data]
    return metrics, pixels


def evaluate_correction(raw, feedback, retry_raw, criteria, artifacts=None, retry_artifacts=None):
    """Compare an audited revision with explicit scalar requirements, never a target image.

    Technical recovery and measurable geometry are separate. No inferred artistic
    reward, causal attribution, training approval, or automatic promotion.
    """
    pair = link_correction(raw, feedback, retry_raw, artifacts, retry_artifacts)
    fields(criteria, ("schema", "source_journal_sha256", "feedback_sha256", "metrics"))
    require(criteria["schema"] == CRITERIA
            and criteria["source_journal_sha256"] == pair["source_journal_sha256"]
            and criteria["feedback_sha256"] == digest(feedback), "criteria binding mismatch")
    rules = criteria["metrics"]
    require(isinstance(rules, list) and len(rules) <= len(IMAGE_METRICS), "invalid metrics budget")
    seen = set()
    for rule in rules:
        fields(rule, ("metric", "desired", "tolerance"))
        metric = rule["metric"]
        require(isinstance(metric, str) and metric in IMAGE_METRICS and metric not in seen,
                "unsupported or duplicate metric")
        seen.add(metric)
        require(all(type(rule[k]) in (int, float) and 0 <= rule[k] <= 1
                    for k in ("desired", "tolerance")), "invalid metric bounds")
    source_ok = pair["source_status"] == "review_required"
    retry_ok = pair["retry_status"] == "review_required"
    technical = ("both_completed" if source_ok and retry_ok else
                 "recovered" if retry_ok else "regressed" if source_ok else "both_failed")
    report = {"schema": COMPARISON, "pair_sha256": digest(pair), "criteria_sha256": digest(criteria),
              "source_journal_sha256": pair["source_journal_sha256"],
              "retry_journal_sha256": pair["retry_journal_sha256"],
              "technical_outcome": technical, "metric_outcome": "unavailable",
              "metrics": [], "image_difference": None, "source_metrics": None,
              "retry_metrics": None, "criteria_precommitted_verified": False,
              "artistic_improvement_verified": False, "training_eligible": False,
              "target_used": False, **FLAGS}
    if not (source_ok and retry_ok):
        return report
    before, before_pixels = _candidate_metrics(raw, artifacts)
    after, after_pixels = _candidate_metrics(retry_raw, retry_artifacts)
    require(len(before_pixels) == len(after_pixels), "comparison size mismatch")
    report.update(source_metrics=before, retry_metrics=after,
                  image_difference={
                      "changed_pixel_fraction": sum(a != b for a, b in zip(before_pixels, after_pixels))/len(before_pixels),
                      "premultiplied_rgba_mae": sum(abs(x-y) for a, b in zip(before_pixels, after_pixels)
                                                    for x, y in zip(a, b))/(len(before_pixels)*4*255**2)})
    if not rules:
        report["metric_outcome"] = "descriptive_only"
        return report
    # Error outside the declared tolerance band. An in-band change is not a gain.
    for rule in rules:
        m, desired, tol = rule["metric"], rule["desired"], rule["tolerance"]
        old = max(0., abs(before[m]-desired)-tol)
        new = max(0., abs(after[m]-desired)-tol)
        direction = "improved" if old-new > 1e-9 else "regressed" if new-old > 1e-9 else "unchanged"
        report["metrics"].append({**rule, "before": before[m], "after": after[m],
                                  "before_error": old, "after_error": new, "direction": direction})
    directions = {m["direction"] for m in report["metrics"]}
    report["metric_outcome"] = ("mixed" if {"improved", "regressed"} <= directions else
                                "regressed" if "regressed" in directions else
                                "improved" if "improved" in directions else "unchanged")
    return report



DECISION_PROPOSAL = "A7_OPERATOR_DECISION_PROPOSAL_V1"


def propose_correction(context, layer_id, model, expected_sha):
    """Use a pinned experimental checkpoint; never apply or invent a patch."""
    from . import operator_decision_training as trainer
    require(digest(model) == _hash(expected_sha), "decision model digest mismatch")
    fields(model, ("schema", "algorithm", "inventory_sha256", "review_sha256",
                   "trainer_sha256", "train_samples", "stats", "margin",
                   "automatic_execution", "reviewer_identity_verified", *FLAGS))
    require(model["schema"] == trainer.MODEL and model["algorithm"] == "categorical_naive_bayes_v1"
            and model["trainer_sha256"] == hashlib.sha256(Path(trainer.__file__).read_bytes()).hexdigest()
            and model["margin"] == trainer.MARGIN and model["automatic_execution"] is False
            and model["reviewer_identity_verified"] is False
            and all(model[k] is False for k in FLAGS), "incompatible decision model")
    for key in ("inventory_sha256", "review_sha256"):
        _hash(model[key])
    samples = model["train_samples"]
    require(isinstance(samples, list) and trainer.MIN_ROWS["train"] <= len(samples) <= 256
            and samples == sorted(set(samples)), "invalid training sample identities")
    for sha in samples:
        _hash(sha)
    stats = model["stats"]
    fields(stats, ("class_counts", "vocab", "counts"))
    prior, vocab, counts = stats["class_counts"], stats["vocab"], stats["counts"]
    require(isinstance(prior, dict) and 2 <= len(prior) <= len(trainer.ACTIONS)
            and set(prior) <= set(trainer.ACTIONS)
            and all(type(n) is int and 1 <= n <= len(samples) for n in prior.values())
            and sum(prior.values()) == len(samples), "invalid class counts")
    fields(counts, prior)
    require(isinstance(vocab, list) and len(vocab) == 5, "invalid model vocabulary")
    allowed = ({f for _, f, _ in ROUTES}, REVIEW_CATEGORIES, None,
               {"visible", "hidden"}, {"single", "multiple"})
    for i, values in enumerate(vocab):
        require(isinstance(values, list) and 1 <= len(values) <= 64
                and all(isinstance(v, str) for v in values)
                and values == sorted(set(values)), "invalid vocabulary entries")
        if i == 2:
            for value in values:
                terms = value.split(",")
                require(value == "none" or (terms == sorted(set(terms))
                        and set(terms) <= IMAGE_METRICS), "invalid metric vocabulary")
        else:
            require(set(values) <= allowed[i], "unexpected vocabulary")
    for action, vectors in counts.items():
        require(isinstance(vectors, list) and len(vectors) == 5, "invalid count vectors")
        for i, vector in enumerate(vectors):
            require(isinstance(vector, dict) and set(vector) <= set(vocab[i])
                    and all(type(n) is int and 1 <= n <= prior[action] for n in vector.values())
                    and sum(vector.values()) == prior[action], "invalid feature counts")
    for i, values in enumerate(vocab):
        require(set(values) == set().union(*(set(v[i]) for v in counts.values())),
                "unused model vocabulary")
    require(len(canonical(context)) <= 131072, "decision context exceeds budget")
    x = trainer.features(context, layer_id)
    result = trainer._predict(stats, x)
    return {"schema": DECISION_PROPOSAL, "model_sha256": expected_sha,
            "context_sha256": digest(context), "layer_id": layer_id,
            "features": list(x), "action": result["action"], "reason": result["reason"],
            "scores": result["scores"], "fixed_rule_action": trainer.RULES.get(x[1]),
            "execution_authorized": False, "target_used": False, **FLAGS}


def prepare_decision_campaign():
    """Predeclare a small balanced, deterministic set of real-render experiments."""
    from . import operator_experience_corpus as corpus
    # Groups are fixed before seeing outcomes; proportions deliberately oversample holdouts.
    quotas = {"train": 12, "validation": 4, "test": 4}
    groups = {s: [] for s in corpus.SPLITS}
    for i in range(10000):
        group = f"operator-pilot-01-{i:04d}"
        split = corpus.split_for(group)
        if len(groups[split]) < quotas[split]:
            groups[split].append(group)
        if all(len(groups[s]) == quotas[s] for s in quotas):
            break
    require(all(len(groups[s]) == quotas[s] for s in quotas), "group allocation failed")
    cases = []
    for index, (split, group) in enumerate((s, g) for s in corpus.SPLITS for g in groups[s]):
        family = "circle" if index % 2 == 0 else "ellipse"
        radius = round(.115 + index * .003, 3)
        params = ({"center": [.40, .50], "radius": radius} if family == "circle" else
                  {"center": [.40, .50], "radii": [radius, .095], "angle": 0})
        plan = {"schema": PLAN, "intent": "controlled geometry correction pilot",
                "size": 96, "supersample": 2, "layers": [
                    {"id": "shape", "family": family, "parameters": params,
                     "style": {"fill": [30 + index * 9, 110, 180, 255],
                               "stroke": None, "stroke_width": 0},
                     "offset": [0, 0], "opacity": 1, "visible": True}]}
        enlarged = strict_json(canonical(params))
        if family == "circle":
            enlarged["radius"] = round(radius + .045, 3)
        else:
            enlarged["radii"][0] = round(radius + .045, 3)
        for action, category, replacement, metric, desired in (
                ("offset", "placement", {"offset": [.20, 0]}, "bbox_center_x", .60),
                ("parameters", "geometry", {"parameters": enlarged}, "bbox_width",
                 round(2*(radius+.045), 3))):
            case = {"id": group + "-" + action, "group_id": group, "split": split,
                    "plan": plan, "plan_sha256": validate(plan),
                    "observation": {"layer_id": "shape", "category": category,
                                    "note": "Controlled requirement mismatch; verify the actual image."},
                    "proposed_change": {"layer_id": "shape", "replace": replacement},
                    "criteria": [{"metric": metric, "desired": desired, "tolerance": .025}]}
            cases.append({**case, "case_sha256": digest(case)})
    return {"schema": "A7_OPERATOR_DECISION_CAMPAIGN_V1", "cases": cases,
            "purpose": "integration_regression", "learned_gain_benchmark": False,
            "groups": quotas, "counts": {s: 2*n for s, n in quotas.items()},
            "executed": False, "training_eligible": False, **FLAGS}



PARAMETER_REQUEST = "A7_OPERATOR_PARAMETER_REQUEST_V1"
PARAMETER_PROPOSAL = "A7_OPERATOR_PARAMETER_PROPOSAL_V1"


def propose_parameters(raw, artifacts, request):
    """One analytic correction from a verified source PNG and a declared scalar goal.

    Limited to one filled, visible, unrotated circle/ellipse. No target image,
    learned weights, clipping workaround, network request or auto-execution.
    """
    audit = audit_trajectory(raw, artifacts)
    require(audit["artifacts_verified"], "verified source candidate required")
    fields(request, ("schema", "source_journal_sha256", "layer_id", "action", "metric",
                     "desired", "tolerance"))
    require(request["schema"] == PARAMETER_REQUEST
            and request["source_journal_sha256"] == audit["journal_sha256"],
            "parameter request binding mismatch")
    action, metric = request["action"], request["metric"]
    allowed = {"offset": ("bbox_center_x", "bbox_center_y"),
               "parameters": ("bbox_width", "bbox_height")}
    require(action in allowed and metric in allowed[action], "unsupported action/metric")
    desired, tolerance = request["desired"], request["tolerance"]
    require(all(type(v) in (int, float) and 0 <= v <= 1 for v in (desired, tolerance)),
            "invalid scalar requirement")
    plan = strict_json(raw.splitlines()[0])["data"]["plan"]
    require(len(plan["layers"]) == 1, "parameter pilot requires a single layer")
    layer = plan["layers"][0]
    family = layer["family"]
    require(layer["id"] == request["layer_id"] and family in ("circle", "ellipse")
            and layer["visible"] and layer["opacity"] == 1
            and layer["style"]["fill"] is not None and layer["style"]["stroke"] is None,
            "unsupported layer for analytic parameter proposal")
    def geometry(current):
        params = current["parameters"]
        fields(params, ("center", "radius") if family == "circle" else ("center", "radii", "angle"))
        if family == "ellipse":
            require(type(params["angle"]) in (int, float) and params["angle"] == 0,
                    "rotated ellipses require another solver")
        center = params["center"]
        radii = [params["radius"]]*2 if family == "circle" else params["radii"]
        for vector in (center, radii):
            require(isinstance(vector, list) and len(vector) == 2
                    and all(type(v) in (int, float) and 0 < v < 1 for v in vector),
                    "invalid normalized geometry")
        rendered = [c+o for c,o in zip(center, current["offset"])]
        for c,r,v in zip(center, radii, rendered):
            require(.01 <= c-r and c+r <= .99, "source geometry outside authoring margin")
            require(r >= 2/plan["size"] and 2/plan["size"] <= v-r
                    and v+r <= 1-2/plan["size"], "clipped or undersized geometry")
        return {"bbox_center_x": rendered[0], "bbox_center_y": rendered[1],
                "bbox_width": 2*radii[0], "bbox_height": 2*radii[1]}

    ideal = geometry(layer)
    measured, _ = _candidate_metrics(raw, artifacts)
    # Refuse unexpected renderer behavior, rather than correcting the wrong object.
    require(all(abs(measured[k]-v) <= 4/plan["size"] for k,v in ideal.items()),
            "source PNG inconsistent with supported geometry")
    report = {"schema": PARAMETER_PROPOSAL, "source_journal_sha256": audit["journal_sha256"],
              "source_plan_sha256": audit["plan_sha256"], "request_sha256": digest(request),
              "source_metrics": measured, "source_ideal_geometry": ideal,
              "method": "analytic_bbox_residual_v1", "learned_parameters": False,
              "execution_authorized": False, "training_eligible": False,
              "target_used": False, **FLAGS}
    residual = desired-measured[metric]
    if abs(residual) <= tolerance:
        return {**report, "status": "already_within_tolerance", "change": None,
                "candidate_plan": None, "candidate_plan_sha256": None,
                "candidate_ideal_geometry": None}
    candidate = strict_json(canonical(plan))
    new = candidate["layers"][0]
    axis = 0 if metric in ("bbox_center_x", "bbox_width") else 1
    if action == "offset":
        require(abs(residual) <= .25, "translation exceeds pilot step; review required")
        new["offset"][axis] += residual
    else:
        delta = residual/2
        require(abs(delta) <= .125, "radius correction exceeds pilot step; review required")
        if family == "circle":
            new["parameters"]["radius"] += delta
        else:
            new["parameters"]["radii"][axis] += delta
    candidate_sha = validate(candidate)
    predicted = geometry(new)
    require(abs(predicted[metric]-ideal[metric]-residual) <= 1e-9,
            "analytic residual inconsistent")
    change = {"layer_id": layer["id"], "replace": {action: new[action]}}
    return {**report, "status": "proposal_requires_render", "change": change,
            "candidate_plan": candidate, "candidate_plan_sha256": candidate_sha,
            "candidate_ideal_geometry": predicted}



RELATION_REQUEST = "A7_OPERATOR_RELATION_REQUEST_V1"
RELATION_REQUEST_V2 = "A7_OPERATOR_RELATION_REQUEST_V2"
AREA_RELATIONS = ("inside_rectangle", "rectangle_overlap", "rectangle_contact_after",
                  "rectangle_contact_before")
RELATION_PROPOSAL = "A7_OPERATOR_RELATION_PROPOSAL_V1"
RELATION_EVALUATION = "A7_OPERATOR_RELATION_EVALUATION_V1"


def _relation_boxes(plan, recipe):
    """Continuous, axis-aligned bounds, verified against authored commands.

    Bounds describe geometry, not visible pixels, occlusion or surface contact.
    """
    boxes = {}
    for layer, authored in zip(plan["layers"], recipe["layers"]):
        family, params = layer["family"], layer["parameters"]
        require(family in ("rectangle", "circle", "ellipse")
                and layer["visible"] and layer["opacity"] == 1
                and layer["style"]["fill"] is not None
                and layer["style"]["fill"][3] == 255
                and layer["style"]["stroke"] is None,
                "relation pilot requires opaque filled axis-aligned primitives")
        def pair(value):
            require(isinstance(value, list) and len(value) == 2
                    and all(type(v) in (float, int) and 0 < v < 1 for v in value),
                    "invalid geometry vector")
            return value
        def length(value):
            require(type(value) in (float, int) and 0 < value < 1, "invalid geometry length")
            return value
        if family == "rectangle":
            fields(params, ("origin", "width", "height"))
            x,y = pair(params["origin"])
            w,h = length(params["width"]), length(params["height"])
            bounds = [x,y,x+w,y+h]
            commands = [{"op": "rect", "args": [x,y,w,h]}]
        else:
            fields(params, ("center", "radius") if family == "circle"
                   else ("center", "radii", "angle"))
            x,y = pair(params["center"])
            if family == "circle":
                rx = ry = length(params["radius"])
                args = [x,y,rx,0,6.283185307179586,False]
                name = "arc"
            else:
                require(type(params["angle"]) in (int,float) and params["angle"] == 0,
                        "rotated ellipse outside relation pilot")
                rx,ry = pair(params["radii"])
                args = [x,y,rx,ry,0,0,6.283185307179586,False]
                name = "ellipse"
            bounds = [x-rx,y-ry,x+rx,y+ry]
            commands = [{"op": name, "args": args}, {"op": "closePath", "args": []}]
        program = authored["program"]
        fields(program, ("schema", "coordinates", "commands"))
        require(program["schema"] == PROGRAM
                and program["coordinates"] == "normalized_xy_y_down"
                and program["commands"] == commands, "authored program differs from source geometry")
        require(all(.01 <= v <= .99 for v in bounds), "outside authoring margin")
        margin = 2/plan["size"]
        require(bounds[2]-bounds[0] >= 2*margin and bounds[3]-bounds[1] >= 2*margin,
                "undersized relation geometry")
        ox,oy = layer["offset"]
        rendered = [bounds[0]+ox,bounds[1]+oy,bounds[2]+ox,bounds[3]+oy]
        require(all(margin <= v <= 1-margin for v in rendered), "clipped relation geometry")
        boxes[layer["id"]] = rendered
    return boxes


def _axis_overlap(a, b, i):
    # Signed shared extent: negative indicates a gap on this axis.
    return min(a[i+2], b[i+2])-max(a[i], b[i])


def _contact_gap(moving, anchor, rule):
    i = 0 if rule["axis"] == "x" else 1
    return (moving[i]-anchor[i+2] if rule["kind"] == "rectangle_contact_after"
            else anchor[i]-moving[i+2])


def _relation_error(boxes, request, rule, value):
    if rule["kind"] not in AREA_RELATIONS:
        return max(0., abs(value-rule["desired"])-rule["tolerance"])
    # V2 area relations specify a minimum, never an equality target.
    minimum = max(0., rule["desired"]-rule["tolerance"])
    error = max(0., minimum-value)
    if rule["kind"].startswith("rectangle_contact_"):
        error = max(error, abs(_contact_gap(boxes[request["moving_layer"]],
                                           boxes[rule["anchor_layer"]], rule)))
    return error


def _relation_values(boxes, request):
    moving = boxes[request["moving_layer"]]
    values = []
    for rule in request["relations"]:
        anchor = boxes[rule["anchor_layer"]]
        i = 0 if rule["axis"] == "x" else 1
        if rule["kind"] == "center_delta":
            value = (moving[i]+moving[i+2]-anchor[i]-anchor[i+2])/2
        elif rule["kind"] == "gap_after":
            value = moving[i]-anchor[i+2]
        elif rule["kind"] == "gap_before":
            value = anchor[i]-moving[i+2]
        elif rule["kind"] == "inside_rectangle":
            value = min(moving[0]-anchor[0], moving[1]-anchor[1],
                        anchor[2]-moving[2], anchor[3]-moving[3])
        elif rule["kind"] == "rectangle_overlap":
            value = min(_axis_overlap(moving,anchor,j) for j in (0,1))
        else:
            value = _axis_overlap(moving,anchor,1-i)
        values.append(value)
    return values


def propose_relations(raw, artifacts, request):
    """One moving layer, fixed anchors; solve the intersection of translation bands."""
    audit = audit_trajectory(raw, artifacts)
    require(audit["artifacts_verified"], "verified source candidate required")
    fields(request, ("schema", "source_journal_sha256", "moving_layer", "relations"))
    require(request["schema"] in (RELATION_REQUEST, RELATION_REQUEST_V2)
            and request["source_journal_sha256"] == audit["journal_sha256"],
            "relation request binding mismatch")
    plan = strict_json(raw.splitlines()[0])["data"]["plan"]
    recipe = strict_json(_read_bounded(Path(artifacts)/"recipe.json", MAX_JSON))
    require(digest(recipe) == strict_json(raw.splitlines()[-1])["data"]["recipe_sha256"],
            "recipe changed after audit")
    boxes = _relation_boxes(plan, recipe)
    moving = request["moving_layer"]
    require(isinstance(moving,str) and moving in boxes and len(boxes) >= 2,
            "unknown moving layer or missing anchors")
    rules = request["relations"]
    require(isinstance(rules,list) and 1 <= len(rules) <= 12, "invalid relation budget")
    seen = set()
    families = {l["id"]: l["family"] for l in plan["layers"]}
    for rule in rules:
        fields(rule, ("anchor_layer", "axis", "kind", "desired", "tolerance"))
        anchor,axis,kind = rule["anchor_layer"],rule["axis"],rule["kind"]
        require(isinstance(anchor,str) and anchor in boxes and anchor != moving,
                "unknown relation anchor")
        if kind in AREA_RELATIONS:
            require(request["schema"] == RELATION_REQUEST_V2 and families[anchor] == "rectangle",
                    "area relation requires V2 and rectangular anchor")
            if kind == "inside_rectangle":
                require(axis == "xy", "containment requires both axes")
            elif kind == "rectangle_overlap":
                require(axis == "xy" and families[moving] == "rectangle",
                        "exact overlap requires two rectangles and both axes")
            else:
                require(axis in ("x","y") and families[moving] == "rectangle",
                        "edge contact requires two rectangles and contact axis")
        else:
            require(axis in ("x","y") and kind in ("center_delta","gap_after","gap_before"),
                    "unsupported relation")
        key = (anchor,axis,kind)
        require(key not in seen, "duplicate relation")
        seen.add(key)
        require(type(rule["desired"]) in (int,float)
                and (-1 if kind == "center_delta" else 0) <= rule["desired"] <= 1
                and type(rule["tolerance"]) in (int,float) and 0 <= rule["tolerance"] <= .1,
                "invalid relation target")
        if kind in AREA_RELATIONS and kind != "inside_rectangle":
            require(rule["desired"] > rule["tolerance"],
                    "overlap/contact requires strictly positive shared extent")
    values = _relation_values(boxes,request)
    margin = 2/plan["size"]
    box = boxes[moving]
    layer = next(l for l in plan["layers"] if l["id"] == moving)
    # Intersect constraints with authoring bounds, offset domain and step budget.
    limits = [[max(-.25,margin-box[i],-1-layer["offset"][i]),
               min(.25,1-margin-box[i+2],1-layer["offset"][i])] for i in (0,1)]
    def restrict(i, lo, hi):
        limits[i][0] = max(limits[i][0],lo)
        limits[i][1] = min(limits[i][1],hi)

    def overlap_interval(anchor, i, minimum):
        # If either rectangle is narrower than the requested shared extent,
        # no translation can satisfy the requirement.
        if min(box[i+2]-box[i],anchor[i+2]-anchor[i]) < minimum-1e-12:
            restrict(i,1.,-1.)
        else:
            restrict(i,anchor[i]+minimum-box[i+2],anchor[i+2]-minimum-box[i])

    for rule,value in zip(rules,values):
        i = 0 if rule["axis"] == "x" else 1
        kind = rule["kind"]
        anchor = boxes[rule["anchor_layer"]]
        minimum = max(0.,rule["desired"]-rule["tolerance"])
        if kind == "inside_rectangle":
            for j in (0,1):
                restrict(j,anchor[j]+minimum-box[j],anchor[j+2]-minimum-box[j+2])
        elif kind == "rectangle_overlap":
            for j in (0,1):
                overlap_interval(anchor,j,minimum)
        elif kind.startswith("rectangle_contact_"):
            gap = _contact_gap(box,anchor,rule)
            shift = -gap if kind == "rectangle_contact_after" else gap
            restrict(i,shift,shift)
            overlap_interval(anchor,1-i,minimum)
        else:
            sign = -1 if kind == "gap_before" else 1
            center = sign*(rule["desired"]-value)
            tol = rule["tolerance"]
            restrict(i,center-tol,center+tol)
    # Exact boundary constraints can differ by floating-point roundoff.
    # Only collapse numerical noise, never a substantive conflict.
    if request["schema"] == RELATION_REQUEST_V2:
        for interval in limits:
            if 0 < interval[0]-interval[1] <= 1e-12:
                interval[:] = [(interval[0]+interval[1])/2]*2
    report = {"schema": RELATION_PROPOSAL, "source_journal_sha256": audit["journal_sha256"],
              "source_plan_sha256": audit["plan_sha256"], "request_sha256": digest(request),
              "method": ("analytic_translation_band_v2" if request["schema"] == RELATION_REQUEST_V2
                         else "analytic_translation_band_v1"), "source_boxes": boxes,
              "source_values": values, "translation_intervals": limits,
              "learned_parameters": False, "pixel_relations_verified": False,
              "execution_authorized": False, "training_eligible": False, "target_used": False, **FLAGS}
    empty = {"change": None, "candidate_plan": None, "candidate_plan_sha256": None,
             "predicted_values": None}
    if any(lo > hi for lo,hi in limits):
        return {**report, **empty, "status": "infeasible_constraints"}
    # Smallest absolute translation satisfying every declared tolerance.
    delta = [max(lo,min(0.,hi)) for lo,hi in limits]
    if all(abs(d) <= 1e-12 for d in delta):
        return {**report, **empty, "status": "already_within_tolerance"}
    candidate = strict_json(canonical(plan))
    updated = next(l for l in candidate["layers"] if l["id"] == moving)
    updated["offset"] = [v+d for v,d in zip(updated["offset"],delta)]
    authored = strict_json(canonical(recipe))
    next(l for l in authored["layers"] if l["id"] == moving)["offset"] = updated["offset"]
    sha = validate(candidate)
    predicted_boxes = _relation_boxes(candidate,authored)
    predicted = _relation_values(predicted_boxes,request)
    require(all(_relation_error(predicted_boxes,request,r,v) <= 1e-9
                for v,r in zip(predicted,rules)), "inconsistent constraint solution")
    return {**report, "status": "proposal_requires_render",
            "change": {"layer_id": moving,"replace": {"offset": updated["offset"]}},
            "candidate_plan": candidate, "candidate_plan_sha256": sha,
            "predicted_values": predicted}


def evaluate_relations(raw, artifacts, request, retry_raw, retry_artifacts):
    """Verify the proposed plan was actually rendered, then measure authored geometry."""
    proposal = propose_relations(raw,artifacts,request)
    require(proposal["status"] == "proposal_requires_render", "no proposal to evaluate")
    retry = audit_trajectory(retry_raw,retry_artifacts)
    require(retry["artifacts_verified"] and retry["journal_sha256"] != proposal["source_journal_sha256"]
            and retry["plan_sha256"] == proposal["candidate_plan_sha256"], "retry does not match proposal")
    plan = strict_json(retry_raw.splitlines()[0])["data"]["plan"]
    recipe = strict_json(_read_bounded(Path(retry_artifacts)/"recipe.json",MAX_JSON))
    require(digest(recipe) == strict_json(retry_raw.splitlines()[-1])["data"]["recipe_sha256"],
            "retry recipe changed after audit")
    boxes = _relation_boxes(plan,recipe)
    values = _relation_values(boxes,request)
    comparisons = []
    for rule,before,after in zip(request["relations"],proposal["source_values"],values):
        old = _relation_error(proposal["source_boxes"],request,rule,before)
        new = _relation_error(boxes,request,rule,after)
        comparison = {**rule,"before":before,"after":after,
                      "before_error":old,"after_error":new}
        if rule["kind"].startswith("rectangle_contact_"):
            moving,anchor = request["moving_layer"],rule["anchor_layer"]
            comparison.update(before_contact_gap=_contact_gap(proposal["source_boxes"][moving],
                                                               proposal["source_boxes"][anchor],rule),
                              after_contact_gap=_contact_gap(boxes[moving],boxes[anchor],rule))
        comparisons.append(comparison)
    met = all(m["after_error"] <= 1e-9 for m in comparisons)
    return {"schema": RELATION_EVALUATION, "proposal_sha256": digest(proposal),
            "retry_journal_sha256": retry["journal_sha256"], "retry_plan_sha256": retry["plan_sha256"],
            "constraints_met_in_authored_geometry": met, "metrics": comparisons,
            "pixel_relations_verified": False, "artistic_improvement_verified": False,
            "training_eligible": False, "target_used": False, **FLAGS}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    check = sub.add_parser("check")
    graphics_check = sub.add_parser("check-graphics")
    graphics_run = sub.add_parser("execute-graphics")
    for command in (graphics_check, graphics_run):
        command.add_argument("--request", type=Path, required=True)
    graphics_run.add_argument("--request-sha", required=True)
    graphics_run.add_argument("--origin", required=True)
    graphics_run.add_argument("--output", type=Path, required=True)
    proposal = sub.add_parser("propose-correction")
    for key in ("context", "model", "output"):
        proposal.add_argument("--" + key, type=Path, required=True)
    proposal.add_argument("--model-sha", required=True)
    proposal.add_argument("--layer-id", required=True)
    relations = sub.add_parser("propose-relations")
    relation_eval = sub.add_parser("evaluate-relations")
    for command in (relations, relation_eval):
        for key in ("journal", "artifacts", "request", "output"):
            command.add_argument("--" + key, type=Path, required=True)
    for key in ("retry-journal", "retry-artifacts"):
        relation_eval.add_argument("--" + key, type=Path, required=True)
    parameter = sub.add_parser("propose-parameters")
    for key in ("journal", "artifacts", "request", "output"):
        parameter.add_argument("--" + key, type=Path, required=True)
    campaign = sub.add_parser("prepare-decision-campaign")
    campaign.add_argument("--output", type=Path, required=True)
    audit = sub.add_parser("audit-trajectory")
    audit.add_argument("--journal", type=Path, required=True)
    audit.add_argument("--artifacts", type=Path)
    audit.add_argument("--output", type=Path, required=True)
    review = sub.add_parser("record-feedback")
    pair = sub.add_parser("link-correction")
    comparison = sub.add_parser("evaluate-correction")
    for command in (review, pair, comparison):
        command.add_argument("--journal", type=Path, required=True)
        command.add_argument("--feedback", type=Path, required=True)
        command.add_argument("--artifacts", type=Path)
        command.add_argument("--output", type=Path, required=True)
    for command in (pair, comparison):
        command.add_argument("--retry-journal", type=Path, required=True)
        command.add_argument("--retry-artifacts", type=Path)
    comparison.add_argument("--criteria", type=Path, required=True)
    run = sub.add_parser("execute")
    prepare = sub.add_parser("prepare-foundation")
    for key in ("job", "model", "output"):
        prepare.add_argument("--" + key, type=Path, required=True)
    prepare.add_argument("--model-sha", required=True)
    goal_parser = sub.add_parser("prepare-goal")
    goal_parser.add_argument("--goal", type=Path, required=True)
    goal_parser.add_argument("--model", type=Path)
    goal_parser.add_argument("--model-sha")
    goal_parser.add_argument("--output", type=Path, required=True)
    for command in (check, run):
        command.add_argument("--plan", type=Path, required=True)
    run.add_argument("--plan-sha", required=True)
    run.add_argument("--origin", required=True)
    run.add_argument("--output", type=Path, required=True)
    run.add_argument("--journal", type=Path, help="new private JSONL outside the output directory")
    args = parser.parse_args()
    try:
        if args.command in ("check-graphics", "execute-graphics"):
            request = strict_json(_read_bounded(args.request, MAX_JSON))
            if args.command == "check-graphics":
                print(check_graphics(request))
                return 0
            require(not args.output.exists(), "output already exists")
            client = DatasetClient(args.origin, os.environ.get("A7_PANEL_TOKEN", ""))
            receipt, recipe, raw = execute_graphics(request, args.request_sha, client)
            args.output.mkdir(mode=0o700, parents=True, exist_ok=False)
            for name, value in (("request.json", request), ("recipe.json", recipe), ("receipt.json", receipt)):
                (args.output / name).write_bytes(canonical(value) + b"\n")
            (args.output / "candidate.png").write_bytes(raw)
            print(json.dumps({"status": receipt["status"], "png_sha256": receipt["png_sha256"]}))
            return 0
        if args.command in ("propose-relations", "evaluate-relations"):
            raw = _read_bounded(args.journal,MAX_TRAJECTORY)
            request = strict_json(_read_bounded(args.request,65536))
            report = (propose_relations(raw,args.artifacts,request)
                      if args.command == "propose-relations" else
                      evaluate_relations(raw,args.artifacts,request,
                                         _read_bounded(args.retry_journal,MAX_TRAJECTORY),
                                         args.retry_artifacts))
            fd = os.open(args.output,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,"wb") as stream:
                stream.write(canonical(report)+b"\n")
            print(json.dumps({"schema":report["schema"],"sha256":digest(report)}))
            return 0
        if args.command == "propose-parameters":
            report = propose_parameters(_read_bounded(args.journal, MAX_TRAJECTORY),
                                        args.artifacts, strict_json(_read_bounded(args.request, 65536)))
            fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(canonical(report) + b"\n")
            print(json.dumps({"status": report["status"], "sha256": digest(report)}))
            return 0
        if args.command in ("propose-correction", "prepare-decision-campaign"):
            if args.command == "propose-correction":
                context = strict_json(_read_bounded(args.context, 131072))
                model = strict_json(_read_bounded(args.model, 1048576))
                report = propose_correction(context, args.layer_id, model, args.model_sha)
            else:
                report = prepare_decision_campaign()
            fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as stream:
                stream.write(canonical(report) + b"\n")
            print(json.dumps({"schema": report["schema"], "sha256": digest(report)}))
            return 0
        if args.command in ("record-feedback", "link-correction", "evaluate-correction"):
            raw = _read_bounded(args.journal, MAX_TRAJECTORY)
            feedback = strict_json(_read_bounded(args.feedback, 65536))
            if args.command == "record-feedback":
                report = record_feedback(raw, feedback, args.artifacts)
                args.output.mkdir(parents=True, exist_ok=False)
                (args.output / "feedback-record.json").write_bytes(canonical(report) + b"\n")
                if report["revision_plan"] is not None:
                    (args.output / "revision-plan.json").write_bytes(
                        canonical(report["revision_plan"]) + b"\n")
            else:
                retry_raw = _read_bounded(args.retry_journal, MAX_TRAJECTORY)
                if args.command == "evaluate-correction":
                    criteria = strict_json(_read_bounded(args.criteria, 65536))
                    report = evaluate_correction(raw, feedback, retry_raw, criteria,
                                                 args.artifacts, args.retry_artifacts)
                else:
                    report = link_correction(raw, feedback, retry_raw,
                                             args.artifacts, args.retry_artifacts)
                with args.output.open("xb") as stream:
                    stream.write(canonical(report) + b"\n")
            print(json.dumps({"schema": report["schema"], "training_eligible": False}))
            return 0
        if args.command == "audit-trajectory":
            report = audit_trajectory(_read_bounded(args.journal, MAX_TRAJECTORY), args.artifacts)
            with args.output.open("xb") as stream:
                stream.write(canonical(report) + b"\n")
            print(json.dumps({"status": report["status"], "artifacts_verified": report["artifacts_verified"]}))
            return 0 if report["status"] == "review_required" else 3
        if args.command == "prepare-goal":
            with args.goal.open("rb") as stream:
                goal = strict_json(stream.read(65537))
            require((args.model is None) == (args.model_sha is None), "model/hash must be paired")
            raw = None
            if args.model is not None:
                from . import foundation_geometry_training as trainer
                raw = trainer.read(args.model, 65536)
            plan, report = prepare_goal(goal, raw, args.model_sha)
            args.output.mkdir(parents=True, exist_ok=False)
            for name, value in (("goal.json", goal), ("plan.json", plan), ("routing.json", report)):
                (args.output / name).write_bytes(canonical(value) + b"\n")
            print(report["plan_sha256"])
            return 0
        if args.command == "prepare-foundation":
            from . import foundation_geometry_training as trainer
            job = strict_json(trainer.read(args.job, 65536))
            plan, report = prepare_foundation(job, trainer.read(args.model, 65536), args.model_sha)
            args.output.mkdir(parents=True, exist_ok=False)
            for name, value in (("job.json", job), ("plan.json", plan),
                                ("preparation.json", report)):
                (args.output / name).write_bytes(canonical(value) + b"\n")
            print(report["plan_sha256"])
            return 0
        with args.plan.open("rb") as stream:
            plan = strict_json(stream.read(MAX_JSON + 1))
        sha = validate(plan)
        if args.command == "check":
            print(sha)
            return 0
        require(sha == args.plan_sha, "plan hash mismatch")
        require(not args.output.exists(), "output already exists")
        client = DatasetClient(args.origin, os.environ.get("A7_PANEL_TOKEN", ""))
        if args.journal is not None:
            require(not args.journal.resolve().is_relative_to(args.output.resolve()),
                    "journal must be outside candidate output")
        with (TrajectoryJournal(args.journal) if args.journal is not None else nullcontext()) as journal:
            receipt, recipe, raw = execute(plan, sha, client, journal=journal)
        args.output.mkdir(parents=True, exist_ok=False)
        for name, value in (("plan.json", plan), ("recipe.json", recipe), ("receipt.json", receipt)):
            (args.output / name).write_bytes(canonical(value) + b"\n")
        (args.output / "candidate.png").write_bytes(raw)
        print(json.dumps({"status": receipt["status"], "png_sha256": receipt["png_sha256"]}))
        return 0
    except (ValueError, TypeError, KeyError, OSError, RecursionError, IndexError, AttributeError, ImportError, OverflowError) as exc:
        # Never print request headers, credentials or arbitrary remote errors.
        parser.exit(2, "Operator failed (" + type(exc).__name__ + ")\n")


if __name__ == "__main__":
    raise SystemExit(main())
