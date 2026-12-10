"""Bounded render-level validation of organic geometry, with frozen author presets."""
import argparse
from collections import defaultdict
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import tempfile

import numpy as np

from . import organic_geometry_training as geo
from . import organic_recipe_composition as comp
from . import organic_surface_training as surface
from . import organic_map_bridge as maps
from . import organic_surface_application as app
from . import dataset_bridge as bridge

PRESET = "A7_ORGANIC_RENDER_VALIDATION_PRESET_V1"
RESULT = "A7_ORGANIC_RENDER_VALIDATION_V1"
MAX_RENDER_CASES = 64
require = surface.require


def check_presets(spec, profile, size):
    require(set(spec) == {"schema", "profile", "perFamilyPerSeed", "forms"}
            and spec["schema"] == PRESET and spec["profile"] == profile,
            "invalid validation preset")
    cap = spec["perFamilyPerSeed"]
    require(type(cap) is int and 1 <= cap <= 16, "invalid per-group budget")
    forms = spec["forms"]
    require(isinstance(forms, dict) and set(forms) == set(geo.families(profile)),
            "one preset per family required")
    for family, form in forms.items():
        require(set(form) == {"schema","profile","authorFields"}
                and form["schema"] == comp.FORM and form["profile"] == profile,
                "invalid author form")
        fields = form["authorFields"]
        require(set(fields) == comp.AUTHOR_FIELDS[profile]
                and fields["schema"] == surface.PROFILES[geo.PROFILE[profile]][2]
                and fields["family"] == family and fields["size"] == size
                and type(fields["size"]) is int and type(fields["seed"]) is int,
                "invalid frozen author fields")
    return cap, forms


def render_mask(recipe, checkout):
    # Same backend used for both candidates; no target RGB or surface weights.
    with tempfile.TemporaryDirectory(prefix="a7-organic-validation-") as temp:
        output = Path(temp) / "maps"
        receipt = maps.export(recipe, checkout, output)
        _, arrays = app.load_manifest(output / "input.json", receipt["inputSha256"])
        return arrays["mask"]


def summarize(rows):
    require(bool(rows), "empty validation family")
    accepted = [r for r in rows if r["learnedIoU"] is not None]
    baseline = float(np.mean([r["baselineIoU"] for r in rows]))
    penalized = sum(r["learnedIoU"] for r in accepted) / len(rows)
    return {"samples":len(rows), "accepted":len(accepted),
            "rejected":len(rows)-len(accepted),
            "baselineMeanIoU":baseline,
            "learnedMeanIoUAccepted":float(np.mean([r["learnedIoU"] for r in accepted]))
                if accepted else None,
            "learnedMeanIoURejectionsZero":penalized,
            "penalizedIoUGain":penalized-baseline}


def evaluate(root, expected, model, spec, checkout, identities):
    root = Path(root).resolve(strict=True)
    report = geo.metadata(root, expected)
    profile = model["profile"]
    require(profile in geo.FIELDS and profile in report["config"]["profiles"],
            "unsupported profile")
    require(model["corpusSha256"] == expected
            and model["configSha256"] == report["config_sha256"]
            and model["trainManifestSha256"] == report["splits"]["train"]["sha256"]
            and model["trainSeedGroups"] == report["config"]["seeds"]["train"],
            "model/corpus mismatch")
    cap, forms = check_presets(spec, profile, report["config"]["size"])
    seeds = report["config"]["seeds"]["validation"]
    per_group = min(cap, report["config"]["per_family_per_seed"])
    budget = len(seeds) * len(forms) * per_group
    require(0 < budget <= MAX_RENDER_CASES, "validation render budget exceeded")
    bridge.checked_checkout(checkout, bridge.ORGANIC_UPSTREAM_SHA)
    ids,pixels = set(model["trainingIds"]),set(model["trainingRasterHashes"])
    groups = defaultdict(list)
    baselines, weights = {}, {}
    for family, form in forms.items():
        w,mean = geo.model_arrays(model,family)
        weights[family] = w
        recipe = {**deepcopy(form["authorFields"]), **geo.decode(profile,mean)}
        baselines[family] = render_mask(recipe,checkout)
    scanned = 0
    for key,pixel,family,x,_,mask,seed,index in geo.read_rows(
            root,report,"validation",profile,include_mask=True):
        scanned += 1
        require(key not in ids and pixel not in pixels,"train/validation leakage")
        if index >= per_group:
            continue
        baseline = comp.iou(mask,baselines[family])
        prediction = np.r_[1.,x] @ weights[family]
        row = {"sampleId":key,"globalSeed":seed,"index":index,"baselineIoU":baseline,
               "learnedIoU":None,"rejection":None}
        try:
            params = geo.decode(profile,prediction)
        except ValueError:
            row["rejection"] = "parameters_out_of_bounds"
        else:
            recipe = {**deepcopy(forms[family]["authorFields"]),**params}
            # Unexpected renderer/contract errors abort the whole evaluation;
            # do not report these as successful or silently omit them.
            candidate = render_mask(recipe,checkout)
            row["learnedIoU"] = comp.iou(mask,candidate)
        groups[family].append(row)
    require(set(groups)==set(forms) and sum(map(len,groups.values()))==budget,
            "unexpected selected validation count")
    results = {f:summarize(rows) for f,rows in sorted(groups.items())}
    return {"schema":RESULT,"protocol":geo.PROTOCOL,"profile":profile,
            "inputs":identities,"corpusSha256":expected,
            "validationManifestSha256":report["splits"]["validation"]["sha256"],
            "rendererCommit":bridge.ORGANIC_UPSTREAM_SHA,
            "selection":"first indices of every validation seed and family",
            "perFamilyPerSeed":per_group,"scannedProfileRows":scanned,"samples":budget,
            "families":results,"cases":dict(groups),
            "macroBaselineIoU":float(np.mean([v["baselineMeanIoU"] for v in results.values()])),
            "macroLearnedIoURejectionsZero":float(np.mean(
                [v["learnedMeanIoURejectionsZero"] for v in results.values()])),
            "officialTestAccessed":False,"targetRGBUsedAsFeature":False,
            "authorPresetIndependenceVerified":False,
            "artApproved":False,"runtimePromotion":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for k in ("corpus","model","preset","dataset-checkout","output"):
        parser.add_argument("--"+k,type=Path,required=True)
    for k in ("corpus-sha","model-sha","preset-sha"):
        parser.add_argument("--"+k,required=True)
    a=parser.parse_args()
    try:
        model=bridge.strict_json(comp.checked_file(a.model,a.model_sha))
        spec=bridge.strict_json(comp.checked_file(a.preset,a.preset_sha,65536))
        report=evaluate(a.corpus,a.corpus_sha,model,spec,a.dataset_checkout,
                        {"modelFileSha256":a.model_sha,"presetFileSha256":a.preset_sha})
        with a.output.open("xb") as f:
            f.write(surface.canonical(report)+b"\n")
    except (OSError,ValueError,KeyError,TypeError,OverflowError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"organic render validation rejected: {exc}\n")


if __name__=="__main__":
    main()
