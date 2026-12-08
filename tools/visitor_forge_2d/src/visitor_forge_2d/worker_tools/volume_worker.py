"""Deterministic, allowlisted volumetric worker operations for agents."""
import argparse
import hashlib
import json
from pathlib import Path

from .volumetric import mesh, run, DIRECTIONS, MAX_FRAME_SIZE, MAX_RASTER_EDGE

CONTRACT = "A7_WORKER_REQUEST_V1"


def capabilities():
    from .volume_color_qa import MAX_BUFFER_BYTES
    return {"contract": "A7_WORKER_CAPABILITIES_V1",
            "operations": {
                "inspect": {"output": "geometry and material inventory", "writes": False},
                "render": {"output": "four CPU previews, mesh, materials and manifest", "writes": True},
            },
            "limits": {"size": [32, 256], "supersample": [1, 2], "parts": 256},
            "nativePrimitives": ["box", "ellipsoid", "tube", "torus", "faceted", "cylinder", "frustum", "icosphere", "bezierTube", "polygonSolid"],
            "staticNauticalForm": {"contract": "A7_STATIC_NAUTICAL_FORM_V1", "module": "visitor_forge_2d.volume_nautical", "maxChains": 8, "maxCoils": 16, "maxLinksPerChain": 32, "nativeOutput": "A7_VOLUMETRIC_V1"},
            "staticTimberForm": {"contract": "A7_STATIC_TIMBER_FORM_V1", "module": "visitor_forge_2d.volume_timber", "maxTimbers": 32, "maxSplintersPerTimber": 8, "nativeOutput": "A7_VOLUMETRIC_V1"},
            "staticOrganicForm": {"contract": "A7_STATIC_ORGANIC_FORM_V1", "module": "visitor_forge_2d.volume_organic", "maxFans": 8, "maxPlates": 32, "nativeOutput": "A7_VOLUMETRIC_V1"},
            "staticBranchForm": {"contract": "A7_STATIC_BRANCH_FORM_V1", "module": "visitor_forge_2d.volume_branching", "maxTrees": 8, "maxBranchesPerTree": 32, "nativeOutput": "A7_VOLUMETRIC_V1"},
            "facetedLimits": {"rings": [2, 8], "radialSamples": [3, 16], "maxTrianglesPerPart": 256},
            "sourceInspection": {"contract": "A7_SOURCE_OPERATIONS_V1", "operation": "inspect",
                                 "renders": False, "compatibilityIsNotApproval": True},
            "heterogeneousBatch": {"contract": "A7_WORKER_BATCH_V1", "maxJobs": 256,
                                   "maxWorkers": 4, "memoryLimit": "external container/cgroup",
                                   "operations": ["inspect", "render"]},
            "projectWorkspace": {"module":"visitor_forge_2d.project_workspace",
                                 "contract":"A7_PROJECT_V1",
                                 "commands":["list","create","resume","revise","checkpoint","render","animate"],
                                 "staticRenderContract":"A7_PROJECT_RENDER_V1",
                                 "animationContract":"A7_PROJECT_ANIMATION_V1",
                                 "deliveryContract":"A7_ASSET_DELIVERY_V1",
                                 "deliveryOption":"--delivery",
                                 "deliveryFormOption":"--form",
                                 "deliveryContextOptions":["--context-background","--context-origin","--context-source"],
                                 "staticFrameLimit":MAX_FRAME_SIZE,
                                 "animationFrameLimit":MAX_FRAME_SIZE,
                                 "maxRasterEdge":MAX_RASTER_EDGE,
                                 "animationAtlasBufferLimitBytes":MAX_BUFFER_BYTES},
            "recipeCatalog": {"module": "visitor_forge_2d.volume_recipe_catalog",
                              "commands": ["save", "search", "history", "show"]},
            "referenceExtract": {"module": "visitor_forge_2d.reference_extract",
                                 "layoutContract": "A7_REFERENCE_LAYOUT_V1",
                                 "reportContract": "A7_REFERENCE_REPORT_V1",
                                 "requiresAI": False, "infersRig": False,
                                 "shapeModule": "visitor_forge_2d.reference_shape",
                                 "shapeContract": "A7_REFERENCE_SHAPE_V1",
                                 "detailModule": "visitor_forge_2d.reference_detail",
                                 "detailContract": "A7_REFERENCE_DETAIL_V1",
                                 "landmarkModule": "visitor_forge_2d.reference_landmarks",
                                 "landmarkContract": "A7_REFERENCE_LANDMARKS_V1",
                                 "trackContract": "A7_REFERENCE_TRACKS_V1",
                                 "appearanceModule": "visitor_forge_2d.reference_appearance",
                                 "appearanceContract": "A7_REFERENCE_APPEARANCE_V1",
                                 "recoveryMaxGap": [0, 2],
                                 "similarityModule": "visitor_forge_2d.reference_deform",
                                 "similarityOption": "--deform",
                                 "intermediateAnchors": ["manual", "unobservable"],
                                 "graphModule": "visitor_forge_2d.reference_graph",
                                 "graphContract": "A7_REFERENCE_GRAPH_V1",
                                 "graphReportContract": "A7_REFERENCE_GRAPH_REPORT_V1",
                                 "guidedModule": "visitor_forge_2d.reference_guided",
                                 "guidanceContract": "A7_REFERENCE_GUIDANCE_V1"},
            "designForm": {"module": "visitor_forge_2d.volume_design_form",
                           "contract": "A7_HUMANOID_FORM_V1",
                           "contracts": ["A7_HUMANOID_FORM_V1", "A7_REGION_FORM_V1"],
                           "genericTemplateOption": "--regions",
                           "commands": ["template", "check", "compile"]},
            "typing": {"module": "visitor_forge_2d.volume_types",
                       "runtimeValidation": "visitor_forge_2d.volume_validation",
                       "strict": True, "coercion": False},
            "materialColor": {"format": "RGB8", "saturation": [0, 2],
                              "defaultSaturation": 1, "scope": "per material",
                              "export": "effective RGB in MTL"},
            "animationPreview": {"contract": "A7_VOLUME_CLIP_V1",
                                 "module": "visitor_forge_2d.volume_animation_preview",
                                 "rigAdapter": "pirate", "rigAdapters": ["declarative", "pirate"], "frames": [4, 32]},
            "maskExport": {"contract": "A7_VOLUME_MASK_SPEC_V1",
                           "module": "visitor_forge_2d.volume_masks",
                           "families": ["slots", "materials"],
                           "optionalFamilies": ["regions", "equipmentSlots"],
                           "supersample": 1},
            "animatedMaskExport": {"module":"visitor_forge_2d.volume_color_qa",
                                   "contract":"A7_COLOR_QA_V1","rigAdapter":"pirate",
                                   "rigAdapters":["declarative","pirate"],
                                   "families":["slots","materials","regions","equipmentSlots"]},
            "animatedColorBatch": {"module":"visitor_forge_2d.volume_color_batch",
                                   "contract":"A7_VOLUME_ANIMATED_COLOR_BATCH_V1",
                                   "maxVariants":16,"cliOption":"--clips"},
            "pending": ["generic_animation_worker", "bounded_repair", "cache", "browser_worker"],
            "requiresBlender": False, "artApproval": False}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    allow_nan=False).encode("utf-8")).hexdigest()


