"""Lossless reference alpha and measured 2D shape/tonal layers; no rendering."""
import base64
from collections import deque
import hashlib
import zlib

from PIL import Image

CONTRACT = "A7_REFERENCE_LAYERS_V1"
FOUR = ((1, 0), (-1, 0), (0, 1), (0, -1))
EIGHT = FOUR + ((1, 1), (1, -1), (-1, 1), (-1, -1))


def packed(raw):
    return {"encoding": "row-major-u8-zlib-base64", "length": len(raw),
            "sha256": hashlib.sha256(raw).hexdigest(),
            "data": base64.b64encode(zlib.compress(raw, 9)).decode("ascii")}


def components(points, directions):
    pending = set(points)
    result = []
    while pending:
        seed = min(pending, key=lambda p: (p[1], p[0]))
        pending.remove(seed)
        todo = deque([seed])
        group = {seed}
        while todo:
            x, y = todo.popleft()
            for dx, dy in directions:
                q = x + dx, y + dy
                if q in pending:
                    pending.remove(q)
                    group.add(q)
                    todo.append(q)
        result.append(group)
    return result


def bounds(points):
    if not points:
        return None
    return [min(x for x, y in points), min(y for x, y in points),
            max(x for x, y in points) + 1, max(y for x, y in points) + 1]


def binary(points, w, h):
    return packed(bytes(255 if (x, y) in points else 0
                        for y in range(h) for x in range(w)))


def describe_shape(points, w, h):
    """Directed cell-edge boundary; preserves holes and disconnected components.

    Foreground uses 8-connectivity and background uses 4-connectivity.
    Edges are exact grid segments, not simplified polygon estimates.
    """
    edges = []
    for x, y in sorted(points, key=lambda p: (p[1], p[0])):
        for dx, dy, start, end in (
            (0, -1, (x, y), (x+1, y)),
            (1, 0, (x+1, y), (x+1, y+1)),
            (0, 1, (x+1, y+1), (x, y+1)),
            (-1, 0, (x, y+1), (x, y))):
            if (x+dx, y+dy) not in points:
                edges.append([*start, *end])
    background = {(x, y) for y in range(h) for x in range(w)} - points
    holes = [g for g in components(background, FOUR)
             if not any(x in (0, w-1) or y in (0, h-1) for x, y in g)]
    return {"bounds": bounds(points), "pixelCount": len(points),
            "centroid": [sum(p[i]+.5 for p in points)/len(points)
                         for i in (0, 1)] if points else None,
            "components": [{"pixels": len(g), "bounds": bounds(g)}
                           for g in components(points, EIGHT)],
            "holes": [{"pixels": len(g), "bounds": bounds(g)} for g in holes],
            "boundaryEdges": edges, "perimeterGridUnits": len(edges)}


