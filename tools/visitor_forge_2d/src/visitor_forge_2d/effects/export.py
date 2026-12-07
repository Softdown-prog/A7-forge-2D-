"""Shared, bounded transparent sprite-sheet export for independent effect modules."""
import json
from pathlib import Path

from PIL import Image
from ..volume_color_depth import rgb565

DIRECTIONS = ("east", "southeast", "south", "southwest", "west",
              "northwest", "north", "northeast")
BUDGET = 1_000_000


def export(recipe, render, output, directions=DIRECTIONS):
    output = Path(output)
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Expected empty output directory")
    size, count = recipe["size"], recipe["frameCount"]
    sheet = Image.new("RGBA", (size*count, size*len(directions)))
    for row, direction in enumerate(directions):
        for frame in range(count):
            image = render(recipe, direction, frame)
            if image.mode != "RGBA" or image.size != (size, size):
                raise ValueError("Invalid effect frame")
            sheet.paste(image, (frame*size, row*size))
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"contract":"A7_EFFECT_EXPORT_V1", "assetId":recipe["assetId"],
                "recipeContract":recipe["contract"], "size":size, "frameCount":count,
                "frameDurationMs":recipe["frameDurationMs"], "rowOrder":list(directions),
                "pivot":[size/2,size/2], "formats":{}, "budgetBytes":BUDGET,
                "artApproved":False, "runtimePromotion":False}
    for name, image in (("rgba8888",sheet),("rgb565",rgb565(sheet))):
        path = output/(name+".png")
        image.save(path, optimize=True)
        length = path.stat().st_size
        if length > BUDGET:
            raise ValueError("Effect sheet exceeds 1 MB")
        manifest["formats"][name] = {"file":path.name,"bytes":length}
    (output/"recipe.json").write_text(json.dumps(recipe,indent=2)+"\n",encoding="utf-8")
    (output/"effect.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8")
    return manifest
