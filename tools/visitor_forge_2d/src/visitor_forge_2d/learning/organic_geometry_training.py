"""CPU silhouette-to-geometry regression on Dataset V0.8.0 in-domain corpus.

Estimates a restricted subset of authored geometry parameters. It does not
reconstruct a full recipe, identify hidden branches, or generate geometry
without an input silhouette. No upstream Python dependency.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np
from . import organic_surface_training as common

CORPUS = "A7_ORGANIC_IN_DOMAIN_V1"
ROW = "A7_ORGANIC_IN_DOMAIN_SAMPLE_V1"
PROTOCOL = "seed_group_in_domain"
MODEL = "A7_ORGANIC_GEOMETRY_MODEL_V1"
REVISION = "887f03f0b868ffcd46a42c69f5bc82c488b8119f"
# Bounds are authored upstream validation bounds, not learned from validation.
FIELDS = {
    "wood-v1": (("width", .10, .22, False), ("length", .48, .68, False)),
    "foliage-v1": (("spread", .40, .62, False), ("leaf_width", .035, .095, False),
                   ("leaf_length", .09, .20, False), ("branches", 4, 9, True),
                   ("leaves_per_branch", 3, 7, True)),
    "rock-v1": (("rx", .32, .65, False), ("ry", .28, .60, False),
                ("irregularity", 0, .22, False)),
}
PROFILE = {"wood-v1": "wood", "foliage-v1": "canopy", "rock-v1": "rock"}
GRID = 8
RIDGE = .01
MAX_ROWS = 100000
require = common.require
digest = common.digest
canonical = common.canonical


def families(profile):
    return tuple(f for f, split in common.PROFILES[PROFILE[profile]][3].items()
                 if split == "train")


def metadata(root, expected):
    raw = common.read(root, "corpus.json", 16 * common.MAX_FILE)
    require(digest(raw) == expected, "corpus hash mismatch")
    report = json.loads(raw)
    require(report["schema"] == CORPUS and report["protocol"] == PROTOCOL
            and report["generator"] == "0.8.0"
            and report["cross_split_duplicates_checked"] is True
            and report["official_test_accessed"] is False
            and report["official_ood_compatible"] is False
            and report["art_approved"] is False and report["training_approved"] is False,
            "unsupported corpus")
    cfg = report["config"]
    require(digest(canonical(cfg)) == report["config_sha256"], "config hash mismatch")
    profiles = cfg["profiles"]
    require(isinstance(profiles, list) and profiles and len(set(profiles)) == len(profiles)
            and all(p in FIELDS for p in profiles), "unsupported profile selection")
    seeds = cfg["seeds"]
    require(set(seeds) == {"train", "validation"} and set(report["splits"]) == set(seeds),
            "unexpected split")
    for groups in seeds.values():
        require(isinstance(groups, list) and groups and all(type(s) is int for s in groups)
                and len(set(groups)) == len(groups), "invalid seed groups")
    require(not set(seeds["train"]) & set(seeds["validation"]), "seed leakage")
    count, size = cfg["per_family_per_seed"], cfg["size"]
    require(type(count) is int and count > 0 and type(size) is int and 64 <= size <= 256,
            "invalid config")
    for split in seeds:
        n = len(seeds[split]) * sum(len(families(p)) for p in profiles) * count
        m = report["splits"][split]
        require(m["count"] == n and n <= MAX_ROWS
                and m["path"] == split + "/samples.jsonl", "invalid split size/path")
    require(report["count"] == sum(m["count"] for m in report["splits"].values()),
            "invalid total")
    return report


def descriptor(mask):
    require(mask.ndim == 2 and mask.shape[0] == mask.shape[1]
            and 64 <= mask.shape[0] <= 256 and mask.dtype == np.uint8
            and np.all((mask == 0) | (mask == 255))
            and np.any(mask == 255), "expected binary square mask")
    # Occupancy grid with normalized coordinates and no target recipe/seed input.
    a = mask.astype(np.float64) / 255
    edges = np.linspace(0, len(a), GRID+1, dtype=int)
    return np.array([a[edges[y]:edges[y+1], edges[x]:edges[x+1]].mean()
                     for y in range(GRID) for x in range(GRID)])


def target(profile, recipe):
    values = []
    for field, low, high, integer in FIELDS[profile]:
        v = recipe[field]
        require(type(v) in (int, float) and np.isfinite(v) and low <= v <= high
                and (not integer or type(v) is int), "invalid target field: " + field)
        values.append((v-low)/(high-low))
    return np.array(values)


def read_rows(root, report, split, profile, *, include_mask=False):
    require(split in ("train", "validation") and profile in report["config"]["profiles"],
            "unsupported split/profile")
    cfg = report["config"]
    meta = report["splits"][split]
    schedule = ((p, f, seed, i) for seed in cfg["seeds"][split] for p in cfg["profiles"]
                for f in families(p) for i in range(cfg["per_family_per_seed"]))
    # Stream one split; confirm manifest hash before yielding any data.
    from hashlib import sha256
    path = root / meta["path"]
    require(path.resolve().is_relative_to(root) and not path.is_symlink()
            and path.stat().st_size <= 512 * 1024 * 1024, "unsafe manifest")
    with path.open("rb") as stream:
        h = sha256()
        for line in stream:
            require(len(line) <= 65536, "manifest row too large")
            h.update(line)
        require(h.hexdigest() == meta["sha256"], "manifest hash mismatch")
        stream.seek(0)
        h2 = sha256()
        seen, pixels, seeds = set(), set(), set()
        counts = Counter()
        for line in stream:
            h2.update(line)
            row = json.loads(line)
            item = next(schedule, None)
            require(item is not None, "unexpected row")
            p, f, group, index = item
            provenance, recipe = row["provenance"], row["target"]["recipe"]
            key = digest(canonical(recipe))
            local = int(digest(canonical([CORPUS, p, f, group, index]))[:16], 16)
            pixel = row["rgba_sha256"]
            require(row["schema"] == ROW and row["protocol"] == PROTOCOL
                    and row["split"] == split and row["profile"] == p
                    and row["sample_id"] == key
                    and row["input"] == {"kind":"organic","family":f,"canvas":cfg["size"]}
                    and recipe["schema"] == common.PROFILES[PROFILE[p]][2]
                    and recipe["family"] == f and recipe["size"] == cfg["size"]
                    and recipe["seed"] == local
                    and provenance == {"source":"original_analytic_formula",
                        "generator":report["generator"],"official_family_split":"train",
                        "global_seed":group,"local_seed":local,"index":index}
                    and row["material_labels"] == common.MATERIAL_LABELS[PROFILE[p]]
                    and row["art_approved"] is False and row["training_approved"] is False,
                    "invalid scheduled row")
            require(isinstance(pixel,str) and len(pixel)==64
                    and key not in seen and pixel not in pixels and local not in seeds,
                    "duplicate or invalid row identity")
            seen.add(key); pixels.add(pixel); seeds.add(local)
            counts[p,f] += 1
            require(set(row["assets"]) == set(common.maps_for(PROFILE[p])), "missing maps")
            if p != profile:
                continue
            # Verify actual selected mask AND target image alpha, no RGB as features.
            arrays = {}
            for kind in ("mask", "image"):
                entry = row["assets"][kind]
                relative = f"{split}/assets/{key}-{kind}.png"
                require(entry["path"] == relative, "invalid asset path")
                raw = common.read(root, relative)
                require(digest(raw) == entry["sha256"] and len(raw) == entry["bytes"],
                        "asset identity mismatch")
                arrays[kind] = common.png(raw, common.MAPS[kind], cfg["size"])
            require(digest(arrays["image"].tobytes()) == pixel
                    and np.array_equal(arrays["image"][...,3], arrays["mask"]),
                    "mask/raster mismatch")
            item = (key, pixel, f, descriptor(arrays["mask"]), target(p,recipe))
            yield (*item, arrays["mask"], group, index) if include_mask else item
        require(h2.hexdigest() == meta["sha256"] and next(schedule,None) is None
                and len(seen) == meta["count"]
                and meta["family_counts"] == [{"profile":p,"family":f,"count":n}
                   for (p,f),n in sorted(counts.items())], "split schedule mismatch")


def fit(root, expected, profile):
    root = Path(root).resolve(strict=True)
    report = metadata(root, expected)
    require(profile in FIELDS, "unknown profile")
    d = GRID**2 + 1
    k = len(FIELDS[profile])
    stats = {f: [np.zeros((d,d)), np.zeros((d,k)), np.zeros(k), 0]
             for f in families(profile)}
    ids, pixels = [], []
    for key,pixel,f,x,y in read_rows(root,report,"train",profile):
        a,b,total,n = stats[f]
        z = np.r_[1.,x]
        a += np.outer(z,z); b += np.outer(z,y); total += y
        stats[f][3] = n+1
        ids.append(key); pixels.append(pixel)
    models = {}
    for f,(a,b,total,n) in stats.items():
        require(n>=2, "insufficient family training rows")
        penalty = np.eye(d)*RIDGE
        penalty[0,0] = 0
        w = np.linalg.solve(a/n+penalty,b/n)
        models[f] = {"weights":w.tolist(),"mean":(total/n).tolist(),"count":n}
    return {"schema":MODEL,"protocol":PROTOCOL,"datasetRevision":REVISION,
            "profile":profile,"grid":GRID,"ridge":RIDGE,"generator":report["generator"],
            "corpusSha256":expected,"configSha256":report["config_sha256"],
            "trainManifestSha256":report["splits"]["train"]["sha256"],
            "trainSeedGroups":report["config"]["seeds"]["train"],
            "fields":[f[0] for f in FIELDS[profile]],"families":models,
            "trainingIds":ids,"trainingRasterHashes":pixels,
            "artApproved":False,"runtimePromotion":False}


def model_arrays(model, family):
    profile = model["profile"]
    require(profile in FIELDS and model["schema"] == MODEL
            and model["protocol"] == PROTOCOL and model["datasetRevision"] == REVISION
            and model["grid"] == GRID and model["ridge"] == RIDGE
            and model["fields"] == [f[0] for f in FIELDS[profile]]
            and set(model["families"]) == set(families(profile))
            and family in model["families"]
            and model["artApproved"] is False and model["runtimePromotion"] is False,
            "invalid model or unsupported family")
    item = model["families"][family]
    w, mean = np.array(item["weights"],dtype=float), np.array(item["mean"],dtype=float)
    k = len(FIELDS[profile])
    require(w.shape == (GRID**2+1,k) and mean.shape == (k,)
            and np.all(np.isfinite(w)) and np.all((mean>=0)&(mean<=1)), "invalid weights")
    return w,mean


def decode(profile, prediction):
    # Explicit abstention instead of clipping an invalid prediction.
    require(np.all(np.isfinite(prediction)) and np.all((prediction>=0)&(prediction<=1)),
            "prediction outside authored bounds")
    result = {}
    for (name,low,high,integer),v in zip(FIELDS[profile],prediction):
        value = float(low+(high-low)*v)
        result[name] = int(round(value)) if integer else value
    return result


def predict(model, family, mask):
    w,_ = model_arrays(model,family)
    values = np.r_[1.,descriptor(mask)] @ w
    return decode(model["profile"],values)


def evaluate(root, expected, model):
    root = Path(root).resolve(strict=True)
    report = metadata(root,expected)
    require(model["corpusSha256"] == expected
            and model["configSha256"] == report["config_sha256"]
            and model["trainManifestSha256"] == report["splits"]["train"]["sha256"]
            and model["trainSeedGroups"] == report["config"]["seeds"]["train"],
            "model/corpus mismatch")
    profile = model["profile"]
    ids,pixels = set(model["trainingIds"]),set(model["trainingRasterHashes"])
    groups = {f:[] for f in families(profile)}
    for key,pixel,f,x,y in read_rows(root,report,"validation",profile):
        require(key not in ids and pixel not in pixels,"train/validation leakage")
        w,mean = model_arrays(model,f)
        pred = np.r_[1.,x] @ w
        valid = bool(np.all(np.isfinite(pred)) and np.all((pred>=0)&(pred<=1)))
        # Raw error includes rejected predictions. Discrete decoded accuracy is separate.
        raw = float(np.mean(np.abs(pred-y)))
        base = float(np.mean(np.abs(mean-y)))
        decoded = None
        if valid:
            params = decode(profile,pred)
            v = np.array([(params[k]-lo)/(hi-lo) for k,lo,hi,_ in FIELDS[profile]])
            decoded = float(np.mean(np.abs(v-y)))
        groups[f].append((raw,base,decoded))
    results = {}
    for f,rows in groups.items():
        require(bool(rows),"missing validation family")
        valid = [v[2] for v in rows if v[2] is not None]
        results[f] = {"samples":len(rows),"accepted":len(valid),
                      "rejected":len(rows)-len(valid),
                      "rawNormalizedMAE":float(np.mean([v[0] for v in rows])),
                      "familyMeanBaselineMAE":float(np.mean([v[1] for v in rows])),
                      "acceptedDecodedMAE":float(np.mean(valid)) if valid else None}
    return {"schema":"A7_ORGANIC_GEOMETRY_EVALUATION_V1","protocol":PROTOCOL,
            "profile":profile,"corpusSha256":expected,
            "validationManifestSha256":report["splits"]["validation"]["sha256"],
            "modelSha256":digest(canonical(model)),"families":results,
            "macroRawNormalizedMAE":float(np.mean([v["rawNormalizedMAE"] for v in results.values()])),
            "macroFamilyMeanBaselineMAE":float(np.mean([v["familyMeanBaselineMAE"] for v in results.values()])),
            "artApproved":False,"runtimePromotion":False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command",required=True)
    for command in ("fit","evaluate","predict"):
        p = sub.add_parser(command)
        p.add_argument("--output",type=Path,required=True)
        if command != "predict":
            p.add_argument("--corpus",type=Path,required=True)
            p.add_argument("--corpus-sha",required=True)
        if command == "fit":
            p.add_argument("--profile",choices=tuple(FIELDS),required=True)
        else:
            p.add_argument("--model",type=Path,required=True)
            p.add_argument("--model-sha",required=True)
        if command == "predict":
            p.add_argument("--mask",type=Path,required=True)
            p.add_argument("--mask-sha",required=True)
            p.add_argument("--family",required=True)
            p.add_argument("--size",type=int,required=True)
    a = parser.parse_args()
    try:
        if a.command == "fit":
            result = fit(a.corpus,a.corpus_sha,a.profile)
        else:
            raw = a.model.read_bytes()
            require(digest(raw)==a.model_sha,"model hash mismatch")
            model = json.loads(raw)
            if a.command == "evaluate":
                result = evaluate(a.corpus,a.corpus_sha,model)
            else:
                raw = a.mask.read_bytes()
                require(digest(raw)==a.mask_sha and 64<=a.size<=256,"mask identity/size mismatch")
                params = predict(model,a.family,common.png(raw,"L",a.size))
                result = {"schema":"A7_ORGANIC_GEOMETRY_PROPOSAL_V1",
                          "profile":model["profile"],"family":a.family,"size":a.size,
                          "parameters":params,"maskSha256":a.mask_sha,"modelSha256":a.model_sha,
                          "status":"review_required","completeRecipe":False,
                          "artApproved":False,"runtimePromotion":False}
        with a.output.open("xb") as f:
            f.write(canonical(result)+b"\n")
    except (OSError,ValueError,KeyError,TypeError,OverflowError,np.linalg.LinAlgError) as exc:
        parser.exit(2,f"organic geometry rejected: {exc}\n")


if __name__ == "__main__":
    main()
