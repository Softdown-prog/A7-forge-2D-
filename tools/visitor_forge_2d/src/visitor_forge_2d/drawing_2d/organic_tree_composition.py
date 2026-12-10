"""Assemble authored tree layouts from independently learned 2D organic parts."""
import argparse
from copy import deepcopy
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from io import BytesIO

import numpy as np
from PIL import Image

from . import organic_parameter_distribution as dist
from . import organic_surface_training as surface
from . import organic_surface_application as app
from . import organic_recipe_composition as comp
from . import organic_map_bridge as maps
from . import dataset_bridge as bridge

SCHEMA = "A7_LEARNED_TREE_LAYOUT_V1"
RESULT = "A7_LEARNED_TREE_COMPOSITION_V1"
ROLES = {"trunk":("wood-v1",{"branch_curved"}),
         "roots":("wood-v1",{"stump_radial"}),
         "branch":("wood-v1",{"branch_curved"}),
         "crown":("foliage-v1",{"rounded_shrub","rosette_cluster"})}
PARENTS = {"roots":{"trunk"}, "branch":{"trunk","branch"},
           "crown":{"trunk","branch","crown"}}
require=surface.require


def identity(value):
    return isinstance(value,str) and value.isascii() and value.isidentifier() and len(value)<=32


def validate(layout, models):
    require(set(layout)=={"schema","canvas","seed","parts","anchor"}
            and layout["schema"]==SCHEMA,"invalid tree layout")
    canvas=layout["canvas"]
    require(isinstance(canvas,list) and len(canvas)==2
            and all(type(v) is int and 64<=v<=512 for v in canvas),"invalid canvas")
    anchor=layout["anchor"]
    require(isinstance(anchor,list) and len(anchor)==2
            and all(type(v) is int and 0<=v<n for v,n in zip(anchor,canvas)),
            "invalid anchor")
    seed=layout["seed"]
    require(type(seed) is int and 0<=seed<2**64,"invalid seed")
    parts=layout["parts"]
    require(isinstance(parts,list) and 3<=len(parts)<=12,"invalid part count")
    seen={}
    for index,part in enumerate(parts):
        require(set(part)=={"id","role","parent","offset","form"}
                and identity(part["id"]) and part["id"] not in seen
                and part["role"] in ROLES,"invalid part")
        role=part["role"]
        parent=part["parent"]
        require((index==0 and role=="trunk" and parent is None)
                or (index>0 and role in PARENTS and parent in seen
                    and seen[parent] in PARENTS[role]),"invalid parent order or role")
        profile,families=ROLES[role]
        form=part["form"]
        got,fields=dist.condition(form,models[profile])
        require(got==profile and fields["family"] in families,"incorrect role family")
        offset=part["offset"]
        require(isinstance(offset,list) and len(offset)==2
                and all(type(v) is int and -256<=v<=512 for v in offset),"invalid offset")
        seen[part["id"]]=role
    require("roots" in seen.values() and "crown" in seen.values(),
            "tree requires roots and crown")
    return canvas


def place(image, offset, canvas):
    w,h=canvas
    require(image.ndim==3 and image.shape[2]==4 and image.dtype==np.uint8
            and np.all((image[...,3]==0)|(image[...,3]==255)),"invalid RGBA component")
    y,x=np.nonzero(image[...,3]==255)
    require(len(x)>0,"empty component")
    xx=x+offset[0]; yy=y+offset[1]
    require(np.all((xx>=0)&(xx<w)&(yy>=0)&(yy<h)),"component clipped")
    result=np.zeros((h,w,4),dtype=np.uint8)
    result[yy,xx]=image[y,x]
    return result


def assemble(parts, layers, canvas, anchor):
    """Opaque compositing in authored order; contacts use full pre-occlusion masks."""
    w,h=canvas
    learned=np.zeros((h,w,4),np.uint8)
    baseline=np.zeros_like(learned)
    labels=np.zeros((h,w),np.uint8)
    masks={}; records=[]
    for index,part in enumerate(parts,1):
        key=part["id"]
        a,b=layers[key]
        candidate=place(a,part["offset"],canvas)
        analytic=place(b,part["offset"],canvas)
        mask=candidate[...,3]==255
        require(np.array_equal(mask,analytic[...,3]==255),"baseline alpha mismatch")
        parent=part["parent"]
        contact=None
        if parent is not None:
            shared=mask & masks[parent]
            y,x=np.nonzero(shared)
            require(len(x)>=2,"disconnected or subpixel contact: "+key)
            contact={"parent":parent,"child":key,"overlapPixels":int(len(x)),
                     "pixel":[int(x[0]),int(y[0])]}
        masks[key]=mask
        learned[mask]=candidate[mask]
        baseline[mask]=analytic[mask]
        labels[mask]=index
        records.append({"id":key,"role":part["role"],"partLabel":index,
                        "fullPixels":int(mask.sum()),"contact":contact})
    for record in records:
        visible=int(np.count_nonzero(labels==record["partLabel"]))
        require(visible>0,"completely hidden component: "+record["id"])
        record["visiblePixels"]=visible
    x,y=anchor
    require(any(masks[p["id"]][y,x] for p in parts if p["role"] in {"trunk","roots"}),
            "anchor must lie on trunk or roots")
    mask=learned[...,3].copy()
    require(np.array_equal(mask,baseline[...,3]) and np.array_equal(mask>0,labels>0),
            "composite maps disagree")
    return {"tree.png":learned,"analytic-baseline.png":baseline,
            "mask.png":mask,"parts.png":labels},records


