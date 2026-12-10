"""Learn bounded family-conditioned geometry distributions and sample without masks."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import tempfile

import numpy as np

from . import organic_geometry_training as geo
from . import organic_surface_training as surface
from . import organic_recipe_composition as comp
from . import organic_map_bridge as maps
from . import organic_surface_application as app
from . import dataset_bridge as bridge

MODEL = "A7_ORGANIC_PARAMETER_DISTRIBUTION_V1"
RESULT = "A7_ORGANIC_GENERATED_BATCH_V1"
MAX_BATCH = 32
MAX_ATTEMPTS = 64
require = surface.require


def fit(root, expected, profile):
    root = Path(root).resolve(strict=True)
    meta = geo.metadata(root, expected)
    require(profile in geo.FIELDS and profile in meta["config"]["profiles"],
            "unsupported profile")
    k = len(geo.FIELDS[profile])
    stats = {f:[0,np.zeros(k),np.zeros((k,k))] for f in geo.families(profile)}
    ids, pixels = [], []
    for key,pixel,family,_,y in geo.read_rows(root,meta,"train",profile):
        n,mean,m2 = stats[family]
        n += 1
        delta = y-mean
        mean += delta/n
        m2 += np.outer(delta,y-mean)
        stats[family][0] = n
        ids.append(key); pixels.append(pixel)
    models = {}
    for family,(n,mean,m2) in stats.items():
        require(n >= max(8,k+1), "insufficient samples for distribution: "+family)
        cov = m2/(n-1)
        cov = (cov+cov.T)/2
        models[family] = {"count":n,"mean":mean.tolist(),"covariance":cov.tolist()}
    return {"schema":MODEL,"protocol":geo.PROTOCOL,"datasetRevision":geo.REVISION,
            "profile":profile,"fields":[f[0] for f in geo.FIELDS[profile]],
            "corpusSha256":expected,"configSha256":meta["config_sha256"],
            "trainManifestSha256":meta["splits"]["train"]["sha256"],
            "trainSeedGroups":meta["config"]["seeds"]["train"],"families":models,
            "trainingIds":ids,"trainingRasterHashes":pixels,
            "artApproved":False,"runtimePromotion":False}


def distribution(model,family):
    profile = model["profile"]
    require(profile in geo.FIELDS and model["schema"]==MODEL
            and model["protocol"]==geo.PROTOCOL and model["datasetRevision"]==geo.REVISION
            and model["fields"]==[f[0] for f in geo.FIELDS[profile]]
            and set(model["families"])==set(geo.families(profile))
            and family in model["families"]
            and model["artApproved"] is False and model["runtimePromotion"] is False,
            "invalid distribution")
    k=len(geo.FIELDS[profile])
    item=model["families"][family]
    mean=np.asarray(item["mean"],dtype=float)
    cov=np.asarray(item["covariance"],dtype=float)
    require(mean.shape==(k,) and cov.shape==(k,k)
            and np.all(np.isfinite(mean)) and np.all((mean>=0)&(mean<=1))
            and np.all(np.isfinite(cov)) and np.allclose(cov,cov.T,atol=1e-10,rtol=0)
            and type(item["count"]) is int and item["count"]>=max(8,k+1),
            "invalid distribution moments")
    eig,vec=np.linalg.eigh(cov)
    require(np.min(eig)>=-1e-10 and np.max(eig)<=k/2,"invalid covariance")
    # Small negative eigenvalues from floating-point roundoff only.
    transform=vec @ np.diag(np.sqrt(np.maximum(eig,0)))
    return mean,transform


def draw(profile,mean,transform,rng):
    for attempt in range(1,MAX_ATTEMPTS+1):
        z=mean+transform @ rng.standard_normal(len(mean))
        if np.all(np.isfinite(z)) and np.all((z>=0)&(z<=1)):
            return geo.decode(profile,z),attempt
    return None,MAX_ATTEMPTS


def condition(form,model):
    require(set(form)=={"schema","profile","authorFields"} and form["schema"]==comp.FORM,
            "invalid author form")
    profile=form["profile"]
    require(profile in comp.AUTHOR_FIELDS and model["profile"]==profile,
            "profile mismatch")
    fields=form["authorFields"]
    require(set(fields)==comp.AUTHOR_FIELDS[profile]
            and fields["schema"]==surface.PROFILES[geo.PROFILE[profile]][2]
            and fields["family"] in geo.families(profile)
            and type(fields["size"]) is int and 64<=fields["size"]<=256
            and type(fields["seed"]) is int,"invalid author fields")
    return profile,fields


def generate(model,form,surface_model,checkout,output,count,seed,identities):
    require(type(count) is int and 1<=count<=MAX_BATCH and type(seed) is int
            and 0<=seed<2**64,"invalid generation budget/seed")
    profile,fields=condition(form,model)
    family=fields["family"]
    mean,transform=distribution(model,family)
    surface.weights(surface_model)
    require(surface_model["domain"]==comp.DOMAIN[profile],"surface model mismatch")
    bridge.checked_checkout(checkout,bridge.ORGANIC_UPSTREAM_SHA)
    rng=np.random.default_rng(seed)
    output=Path(output)
    require(not output.exists(),"output exists")
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".a7-organic-generate-",dir=output.parent))
    rows=[]; raster=set(); mask_ids=set(); recipe_ids=set()
    known_training_rasters=set(model['trainingRasterHashes'])
    try:
        for index in range(count):
            params,attempts=draw(profile,mean,transform,rng)
            row={"index":index,"attempts":attempts,"status":"rejected"}
            if params is None:
                row["reason"]="out_of_bounds_sampling"
                rows.append(row)
                continue
            # Vary only learned fields and a separately derived procedural seed.
            authored=deepcopy(fields)
            authored["seed"]=int(surface.digest(surface.canonical(
                ["A7_ORGANIC_GENERATION_SEED_V1",fields["seed"],seed,index]))[:16],16)
            recipe={**authored,**params}
            rid=surface.digest(surface.canonical(recipe))
            require(rid not in recipe_ids,"duplicate generated recipe")
            recipe_ids.add(rid)
            item=stage/f"sample-{index:03d}"
            item.mkdir()
            (item/"recipe.json").write_bytes(surface.canonical(recipe)+b"\n")
            receipt=maps.export(recipe,checkout,item/"maps")
            manifest,arrays=app.load_manifest(item/"maps"/"input.json",receipt["inputSha256"])
            report,images=app.apply(surface_model,manifest,arrays)
            app.write(item/"render",report,images)
            rgba_sha=surface.digest(images["candidate.png"].tobytes())
            mask_sha=surface.digest(arrays["mask"].tobytes())
            row.update({"status":"review_required","recipeSha256":rid,
                        "parameters":params,"rasterSha256":rgba_sha,"maskRasterSha256":mask_sha,
                        "duplicateRaster":rgba_sha in raster,"duplicateMask":mask_sha in mask_ids,
                        "matchesTrainingRaster":rgba_sha in known_training_rasters,
                        "path":item.name,
                        "renderReportSha256":surface.digest((item/"render"/"report.json").read_bytes())})
            raster.add(rgba_sha); mask_ids.add(mask_sha)
            rows.append(row)
        result={"schema":RESULT,"profile":profile,"family":family,"count":count,
                "rendered":sum(r["status"]=="review_required" for r in rows),
                "rejected":sum(r["status"]=="rejected" for r in rows),
                "uniqueRasters":len(raster),"uniqueMasks":len(mask_ids),
                "generationSeed":seed,"rendererCommit":bridge.ORGANIC_UPSTREAM_SHA,
                "inputs":identities,"referenceMaskUsed":False,"targetRGBUsed":False,
                "automaticSelection":False,"rows":rows,
                "artApproved":False,"runtimePromotion":False}
        (stage/"report.json").write_bytes(surface.canonical(result)+b"\n")
        require(not output.exists(),"output exists")
        stage.rename(output)
        return result
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def evaluate(root,expected,model,seed):
    root=Path(root).resolve(strict=True)
    meta=geo.metadata(root,expected)
    profile=model["profile"]
    require(model["corpusSha256"]==expected
            and model["configSha256"]==meta["config_sha256"]
            and model["trainManifestSha256"]==meta["splits"]["train"]["sha256"]
            and model["trainSeedGroups"]==meta["config"]["seeds"]["train"],
            "model/corpus mismatch")
    require(type(seed) is int and 0<=seed<2**64,"invalid evaluation seed")
    rng=np.random.default_rng(seed)
    ids=set(model["trainingIds"]); pixels=set(model["trainingRasterHashes"])
    groups={f:{"target":[],"generated":[],"uniform":[],"rejected":0}
            for f in geo.families(profile)}
    distributions={f:distribution(model,f) for f in groups}
    for key,pixel,f,_,y in geo.read_rows(root,meta,"validation",profile):
        require(key not in ids and pixel not in pixels,"train/validation leakage")
        g=groups[f]
        g["target"].append(y)
        # One fixed-budget sample and one uniform baseline per validation row;
        # neither sees target parameters during generation.
        params,_=draw(profile,*distributions[f],rng)
        g["uniform"].append(geo.target(profile,geo.decode(profile,rng.random(len(y)))))
        if params is None:
            g["rejected"]+=1
        else:
            g["generated"].append(geo.target(profile,params))
    results={}
    for f,g in groups.items():
        require(bool(g["target"]),"missing validation family")
        truth=np.asarray(g["target"])
        def moments(samples):
            if not samples:
                return None
            data=np.asarray(samples)
            return {"meanMAE":float(np.mean(np.abs(data.mean(axis=0)-truth.mean(axis=0)))),
                    "stdMAE":float(np.mean(np.abs(data.std(axis=0)-truth.std(axis=0))))}
        results[f]={"samples":len(truth),"accepted":len(g["generated"]),
                    "rejected":g["rejected"],"learnedAccepted":moments(g["generated"]),
                    "uniformBaseline":moments(g["uniform"])}
    return {"schema":"A7_ORGANIC_DISTRIBUTION_EVALUATION_V1","profile":profile,
            "protocol":geo.PROTOCOL,"corpusSha256":expected,
            "validationManifestSha256":meta["splits"]["validation"]["sha256"],
            "modelSha256":surface.digest(surface.canonical(model)),
            "evaluationSeed":seed,"families":results,
            "officialTestAccessed":False,"artApproved":False,"runtimePromotion":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    for cmd in ("fit","evaluate","generate"):
        p=sub.add_parser(cmd)
        p.add_argument("--output",type=Path,required=True)
        if cmd!="generate":
            p.add_argument("--corpus",type=Path,required=True)
            p.add_argument("--corpus-sha",required=True)
        if cmd=="fit":
            p.add_argument("--profile",choices=tuple(geo.FIELDS),required=True)
        else:
            p.add_argument("--model",type=Path,required=True)
            p.add_argument("--model-sha",required=True)
            p.add_argument("--seed",type=int,required=True)
        if cmd=="generate":
            for key in ("form","surface-model","dataset-checkout"):
                p.add_argument("--"+key,type=Path,required=True)
            for key in ("form-sha","surface-model-sha"):
                p.add_argument("--"+key,required=True)
            p.add_argument("--count",type=int,required=True)
    a=parser.parse_args()
    try:
        if a.command=="fit":
            result=fit(a.corpus,a.corpus_sha,a.profile)
        else:
            model=bridge.strict_json(comp.checked_file(a.model,a.model_sha))
            if a.command=="evaluate":
                result=evaluate(a.corpus,a.corpus_sha,model,a.seed)
            else:
                form=bridge.strict_json(comp.checked_file(a.form,a.form_sha,65536))
                sm=bridge.strict_json(comp.checked_file(a.surface_model,a.surface_model_sha))
                result=generate(model,form,sm,a.dataset_checkout,a.output,a.count,a.seed,
                    {"distributionFileSha256":a.model_sha,"formFileSha256":a.form_sha,
                     "surfaceModelFileSha256":a.surface_model_sha})
                print(json.dumps(result))
                return
        with a.output.open("xb") as f:
            f.write(surface.canonical(result)+b"\n")
    except (OSError,ValueError,KeyError,TypeError,OverflowError,subprocess.SubprocessError,
            np.linalg.LinAlgError) as exc:
        parser.exit(2,f"organic distribution rejected: {exc}\n")


if __name__=="__main__":
    main()
