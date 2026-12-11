"""Boundary-local attachments to editable organic masses; no learned placement."""
import argparse
import hashlib
import json
import math
from pathlib import Path
from . import organic_mass_2d as mass

SCHEMA = 'A7_ORGANIC_MASS_ATTACHMENTS_V1'
KINDS = ('crystal', 'stone', 'root', 'drip', 'leaf')
require = mass.require


def socket(part, segment, t, pose):
    """Cubic point, tangent and outward normal, in normalized canvas units."""
    require(type(segment) is int and 0 <= segment < 8 and mass.finite(t,0,1),'invalid socket')
    commands=part['poseProgram' if pose else 'restProgram']['commands']
    a=commands[segment]['args'][-2:];b,c,d=[commands[segment+1]['args'][i:i+2] for i in (0,2,4)]
    u=1-t
    point=[u**3*x+3*u*u*t*y+3*u*t*t*z+t**3*w for x,y,z,w in zip(a,b,c,d)]
    tangent=[3*u*u*(y-x)+6*u*t*(z-y)+3*t*t*(w-z) for x,y,z,w in zip(a,b,c,d)]
    norm=math.hypot(*tangent);require(norm>1e-9,'degenerate socket')
    tangent=[v/norm for v in tangent];normal=[tangent[1],-tangent[0]]
    radius=math.dist(point,part['poseCenter' if pose else 'restCenter'])
    require(radius>1e-9,'degenerate socket radius')
    return point,tangent,normal,radius


def path(kind,frame,width,length,tilt):
    anchor,tangent,normal,radius=frame
    # Width and length are relative to the local radius; positive y is outward.
    def xy(x,y):
        a,b=mass.rotate([x*width*radius,y*length*radius],tilt)
        p=[v+a*t+b*n for v,t,n in zip(anchor,tangent,normal)]
        require(all(.01<=v<=.99 for v in p),'attachment clipped')
        return p
    commands=[]
    def move(x,y):commands.append({'op':'moveTo','args':xy(x,y)})
    def line(x,y):commands.append({'op':'lineTo','args':xy(x,y)})
    def curve(*pts):commands.append({'op':'bezierCurveTo','args':[v for p in pts for v in xy(*p)]})
    if kind in ('crystal','stone'):
        vertices=([(-.5,-.35),(.5,-.35),(.55,.48),(.12,1.),(-.48,.63)] if kind=='crystal' else [(-.48,-.55),(.36,-.45),(.58,.18),(.17,.67),(-.52,.42)])
        move(*vertices[0])
        for p in vertices[1:]:line(*p)
    elif kind=='root':
        move(-.5,-.35);curve((-.6,.18),(-.25,.65),(.18,1.));curve((.20,.57),(.52,.02),(.5,-.35));line(-.5,-.35)
    elif kind=='drip':
        move(-.5,-.35);curve((-.43,.12),(-.23,.42),(-.24,.72));curve((-.25,1.05),(.32,1.05),(.27,.72));curve((.22,.42),(.48,.12),(.5,-.35));line(-.5,-.35)
    elif kind=='leaf':
        move(0,-.3);curve((-.68,.0),(-.62,.55),(0,1.));curve((.62,.55),(.68,0),(0,-.3))
    else:raise ValueError('unknown attachment kind')
    commands.append({'op':'closePath','args':[]})
    return {'schema':'A7_CANVAS_GEOMETRY_V1','coordinates':'normalized_xy_y_down','commands':commands}


