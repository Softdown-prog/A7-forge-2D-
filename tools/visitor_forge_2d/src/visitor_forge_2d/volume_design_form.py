"""Structured asset authoring: fill semantic regions, compile native volume JSON."""
import argparse
import json
from pathlib import Path

from .volume_worker import CONTRACT, execute, digest
from .volume_types import VolumeRecipe
from .volume_validation import identifier, validate_metadata, validate_part

FORM = "A7_HUMANOID_FORM_V1"
GENERIC_FORM = "A7_REGION_FORM_V1"
REGIONS = {
    "head": "Crânio, mandíbula, formato e proporções",
    "face": "Olhos, nariz, boca, dentes e expressão",
    "neck": "Pescoço e ligação cabeça-tórax",
    "torso": "Tórax, costas, coluna, cintura e quadril",
    "arms": "Ombros, braços, cotovelos e antebraços",
    "hands": "Mãos, dedos, punhos e pegada",
    "legs": "Coxas, joelhos, canelas e articulações",
    "feet": "Pés, tornozelos e contato com o chão",
    "headwear": "Chapéu, capacete, cabelo ou adereços",
    "clothing": "Roupa, mangas, camadas, costuras, dobras",
    "accessories": "Cintos, fivelas, ornamentos e assimetrias",
    "equipment": "Objetos empunhados, armas e acessórios funcionais",
}
STATES = ("pending", "present", "absent")


def _declared_regions(names):
    if not isinstance(names, list) or not 1 <= len(names) <= 256:
        raise ValueError("regionSchema: expected 1..256 region names")
    for index, name in enumerate(names):
        identifier(name, f"regionSchema[{index}]")
    if len(set(names)) != len(names):
        raise ValueError("regionSchema: duplicate region names")
    return names


def _region_names(form):
    if form["contract"] == FORM:
        if "regionSchema" in form:
            raise ValueError("Humanoid form uses fixed regions")
        return list(REGIONS)
    return _declared_regions(form.get("regionSchema"))


def template(region_names=None):
    names = list(REGIONS) if region_names is None else _declared_regions(region_names)
    result = {
        "contract": FORM,
        "recipe": {"contract": "A7_VOLUMETRIC_V1", "assetId": "",
                   "camera": None, "materials": {}},
        "regions": {key: {"state": "pending", "description": "", "parts": []}
                    for key in names},
        "reviewGoals": [],
    }
    if region_names is not None:
        result["contract"] = GENERIC_FORM
        result["regionSchema"] = list(names)
    return result


def assess(form):
    """Return explicit omissions; text is intent, not executable geometry."""
    if not isinstance(form, dict) or form.get("contract") not in (FORM, GENERIC_FORM):
        raise ValueError("Unsupported form contract")
    if set(form) - {"contract", "recipe", "regions", "partOrder", "reviewGoals", "regionSchema"}:
        raise ValueError("Unknown form field")
    metadata = form.get("recipe")
    if not isinstance(metadata, dict) or "parts" in metadata:
        raise ValueError("Recipe metadata must not duplicate region parts")
    if metadata.get("contract") != "A7_VOLUMETRIC_V1":
        raise ValueError("Unsupported recipe contract")
    names = _region_names(form)
    regions = form.get("regions")
    if not isinstance(regions, dict) or set(regions) != set(names):
        raise ValueError("Every named region is required, even when absent")
    pending, issues, parts = [], [], {}
    materials = validate_metadata(metadata, draft=True)
    for name in names:
        region = regions[name]
        if not isinstance(region, dict) or set(region) != {"state", "description", "parts"}:
            raise ValueError("Invalid region: " + name)
        state, description, geometry = region["state"], region["description"], region["parts"]
        if state not in STATES or not isinstance(description, str) or not isinstance(geometry, list):
            raise ValueError("Invalid region fields: " + name)
        if state == "pending":
            pending.append(name)
        elif not description.strip():
            issues.append(name + ": explain the design or intentional absence")
        if state == "present" and not geometry:
            issues.append(name + ": missing procedural geometry")
        if state == "absent" and geometry:
            issues.append(name + ": absent region cannot contain geometry")
        for index, part in enumerate(geometry):
            if not isinstance(part, dict) or not isinstance(part.get("id"), str):
                raise ValueError("Invalid part in " + name)
            if part["id"] in parts:
                raise ValueError("Duplicate part ID: " + part["id"])
            parts[part["id"]] = part
            try:
                validate_part(part, f"regions.{name}.parts[{index}]", materials)
            except ValueError as error:
                issues.append(str(error))
    if not isinstance(metadata.get("assetId"), str) or not metadata["assetId"].strip():
        issues.append("recipe.assetId: required")
    if not isinstance(metadata.get("camera"), dict):
        issues.append("recipe.camera: required")
    if not isinstance(metadata.get("materials"), dict) or not metadata["materials"]:
        issues.append("recipe.materials: required")
    goals = form.get("reviewGoals", [])
    if not isinstance(goals, list) or any(not isinstance(g, str) or not g.strip() for g in goals):
        raise ValueError("Review goals must be nonempty strings")
    order = form.get("partOrder", list(parts))
    if not isinstance(order, list) or any(not isinstance(i, str) for i in order):
        raise ValueError("Invalid part order")
    if len(order) != len(parts) or set(order) != set(parts):
        issues.append("partOrder: must contain every part exactly once")
    if not parts:
        issues.append("No procedural geometry")
    if "rig" in metadata and not pending:
        from .volume_rig_spec import compile_rig
        try:
            compile_rig(metadata["rig"], parts)
        except ValueError as error:
            issues.append(str(error))
    return {"contract": "A7_FORM_REPORT_V1", "pending": pending, "issues": issues,
            "partCount": len(parts), "readyToCompile": not pending and not issues,
            "artApproved": False, "runtimePromotion": False}


def compile_recipe(form: dict) -> VolumeRecipe:
    report = assess(form)
    if not report["readyToCompile"]:
        raise ValueError("Incomplete form: " + "; ".join(report["pending"] + report["issues"]))
    parts = {p["id"]: p for key in _region_names(form) for p in form["regions"][key]["parts"]}
    order = form.get("partOrder", list(parts))
    # Retain the renderer's actual recipe schema and native ordering.
    recipe = json.loads(json.dumps({**form["recipe"], "parts": [parts[i] for i in order]},
                                   allow_nan=False))
    execute({"contract": CONTRACT, "operation": "inspect", "recipe": recipe})
    return recipe


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    template_parser = sub.add_parser("template")
    template_parser.add_argument("--regions", nargs="+", help="Explicit semantic region names for a generic asset")
    for name in ("check", "compile"):
        command = sub.add_parser(name)
        command.add_argument("--form", required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == "template":
            result = template(args.regions)
        else:
            form = json.loads(args.form.read_text(encoding="utf-8"))
            if args.command == "compile":
                result = compile_recipe(form)
            else:
                result = assess(form)
                if result["readyToCompile"]:
                    result["recipeSha256"] = digest(compile_recipe(form))
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
        return 2 if args.command == "check" and not result["readyToCompile"] else 0
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps({"contract": "A7_FORM_ERROR_V1", "error": str(error)[:1000]}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
