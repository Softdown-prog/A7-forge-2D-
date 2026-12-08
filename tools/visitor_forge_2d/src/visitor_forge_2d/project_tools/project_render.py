"""Profile-bound static CPU preview worker. Never promotes runtime assets."""
from copy import deepcopy
import hashlib
import json
import shutil

from .project_contract import fingerprint, project_id
from .project_store import project_path, resume
from .volume_validation import fields, number
from .volume_game_scale import plan_scale
from .volume_materials import settings, ShadowMap
from .volume_color_depth import rgb565, indexed256
from .volumetric import mesh, render

CONTRACT = "A7_PROJECT_RENDER_V1"


def prepare(root, pid, request, *, contract=CONTRACT, extra_required=()):
    req = fields(request,"job",{"contract","projectId","profileSha256","jobId",
                 "recipe","format"} | set(extra_required),{"scaleClass","heightPx","budgetException"})
    if req["contract"]!=contract or req["projectId"]!=pid:
        raise ValueError("Job contract or project mismatch")
    job_id = project_id(req["jobId"])
    context = resume(root,pid)
    profile = context["profile"]
    if req["profileSha256"]!=context["profileSha256"]:
        raise ValueError("Stale profile revision")
    recipe = deepcopy(req["recipe"])
    if not isinstance(recipe,dict) or recipe.get("contract")!=profile["contracts"].get("recipe"):
        raise ValueError("Recipe contract does not match project")
    if not isinstance(recipe.get("camera"),dict):
        raise ValueError("Recipe camera requires asset-specific span and target")
    if "elevation" in recipe["camera"] and recipe["camera"]["elevation"]!=profile["camera"]["elevation"]:
        raise ValueError("Camera elevation conflicts with project")
    if "lighting" in recipe and recipe["lighting"]!=profile["lighting"]:
        raise ValueError("Lighting conflicts with project")
    recipe["camera"].update(profile["camera"])
    recipe["lighting"] = deepcopy(profile["lighting"])
    policy = profile["export"]
    fmt = req["format"]
    if fmt not in policy["formats"]:
        raise ValueError("Color format not allowed by project")
    if ("scaleClass" in req)==("heightPx" in req):
        raise ValueError("Choose exactly one scaleClass or heightPx")
    if "scaleClass" in req:
        cls = project_id(req["scaleClass"])
        if cls not in policy["referenceHeightsPx"]:
            raise ValueError("Unknown project scale class")
        height = policy["referenceHeightsPx"][cls]
    else:
        height = req["heightPx"]
        number(height,"job.heightPx",1,integer=True)
    reason = req.get("budgetException")
    if "budgetException" in req and (not policy["allowBudgetExceptions"]
            or not isinstance(reason,str) or not reason.strip()):
        raise ValueError("Budget exception not permitted or missing justification")
    return req, context, recipe, height, job_id, reason


def execute(root, pid, request):
    req, context, recipe, height, job_id, reason = prepare(root,pid,request)
    profile = context["profile"]
    policy = profile["export"]
    fmt = req["format"]
    triangles = mesh(recipe)
    directions = policy["directions"]
    reference_direction = "south" if "south" in directions else directions[0]
    plan = plan_scale(recipe["camera"],triangles,[],height,
                      reference_direction=reference_direction)
    if "scale" in profile["contracts"] and profile["contracts"]["scale"]!=plan["contract"]:
        raise ValueError("Scale contract does not match project")
    recipe["camera"] = plan["camera"]
    folder = project_path(root,pid)/"renders"
    if folder.is_symlink():
        raise ValueError("Symlink is not a workspace path")
    folder.mkdir(exist_ok=True)
    output = folder/job_id
    output.mkdir()  # exclusive; never overwrite previous jobs
    try:
        result = _render(recipe,triangles,plan,directions,fmt,output)
        total = sum(entry["bytes"] for entry in result.values())
        within = total<=policy["defaultBudgetBytes"]
        manifest = {"contract":"A7_PROJECT_RENDER_RESULT_V1",
                    "projectId":pid,"repository":profile["repository"],
                    "profileRevision":profile["revision"],"profileSha256":context["profileSha256"],
                    "requestSha256":fingerprint(req),"effectiveRecipeSha256":fingerprint(recipe),
                    "jobId":job_id,"format":fmt,"rowOrder":directions,
                    "scale":plan,"views":result,"totalBytes":total,
                    "budgetBytes":policy["defaultBudgetBytes"],"withinBudget":within,
                    "budgetException":reason,"budgetAccepted":within or reason is not None,
                    "decodedRgbaBytesEstimate":plan["size"]**2*4*len(directions),
                    "requireVisualApproval":policy["requireVisualApproval"],
                    "artApproved":False,"runtimePromotion":False}
        (output/"project-render.json").write_text(json.dumps(manifest,indent=2)+"\n",
                                                  encoding="utf-8")
        return manifest
    except Exception:
        shutil.rmtree(output)
        raise


def _render(recipe,triangles,plan,directions,fmt,output):
    _,light,_,_,_,shadows = settings(recipe)
    shadow = ShadowMap(triangles,light) if shadows else None
    result = {}
    for direction in directions:
        image = render(recipe,triangles,direction,plan["size"],shadow_map=shadow)
        bounds = image.getbbox()
        if not bounds or min(bounds[0],bounds[1],plan["size"]-bounds[2],
                             plan["size"]-bounds[3])<1:
            raise ValueError("Empty or clipped project preview")
        if fmt=="rgb565":
            image = rgb565(image)
        elif fmt=="indexed256":
            image = indexed256(image)
        path = output/(direction+".png")
        image.save(path,optimize=True)
        content = path.read_bytes()
        result[direction] = {"file":path.name,"bytes":len(content),
                             "sha256":hashlib.sha256(content).hexdigest(),
                             "visibleHeightPx":bounds[3]-bounds[1]}
    return result
