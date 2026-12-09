"""Bounded CPU measurements for references without a supplied layout or labels."""

from io import BytesIO
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter, ImageStat, UnidentifiedImageError

from . import reference_appearance, reference_detail, reference_extract
from . import reference_knowledge, reference_recognition, reference_regions
from . import reference_shape, reference_static, reference_topology
from .semantic_knowledge import canonical

VERSION = "a7-drive-visual-v1"
FORMATS = {"PNG", "JPEG", "WEBP", "GIF", "BMP", "TIFF"}
MIMES = {"image/png", "image/jpeg", "image/webp", "image/gif", "image/bmp", "image/tiff"}
MAX_PIXELS = 1_000_000
MAX_ANALYSIS_SIDE = 512
MAX_REGIONS = 8


class InvalidImage(ValueError):
    pass


def json_bytes(value):
    return (canonical(value) + "\n").encode("utf-8")


def image_bytes(image):
    stream = BytesIO()
    image.save(stream, format="PNG")
    return stream.getvalue()


def background_for(image):
    if image.getchannel("A").getextrema() != (255, 255):
        return "alpha-threshold"
    w, h = image.size
    corners_and_edges = [
        *image.crop((0, 0, w, 1)).getdata(),
        *image.crop((0, h - 1, w, h)).getdata(),
        *image.crop((0, 0, 1, h)).getdata(),
        *image.crop((w - 1, 0, w, h)).getdata(),
    ]
    spread = max(max(c[i] for c in corners_and_edges) - min(c[i] for c in corners_and_edges)
                 for i in range(3))
    return "opaque-border-contrast" if spread <= 12 else None


def spans(projection):
    """Split at two or more entirely empty lines; single empty lines stay internal."""
    occupied = [i for i, value in enumerate(projection) if value]
    if not occupied:
        return []
    ranges = []
    start = previous = occupied[0]
    for current in occupied[1:]:
        if current - previous >= 3:
            ranges.append((start, previous + 1))
            start = current
        previous = current
    return [*ranges, (start, previous + 1)]


def comparable(ranges):
    sizes = [end - start for start, end in ranges]
    if not sizes or max(sizes) > 2 * min(sizes):
        return False
    gaps = [b[0] - a[1] for a, b in zip(ranges, ranges[1:])]
    return not gaps or max(gaps) <= 2 * min(gaps)


def layout(mask):
    """Propose a spatial grid only where coherent, empty gutters support it."""
    w, h = mask.size
    xs = spans(mask.crop((x, 0, x + 1, h)).getbbox() for x in range(w))
    ys = spans(mask.crop((0, y, w, y + 1)).getbbox() for y in range(h))
    if len(xs) * len(ys) < 2:
        return [(0, 0, w, h)], None
    if len(xs) * len(ys) > MAX_REGIONS or not (comparable(xs) and comparable(ys)):
        return [(0, 0, w, h)], "ambiguous_gutters"
    boxes = [(x0, y0, x1, y1) for y0, y1 in ys for x0, x1 in xs]
    if sum(mask.crop(box).getbbox() is not None for box in boxes) != len(boxes):
        return [(0, 0, w, h)], "incomplete_grid"
    return boxes, "spatial_grid_candidate"