def compose(spec):
    require(isinstance(spec,dict) and set(spec)=={'schema','mass','attachments'} and spec['schema']==SCHEMA,'invalid attachment layout')
    result=mass.compose(spec['mass']);parents={p['id']:p for p in result['parts']};ids=set(parents);layers={p['layer'] for p in parents.values()}
    items=spec['attachments'];require(isinstance(items,list) and 1<=len(items)<=24 and len(ids)+len(items)<=64,'attachment budget')
    sockets=[]
    for item in items:
        require(isinstance(item,dict) and set(item)=={'id','parent','kind','segment','t','width','length','tilt','layer','color'},'invalid attachment fields')
        k,p,kind=item['id'],item['parent'],item['kind'];order=item['layer'];color=item['color']
        require(mass.identity(k) and k not in ids and isinstance(p,str) and p in parents and kind in KINDS,'invalid attachment identity')
        require(type(order) is int and 0<=order<64 and order not in layers,'invalid layer')
        require(isinstance(color,str) and len(color)==7 and color[0]=='#' and all(c in '0123456789abcdefABCDEF' for c in color[1:]),'invalid color')
        w,l,a=(item[v] for v in ('width','length','tilt'));require(mass.finite(w,.12,1.5) and mass.finite(l,.12,1.5) and mass.finite(a,-.8,.8),'invalid attachment proportions')
        rest=socket(parents[p],item['segment'],item['t'],False);pose=socket(parents[p],item['segment'],item['t'],True)
        result['parts'].append({'id':k,'parent':p,'kind':kind,'layer':order,'color':color,'restProgram':path(kind,rest,w,l,a),'poseProgram':path(kind,pose,w,l,a)})
        sockets.append({'id':k,'parent':p,'restAnchor':rest[0],'poseAnchor':pose[0],'restRadius':rest[3],'poseRadius':pose[3]})
        ids.add(k);layers.add(order)
    return {**result,'schema':'A7_ORGANIC_MASS_ATTACHMENTS_RESULT_V1','sockets':sockets}


def preset(name):
    base=mass.preset(name);items=[]
    def add(k,p,kind,seg,t,w,l,c,tilt=0.):
        items.append({'id':k,'parent':p,'kind':kind,'segment':seg,'t':t,'width':w,'length':l,'tilt':tilt,'layer':32+len(items),'color':c})
    if name=='stump':
        add('root_tip_left','trunk','root',3,.2,.45,.70,'#62452e',-.3)
        add('root_tip_right','trunk','root',0,.8,.42,.75,'#684a32',.3)
        add('root_tip_front','trunk','root',2,.0,.40,.42,'#795438',.15)
        add('sprout','trunk','leaf',7,.4,.34,.55,'#728c40',-.2)
    elif name=='crystal_slime':
        for i,(seg,t,w,l,a) in enumerate([(5,.15,.34,.53,-.12),(6,.25,.38,.48,.15),(7,.15,.31,.45,.22),(3,.1,.22,.35,-.15)]):
            add('crystal_'+str(i),'body','crystal',seg,t,w,l,'#81cbe8' if i%2 else '#4e95c8',a)
        add('blue_drip','arm_1','drip',1,.5,.32,.35,'#69a9bf')
    elif name=='mud_slime':
        for i,(seg,t) in enumerate([(5,.2),(7,.1),(0,.35),(2,.7)]):add('stone_'+str(i),'body','stone',seg,t,.32,.24,'#c5a77e')
        add('mud_drip','arm_0','drip',2,.1,.40,.48,'#a17a4a')
    elif name=='heavy_rig':
        add('arm_leaf','arm_left_3','leaf',4,.4,.75,.85,'#a6bc65')
        add('arm_drip','arm_right_3','drip',2,.0,.65,.65,'#8ca950')
    else:raise ValueError('unknown preset')
    return {'schema':SCHEMA,'mass':base,'attachments':items}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output',type=Path,required=True);a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    report={'schema':'A7_ORGANIC_ATTACHMENT_PILOT_V1','sourceSha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'cases':{},**mass.FLAGS}
    for name in ('stump','mud_slime','crystal_slime','heavy_rig','heavy_rig_pose'):
        spec=preset('heavy_rig' if name=='heavy_rig_pose' else name)
        if name=='heavy_rig_pose':spec['mass']['rig']['joint_delta_rad']['arm_left_1']=.18;spec['mass']['rig']['joint_delta_rad']['arm_right_1']=-.18
        r=compose(spec);(a.output/(name+'.json')).write_text(json.dumps({'layout':spec,'result':r},sort_keys=True,indent=2)+'\n')
        report['cases'][name]={}
        for size in (96,256):
            image,mask,labels,m=mass.raster(r,size);mass.raster(r,size,False)
            for kind,im in [('rgba',image),('mask',mask),('parts',labels)]:im.save(a.output/f'{name}-{size}-{kind}.png')
            report['cases'][name][str(size)]=m
    (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')


if __name__=='__main__':main()
