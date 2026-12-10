"""Compose and render an organic geometry proposal with explicit author inputs."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np

from . import organic_geometry_training as geometry
from . import organic_surface_training as surface
from . import organic_surface_application as application
from . import organic_map_bridge as maps
from . import dataset_bridge as bridge

FORM = "A7_ORGANIC_AUTHOR_INPUT_V1"
RESULT = "A7_ORGANIC_COMPOSITION_V1"
DOMAIN = {"wood-v1":"wood", "foliage-v1":"canopy", "rock-v1":"weathered-rock"}
# Exact upstream recipe fields not predicted by the geometry model.
AUTHOR_FIELDS = {
    "wood-v1": {"schema","family","size","seed","angle","depth","bend","detail",
                "branches","bark","cut","light","ambient"},
    "foliage-v1": {"schema","family","size","seed","angle","depth","detail",
                   "stem","leaf","vein","light","ambient"},
    "rock-v1": {"schema","family","size","seed","angle","depth","roughness",
                "moss_coverage","moss_relief","edge_softness","stone","moss","light","ambient"},
}


def compose(form, model, mask):
    surface.require(set(form) == {"schema","profile","authorFields"}
                    and form["schema"] == FORM, "invalid author form")
    profile = form["profile"]
    surface.require(profile in AUTHOR_FIELDS and model["profile"] == profile,
                    "geometry profile mismatch")
    authored = form["authorFields"]
    surface.require(set(authored) == AUTHOR_FIELDS[profile],
                    "supply exactly non-predicted fields; no target geometry")
    surface.require(authored["schema"] == surface.PROFILES[geometry.PROFILE[profile]][2]
                    and authored["family"] in geometry.families(profile)
                    and type(authored["size"]) is int
                    and mask.shape == (authored["size"],authored["size"])
                    and type(authored["seed"]) is int, "invalid author condition")
    family = authored["family"]
    params = geometry.predict(model,family,mask)
    _,mean = geometry.model_arrays(model,family)
    baseline = geometry.decode(profile,mean)
    return ({**deepcopy(authored),**params}, {**deepcopy(authored),**baseline})


def iou(a,b):
    a,b = a == 255,b == 255
    union = np.count_nonzero(a | b)
    surface.require(union > 0,"empty union")
    return float(np.count_nonzero(a & b)/union)


def checked_file(path, expected, limit=64*surface.MAX_FILE):
    path = Path(path).resolve(strict=True)
    raw = surface.read(path.parent,path.name,limit)
    surface.require(surface.digest(raw)==expected,"file hash mismatch: "+path.name)
    return raw


def run(form, geometry_model, surface_model, mask, checkout, output, identities):
    profile = form["profile"]
    surface.weights(surface_model)
    surface.require(profile in DOMAIN and surface_model["domain"]==DOMAIN[profile],
                    "surface model domain mismatch")
    candidate,baseline = compose(form,geometry_model,mask)
    output=Path(output)
    surface.require(not output.exists(),"output exists")
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".a7-organic-compose-",dir=output.parent))
    try:
        metrics={}
        for name,recipe in (("learned",candidate),("family-mean",baseline)):
            root=stage/name
            root.mkdir()
            (root/"recipe.json").write_bytes(surface.canonical(recipe)+b"\n")
            receipt=maps.export(recipe,checkout,root/"maps")
            manifest,arrays=application.load_manifest(root/"maps"/"input.json",
                                                       receipt["inputSha256"])
            report,images=application.apply(surface_model,manifest,arrays)
            application.write(root/"render",report,images)
            metrics[name]={"maskIoU":iou(mask,arrays["mask"]),
                           "recipeSha256":receipt["recipeSha256"],
                           "mapsManifestSha256":receipt["inputSha256"],
                           "renderReportSha256":surface.digest((root/"render"/"report.json").read_bytes())}
        report={"schema":RESULT,"profile":profile,"family":candidate["family"],
                "inputs":identities,"rendererCommit":bridge.ORGANIC_UPSTREAM_SHA,
                "learnedFields":[v[0] for v in geometry.FIELDS[profile]],
                "authorFields":sorted(AUTHOR_FIELDS[profile]),"metrics":metrics,
                "iouGain":metrics["learned"]["maskIoU"]-metrics["family-mean"]["maskIoU"],
                "status":"review_required","targetRGBUsed":False,
                "referenceMaskUsed":True,"automaticSelection":False,
                "artApproved":False,"runtimePromotion":False}
        (stage/"report.json").write_bytes(surface.canonical(report)+b"\n")
        surface.require(not output.exists(),"output exists")
        stage.rename(output)
        return report
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in ("form","geometry-model","surface-model","mask","dataset-checkout","output"):
        parser.add_argument("--"+key,type=Path,required=True)
    for key in ("form-sha","geometry-model-sha","surface-model-sha","mask-sha"):
        parser.add_argument("--"+key,required=True)
    a=parser.parse_args()
    try:
        form=bridge.strict_json(checked_file(a.form,a.form_sha,65536))
        gm=bridge.strict_json(checked_file(a.geometry_model,a.geometry_model_sha))
        sm=bridge.strict_json(checked_file(a.surface_model,a.surface_model_sha))
        size=form["authorFields"]["size"]
        surface.require(type(size) is int and 64<=size<=256,"invalid canvas")
        mask=surface.png(checked_file(a.mask,a.mask_sha,surface.MAX_FILE),"L",size)
        identities={"formFileSha256":a.form_sha,"geometryModelFileSha256":a.geometry_model_sha,
                    "surfaceModelFileSha256":a.surface_model_sha,"maskFileSha256":a.mask_sha}
        print(json.dumps(run(form,gm,sm,mask,a.dataset_checkout,a.output,identities)))
    except (OSError,ValueError,KeyError,TypeError,OverflowError,subprocess.SubprocessError) as exc:
        parser.exit(2,f"organic composition rejected: {exc}\n")


if __name__=="__main__":
    main()
