"""Bridge posed mesh and independent projectile export; no gameplay simulation."""
import math
from .effects.projectiles import validate as validate_projectile
from .effects.export import DIRECTIONS as EFFECT_DIRECTIONS
from .project_contract import fingerprint
from .volume_animation import clip_samples, validate_clip
from .volume_game_scale import axes
from .volume_rig_catalog import rig_for_recipe
from .volumetric import DIRECTIONS, mesh

CONTRACT = "A7_CAST_EVENT_V1"


def launch_event(recipe, clip, event, projectile, scale, directions):
    """Use the actual exported pose at one zero-based frame.

    The anchor is the center of the posed source part's bounds, not a
    guessed pixel or an inferred socket. Coordinates use the renderer's
    continuous pixel space; offsets are relative to the character ground
    origin. Cardinal effect rows follow the direction names.
    """
    if (not isinstance(event, dict)
            or set(event) != {"contract","clipId","releaseFrame","sourcePart","projectileId"}
            or event["contract"] != CONTRACT):
        raise ValueError("Invalid cast event contract")
    validate_projectile(projectile)
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    validate_clip(clip, rig)
    frame = event["releaseFrame"]
    if (clip["loop"] or event["clipId"] != clip["id"]
            or type(frame) is not int or not 0 <= frame < clip["frameCount"]
            or event["projectileId"] != projectile["assetId"]
            or not isinstance(event["sourcePart"],str)
            or event["sourcePart"] not in rig.bindings):
        raise ValueError("Invalid cast event binding")
    if (not isinstance(directions,(list,tuple)) or not directions
            or len(set(directions)) != len(directions)
            or any(d not in DIRECTIONS or d not in EFFECT_DIRECTIONS for d in directions)):
        raise ValueError("Invalid cast directions")
    if (scale.get("contract") != "A7_GAME_SCALE_V1"
            or scale["camera"]["target"] != recipe["camera"]["target"]
            or scale["camera"]["elevation"] != recipe["camera"]["elevation"]
            or not math.isclose(scale["size"]/scale["camera"]["span"],scale["pixelsPerUnit"])):
        raise ValueError("Cast event must use the actual character scale")
    sample = next(s for i,s in enumerate(clip_samples(triangles,rig,clip)) if i==frame)
    points = [v for name,_,vertices in sample.triangles
              if name == event["sourcePart"] for v in vertices]
    if not points:
        raise ValueError("Cast source has no geometry")
    center = [(min(v[axis] for v in points)+max(v[axis] for v in points))/2
              for axis in range(3)]
    relative = [v-t for v,t in zip(center,scale["camera"]["target"],strict=True)]
    per_unit = scale["pixelsPerUnit"]
    half = scale["size"]/2
    views = {}
    for direction in directions:
        right,up = axes(scale["camera"],direction)
        point = [half+sum(a*b for a,b in zip(relative,right,strict=True))*per_unit,
                 half-sum(a*b for a,b in zip(relative,up,strict=True))*per_unit]
        if not all(0<=v<scale["size"] for v in point):
            raise ValueError("Cast source outside character frame")
        ground = scale["groundOriginPx"][direction]
        views[direction] = {"anchorPx":point,"offsetFromGroundPx":[a-b for a,b in zip(point,ground,strict=True)],
                            "projectileRow":EFFECT_DIRECTIONS.index(direction)}
    return {"contract":"A7_CAST_EVENT_RESULT_V1",
            "event":event,"recipeSha256":fingerprint(recipe),"clipSha256":fingerprint(clip),
            "projectileSha256":fingerprint(projectile),"scaleSha256":fingerprint(scale),
            "releaseTimeMs":frame*clip["frameDurationMs"],
            "sourcePosition":center,"sourceAnchor":"posed-part-bounds-center",
            "characterFrameSize":scale["size"],"views":views,
            "projectilePivotPx":[projectile["size"]/2]*2,
            "artApproved":False,"runtimePromotion":False}
