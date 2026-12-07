"""Project-bound animation and mask export; reuse the existing color QA engine."""
import json
import shutil
from itertools import chain

from .project_render import prepare
from .project_contract import fingerprint
from .project_store import project_path
from .volume_animation import clip_frames, validate_clip
from .volume_color_qa import run, MAX_FRAME_SIZE, validate_sheet_capacity
from .volume_game_scale import plan_scale
from .volume_masks import validate_spec, groups
from .volume_rig_catalog import rig_for_recipe
from .volumetric import mesh

CONTRACT = "A7_PROJECT_ANIMATION_V1"


def execute(root,pid,request):
    req,ctx,recipe,height,job_id,reason = prepare(
        root,pid,request,contract=CONTRACT,
        extra_required=("clips","maskSpec","referenceClip"))
    profile = ctx["profile"]
    policy = profile["export"]
    contracts = profile["contracts"]
    # A project job must not silently fall back to a pirate-specific legacy rig.
    rig_spec = recipe.get("rig")
    if not isinstance(rig_spec,dict) or rig_spec.get("contract")!=contracts.get("rig"):
        raise ValueError("Project animation requires matching declarative rig")
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe,triangles)
    clips = req["clips"]
    if not isinstance(clips,list) or not 1<=len(clips)<=8:
        raise ValueError("Expected 1..8 animation clips")
    for clip in clips:
        validate_clip(clip,rig)
        if clip["contract"]!=contracts.get("animation"):
            raise ValueError("Animation contract does not match project")
    by_id = {clip["id"]:clip for clip in clips}
    if len(by_id)!=len(clips):
        raise ValueError("Duplicate animation ID")
    reference_id = req["referenceClip"]
    if not isinstance(reference_id,str) or reference_id not in by_id:
        raise ValueError("Reference clip not present")
    reference = next(clip_frames(triangles,rig,by_id[reference_id]))
    spec = validate_spec(recipe,req["maskSpec"])
    if spec["contract"]!=contracts.get("masks"):
        raise ValueError("Mask contract does not match project")
    directions = policy["directions"]
    ref_direction = "south" if "south" in directions else directions[0]
    # Preserve native silhouette scale; reject unsupported frame/buffer sizes.
    plan = plan_scale(recipe["camera"],reference,
                      chain.from_iterable(clip_frames(triangles,rig,c) for c in clips),
                      height,reference_direction=ref_direction,max_size=MAX_FRAME_SIZE)
    if plan["contract"]!=contracts.get("scale"):
        raise ValueError("Scale contract does not match project")
    recipe["camera"] = plan["camera"]
    grouped = groups(recipe,spec)
    for clip in clips:
        validate_sheet_capacity(plan["size"],clip["frameCount"],directions,grouped)
    folder = project_path(root,pid)/"renders"
    if folder.is_symlink():
        raise ValueError("Symlink is not a workspace path")
    folder.mkdir(exist_ok=True)
    output = folder/job_id
    output.mkdir()
    try:
        fmt = req["format"]
        qa = run(recipe,clips,spec,output,plan["size"],formats=(fmt,),
                 directions=directions,strict_bounds=True)
        beauty = qa["totalSheetBytes"][fmt]
        masks = sum(a["maskBytes"] for a in qa["actions"].values())
        budget = policy["defaultBudgetBytes"]
        within = beauty<=budget
        manifest = {"contract":"A7_PROJECT_ANIMATION_RESULT_V1",
                    "projectId":pid,"repository":profile["repository"],
                    "profileRevision":profile["revision"],"profileSha256":ctx["profileSha256"],
                    "requestSha256":fingerprint(req),"effectiveRecipeSha256":fingerprint(recipe),
                    "jobId":job_id,"format":fmt,"rowOrder":directions,
                    "referenceClip":reference_id,"referenceFrame":0,"scale":plan,
                    "colorQa":"color-qa.json","actions":list(by_id),
                    "totalBytes":beauty,"maskBytes":masks,"totalWithMasksBytes":beauty+masks,
                    "maxEstimatedBufferBytes":qa["maxEstimatedBufferBytes"],
                    "bufferLimitBytes":qa["bufferLimitBytes"],
                    "budgetBytes":budget,"withinBudget":within,"budgetException":reason,
                    "budgetAccepted":within or reason is not None,
                    "decodedRgbaBytesEstimate":plan["size"]**2*4*len(directions)*
                                                sum(c["frameCount"] for c in clips),
                    "requireVisualApproval":policy["requireVisualApproval"],
                    "artApproved":False,"runtimePromotion":False}
        (output/"project-animation.json").write_text(json.dumps(manifest,indent=2)+"\n",
                                                     encoding="utf-8")
        return manifest
    except Exception:
        shutil.rmtree(output)
        raise
