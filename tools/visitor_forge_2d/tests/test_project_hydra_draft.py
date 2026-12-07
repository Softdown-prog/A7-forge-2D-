"""Project pilot: validate authored Hydra through native authoring and animation APIs."""
import json
from pathlib import Path

from visitor_forge_2d.volume_design_form import assess, compile_recipe
from visitor_forge_2d.volume_animation import clip_frames, validate_clip
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT = Path(__file__).resolve().parents[1] / "projects" / "terrania"


def test_hydra_draft_compiles_and_all_clips_validate():
    asset = ROOT / "hydra"
    form = json.loads((asset / "hydra_v01.form.json").read_text())
    profile = json.loads((ROOT / "project.json").read_text())
    clips = json.loads((asset / "hydra_v01.clips.json").read_text())
    assert form["recipe"]["camera"]["elevation"] == profile["camera"]["elevation"]
    assert form["recipe"]["lighting"] == profile["lighting"]
    assert assess(form)["readyToCompile"]
    recipe = compile_recipe(form)
    triangles = mesh(recipe)
    rig = rig_for_recipe(recipe, triangles)
    assert len(rig.skin_chains) == 4
    assert len(clips) == 5
    for clip in clips:
        validate_clip(clip, rig)
    idle = list(clip_frames(triangles, rig, clips[0]))
    assert len(idle) == clips[0]["frameCount"]
    assert idle[0] != idle[len(idle)//2]
