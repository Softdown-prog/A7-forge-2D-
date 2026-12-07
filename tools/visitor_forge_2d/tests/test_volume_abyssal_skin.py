"""Production V4 chains retain topology and preserve all rigid attachments."""
import json
from pathlib import Path

from visitor_forge_2d.volume_animation import clip_frames, sample_pose
from visitor_forge_2d.volume_abyssal_rig import abyssal_rig
from visitor_forge_2d.volume_rig_catalog import rig_for_recipe
from visitor_forge_2d.volumetric import mesh

ROOT=Path(__file__).resolve().parents[1]/"examples"
STEM="volumetric_abyssal_pirate_04"


def load(suffix):
    return json.loads((ROOT/(STEM+suffix+".json")).read_text())


def test_six_production_chains():
    recipe=load("")
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    names={f"tentacle_{i}" for i in range(6)}
    assert set(rig.skin_chains)==names
    assert len(rig.joints)==35
    assert len(rig.bindings)==len(recipe["parts"])==107
    assert rig.pose(triangles)==triangles
    for name in sorted(names):
        chain=recipe["rig"]["skinChains"][name]
        assert chain==[name,name+"_mid",name+"_tip"]
        posed=rig.pose(triangles,{name+"_mid":(20,0,0),name+"_tip":(-12,0,0)})
        assert any(a!=b for a,b in zip(triangles,posed) if a[0]==name)
        assert all(a==b for a,b in zip(triangles,posed) if a[0]!=name)
        shared={}
        for (part,mat,vertices),(p,m,after) in zip(triangles,posed,strict=True):
            assert (p,m)==(part,mat)
            if part==name:
                for v,w in zip(vertices,after):
                    assert shared.setdefault(v,w)==w


def test_flexible_motion_in_every_clip():
    recipe=load("")
    triangles=mesh(recipe)
    rig=rig_for_recipe(recipe,triangles)
    legacy=abyssal_rig(recipe,triangles)
    for clip in load(".clips"):
        count=clip["frameCount"]
        times=[i/(count if clip["loop"] else count-1) for i in range(count)]
        changed=set()
        for time in times:
            angles=sample_pose(clip["keyframes"],time)
            flexible=rig.pose(triangles,angles)
            rigid=legacy.pose(triangles,{k:v for k,v in angles.items() if k in legacy.joints})
            for a,b in zip(flexible,rigid,strict=True):
                if a[0] in rig.skin_chains:
                    if a!=b:
                        changed.add(a[0])
                else:
                    assert a==b
        assert changed==set(rig.skin_chains),clip["id"]
        frames=list(clip_frames(triangles,rig,clip))
        assert frames[0]!=frames[1],clip["id"]
