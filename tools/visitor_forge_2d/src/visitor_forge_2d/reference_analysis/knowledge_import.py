"""Import existing, provenance-preserving reference evidence into A7 knowledge.

Plan is offline by default. Apply is explicit and requires live service smoke.
One SQL transaction per source; R2 writes are immutable and retryable.
"""
import argparse
from dataclasses import dataclass, field
import io
import json
from pathlib import Path
import re
import zipfile

from PIL import Image

from . import knowledge_services as svc
from . import reference_catalog as catalog
from . import reference_detail as detail
from . import reference_knowledge as geometry
from . import semantic_knowledge as semantic

CONTRACT = "A7_KNOWLEDGE_IMPORT_V1"
# Existing, reviewed folder identities, not pixel-level classifications.
TERRANIA = {
    "hydra": ("creatures", ["hydra"]),
    "knight": ("characters", ["knight"]),
    "wizard": ("characters", ["wizard"]),
    "wizard_fire_area": ("characters", ["wizard", "fire", "area"]),
    "wizard_fire_reference": ("characters", ["wizard", "fire"]),
    "wizard_gold": ("characters", ["wizard", "gold"]),
    "wizard_green": ("characters", ["wizard", "green"]),
    "wizard_griffin": ("mounts", ["wizard", "griffin", "mount"]),
}
MAX_BATCH_BYTES = 128 * 1024 * 1024


@dataclass
class Blob:
    kind: str
    data: bytes
    name: str

    @property
    def sha(self):
        return svc.sha256(self.data)


@dataclass
class Source:
    payload: dict
    objects: list[Blob] = field(default_factory=list)
    candidates: list = field(default_factory=list)
    legacy_regions: int = 0
    detail_frames: int = 0

    @property
    def identity(self):
        return self.payload["knowledgeId"]

    @property
    def sha(self):
        return self.payload["sourceSha256"]

    @property
    def has_original(self):
        return any(b.kind == "original" for b in self.objects)


def load_json(path):
    raw = svc.read_file(path)
    return raw, json.loads(raw)


def verified_image(raw, sha, size):
    if svc.sha256(raw) != sha:
        raise ValueError("Original source SHA256 mismatch")
    if (not isinstance(size, list) or len(size) != 2
            or any(type(n) is not int or n <= 0 for n in size)
            or size[0] * size[1] > catalog.MAX_SOURCE_PIXELS):
        raise ValueError("Invalid source dimensions")
    with Image.open(io.BytesIO(raw)) as image:
        if list(image.size) != size:
            raise ValueError("Original source dimension mismatch")
        image.verify()


def sprite_source(folder, category, tags, original_dir=None):
    raw, report = load_json(folder / "reference.summary.json")
    if report.get("artApproved") is not False or report.get("rigInferred") is not False:
        raise ValueError("Expected unapproved reference summary")
    if report.get("contract") != "A7_REFERENCE_SUMMARY_V1":
        raise ValueError("Unsupported summary contract")
    sha = report["sourceSha256"]
    # Existing candidate geometry contract validates mask and frame identities.
    candidates = geometry.evidence_from_report(report, category, tags)
    width, height = report["size"]
    if (type(width) is not int or type(height) is not int
            or not 0 < width * height <= catalog.MAX_SOURCE_PIXELS
            or width <= 0 or height <= 0):
        raise ValueError("Invalid summary dimensions")
    for frame in report["frames"]:
        box = frame["box"]
        if (len(box) != 4 or any(type(n) is not int for n in box)
                or not 0 <= box[0] < box[2] <= width
                or not 0 <= box[1] < box[3] <= height):
            raise ValueError("Frame outside source")
    blobs = [Blob("report", raw, "reference.summary.json")]
    # Retain the exact recorded layout and review notes. Never infer parts from filenames.
    for name in ("reference.layout.json", "reference.review-notes.json"):
        path = folder / name
        if path.is_file():
            data, meta = load_json(path)
            if meta.get("sourceSha256", sha) != sha:
                raise ValueError("Reference metadata source mismatch")
            blobs.append(Blob("report", data, name))
    valid_keys = set(detail.keys(report["frames"]))
    detail_keys = set()
    for name in ("reference.detail.json", "reference.detail.idle.json"):
        path = folder / name
        if path.is_file():
            data, meta = load_json(path)
            if meta["sourceSha256"] != sha:
                raise ValueError("Detail source mismatch")
            keys = set(detail.unpack(meta))
            if not keys <= valid_keys or detail_keys & keys:
                raise ValueError("Detail frame coverage mismatch")
            detail_keys |= keys
            blobs.append(Blob("mask", data, name))
    # Only exact originals, never substituted renders. External files named by SHA.
    originals = [folder / "source.webp", folder / "source.png"]
    if original_dir is not None:
        originals += [original_dir / (sha + ".webp"), original_dir / (sha + ".png")]
    available = [path for path in originals if path.is_file()]
    if available:
        for path in available:
            data = svc.read_file(path)
            verified_image(data, sha, report["size"])
            if not any(b.kind == "original" for b in blobs):
                blobs.append(Blob("original", data, path.name))
    payload = {
        "contract": semantic.CONTRACT, "projectId": "terrania",
        "knowledgeId": "sprites/" + folder.name, "category": category,
        "label": folder.name.replace("_", " "), "tags": list(tags),
        "sourceSha256": sha, "geometry": None, "reviewStatus": "observed",
        "evidence": {"reportContract": report["contract"],
                     "frameCount": len(candidates), "detailFrameCount": len(detail_keys),
                     "summarySha256": blobs[0].sha,
                     "semanticPartsInferred": False, "geometryCandidateOnly": True},
    }
    semantic.record(payload)
    return Source(payload, blobs, candidates, detail_frames=len(detail_keys))


