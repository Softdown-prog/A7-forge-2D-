"""Reusable static revision review: common camera, scale, native masks and scores."""
import json
from pathlib import Path
from copy import deepcopy

from PIL import Image, ImageDraw

from .project_contract import fingerprint
from .reference_fit import HEIGHT, normalized, reference_targets, score_targets, frame_regressions
from .volume_game_scale import plan_scale
from .volume_masks import validate_spec, view_masks
from .volume_materials import settings, ShadowMap
from .volumetric import DIRECTIONS, mesh


def compare(baseline, candidate, baseline_spec, candidate_spec, report, detail,
            output, *, lighting, action="idle", indices=(0,), direction="south", height=96):
    """Compare two static revisions at baseline-derived scale, not independent zooms.

    Output is a new review directory. No mutation or runtime promotion.
    Reference score uses the same silhouette normalization as reference_fit.
    """
    if not isinstance(indices,(list,tuple)) or not 1<=len(indices)<=6:
        raise ValueError("Expected 1..6 reference indices")
    if direction not in DIRECTIONS or type(height) is not int or not 32<=height<=128:
        raise ValueError("Invalid comparison direction or height")
    if "rig" in baseline or "rig" in candidate:
        raise ValueError("Static review requires unrigged recipes")
    if baseline["camera"]!=candidate["camera"]:
        raise ValueError("Revision review requires identical authored cameras")
    validate_spec(baseline,baseline_spec)
    validate_spec(candidate,candidate_spec)
    targets=reference_targets(report,action,indices[0],detail,indices[1:])
    meshes=[mesh(baseline),mesh(candidate)]
    plan=plan_scale(baseline["camera"],meshes[0],[meshes[1]],height,
                    reference_direction=direction,padding=6,max_size=256)
    size=plan["size"]
    output=Path(output)
    output.mkdir(parents=True,exist_ok=False)
    directions=list(DIRECTIONS)
    board=Image.new("RGB",(size*len(directions)*2, (size*2+20)*2+20),(36,43,51))
    draw=ImageDraw.Draw(board)
    for col,d in enumerate(directions):
        draw.text((col*size*2+5,3),d,fill="white")
    result={"contract":"A7_STATIC_REVISION_REVIEW_V1","sourceSha256":report["sourceSha256"],
            "referenceReportSha256":fingerprint(report),"referenceDetailSha256":fingerprint(detail) if detail is not None else None,
            "action":action,"indices":list(indices),"comparisonDirection":direction,
            "scale":plan,"lighting":deepcopy(lighting),"directions":directions,"revisions":{},
            "artApproved":False,"runtimePromotion":False}
    for row,(label,recipe,spec,triangles) in enumerate(zip(
            ("baseline","candidate"),(baseline,candidate),(baseline_spec,candidate_spec),meshes,strict=True)):
        posed={**recipe,"camera":plan["camera"],"lighting":deepcopy(lighting)}
        _,light,_,_,_,shadows=settings(posed)
        shadow=ShadowMap(triangles,light) if shadows else None
        folder=output/label
        folder.mkdir()
        entry={"recipeSha256":fingerprint(recipe),"maskSpecSha256":fingerprint(spec),
               "views":{}}
        visible_slots=set()
        y=20+row*(size*2+20)
        draw.text((5,y),label,fill="white")
        for col,d in enumerate(directions):
            beauty,ids,masks=view_masks(posed,triangles,spec,d,size,shadow_map=shadow)
            alpha=beauty.getchannel("A")
            bounds=alpha.getbbox()
            if not bounds or min(bounds[0],bounds[1],size-bounds[2],size-bounds[3])<1:
                raise ValueError("Empty or clipped revision view")
            for family in masks.values():
                if list(map(sum,zip(*(m.getdata() for m in family.values()))))!=list(alpha.getdata()):
                    raise ValueError("Mask coverage mismatch")
            visible_slots.update(name for name,im in masks["slots"].items() if im.getbbox())
            path=folder/(d+".png")
            beauty.save(path,optimize=True)
            ids.save(folder/(d+"-ids.png"),optimize=True)
            for name,im in masks["slots"].items():
                im.save(folder/(d+"-"+name+".png"),optimize=True)
            entry["views"][d]={"file":str(path.relative_to(output)),
                                "bytes":path.stat().st_size,"visibleHeightPx":bounds[3]-bounds[1]}
            if d==direction:
                entry["score"]=score_targets(targets,normalized(alpha,HEIGHT/height))
            enlarged=beauty.resize((size*2,size*2),Image.Resampling.NEAREST)
            board.paste(enlarged,(col*size*2,y+20),enlarged)
        entry["visibleSlots"]=sorted(visible_slots)
        result["revisions"][label]=entry
    before=result["revisions"]["baseline"]["score"]
    after=result["revisions"]["candidate"]["score"]
    result["deltaIou"]=after["iou"]-before["iou"]
    result["regressedReferenceIndices"]=frame_regressions(before,after)
    board.save(output/"comparison.png",optimize=True)
    (output/"review.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n",encoding="utf-8")
    return result
