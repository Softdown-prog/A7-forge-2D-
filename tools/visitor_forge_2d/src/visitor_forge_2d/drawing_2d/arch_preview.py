"""Render exact arch Canvas commands for review (sampled Bezier paths)."""
import argparse
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
try:
    from visitor_forge_2d.arch_composition_training import bezier
except ModuleNotFoundError:
    from arch_composition_training import bezier


def render(draw, recipe, ox, oy, size):
    def xy(x,y):return (ox+x*size,oy+y*size)
    for p in recipe["parts"]:
        cmds=p["commands"]
        if p["id"]!="cap":
            x,y,w,h=cmds[0]["args"];draw.rectangle([xy(x,y),xy(x+w,y+h)],fill="#7398a1",outline="#263d45",width=2)
        else:
            points=[];current=None
            for c in cmds:
                op,a=c["op"],c["args"]
                if op in ("moveTo","lineTo"):current=a;points.append(xy(*a))
                elif op=="bezierCurveTo":
                    points.extend(xy(*v) for v in bezier(current,a)[1:]);current=a[-2:]
            draw.polygon(points,fill="#d7a86d",outline="#6b4b2a",width=2)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--sequence",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    data=json.loads(a.sequence.read_text());image=Image.new("RGB",(1300,760),"#faf7f2");d=ImageDraw.Draw(image)
    try:
        head=ImageFont.truetype("DejaVuSans.ttf",30);small=ImageFont.truetype("DejaVuSans.ttf",17);label=ImageFont.truetype("DejaVuSans.ttf",21)
    except OSError:head=small=label=ImageFont.load_default()
    d.text((30,20),"A7 | Arco vazado - sequência de edição",font=head,fill="#24343a");d.text((30,60),f"Método: {data['method']} | pilares: azul | topo: ocre | fundo: vão livre",font=small,fill="#53636b")
    for row,mode in enumerate(("fixed","adapted")):
        y=105+row*320;d.text((30,y),"Parâmetros fixos" if row==0 else "Parâmetros recalculados",font=label,fill="#24343a")
        for i,item in enumerate(data["cases"]):
            x=30+i*315;v=item[mode];req=v["input"];m=v["metrics"]
            d.rounded_rectangle((x,y+34,x+296,y+307),radius=10,fill="#ffffff",outline="#ded7ce")
            render(d,v["recipe"],x+33,y+44,230)
            name={"base":"Base","wider":"Mais largo","narrower":"Mais estreito","taller":"Mais alto"}[item["label"]]
            d.text((x+13,y+260),f"{name}  {req['width']:.2f} x {req['height']:.2f}",font=small,fill="#24343a")
            d.text((x+13,y+281),f"Vão: {m['openingFraction']:.1%}",font=small,fill="#53636b")
    with a.output.open("xb") as f:image.save(f,format="PNG")


if __name__=="__main__":main()