def appearance(image, mask=None):
    rgb = image.convert("RGB")
    usable = mask if mask is not None and mask.getbbox() else image.getchannel("A").point(
        lambda value: 255 if value >= 128 else 0)
    if not usable.getbbox():
        return {"status": "unresolved", "reason": "no_visible_samples"}, None
    luminance = rgb.convert("L")
    values = luminance.histogram(usable)
    sample = Image.new("RGB", (sum(values), 1))
    # The observation raster is at most 512×512.
    sample.putdata([p for p, keep in zip(rgb.getdata(), usable.getdata(), strict=True) if keep])
    indexed = sample.quantize(colors=12, dither=Image.Dither.NONE)
    palette = indexed.getpalette()
    colors = [[*palette[3 * i:3 * i + 3], count] for count, i in
              sorted(indexed.getcolors(), key=lambda pair: (-pair[0], pair[1]))]
    grid = []
    for row in range(3):
        line = []
        for column in range(3):
            box = (column * rgb.width // 3, row * rgb.height // 3,
                   (column + 1) * rgb.width // 3, (row + 1) * rgb.height // 3)
            weights = luminance.crop(box).histogram(usable.crop(box))
            count = sum(weights)
            line.append(round(sum(i * n for i, n in enumerate(weights)) / count, 2) if count else None)
        grid.append(line)
    interior = usable.filter(ImageFilter.MinFilter(5))
    interior.paste(0, (0, 0, interior.width, min(2, interior.height)))
    interior.paste(0, (0, max(0, interior.height - 2), interior.width, interior.height))
    interior.paste(0, (0, 0, min(2, interior.width), interior.height))
    interior.paste(0, (max(0, interior.width - 2), 0, interior.width, interior.height))
    residual = ImageChops.difference(luminance, luminance.filter(ImageFilter.BoxBlur(2)))
    high_frequency = ImageStat.Stat(residual, mask=interior).mean[0] if interior.getbbox() else None
    gradient = [None if a is None or b is None else round(b - a, 2)
                for a, b in ((grid[1][0], grid[1][2]), (grid[0][1], grid[2][1]))]
    texture = None
    if high_frequency is not None and high_frequency >= 3 and mask is not None:
        texture = Image.composite(image, Image.new("RGBA", image.size), interior)
        texture = texture.crop(interior.getbbox())
    return {"status": "observed", "scope": "foreground" if mask is not None else "visible_raster",
            "paletteRgbCount": colors, "luminanceGrid": grid, "luminanceDeltaXY": gradient,
            "luminanceRange": [next(i for i, n in enumerate(values) if n),
                               255 - next(i for i, n in enumerate(reversed(values)) if n)],
            "meanLocalLumaResidual": round(high_frequency, 2) if high_frequency is not None else None,
            "textureCandidate": texture is not None,
            "lighting": "apparent_tonal_variation_only", "shadowOwnership": "unresolved"}, texture


def describe_region(index, box, mask, assets, image):
    crop = image.crop(box)
    mask = mask.crop(box)
    signature = reference_shape.encode({
        (i % 24, i // 24) for i, v in enumerate(mask.resize((24, 24), Image.Resampling.BOX).tobytes())
        if v >= 64})
    shape = reference_shape.describe(signature)
    geometry = reference_knowledge.mask_geometry(signature)
    topology = reference_topology.describe(mask)
    regions = reference_regions.describe(mask, topology) if topology["skeleton"] else None
    left, top, right, bottom = mask.getbbox()
    full_box = [left + box[0], top + box[1], right + box[0], bottom + box[1]]
    count = mask.histogram()[255]
    light = {"index": index, "box": list(box), "bounds": full_box,
             "occupiedPixels": count, "aspect": round((right - left) / (bottom - top), 6),
             "occupancy": round(count / ((right - left) * (bottom - top)), 6),
             "normalizedBounds": [round(value / side, 6) for value, side in
                                  zip(full_box, [image.width, image.height] * 2, strict=True)],
             "centroid24": shape["centroid"], "mask24Hex": signature,
             "cropMask32Hex": reference_static.signature(mask.crop(mask.getbbox())),
             "primitive": "filled_rectangle" if count == (right - left) * (bottom - top) else None}
    palette, texture = appearance(crop, mask)
    assets[f"mask-{index}.png"] = ("mask", image_bytes(mask))
    assets[f"crop-{index}.png"] = ("crop", image_bytes(crop))
    if texture is not None:
        assets[f"texture-{index}.png"] = ("texture", image_bytes(texture))
    if geometry["path"]:
        assets[f"silhouette-{index}.svg"] = ("svg", (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" '
            f'shape-rendering="crispEdges"><path d="{geometry["path"]}"/></svg>\n').encode("ascii"))
    descriptor = reference_recognition.descriptor(signature)
    return (light, {"region": index, "shape": shape, "paths": geometry, "topology": topology,
                    "regions": regions, "appearance": palette},
            descriptor["vector"] if descriptor else None)


def raster_observation(image, assets, offset, infer_grid):
    image.thumbnail((MAX_ANALYSIS_SIDE, MAX_ANALYSIS_SIDE), Image.Resampling.BOX)
    mode = background_for(image)
    limits = []
    if mode is None:
        limits.append("opaque_background_unresolved")
    else:
        if mode == "alpha-threshold":
            mask = image.getchannel("A").point(lambda value: 255 if value >= 128 else 0)
        else:
            _, mask = reference_extract.extract_frame(image, (0, 0, *image.size), min_area=1, inset=0)
        if mask.getbbox():
            boxes, grid = layout(mask) if infer_grid else ([(0, 0, *image.size)], None)
            if grid:
                limits.append(grid)
            regions = [describe_region(offset + i, box, mask, assets, image) for i, box in enumerate(boxes)]
            palette, _ = appearance(image, mask)
            return mode, limits, regions, palette
        limits.append("foreground_unresolved")
    palette, _ = appearance(image)
    return mode, limits, [], palette


def inspect_image(raw, sha, max_pixels=MAX_PIXELS):
    """Return a versioned report, lightweight SQL payload, and immutable asset bytes."""
    assets = {"original": ("original", raw)}
    frames = []
    pixels = 0
    light, geometry, vectors = [], [], []
    try:
        with Image.open(BytesIO(raw), formats=sorted(FORMATS)) as probe:
            if probe.width * probe.height > max_pixels or max(probe.size) > 8192:
                raise InvalidImage("pixel_limit")
            probe.verify()
        with Image.open(BytesIO(raw), formats=sorted(FORMATS)) as source:
            source_size = list(source.size)
            fmt = source.format
            # Pillow exposes an actual animation flag for GIF/WebP/APNG. TIFF pages
            # are separate observations in page order and carry no timing.
            total = source.n_frames if hasattr(source, "n_frames") else 1
            temporal = total > 1 and fmt != "TIFF"
            for frame in range(min(total, MAX_REGIONS)):
                source.seek(frame)
                area = source.width * source.height
                if area > max_pixels or max(source.size) > 8192:
                    if frame == 0:
                        raise InvalidImage("pixel_limit")
                    break
                pixels += area
                if pixels > 2 * max_pixels:
                    break
                image = source.convert("RGBA")
                mode, limits, regions, palette = raster_observation(image, assets, len(light), total == 1)
                duration = source.info.get("duration")
                if (not temporal or (frame == 0 and source.info.get("default_image"))
                        or not isinstance(duration, (int, float)) or not 0 <= duration < 3_600_000):
                    duration = None
                frames.append({"frame": frame, "size": list(source.size),
                               "analysisSize": list(image.size), "background": mode,
                               "durationMs": duration, "limits": limits, "appearance": palette,
                               "regions": [record[0]["index"] for record in regions]})
                for item, drawing, descriptor in regions:
                    light.append({"frame": frame, "evidenceState": "candidate", **item})
                    geometry.append(drawing)
                    if descriptor:
                        vectors.append((item["index"], descriptor))
    except Image.DecompressionBombError as exc:
        raise InvalidImage("pixel_limit") from exc
    except (UnidentifiedImageError, SyntaxError, OSError, EOFError) as exc:
        raise InvalidImage("invalid_image") from exc

    limits = sorted({limit for frame in frames for limit in frame["limits"]})
    if len(frames) < total:
        limits.append("frame_budget")
    if any(frame["analysisSize"] != frame["size"] for frame in frames):
        limits.append("analysis_resampled")
    if any(not region["mask24Hex"].strip("0") for region in light):
        limits.append("feature_below_grid_resolution")
    report = {"contract": "A7_DRIVE_VISUAL_OBSERVATION_V1", "extractorVersion": VERSION,
              "sourceSha256": sha, "size": source_size, "format": fmt, "frames": frames,
              "totalFrames": total, "sequence": "encoded_timing" if temporal else
              "page_order" if total > 1 else "none",
              "state": "observed", "coverage": "partial" if limits else "measured",
              "limits": limits, "artApproved": False, "semanticLabelsInferred": False,
              "poseMeaning": "silhouette_landmarks_only", "materialsInferred": False}
    assets["geometry.json"] = ("geometry", json_bytes({"coordinateSpace": "analysis-raster",
                                                       "regions": geometry}))
    # The existing detail/appearance packs are single-raster contracts. Reuse them
    # for one-image reference sheets only; animated pages keep their own samples.
    return report, light, vectors, assets


def add_raster_packs(raw, sha, report, regions, assets, directory):
    if report["totalFrames"] != 1 or not regions or report["frames"][0]["analysisSize"] != report["size"]:
        return
    directory = Path(directory)
    frames = []
    for region in regions:
        i = region["index"]
        filename = f"observed_{i:02}.png"
        (directory / filename).write_bytes(assets[f"mask-{i}.png"][1])
        frames.append({"action": "observed", "index": i, "box": region["box"]})
    legacy = {"contract": "A7_REFERENCE_REPORT_V1", "sourceSha256": sha,
              "size": report["size"], "frames": frames}
    (directory / "reference.json").write_bytes(json_bytes(legacy))
    source = directory / "source.image"
    source.write_bytes(raw)
    detail = reference_detail.pack(directory)
    assets["detail.json"] = ("report", json_bytes(detail))
    if any(reference_detail.unpack(detail).values()):
        packed = reference_appearance.pack(source, legacy, detail)
        assets["appearance.json"] = ("report", json_bytes(packed))
