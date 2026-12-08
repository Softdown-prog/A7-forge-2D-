import pytest
from visitor_forge_2d.volume_worker import execute


def test_source_inspection_never_renders_or_hides_unsupported_geometry(tmp_path):
    recipe = {"contract": "A7_SOURCE_OPERATIONS_V1", "assetId": "test",
              "source": {}, "palette": [], "studio": {}, "framing": {},
              "orientationDegrees": [0, 0, 0],
              "materials": {"metal": {"spec": .5}},
              "operations": [{"kind": "cone", "parameters":
                              {"name": "tip", "m": "metal", "flat": True,
                               "loc": [0, 0, 0], "r1": .5, "r2": 0,
                               "h": 1, "verts": 4, "rot": [0, 0, 0]}}]}
    request = {"contract": "A7_WORKER_REQUEST_V1", "operation": "inspect",
               "recipe": recipe}
    result = execute(request, tmp_path)
    assert not result["compatible"] and not result["rendered"]
    assert "native_cone_frustum" not in result["gaps"]
    assert result["gaps"]["radial_source_phase_parity"] == 1
    assert result["operations"][0]["nativeGeometryProbe"]["triangles"] == 6
    recipe["operations"][0]["parameters"]["verts"] = 2
    assert execute(request)["gaps"]["native_radial_parameter_incompatibility"] == 1
    assert not list(tmp_path.iterdir())
    with pytest.raises(ValueError, match="inspect-only"):
        execute({**request, "operation": "render"}, tmp_path)


@pytest.mark.parametrize("kind,parameters,count,gap", [
    ("sphere", {"loc":[0,0,1],"scale":[.5,.3,.2],"sub":3,"rot":[0,0,0]},
     320,"icosphere_source_orientation_parity"),
    ("tube", {"pts":[[0,0,0],[1,0,1]],"radii":[.3,.1],"res":10,
              "handleType":"AUTO","bevelResolution":4,"fillCaps":True},
     436,"bezier_source_handle_radius_frame_parity"),
])
def test_source_curved_mesh_probes_do_not_claim_blender_parity(kind,parameters,count,gap):
    from visitor_forge_2d.volume_source_inspection import inspect_source
    result = inspect_source({"contract":"A7_SOURCE_OPERATIONS_V1","assetId":"test",
        "source":{},"palette":[],"studio":{},"framing":{},"orientationDegrees":[0,0,0],
        "materials":{"m":{"spec":.5}},
        "operations":[{"kind":kind,"parameters":{"name":"part","m":"m",**parameters}}]})
    assert result["operations"][0]["nativeGeometryProbe"]["triangles"] == count
    assert result["gaps"][gap] == 1
    assert not result["compatible"] and not result["rendered"]
