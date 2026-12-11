"""Diagnostic only: actual planar contour baseline vs authored 2D composition."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw
from visitor_forge_2d import anatomical_contours as g

N=256
CASES={'crystal_beetle':'insect','viscous_spider':'arachnid','woodland_beast':'quadruped'}
FLAGS={'artApproved':False,'runtimePromotion':False,'learned':False}


def polygon(points):
    return {'schema':'A7_CANVAS_GEOMETRY_V1','coordinates':'normalized_xy_y_down','commands':[{'op':'moveTo' if i==0 else 'lineTo','args':list(p)} for i,p in enumerate(points)]+[{'op':'closePath','args':[]}]}


def oval(x,y,rx,ry):
    p=g.disk([.5,.5],.1)
    for c in p['commands']:
        a=c['args'];c['args']=[x+(v-.5)*rx/.1 if i%2==0 else y+(v-.5)*ry/.1 for i,v in enumerate(a)]
    return p


def layer(items, name, color, program):
    if any(not math.isfinite(x) or not 0<=x<=1 for c in program['commands'] for x in c['args']):raise ValueError('out of bounds')
    items.append({'id':name,'color':color,'program':program})


def baseline(family):
    ids=[j[0] for j in g.rig.LAYOUTS[family]]
    src={'operation':'construct_articulated_contours','family':family,'scale':.45,'bone_length_multipliers':dict.fromkeys(ids[1:],1.),'joint_delta_rad':dict.fromkeys(ids[1:],0.),'joint_width_multipliers':dict.fromkeys(ids,.34)}
    result,metrics=g.solve(src);items=[]
    for p in result['posed_parts']:layer(items,p['id'],'#8499a4',p['program'])
    return {'source':src,'metrics':metrics,'layers':items}


def authored(case):
    items=[]
    def poly(name,color,pts):layer(items,name,color,polygon(pts))
    def mass(name,color,x,y,rx,ry):layer(items,name,color,oval(x,y,rx,ry))
    def chain(name,color,points,radii):
        for i,(a,b) in enumerate(zip(points,points[1:])):
            length=math.dist(a,b);r=min(radii[i],length*.44);s=min(radii[i+1],length*.44)
            layer(items,f'{name}_{i}',color,g.tube(a,b,r,s))
    if case in ('crystal_beetle','viscous_spider'):
        crystal=case=='crystal_beetle';n=3 if crystal else 4
        dark='#514335' if crystal else '#342e2b';light='#8a7355' if crystal else '#514945'
        for side in (-1,1):
            for i in range(n):
                y=.40+i*.075;reach=.29+.035*(i%2)
                pts=[(.5+side*.13,y),(.5+side*.24,y-.09),(.5+side*reach,y+.09),(.5+side*(reach+.04),y+.19)]
                chain(f'leg_{side}_{i}',dark,pts,[.032,.028,.02,.008])
        mass('abdomen',dark,.53,.40,.23,.19);mass('carapace',light,.51,.39,.20,.16)
        mass('head',dark,.40,.61,.13,.10);mass('face',light,.38,.60,.11,.08)
        for side in (-1,1):
            x=.39+side*.063;mass(f'eye_{side}','#77d7f8' if crystal else '#b16736',x,.60,.018,.014)
            chain(f'fang_{side}','#c7af81' if crystal else dark,[(x,.66),(x+side*.025,.73),(x,.77)],[.016,.012,.004])
        if crystal:
            for i,(x,y,w,h) in enumerate([(.37,.38,.09,.20),(.50,.36,.12,.31),(.62,.39,.10,.24),(.70,.45,.075,.17)]):
                a=(x-w/2,y);b=(x-w*.30,y-h*.72);c=(x+w*.10,y-h);d=(x+w/2,y-h*.65);e=(x+w*.38,y)
                poly(f'crystal_{i}_left','#66b7dd',[a,b,c,(x,y)])
                poly(f'crystal_{i}_right','#347cab',[(x,y),c,d,e])
                poly(f'crystal_{i}_light','#b9edfa',[b,c,(x,y-h*.56)])
            for i,(x,y) in enumerate([(.35,.43),(.47,.49),(.58,.48),(.65,.41)]):
                poly(f'plate_{i}','#9c8667',[(x-.04,y),(x,y-.035),(x+.05,y-.014),(x+.033,y+.04),(x-.03,y+.03)])
        else:
            mass('abdomen_highlight','#75685a',.46,.32,.071,.035)
            for i,(x,y) in enumerate([(.35,.47),(.64,.48),(.72,.56),(.43,.68)]):
                chain(f'drip_{i}','#241f20',[(x,y),(x-.012,y+.06),(x,y+.11)],[.011,.009,.004])
            for i in range(4):mass(f'small_eye_{i}','#b16736',.35+i*.024,.57,.008,.007)
    else:
        bark='#624831';wood='#8a6743';shadow='#423322'
        for i,(x,y,end) in enumerate([(.57,.48,(.53,.80)),(.76,.51,(.82,.77)),(.36,.49,(.23,.85)),(.64,.58,(.61,.88))]):
            chain(f'leg_{i}',shadow if i<2 else bark,[(x,y),(x-.04,y+.17),end],[.06,.045,.023])
            poly(f'claw_{i}',wood,[(end[0]-.035,end[1]-.012),(end[0]+.028,end[1]-.018),(end[0]+.035,end[1]+.025),(end[0],end[1]+.015),(end[0]-.055,end[1]+.034)])
        mass('torso',bark,.58,.45,.25,.17);mass('shoulder',wood,.42,.44,.15,.16)
        poly('head',bark,[(.20,.46),(.30,.34),(.43,.39),(.41,.56),(.27,.60),(.16,.54)])
        poly('jaw',shadow,[(.18,.55),(.29,.59),(.39,.55),(.30,.66),(.21,.63)])
        for i in range(4):poly(f'tooth_{i}','#d2bd91',[(.22+i*.025,.56),(.235+i*.025,.56),(.23+i*.025,.60)])
        mass('eye','#d3ab5a',.28,.47,.013,.009)
        for i,(x,y) in enumerate([(.32,.35),(.42,.29),(.54,.28),(.66,.30),(.77,.34)]):
            poly(f'branch_{i}',wood,[(x-.035,y+.12),(x-.05,y-.04),(x+.005,y),(x+.055,y-.06),(x+.025,y+.12)])
            chain(f'vine_{i}','#65743a',[(x,y+.08),(x+.05,y+.14),(x+.015,y+.21)],[.012,.011,.008])
            mass(f'flower_{i}','#b95b61',x+.02,y-.02,.021,.018)
        chain('tail',bark,[(.78,.46),(.87,.49),(.89,.59),(.86,.67)],[.035,.022,.012,.005])
    return {'layers':items,'manualLayout':True,'metrics':{'layers':len(items)}}


def points(program):
    out=[];start=None
    for c in program['commands']:
        a=c['args'];op=c['op']
        if op in ('moveTo','lineTo'):start=a;out.append(a)
        elif op=='bezierCurveTo':
            b,d,e=a[:2],a[2:4],a[4:]
            for i in range(1,25):
                t=i/24;u=1-t;out.append([u**3*start[j]+3*u*u*t*b[j]+3*u*t*t*d[j]+t**3*e[j] for j in (0,1)])
            start=e
        elif op!='closePath':raise ValueError('unsupported operation')
    return out


def render(recipe):
    im=Image.new('RGBA',(N,N));d=ImageDraw.Draw(im)
    for p in recipe['layers']:
        d.polygon([(round(x*(N-1)),round(y*(N-1))) for x,y in points(p['program'])],fill=p['color'])
    return im


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report={'schema':'A7_CREATURE_DIAGNOSTIC_V1','contourSha256':hashlib.sha256(Path(g.__file__).read_bytes()).hexdigest(),'rigSha256':hashlib.sha256(Path(g.rig.__file__).read_bytes()).hexdigest(),'cases':{},**FLAGS}
    for name,family in CASES.items():
        for mode,recipe in [('baseline',baseline(family)),('authored',authored(name))]:
            stem=f'{name}-{mode}';im=render(recipe);im.save(a.output/(stem+'.png'));(a.output/(stem+'.json')).write_text(json.dumps(recipe,sort_keys=True,indent=2)+'\n');report['cases'][stem]={**recipe['metrics'],'alphaPixels':sum(x>0 for x in im.getchannel('A').getdata()),'manualLayout':mode=='authored'}
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':main()