def legacy_sources(directory, archive_path=None):
    manifest, entries = catalog.load_catalog(directory)
    payloads = semantic.legacy_records(directory)
    if manifest["projectId"] != "terrania":
        raise ValueError("Unexpected legacy project")
    manifest_data = svc.read_file(directory / "catalog.json")
    # Validate complete archive before any service call. No filesystem extraction.
    if archive_path is not None:
        catalog.verify_archive(directory, archive_path)
    archive = zipfile.ZipFile(archive_path) if archive_path is not None else None
    try:
        result = []
        for payload, (entry, regions) in zip(payloads, entries, strict=True):
            if payload["sourceSha256"] != entry["sourceSha256"]:
                raise ValueError("Legacy catalog identity mismatch")
            blobs = [Blob("report", svc.read_file(directory / entry["evidencePath"]), "evidence.json"),
                     Blob("report", manifest_data, "catalog.json")]
            if archive is not None:
                # Check bytes again on the same archive handle used for import.
                info = archive.getinfo(entry["sourcePath"])
                if info.file_size != entry["sourceBytes"]:
                    raise ValueError("Legacy source length mismatch")
                data = archive.read(info)
                verified_image(data, entry["sourceSha256"], entry["sourceSize"])
                with Image.open(io.BytesIO(data)) as image:
                    for region in regions:
                        raw = image.crop(region["box"]).convert("RGB").tobytes()
                        if svc.sha256(raw) != region["rgbSha256"]:
                            raise ValueError("Legacy region hash mismatch")
                blobs.append(Blob("original", data, entry["sourcePath"]))
            # Preserve original source-level semantic record; no fabricated region labels.
            semantic.record(payload)
            result.append(Source(payload, blobs, legacy_regions=len(regions)))
        return result
    finally:
        if archive is not None:
            archive.close()


def plan(project_dir, archive=None, original_dir=None):
    project_dir = Path(project_dir)
    if project_dir.name != "terrania":
        raise ValueError("Use the Terrania project directory")
    if original_dir is not None:
        original_dir = Path(original_dir)
    sources = legacy_sources(project_dir / "references" / "legacy", archive)
    for name, (category, tags) in TERRANIA.items():
        sources.append(sprite_source(project_dir / name, category, tags, original_dir))
    identities = {s.identity for s in sources}
    hashes = {s.sha for s in sources}
    if len(identities) != len(sources) or len(hashes) != len(sources):
        raise ValueError("Duplicate source identity; resolve explicitly")
    size = sum(len(b.data) for s in sources for b in s.objects)
    if size > MAX_BATCH_BYTES:
        raise ValueError("Import exceeds 128 MiB snapshot limit")
    return sources


