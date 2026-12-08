"""Extract the existing Terrania atlas, joined to the inspect-only recipe batch."""
import argparse
import hashlib
import json
from pathlib import Path
import re

from PIL import Image
from visitor_forge_2d.reference_pixel_layers import extract_layers, verify_layers

REVISION = "e203f2700075f1686ee5f3e3a37659b94cccb364"
BLOBS = {"public/loot/item-icons.png": "0dd278019cc41574d65fc46cd82a0bf33be42cb8",
         "src/app/item-icon-atlas.ts": "73722a9b40dc26d6ed327843820a159a5177b15f"}


def pinned(root, path):
    raw = (root / path).read_bytes()
    sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
    if sha != BLOBS[path]:
        raise ValueError(f"Source blob changed: {path}")
    return raw


def run(source, batch_path, output):
    from io import BytesIO
    source, output = Path(source), Path(output)
    raw = pinned(source, "public/loot/item-icons.png")
    index = pinned(source, "src/app/item-icon-atlas.ts").decode("utf-8")
    match = re.search(r"ids:\s*(\[.*?\])\s*as readonly", index, re.S)
    ids = json.loads(re.sub(r",\s*\]$", "]", match.group(1)))
    cell, cols, rows = (int(re.search(r"\b"+k+r":\s*(\d+)", index).group(1))
                        for k in ("cell", "cols", "rows"))
    batch = json.loads(Path(batch_path).read_text(encoding="utf-8"))
    recipes = {j["id"]: j["request"]["recipe"] for j in batch["jobs"]}
    if len(ids) != 82 or len(set(ids)) != 82 or set(ids) != set(recipes):
        raise ValueError("Atlas and real source recipe IDs differ")
    if any(not re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,63}", iid) for iid in ids):
        raise ValueError("Unsafe atlas ID")
    output.mkdir(parents=True, exist_ok=False)
    entries = []
    with Image.open(BytesIO(raw)) as atlas:
        if atlas.mode != "RGBA" or atlas.size != (cols*cell, rows*cell):
            raise ValueError("Atlas dimensions or mode changed")
        for i, iid in enumerate(ids):
            x, y = i%cols*cell, i//cols*cell
            box = [x, y, x+cell, y+cell]
            layers = extract_layers(atlas.crop(box))
            if not layers["shape"]["pixelCount"]:
                raise ValueError(f"Empty core silhouette: {iid}")
            recipe = recipes[iid]
            if recipe["source"]["revision"] != REVISION:
                raise ValueError("Recipe revision mismatch")
            groups = {}
            for n, op in enumerate(recipe["operations"]):
                groups.setdefault(op["parameters"]["m"], []).append(
                    {"index": n, "name": op["parameters"]["name"], "kind": op["kind"]})
            layers.update(assetId=iid, sourceRevision=REVISION, box=box,
                          sourceMaterialGroups=groups,
                          sourceMaterialGroupsArePixelMasks=False)
            filename = iid + ".json"
            (output/filename).write_text(json.dumps(layers, separators=(",", ":")),
                                         encoding="utf-8")
            stored = json.loads((output/filename).read_text(encoding="utf-8"))
            proof = verify_layers(stored)
            entries.append({"id":iid,"file":filename,"verified":proof["verified"],
                            "shapePixels":layers["shape"]["pixelCount"],
                            "holes":len(layers["shape"]["holes"]),
                            "components":len(layers["shape"]["components"]),
                            "darkPixels":layers["tonal"]["darkPixels"],
                            "sourceMaterialGroups":len(groups)})
    summary = {"contract":"A7_INVENTORY_REFERENCE_BATCH_V1","revision":REVISION,
               "atlasSha256":hashlib.sha256(raw).hexdigest(),"cell":cell,
               "extracted":len(entries),"verified":sum(e["verified"] for e in entries),
               "alphaMasks":len(entries),
               "silhouetteMasks":len(entries),"tonalMaps":len(entries),
               "itemsWithHoles":sum(e["holes"]>0 for e in entries),
               "itemsWithDarkCandidates":sum(e["darkPixels"]>0 for e in entries),
               "physicalShadowMasks":0,"semanticPixelMasks":0,"rendered":0,
               "items":entries}
    (output/"summary.json").write_text(json.dumps(summary,indent=2),encoding="utf-8")
    print(json.dumps({k:v for k,v in summary.items() if k != "items"},indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("batch",type=Path)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    run(args.source,args.batch,args.output)
