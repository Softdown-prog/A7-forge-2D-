import pytest
from visitor_forge_2d.volume_worker import execute


def test_source_inspection_never_renders_or_hides_unsupported_geometry(tmp_path):
    recipe = {"contract": "A7_SOURCE_OPERATIONS_V1", "assetId": "test",
              "source": {}, "palette": [], "studio": {}, "framing": {},
              "orientationDegrees": [0, 0, 0],
              "materials": {"metal": {"spec": .5}},
              "operations": [{"kind": "cone", "parameters":
                              {"name": "tip", "m": "metal", "flat": True}}]}
    request = {"contract": "A7_WORKER_REQUEST_V1", "operation": "inspect",
               "recipe": recipe}
    result = execute(request, tmp_path)
    assert not result["compatible"] and not result["rendered"]
    assert result["gaps"]["native_cone_frustum"] == 1
    assert not list(tmp_path.iterdir())
    with pytest.raises(ValueError, match="inspect-only"):
        execute({**request, "operation": "render"}, tmp_path)