def execute(request, output=None):
    if isinstance(request, dict) and request.get("contract") == "A7_WORKER_BATCH_V1":
        from .volume_batch import execute_batch
        return execute_batch(request, output)
    if not isinstance(request, dict) or request.get("contract") != CONTRACT:
        raise ValueError("Unsupported worker request")
    if set(request) - {"contract", "operation", "recipe", "size", "supersample"}:
        raise ValueError("Unknown worker request field")
    operation = request.get("operation")
    if operation not in ("inspect", "render"):
        raise ValueError("Unsupported operation")
    recipe = request.get("recipe")
    if not isinstance(recipe, dict):
        raise ValueError("Expected inline recipe object")
    size, supersample = request.get("size", 112), request.get("supersample", 1)
    if type(size) is not int or not 32 <= size <= 256:
        raise ValueError("Invalid worker render size")
    if type(supersample) is not int or supersample not in (1, 2):
        raise ValueError("Invalid worker supersample")
    fingerprint = digest(request)
    if recipe.get("contract") == "A7_SOURCE_OPERATIONS_V1":
        if operation != "inspect":
            raise ValueError("Source operation recipes are inspect-only")
        from .volume_source_inspection import inspect_source
        return {**inspect_source(recipe), "requestSha256": fingerprint}
    triangles = mesh(recipe)
    summary = {"contract": "A7_WORKER_RESULT_V1", "operation": operation,
               "requestSha256": fingerprint, "triangles": len(triangles),
               "parts": len({t[0] for t in triangles}),
               "materials": sorted({t[1] for t in triangles}),
               "artApproved": False, "runtimePromotion": False}
    if operation == "render":
        if output is None:
            raise ValueError("Render requires an explicit output directory")
        output = Path(output)
        if output.exists() and (not output.is_dir() or any(output.iterdir())):
            raise ValueError("Render requires an empty output directory")
        manifest = run(recipe, output, size, supersample=supersample)
        summary["views"] = {d: manifest["directions"][d]["opaqueHeight"] for d in DIRECTIONS}
        summary["files"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                            for p in sorted(output.iterdir()) if p.is_file()}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("capabilities")
    job = sub.add_parser("execute")
    job.add_argument("--request", required=True, type=Path)
    job.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "capabilities":
            result = capabilities()
        else:
            result = execute(json.loads(args.request.read_text(encoding="utf-8")), args.output)
    except (ValueError, KeyError, TypeError, OSError) as error:
        print(json.dumps({"contract": "A7_WORKER_ERROR_V1", "error": str(error)[:300]}))
        return 2
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 1 if result.get("failed", 0) else 0


if __name__ == "__main__":
    raise SystemExit(main())
