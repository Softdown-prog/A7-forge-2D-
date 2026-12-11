"""Editable organic mass paths, optional planar rig binding and raster contact checks."""
import argparse
import hashlib
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageChops
from . import anatomical_contours as curves
from .creature_diagnostic import points

SCHEMA = 'A7_ORGANIC_MASS_LAYOUT_V1'
FLAGS = {'artApproved':False,'runtimePromotion':False,'learned':False}
require = curves.require


def finite(v,lo,hi):
    return type(v) in (int,float) and math.isfinite(v) and lo<=v<=hi


def pair(v,lo,hi):
    require(isinstance(v,list) and len(v)==2 and all(finite(x,lo,hi) for x in v),'invalid pair')
    return v


def rotate(p,a):
    x,y=p;c,s=math.cos(a),math.sin(a)
    return [c*x-s*y,s*x+c*y]


def outline(center,radii,lobes,angle):
    """Eight radial cubic sectors; each control stays inside its angular sector."""
    pair(center,.01,.99);pair(radii,.008,.35)
    require(isinstance(lobes,list) and len(lobes)==8 and all(finite(x,.65,1.35) for x in lobes),'invalid lobes')
    require(finite(angle,-2*math.pi,2*math.pi),'invalid angle')
    nodes=[];tangents=[]
    for i,r in enumerate(lobes):
        a=i*math.tau/8;u,v=math.cos(a),math.sin(a)
        nodes.append([r*u,r*v]);tangents.append([-v,u])
    def world(p):
        a=rotate([p[0]*radii[0],p[1]*radii[1]],angle)
        return [center[0]+a[0],center[1]+a[1]]
    cs=[]
    for i,a in enumerate(nodes):
        j=(i+1)%8;b=nodes[j]
        # Tangents lie within the 45-degree sector; positive handles preserve G1.
        c=curves.offset(a,tangents[i],.23*lobes[i]);d=curves.offset(b,tangents[j],-.23*lobes[j])
        cs.append(curves.cubic(world(c),world(d),world(b)))
    return curves.closed(world(nodes[0]),cs)


def identity(x):
    return isinstance(x,str) and x.isascii() and x.isidentifier() and len(x)<=32


def compose(layout):
    require(isinstance(layout,dict) and set(layout)=={'schema','rig','parts'} and layout['schema']==SCHEMA,'invalid layout')
    skeleton=None if layout['rig'] is None else curves.rig.solve(layout['rig'])[0]
    frames={}
    if skeleton:
        rest,pose=skeleton['rest_joints_xy'],skeleton['posed_joints_xy']
        frames['root']=(rest['root'],pose['root'],0.)
        for b in skeleton['bones']:
            j,p=b['id'],b['parent'];a,c=rest[p],pose[p];u,v=rest[j],pose[j]
            frames[j]=(u,v,math.atan2(v[1]-c[1],v[0]-c[0])-math.atan2(u[1]-a[1],u[0]-a[0]))
    parts=layout['parts'];require(isinstance(parts,list) and 1<=len(parts)<=48,'invalid part count')
    ids=set();layers=set();out=[]
    for item in parts:
        require(isinstance(item,dict) and set(item)=={'id','parent','joint','offset','radii','lobes','angle','layer','color'},'invalid part fields')
        k,p,j=item['id'],item['parent'],item['joint'];order=item['layer'];color=item['color']
        require(identity(k) and k not in ids and (p is None if not ids else p in ids),'invalid part hierarchy')
        require(type(order) is int and 0<=order<48 and order not in layers,'invalid layer')
        require(isinstance(color,str) and len(color)==7 and color[0]=='#' and all(c in '0123456789abcdefABCDEF' for c in color[1:]),'invalid color')
        require(finite(item['angle'],-math.pi,math.pi),'invalid angle')
        offset=pair(item['offset'],-.48,.48)
        if skeleton:
            require(isinstance(j,str) and j in frames,'unknown joint');r,s,a=frames[j]
        else:
            require(j is None,'static layout cannot bind joint');r=s=[.5,.5];a=0.
        rest_center=[x+y for x,y in zip(r,offset)];pose_center=[x+y for x,y in zip(s,rotate(offset,a))]
        # atan2 branch differences are normalized before adding authored angle.
        a=math.atan2(math.sin(a),math.cos(a))
        out.append({'id':k,'parent':p,'joint':j,'layer':order,'color':color,'restCenter':rest_center,'poseCenter':pose_center,
                    'restProgram':outline(rest_center,item['radii'],item['lobes'],item['angle']),
                    'poseProgram':outline(pose_center,item['radii'],item['lobes'],item['angle']+a)})
        ids.add(k);layers.add(order)
    return {'schema':'A7_ORGANIC_MASS_RESULT_V1','parts':out,'skeleton':skeleton,**FLAGS}