def generate(layout, models, finishes, checkout, output, inputs):
    require(set(models)==set(finishes)=={"wood-v1","foliage-v1"},"missing model pair")
    canvas=validate(layout,models)
    for profile,model in finishes.items():
        surface.weights(model)
        require(model["domain"]==comp.DOMAIN[profile],"finish profile mismatch")
    bridge.checked_checkout(checkout,bridge.ORGANIC_UPSTREAM_SHA)
    output=Path(output)
    require(not output.exists(),"output exists")
    output.parent.mkdir(parents=True,exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix=".a7-tree-",dir=output.parent))
    rng=np.random.default_rng(layout["seed"])
    layers={}; receipts={}
    try:
        for index,part in enumerate(layout["parts"]):
            key=part["id"]
            profile,fields=dist.condition(part["form"],models[ROLES[part["role"]][0]])
            mean,transform=dist.distribution(models[profile],fields["family"])
            params,attempts=dist.draw(profile,mean,transform,rng)
            require(params is not None,"parameter sampling rejected: "+key)
            authored=deepcopy(fields)
            authored["seed"]=int(surface.digest(surface.canonical(
                [SCHEMA,layout["seed"],fields["seed"],index,key]))[:16],16)
            recipe={**authored,**params}
            root=stage/"components"/key
            root.mkdir(parents=True)
            (root/"recipe.json").write_bytes(surface.canonical(recipe)+b"\n")
            receipt=maps.export(recipe,checkout,root/"maps")
            manifest,arrays=app.load_manifest(root/"maps"/"input.json",receipt["inputSha256"])
            review,images=app.apply(finishes[profile],manifest,arrays)
            app.write(root/"render",review,images)
            layers[key]=(images["candidate.png"],images["analytic-baseline.png"])
            receipts[key]={"recipeSha256":receipt["recipeSha256"],
                           "mapsManifestSha256":receipt["inputSha256"],
                           "renderReportSha256":surface.digest((root/"render"/"report.json").read_bytes()),
                           "samplingAttempts":attempts,"learnedParameters":params}
        images,records=assemble(layout["parts"],layers,canvas,layout["anchor"])
        hashes={}
        for name,array in images.items():
            stream=BytesIO()
            Image.fromarray(array).save(stream,format="PNG")
            raw=stream.getvalue()
            (stage/name).write_bytes(raw)
            hashes[name]=surface.digest(raw)
        report={"schema":RESULT,"canvas":canvas,"anchor":layout["anchor"],
                "layoutSha256":surface.digest(surface.canonical(layout)),
                "rendererCommit":bridge.ORGANIC_UPSTREAM_SHA,"inputs":inputs,
                "parts":records,"components":receipts,"outputs":hashes,
                "referenceMaskUsed":False,"targetRGBUsed":False,
                "layoutLearned":False,"layerOrder":"authored",
                "status":"review_required","artApproved":False,"runtimePromotion":False}
        (stage/"report.json").write_bytes(surface.canonical(report)+b"\n")
        require(not output.exists(),"output exists")
        stage.rename(output)
        return report
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ("layout","wood-distribution","foliage-distribution","wood-finish","foliage-finish"):
        parser.add_argument("--"+name,type=Path,required=True)
        parser.add_argument("--"+name+"-sha",required=True)
    parser.add_argument("--dataset-checkout",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    a=parser.parse_args()
    try:
        names=("layout","wood_distribution","foliage_distribution","wood_finish","foliage_finish")
        data={name:bridge.strict_json(comp.checked_file(getattr(a,name),getattr(a,name+"_sha"),
                    65536 if name=="layout" else 64*surface.MAX_FILE)) for name in names}
        inputs={name+"Sha256":getattr(a,name+"_sha") for name in names}
        print(json.dumps(generate(data["layout"],
            {"wood-v1":data["wood_distribution"],"foliage-v1":data["foliage_distribution"]},
            {"wood-v1":data["wood_finish"],"foliage-v1":data["foliage_finish"]},
            a.dataset_checkout,a.output,inputs)))
    except (OSError,ValueError,KeyError,TypeError,OverflowError,subprocess.SubprocessError,
            np.linalg.LinAlgError) as exc:
        parser.exit(2,f"tree composition rejected: {exc}\n")


if __name__=="__main__":
    main()
