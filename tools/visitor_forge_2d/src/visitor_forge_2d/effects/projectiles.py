"""CPU procedural game projectile sprites, independent of characters and gameplay."""
import argparse
import json
import math
import re
from pathlib import Path

from PIL import Image

from .export import DIRECTIONS, export

CONTRACT = "A7_PROJECTILE_V1"
KINDS = ("arrow","shot","orb")
FIELDS = {"contract","assetId","kind","size","frameCount","frameDurationMs","baseColor","accentColor"}


def validate(recipe):
    if not isinstance(recipe,dict) or set(recipe)!=FIELDS or recipe["contract"]!=CONTRACT:
        raise ValueError("Invalid projectile contract")
    name = recipe["assetId"]
    if not isinstance(name,str) or not re.fullmatch(r"[a-z][a-z0-9_]{0,47}",name):
        raise ValueError("Invalid assetId")
    if recipe["kind"] not in KINDS:
        raise ValueError("Unsupported projectile kind")
    for key, low, high in (("size",32,128),("frameCount",4,16),("frameDurationMs",20,250)):
        value = recipe[key]
        if type(value) is not int or not low<=value<=high:
            raise ValueError("Invalid "+key)
    for key in ("baseColor","accentColor"):
        color = recipe[key]
        if not isinstance(color,list) or len(color)!=3 or any(type(c) is not int or not 0<=c<=255 for c in color):
            raise ValueError("Invalid "+key)
    return recipe


def clamp(x):
    return max(0.,min(1.,x))


def color(rgb, light):
    return tuple(round(max(0,min(255,c*light))) for c in rgb)


def sample(recipe, x, y, phase, edge):
    """Analytic silhouettes and rounded surface lighting in local flight coordinates."""
    base, accent = recipe["baseColor"],recipe["accentColor"]
    pulse = .5+.5*math.cos(phase)
    kind = recipe["kind"]
    if kind == "arrow":
        # Shaft, tapered metal head and broad fletching.
        if .30<=x<=.84:
            width = .19*(.84-x)/.54
            rgb = accent
        elif -.83<=x<-.48:
            width = .065+.105*(.83+x)/.35
            rgb = accent
        elif -.83<=x<.30:
            width, rgb = .047,base
        else:
            return (0,0,0,0)
        if width<=0:
            return (0,0,0,0)
        alpha = clamp((width-abs(y))/edge+.5)
        light = .60+.47*math.sqrt(clamp(1-(y/width)**2))+.12*pulse*(rgb is accent)
        return (*color(rgb,light),round(255*alpha))
    if kind == "shot":
        u,v=(x-.32)/.42,y/.135
        d=math.hypot(u,v)
        if d<1+edge/.135:
            alpha=clamp((1-d)*.135/edge+.5)
            light=.58+.53*math.sqrt(clamp(1-d*d))+.12*pulse
            if alpha:
                return (*color(base,light),round(255*alpha))
        # Short luminous tracer, not a simulated physical trajectory.
        width=.075*clamp((x+.85)/.85)
        if -.85<x<.15 and width>0:
            alpha=clamp(1-abs(y)/width)*clamp((x+.85)/.85)*(.48+.25*pulse)
            return (*accent,round(255*alpha))
        return (0,0,0,0)
    # Magical orb: luminous rounded core, smooth halo and tapered pulsating tail.
    radius=.265+.035*pulse
    d=math.hypot(x-.27,y)
    if d<radius:
        light=math.sqrt(clamp(1-(d/radius)**2))
        rgb=tuple(round(b+(a-b)*light) for b,a in zip(base,accent))
        return (*rgb,255)
    halo=.65*clamp(1-(d-radius)/.19)**2
    width=.19*clamp((x+.87)/1.14)
    tail=0.
    if -.87<x<.27 and width>0:
        tail=clamp(1-abs(y)/width)**1.5*clamp((x+.87)/1.14)*(.65+.22*pulse)
    alpha=max(halo,tail)
    return (*base,round(255*alpha)) if alpha else (0,0,0,0)


def render(recipe, direction, frame):
    validate(recipe)
    if direction not in DIRECTIONS or type(frame) is not int or not 0<=frame<recipe["frameCount"]:
        raise ValueError("Invalid direction or frame")
    size=recipe["size"]
    angle=DIRECTIONS.index(direction)*math.pi/4
    c,s=math.cos(angle),math.sin(angle)
    phase=2*math.pi*frame/recipe["frameCount"]
    pixels=[]
    for j in range(size):
        for i in range(size):
            x,y=(i+.5-size/2)*2/size,(j+.5-size/2)*2/size
            pixels.append(sample(recipe,x*c+y*s,-x*s+y*c,phase,2/size))
    image=Image.new("RGBA",(size,size))
    image.putdata(pixels)
    return image


def run(recipe,output):
    validate(recipe)
    return export(recipe,render,output)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipe",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    print(json.dumps(run(json.loads(args.recipe.read_text(encoding="utf-8")),args.output),indent=2))


if __name__=="__main__":
    main()