def describe(sources):
    objects = {(s.payload["projectId"], b.sha):len(b.data) for s in sources for b in s.objects}
    return {"contract": CONTRACT, "sources":len(sources),
            "sourceVectors":len(sources), "legacyRegions":sum(s.legacy_regions for s in sources),
            "geometryCandidates":sum(len(s.candidates) for s in sources),
            "detailFrames":sum(s.detail_frames for s in sources),
            "originalsAvailable":sum(s.has_original for s in sources),
            "missingOriginals":[s.identity for s in sources if not s.has_original],
            "objectReferences":sum(len(s.objects) for s in sources),
            "uniqueR2Objects":len(objects), "uniqueR2Bytes":sum(objects.values()),
            "artApproved":False, "runtimePromotion":False,
            "items":[{"id":s.identity,"sourceSha256":s.sha,"originalAvailable":s.has_original,
                      "objects":[{"kind":b.kind,"name":b.name,"sha256":b.sha,"bytes":len(b.data)}
                                 for b in s.objects]} for s in sources]}


def check_geometry_permissions(conn):
    with conn.cursor() as cur:
        cur.execute("SELECT has_table_privilege('a7_knowledge.evidence','SELECT'),"
                    "has_table_privilege('a7_knowledge.evidence','INSERT')")
        if cur.fetchone() != (True, True):
            raise ValueError("Missing geometry evidence permissions")


def import_source(conn, client, bucket, source, verified):
    """Register one source. Cache verification only within this invocation."""
    project = source.payload["projectId"]
    created = 0
    for blob in source.objects:
        sha = blob.sha
        key = svc.object_key(project, sha)
        cache_key = (bucket, key)
        if cache_key not in verified:
            created += int(svc.upload(client, bucket, key, blob.data))
            verified.add(cache_key)
        svc.register(conn, project, source.sha, blob.kind, sha, len(blob.data), bucket)
    revision = semantic.store(conn, source.payload)
    if source.candidates:
        geometry.store(conn, source.candidates)
    return {"id":source.identity,"semanticRevision":revision,
            "originalAvailable":source.has_original,"geometryCandidates":len(source.candidates),
            "newR2Objects":created}


def apply(conn, client, bucket, sources, emit=lambda result: None):
    """Require real smoke, then commit each source independently. Stop on failure."""
    svc.smoke(conn, client, bucket)
    check_geometry_permissions(conn)
    conn.commit()
    results = []
    verified = set()
    for source in sources:
        try:
            result = import_source(conn, client, bucket, source, verified)
            conn.commit()
        except Exception:
            conn.rollback()
            # An uploaded object may remain; re-run is safe and never deletes real data.
            raise RuntimeError("Import stopped at " + source.identity) from None
        results.append(result)
        emit(result)
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-dir", required=True, type=Path)
    parser.add_argument("--legacy-archive", type=Path)
    parser.add_argument("--original-dir", type=Path)
    parser.add_argument("--apply", action="store_true", help="Explicit live import")
    parser.add_argument("--allow-missing-originals", action="store_true")
    args = parser.parse_args()
    try:
        sources = plan(args.project_dir, args.legacy_archive, args.original_dir)
        summary = describe(sources)
        summary["mode"] = "apply" if args.apply else "plan"
        print(json.dumps(summary, ensure_ascii=False), flush=True)
        if not args.apply:
            return 0
        if summary["missingOriginals"] and not args.allow_missing_originals:
            raise ValueError("Missing originals; provide them or explicitly allow evidence-only import")
        with svc.database() as conn:
            client, bucket = svc.r2_client()
            receipts = apply(conn, client, bucket, sources,
                             lambda receipt: print(json.dumps(receipt), flush=True))
        print(json.dumps({"completedSources":len(receipts),"artApproved":False,
                          "runtimePromotion":False}), flush=True)
        return 0
    except Exception as exc:
        # Do not emit SDK exception details, DSNs or credentials.
        message = str(exc) if type(exc) is RuntimeError and str(exc).startswith("Import stopped at ") else type(exc).__name__
        parser.exit(2, "A7 import failed: " + message + "; inspect inputs/permissions; rerun safely.\n")


if __name__ == "__main__":
    raise SystemExit(main())
