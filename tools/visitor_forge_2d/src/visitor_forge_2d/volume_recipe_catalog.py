"""Local, versioned catalog of real volumetric recipes; no component library."""
import argparse
import json
import re
from pathlib import Path

from .volume_worker import CONTRACT, digest, execute

CATALOG_CONTRACT = "A7_RECIPE_VERSION_V1"
_ID = re.compile(r"[a-z0-9][a-z0-9_-]{0,79}")
_HASH = re.compile(r"[0-9a-f]{64}")


def _check(value, pattern, label):
    if not isinstance(value, str) or not pattern.fullmatch(value):
        raise ValueError("Invalid " + label)
    return value


def _folder(root, asset_id):
    path = Path(root) / _check(asset_id, _ID, "asset ID")
    if path.is_symlink():
        raise ValueError("Recipe directory must not be a symlink")
    return path


def _path(root, asset_id, version):
    path = _folder(root, asset_id) / (_check(version, _HASH, "version") + ".json")
    if path.is_symlink():
        raise ValueError("Recipe file must not be a symlink")
    return path


def load(root, asset_id, version):
    record = json.loads(_path(root, asset_id, version).read_text(encoding="utf-8"))
    if not isinstance(record, dict) or record.get("contract") != CATALOG_CONTRACT:
        raise ValueError("Invalid recipe record")
    payload = {k: v for k, v in record.items() if k != "version"}
    if (record.get("assetId") != asset_id or record.get("version") != version
            or digest(payload) != version):
        raise ValueError("Recipe integrity check failed")
    return record


def save(root, asset_id, recipe, *, title, engine_ref, tags=(), parent=None):
    folder = _folder(root, asset_id)
    if not isinstance(title, str) or not title.strip() or len(title) > 200:
        raise ValueError("Invalid title")
    if not isinstance(engine_ref, str) or not engine_ref.strip() or len(engine_ref) > 200:
        raise ValueError("An engine version or commit reference is required")
    if isinstance(tags, str) or any(not isinstance(t, str) or not t.strip()
                                    or len(t) > 80 for t in tags):
        raise ValueError("Invalid tags")
    if parent is not None:
        load(root, asset_id, parent)
    validation = execute({"contract": CONTRACT, "operation": "inspect", "recipe": recipe})
    payload = {"contract": CATALOG_CONTRACT, "assetId": asset_id, "title": title.strip(),
               "engineRef": engine_ref.strip(), "tags": sorted(set(t.strip() for t in tags)),
               "parent": parent, "recipeSha256": digest(recipe), "recipe": recipe,
               "validation": validation}
    version = digest(payload)
    record = {**payload, "version": version}
    path = _path(root, asset_id, version)
    if path.exists():
        return load(root, asset_id, version)
    if parent is None and folder.exists() and any(folder.glob("*.json")):
        raise ValueError("An existing asset requires an explicit parent version")
    folder.mkdir(parents=True, exist_ok=True)
    serialized = json.dumps(record, ensure_ascii=False, sort_keys=True,
                            indent=2, allow_nan=False) + "\n"
    try:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(serialized)
    except FileExistsError:
        return load(root, asset_id, version)
    return record


def search(root, query="", asset_id=None):
    root = Path(root)
    folders = [_folder(root, asset_id)] if asset_id is not None else sorted(root.glob("*"))
    words = query.casefold().split()
    results = []
    for folder in folders:
        if not folder.is_dir() or folder.is_symlink() or not _ID.fullmatch(folder.name):
            continue
        for path in sorted(folder.glob("*.json")):
            if not _HASH.fullmatch(path.stem):
                continue
            record = load(root, folder.name, path.stem)
            haystack = " ".join([record["assetId"], record["title"], *record["tags"]]).casefold()
            if all(word in haystack for word in words):
                results.append({k: record[k] for k in
                                ("assetId", "version", "parent", "title", "tags",
                                 "engineRef", "recipeSha256")})
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", required=True, type=Path)
    commands = parser.add_subparsers(dest="command", required=True)
    store = commands.add_parser("save")
    store.add_argument("--asset", required=True)
    store.add_argument("--recipe", type=Path, required=True)
    store.add_argument("--title", required=True)
    store.add_argument("--engine-ref", required=True)
    store.add_argument("--tag", action="append", default=[])
    store.add_argument("--parent")
    find = commands.add_parser("search")
    find.add_argument("query", nargs="?", default="")
    history = commands.add_parser("history")
    history.add_argument("--asset", required=True)
    show = commands.add_parser("show")
    show.add_argument("--asset", required=True)
    show.add_argument("--version", required=True)
    show.add_argument("--recipe-only", action="store_true")
    args = parser.parse_args()
    try:
        if args.command == "save":
            recipe = json.loads(args.recipe.read_text(encoding="utf-8"))
            record = save(args.catalog, args.asset, recipe, title=args.title,
                          engine_ref=args.engine_ref, tags=args.tag, parent=args.parent)
            result = {k: record[k] for k in ("assetId", "version", "parent",
                                              "recipeSha256", "validation")}
        elif args.command == "search":
            result = search(args.catalog, args.query)
        elif args.command == "history":
            result = search(args.catalog, asset_id=args.asset)
        else:
            result = load(args.catalog, args.asset, args.version)
            if args.recipe_only:
                result = result["recipe"]
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps({"contract": "A7_RECIPE_CATALOG_ERROR_V1", "error": str(error)[:300]}))
        return 2
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, allow_nan=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
