"""Inspect source geometry contracts without rendering or discarding parameters."""
from collections import Counter
from .volume_validation import validate_recipe
from .volumetric import mesh
import math

CONTRACT = "A7_SOURCE_OPERATIONS_V1"
# Source semantics, not merely names of visually similar native primitives.
GEOMETRY_GAPS = {
    "sphere": ("icosphere_source_orientation_parity",),
    "cone": (),
    "cyl": ("smooth_vertex_normals",),
    "tube": ("bezier_source_handle_radius_frame_parity", "bezier_source_bevel_tessellation_parity", "smooth_vertex_normals"),
    "poly": ("smooth_vertex_normals", "polygon_source_solidify_parity"),
    "grid": ("deformed_grid_solidify_subdivision", "smooth_vertex_normals"),
    "torus": ("smooth_vertex_normals",),
}


def probe_radial(kind, args):
    """Exercise the real native mesh path, not a static capability whitelist."""
    part = {"id": "probe", "material": "probe", "center": args["loc"],
            "height": args["h"], "sides": args["verts"],
            "rotation": [math.degrees(x) for x in args["rot"]]}
    if kind == "cyl":
        part.update(kind="cylinder", radius=args["r"], scale=args["scale"])
    else:
        part.update(kind="frustum", bottomRadius=args["r1"], topRadius=args["r2"])
    triangles = mesh({"contract": "A7_VOLUMETRIC_V1",
                      "materials": {"probe": [0, 0, 0]},
                      "camera": {"elevation": 28, "span": 2, "target": [0, 0, 0]},
                      "parts": [part]})
    if not triangles:
        raise ValueError("Native radial mesh is empty")
    return len(triangles)


def probe_curved(kind, args):
    part = {"id": "probe", "material": "probe"}
    if kind == "sphere":
        part.update(kind="icosphere", center=args["loc"], radii=args["scale"],
                    subdivisions=args["sub"], rotation=[math.degrees(x) for x in args["rot"]])
    else:
        if args.get("handleType") != "AUTO":
            raise ValueError("Unmapped source handle policy")
        part.update(kind="bezierTube", points=args["pts"], radii=args["radii"],
                    resolution=args["res"], bevelResolution=args["bevelResolution"],
                    fillCaps=args["fillCaps"])
    triangles = mesh({"contract": "A7_VOLUMETRIC_V1",
                      "materials": {"probe": [0, 0, 0]},
                      "camera": {"elevation": 28, "span": 2, "target": [0, 0, 0]},
                      "parts": [part]})
    if not triangles:
        raise ValueError("Native curved mesh is empty")
    return len(triangles)


def probe_polygon(args):
    part = {"id": "probe", "kind": "polygonSolid", "material": "probe",
            "points": args["pts"], "thickness": args["thick"],
            "offset": args["solidifyOffset"], "center": args["loc"],
            "rotation": [math.degrees(x) for x in args["rot"]]}
    return len(mesh({"contract": "A7_VOLUMETRIC_V1",
                     "materials": {"probe": [0, 0, 0]},
                     "camera": {"elevation": 28, "span": 2, "target": [0, 0, 0]},
                     "parts": [part]}))