def raster(result,size,pose=True):
    require(type(size) is int and 64<=size<=256,'invalid resolution')
    masks={};contacts=[];key='poseProgram' if pose else 'restProgram'
    for p in result['parts']:
        mask=Image.new('L',(size,size));ImageDraw.Draw(mask).polygon([(round(x*(size-1)),round(y*(size-1))) for x,y in points(p[key])],fill=255)
        require(mask.getbbox() is not None,'empty mass')
        if p['parent'] is not None:
            shared=ImageChops.darker(mask,masks[p['parent']]);n=shared.histogram()[255]
            require(n>=2,'disconnected mass: '+p['id']);contacts.append({'child':p['id'],'parent':p['parent'],'overlapPixels':n})
        masks[p['id']]=mask
    image=Image.new('RGBA',(size,size));labels=Image.new('L',(size,size))
    ordered=sorted(result['parts'],key=lambda p:p['layer'])
    for i,p in enumerate(ordered,1):
        image.paste(p['color'],(0,0,size,size),masks[p['id']]);labels.paste(i,(0,0,size,size),masks[p['id']])
    # Paste of an RGB string into RGBA must preserve fully opaque painted pixels.
    alpha=image.getchannel('A');hist=labels.histogram()
    require(alpha.histogram()[255]==size*size-hist[0],'alpha/label mismatch')
    visible=[{'id':p['id'],'pixels':hist[i]} for i,p in enumerate(ordered,1)]
    return image,alpha,labels,{'size':size,'occupiedPixels':alpha.histogram()[255],'contacts':contacts,'visible':visible,'hidden':[v['id'] for v in visible if not v['pixels']]}


def preset(name):
    """Authored geometry presets, not inferred designs or material models."""
    parts=[];rig=None
    def add(k,p,x,y,rx,ry,color,*,joint=None,angle=0.,lobes=None,layer=None):
        parts.append({'id':k,'parent':p,'joint':joint,'offset':[x,y],'radii':[rx,ry],'lobes':lobes or [1.]*8,'angle':angle,'layer':len(parts) if layer is None else layer,'color':color})
    irregular=[1.05,.95,1.08,.85,1.12,.93,1.02,.92]
    if name=='stump':
        add('trunk',None,0,-.02,.17,.25,'#79563c',lobes=irregular,layer=8)
        for i,(x,y,a) in enumerate([(-.19,.19,-.65),(-.13,.24,-1.05),(.17,.21,.7),(.24,.15,.35),(.02,.25,1.5)]):
            add('root_'+str(i),'trunk',x,y,.19,.055,'#5c402d',angle=a,lobes=irregular,layer=i)
        add('cut','trunk',0,-.22,.174,.08,'#caa477',lobes=irregular,layer=9)
    elif name in ('mud_slime','crystal_slime'):
        blue=name=='crystal_slime';base,shadow,light=('#397d9b','#285371','#69a9bf') if blue else ('#8a633a','#62472f','#b38b54')
        add('body',None,0,-.045,.23,.28,base,lobes=irregular,layer=8)
        if blue:
            for i,x in enumerate((-.13,.13)):add('foot_'+str(i),'body',x,.24,.12,.13,shadow,layer=i)
        else:add('pool','body',0,.25,.34,.075,shadow,lobes=[1.,1.,1.12,.86,1.,.86,.96,1.12],layer=0)
        for i,s in enumerate((-1,1)):
            add('arm_'+str(i),'body',s*.23,.035,.105,.17,shadow,angle=-s*.4,layer=2+i)
            add('drip_'+str(i),'arm_'+str(i),s*.28,.16,.034,.082,base,layer=4+i)
        add('face_mass','body',-.025,-.155,.17,.13,light,layer=9)
    elif name=='heavy_rig':
        f='heavy_humanoid';ids=[r[0] for r in curves.rig.LAYOUTS[f][1:]]
        rig={'operation':'pose_planar_skeleton','family':f,'scale':.45,'bone_length_multipliers':dict.fromkeys(ids,1.),'joint_delta_rad':dict.fromkeys(ids,0.)}
        add('torso',None,0,-.035,.112,.135,'#58763d',joint='root',layer=20)
        add('head','torso',0,0,.084,.077,'#779450',joint='head',layer=21)
        for i,side in enumerate(('left','right')):
            for limb,rx,ry in (('arm',.052,.056),('leg',.044,.052)):
                parent='torso'
                for j in range(1,4):
                    k=f'{limb}_{side}_{j}';add(k,parent,0,0,rx,ry,'#486032' if i==0 else '#6d8846',joint=k,layer=i*6+(0 if limb=='arm' else 3)+j-1);parent=k
    else:raise ValueError('unknown preset')
    return {'schema':SCHEMA,'rig':rig,'parts':parts}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',required=True,type=Path);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report={'schema':'A7_ORGANIC_MASS_PILOT_V1','sourceSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'cases':{},**FLAGS}
    for name in ('stump','mud_slime','crystal_slime','heavy_rig','heavy_rig_pose'):
        spec=preset('heavy_rig' if name=='heavy_rig_pose' else name)
        if name=='heavy_rig_pose':spec['rig']['joint_delta_rad']['arm_left_1']=.18;spec['rig']['joint_delta_rad']['arm_right_1']=-.18
        result=compose(spec);(a.output/(name+'.json')).write_text(json.dumps({'layout':spec,'result':result},sort_keys=True,indent=2)+'\n')
        report['cases'][name]={}
        for size in (96,256):
            image,mask,labels,metrics=raster(result,size);raster(result,size,False)
            for kind,im in [('rgba',image),('mask',mask),('parts',labels)]:im.save(a.output/f'{name}-{size}-{kind}.png')
            report['cases'][name][str(size)]=metrics
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':main()
