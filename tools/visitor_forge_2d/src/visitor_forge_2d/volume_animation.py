"""Reusable, strictly validated joint-keyframe animation, independent of the renderer."""
from .volume_validation import fields, array, number, obj, vector, fail
from .volume_foot_contact import validate_contacts, center_xy, contact_offset
from .volume_air_phase import validate_air_phases, air_height

CONTRACT = "A7_VOLUME_CLIP_V1"
ZERO = (0, 0, 0)


def validate_clip(clip, rig):
    data = fields(clip, "clip", {"contract", "id", "loop", "frameCount",
                  "frameDurationMs", "groundParts", "keyframes"}, {"footContacts", "airPhases", "groundMode"})
    if data["contract"] != CONTRACT:
        fail("clip.contract", "Unsupported animation contract")
    name = data["id"]
    if not isinstance(name, str) or not name.isascii() or not name.isidentifier():
        fail("clip.id", "Expected ASCII identifier")
    if type(data["loop"]) is not bool:
        fail("clip.loop", "Expected boolean")
    number(data["frameCount"], "clip.frameCount", 4, 32, integer=True)
    number(data["frameDurationMs"], "clip.frameDurationMs", 20, 1000, integer=True)
    if data["frameDurationMs"] % 10:
        fail("clip.frameDurationMs", "Expected multiples of 10 for GIF timing")
    ground = array(data["groundParts"], "clip.groundParts", 1, 256)
    if any(not isinstance(p, str) or p not in rig.bindings for p in ground):
        fail("clip.groundParts", "Unknown mesh part")
    if len(set(ground)) != len(ground):
        fail("clip.groundParts", "Duplicate mesh part")
    if data.get("groundMode", "parts") not in ("parts", "mesh"):
        fail("clip.groundMode", "Expected parts or mesh")
    if "footContacts" in data:
        validate_contacts(data["footContacts"], ground, rig)
    if "airPhases" in data:
        validate_air_phases(data["airPhases"], data.get("footContacts", []),
                            data["frameCount"], data["loop"])
    keys = array(data["keyframes"], "clip.keyframes", 2, 32)
    previous = -1
    for i, key in enumerate(keys):
        path = f"clip.keyframes[{i}]"
        fields(key, path, {"time", "rotations"}, set())
        number(key["time"], path+".time", 0, 1)
        if key["time"] <= previous:
            fail(path+".time", "Keyframes must increase")
        previous = key["time"]
        rotations = obj(key["rotations"], path+".rotations")
        for joint, angles in rotations.items():
            if joint not in rig.joints:
                fail(path+".rotations", "Unknown joint")
            vector(angles, path+".rotations."+joint, -180, 180)
    if keys[0]["time"] != 0 or keys[-1]["time"] != 1:
        fail("clip.keyframes", "Endpoints must be 0 and 1")
    if data["loop"] and any(tuple(keys[0]["rotations"].get(j, ZERO)) !=
                            tuple(keys[-1]["rotations"].get(j, ZERO)) for j in rig.joints):
        fail("clip.keyframes", "Loop endpoints must match")
    return data


def sample_pose(keys, time):
    """Sample validated keys; omitted joints mean bind pose, not previous value."""
    for a, b in zip(keys, keys[1:]):
        if time <= b["time"]:
            t = (time-a["time"])/(b["time"]-a["time"])
            t = t*t*(3-2*t)
            # Exact endpoint values avoid cancellation on return to bind pose.
            joints = a["rotations"].keys() | b["rotations"].keys()
            if time == a["time"]:
                return {j: tuple(a["rotations"].get(j, ZERO)) for j in joints}
            if time == b["time"]:
                return {j: tuple(b["rotations"].get(j, ZERO)) for j in joints}
            return {j: tuple(x+(y-x)*t for x,y in zip(a["rotations"].get(j, ZERO),
                        b["rotations"].get(j, ZERO))) for j in joints}
    raise ValueError("Time outside timeline")


def clip_frames(triangles, rig, clip):
    """Render-independent mesh poses, with rigid equipment bindings preserved."""
    clip = validate_clip(clip, rig)
    count = clip["frameCount"]
    denominator = count if clip["loop"] else count-1
    support = set(rig.bindings) if clip.get("groundMode") == "mesh" else set(clip["groundParts"])
    triangles = list(triangles)
    contacts = clip.get("footContacts", [])
    anchors = [center_xy(rig.pose(triangles, sample_pose(clip["keyframes"], c["anchor"])),
                         c["part"]) for c in contacts]
    for index in range(count):
        time = index/denominator
        posed = rig.pose(triangles, sample_pose(clip["keyframes"], time))
        ground = min(p[2] for name, _, vertices in posed if name in support for p in vertices)
        dx, dy = contact_offset(posed, time, contacts, anchors)
        lift = air_height(time, clip.get("airPhases", []))
        if lift:
            yield [(name, mat, tuple((x+dx,y+dy,z-ground+lift) for x,y,z in vertices))
                   for name, mat, vertices in posed]
        elif dx or dy:
            yield [(name, mat, tuple((x+dx,y+dy,z-ground) for x,y,z in vertices))
                   for name, mat, vertices in posed]
        else:
            yield [(name, mat, tuple((x,y,z-ground) for x,y,z in vertices))
                   for name, mat, vertices in posed]