def inspect_source(recipe):
    if set(recipe) != {"contract", "assetId", "source", "palette", "materials",
                       "operations", "orientationDegrees", "studio", "framing"}:
        raise ValueError("Invalid source recipe envelope")
    if recipe["contract"] != CONTRACT:
        raise ValueError("Unknown source recipe")
    ops, materials = recipe["operations"], recipe["materials"]
    if not isinstance(ops, list) or not ops or not isinstance(materials, dict):
        raise ValueError("Missing source operations or materials")
    gaps = Counter()
    occurrences = []
    names = Counter()
    for index, op in enumerate(ops):
        kind, args = op["kind"], op["parameters"]
        name, material = args["name"], args["m"]
        names[name] += 1
        if material not in materials:
            raise ValueError("Unknown source material")
        features = set(GEOMETRY_GAPS.get(kind, ("unsupported_source_operation:" + kind,)))
        geometry_probe = None
        if kind in ("cyl", "cone"):
            # Native geometry works independently of material or source shading.
            # Angular registration against Blender is still an explicit gap.
            features.add("radial_source_phase_parity")
            try:
                geometry_probe = {"triangles": probe_radial(kind, args)}
            except (ValueError, KeyError, TypeError) as error:
                features.add("native_radial_parameter_incompatibility")
                geometry_probe = {"error": str(error)}
        if kind == "poly":
            try:
                geometry_probe = {"triangles": probe_polygon(args)}
            except (ValueError, KeyError, TypeError) as error:
                features.add("native_polygon_parameter_incompatibility")
                geometry_probe = {"error": str(error)}
        if kind in ("sphere", "tube"):
            try:
                geometry_probe = {"triangles": probe_curved(kind, args)}
            except (ValueError, KeyError, TypeError) as error:
                features.add("native_curved_parameter_incompatibility")
                geometry_probe = {"error": str(error)}
        if kind == "sphere" and not args.get("flat", False):
            features.add("smooth_vertex_normals")
        if kind == "sphere" and args.get("disp"):
            features.add("deterministic_mesh_displacement")
        if kind == "sphere" and args.get("ss"):
            features.add("mesh_subdivision_modifier")
        if kind == "cone" and not args.get("flat", True):
            features.add("smooth_vertex_normals")
        if kind == "cone" and args.get("bevel"):
            features.add("mesh_bevel_modifier")
        if args.get("parent") is not None:
            features.add("source_parent_transform")
        if kind == "torus":
            # Validate actual native torus parameters independently of source shading.
            # RGB is a validation placeholder ONLY; never a converted source material.
            part = {"id": "band", "kind": "torus", "material": "probe",
                    "center": args["location"], "majorRadius": args["major_radius"],
                    "minorRadius": args["minor_radius"],
                    "majorSegments": args["major_segments"],
                    "minorSegments": args["minor_segments"],
                    "rotation": [math.degrees(x) for x in args["rotation"]]}
            try:
                validate_recipe({"contract": "A7_VOLUMETRIC_V1",
                                 "materials": {"probe": [0, 0, 0]},
                                 "camera": {"elevation": 28, "span": 2, "target": [0, 0, 0]},
                                 "parts": [part]})
            except ValueError:
                features.add("native_torus_parameter_incompatibility")
        mat = materials[material]
        features.add("linear_rgb_material_input")
        if mat.get("trans"):
            features.add("material_transmission_ior")
        if mat.get("sss"):
            features.add("material_subsurface")
        if mat.get("emit") is not None:
            features.add("material_independent_emission_rgb_strength")
        if mat.get("bump"):
            features.add("material_noise_bump")
        if mat.get("spec") != .5:
            features.add("material_specular_ior_level")
        if mat.get("sheen") or mat.get("coat"):
            features.add("material_sheen_coat")
        gaps.update(features)
        occurrences.append({"index": index, "name": name, "kind": kind,
                            "material": material, "gaps": sorted(features),
                            "nativeGeometryProbe": geometry_probe})
    global_gaps = ["source_multi_light_world_studio", "source_icon_root_framing"]
    if any(n > 1 for n in names.values()) or any(not n.isidentifier() for n in names):
        global_gaps.append("source_part_identity_normalization")
    gaps.update(global_gaps)
    return {"contract": "A7_SOURCE_INSPECTION_RESULT_V1", "operation": "inspect",
            "assetId": recipe["assetId"], "source": recipe["source"],
            "operationCount": len(ops), "kindCounts": dict(sorted(Counter(
                op["kind"] for op in ops).items())),
            "compatible": not gaps, "gaps": dict(sorted(gaps.items())),
            "globalGaps": global_gaps, "operations": occurrences,
            "rendered": False, "artApproved": False, "runtimePromotion": False}
