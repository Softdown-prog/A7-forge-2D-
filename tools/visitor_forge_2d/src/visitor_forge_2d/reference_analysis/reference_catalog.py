"""Verify an external legacy reference archive against versioned evidence.

This tool is independent of fitting/rig and never promotes an asset.
Usage: python -m visitor_forge_2d.reference_catalog CATALOG_DIR ARCHIVE.zip
"""
import argparse
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path

from PIL import Image

CONTRACT = "A7_LEGACY_REFERENCE_CATALOG_V1"
HEX = re.compile(r"[0-9a-f]{64}")
SAFE_ID = re.compile(r"[a-z][a-z0-9_]*\/[a-z][a-z0-9_]*")
MAX_SOURCE_BYTES = 16 * 1024 * 1024
MAX_SOURCE_PIXELS = 16_000_000


def digest(data):
    return hashlib.sha256(data).hexdigest()


def load_catalog(directory):
    directory = Path(directory)
    data = json.loads((directory / "catalog.json").read_text(encoding="utf-8"))
    if (data.get("contract") != CONTRACT or data.get("artApproved") is not False
            or data.get("runtimePromotion") is not False):
        raise ValueError("Invalid catalog contract or approval flags")
    entries = data["datasets"]
    if not entries or data["sourceCount"] != len(entries):
        raise ValueError("Source count mismatch")
    ids, hashes = set(), set()
    records = []
    total = 0
    for entry in entries:
        name = entry["id"]
        sha = entry["sourceSha256"]
        if (not SAFE_ID.fullmatch(name) or not HEX.fullmatch(sha)
                or name in ids or sha in hashes):
            raise ValueError("Invalid or duplicate source")
        ids.add(name)
        hashes.add(sha)
        if entry["sourcePath"] not in (name + "/source.webp", name + "/source.png"):
            raise ValueError("Unsafe source path")
        if entry["evidencePath"] != name + "/evidence.json":
            raise ValueError("Unsafe evidence path")
        width, height = entry["sourceSize"]
        if (type(width) is not int or type(height) is not int or width <= 0
                or height <= 0 or width * height > MAX_SOURCE_PIXELS
                or type(entry["sourceBytes"]) is not int
                or not 0 < entry["sourceBytes"] <= MAX_SOURCE_BYTES):
            raise ValueError("Invalid source dimensions or size")
        evidence = json.loads((directory / entry["evidencePath"]).read_text(encoding="utf-8"))
        if (len(evidence) != entry["regionCount"] or not evidence
                or [{"id": r["id"], "box": r["box"]} for r in evidence] != entry["regions"]
                or len({r["id"] for r in evidence}) != len(evidence)):
            raise ValueError("Region contract mismatch")
        for region in evidence:
            box = region["box"]
            if (len(box) != 4 or any(type(x) is not int for x in box)
                    or not 0 <= box[0] < box[2] <= width
                    or not 0 <= box[1] < box[3] <= height
                    or not HEX.fullmatch(region["rgbSha256"])):
                raise ValueError("Invalid region coordinates or hash")
        total += len(evidence)
        records.append((entry, evidence))
    if total != data["regionCount"]:
        raise ValueError("Region count mismatch")
    return data, records


def verify_archive(directory, archive):
    """Read only explicitly catalogued members; no extraction to filesystem."""
    data, records = load_catalog(directory)
    verified = 0
    with zipfile.ZipFile(archive) as z:
        members = z.infolist()
        if len({m.filename for m in members}) != len(members):
            raise ValueError("Duplicate archive member")
        for entry, evidence in records:
            info = z.getinfo(entry["sourcePath"])
            if info.file_size != entry["sourceBytes"]:
                raise ValueError("Source byte count mismatch: " + entry["id"])
            raw = z.read(info)
            if digest(raw) != entry["sourceSha256"]:
                raise ValueError("Source hash mismatch: " + entry["id"])
            with Image.open(io.BytesIO(raw)) as image:
                if list(image.size) != entry["sourceSize"]:
                    raise ValueError("Source dimensions mismatch: " + entry["id"])
                for region in evidence:
                    crop = image.crop(region["box"]).convert("RGB")
                    if digest(crop.tobytes()) != region["rgbSha256"]:
                        raise ValueError("Crop hash mismatch: " + entry["id"] + "/" + region["id"])
                    verified += 1
    return {"contract": "A7_LEGACY_ARCHIVE_VERIFICATION_V1",
            "verifiedSources": len(records), "verifiedRegions": verified,
            "artApproved": False, "runtimePromotion": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_dir")
    parser.add_argument("archive")
    args = parser.parse_args()
    print(json.dumps(verify_archive(args.catalog_dir, args.archive), indent=2))


if __name__ == "__main__":
    main()