def extract_layers(image):
    """Measure native pixels. Darkness is a candidate cue, never a shadow pass."""
    if not isinstance(image, Image.Image) or image.mode != "RGBA":
        raise ValueError("Expected original RGBA image")
    w, h = image.size
    if not (1 <= w <= 256 and 1 <= h <= 256):
        raise ValueError("Reference cell must be 1..256 pixels per edge")
    raw = image.tobytes()
    pixels = list(image.getdata())
    alpha = bytes(p[3] for p in pixels)
    support = {(i % w, i // w) for i, a in enumerate(alpha) if a > 0}
    core = {(i % w, i // w) for i, a in enumerate(alpha) if a >= 128}
    # Integer display-referred Rec.709 luma; ignore transparent/partial pixels
    # when fitting the tonal threshold. Never claim linear irradiance.
    luma = [(2126*r + 7152*g + 722*b + 5000)//10000 for r,g,b,a in pixels]
    values = sorted(luma[i] for i, a in enumerate(alpha) if a >= 128)
    threshold = values[(len(values)-1)//4] if values else None
    middle = values[(len(values)-1)//2] if values else None
    dark = {(i%w, i//w) for i, a in enumerate(alpha)
            if a >= 128 and threshold is not None and threshold < middle
            and luma[i] <= threshold}
    return {"contract": CONTRACT, "size": [w, h],
            "sourceRgbaSha256": hashlib.sha256(raw).hexdigest(),
            "rgba": packed(raw), "alphaMask": packed(alpha),
            "supportMask": binary(support, w, h), "silhouetteMask": binary(core, w, h),
            "shape": describe_shape(core, w, h),
            "supportShape": describe_shape(support, w, h),
            "tonal": {"kind": "observed-dark-region-candidate",
                      "threshold": threshold, "median": middle,
                      "thresholdMethod": "lower-quartile-luma-below-median-alpha128",
                      "luma": packed(bytes(v if a else 0 for v,a in zip(luma,alpha))),
                      "darkMask": binary(dark, w, h), "darkPixels": len(dark),
                      "physicalShadowIdentified": False},
            "semanticPixelMasksIdentified": False, "rendered": False,
            "artApproved": False}


def unpack_bytes(record, expected_length):
    """Bounded decoder: reject corrupt, truncated, trailing or oversized data."""
    if (not isinstance(record, dict)
            or record.get("encoding") != "row-major-u8-zlib-base64"
            or type(record.get("length")) is not int
            or record["length"] != expected_length):
        raise ValueError("Invalid packed layer metadata")
    encoded = record.get("data")
    if not isinstance(encoded, str) or len(encoded) > 2 * expected_length + 1024:
        raise ValueError("Invalid packed layer size")
    try:
        stream = zlib.decompressobj()
        raw = stream.decompress(base64.b64decode(encoded, validate=True), expected_length + 1)
    except (ValueError, zlib.error) as error:
        raise ValueError("Invalid packed layer bytes") from error
    if (len(raw) != expected_length or not stream.eof or stream.unused_data
            or stream.unconsumed_tail or hashlib.sha256(raw).hexdigest() != record.get("sha256")):
        raise ValueError("Packed layer integrity mismatch")
    return raw


def verify_layers(record):
    """Reconstruct reference pixels and prove all derived fields match them.

    Does not render anything, infer geometry, or approve artwork. Optional
    provenance fields are left intact by callers and verified at their boundary.
    """
    if not isinstance(record, dict) or record.get("contract") != CONTRACT:
        raise ValueError("Unsupported reference layer contract")
    size = record.get("size")
    if (not isinstance(size, list) or len(size) != 2
            or any(type(n) is not int or not 1 <= n <= 256 for n in size)):
        raise ValueError("Invalid layer dimensions")
    w, h = size
    raw = unpack_bytes(record.get("rgba"), w*h*4)
    expected = extract_layers(Image.frombytes("RGBA", (w,h), raw))
    for key in ("alphaMask", "supportMask", "silhouetteMask"):
        if unpack_bytes(record.get(key), w*h) != unpack_bytes(expected[key], w*h):
            raise ValueError("Derived mask mismatch: " + key)
    tonal = record.get("tonal")
    if not isinstance(tonal, dict):
        raise ValueError("Missing tonal layer")
    for key in ("luma", "darkMask"):
        if unpack_bytes(tonal.get(key), w*h) != unpack_bytes(expected["tonal"][key], w*h):
            raise ValueError("Derived tonal mismatch: " + key)
    for key in ("sourceRgbaSha256", "shape", "supportShape",
                "semanticPixelMasksIdentified", "rendered", "artApproved"):
        if record.get(key) != expected[key]:
            raise ValueError("Derived metadata mismatch: " + key)
    for key in ("kind", "threshold", "median", "thresholdMethod", "darkPixels",
                "physicalShadowIdentified"):
        if key not in tonal or tonal[key] != expected["tonal"][key]:
            raise ValueError("Derived tonal metadata mismatch: " + key)
    return {"size": size, "sourceRgbaSha256": expected["sourceRgbaSha256"],
            "verified": True, "rendered": False}
