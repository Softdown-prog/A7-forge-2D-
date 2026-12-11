"""Planar forward kinematics for the A7 anatomy curriculum, independent of 3D rigs."""
import math

EPS = 1e-9


def require(ok, message):
    if not ok:
        raise ValueError(message)


def chain(prefix, parent, points):
    result = []
    for i, (x, y) in enumerate(points, 1):
        name = f'{prefix}_{i}'
        result.append((name, parent, x, y))
        parent = name
    return tuple(result)


def biped(w, leg, arm):
    out = (('root', None, 0, 0), ('chest', 'root', 0, -22), ('head', 'chest', 0, -39))
    for side, s in (('left', -1), ('right', 1)):
        out += chain('arm_'+side, 'chest', [(s*w,-21),(s*(w+arm),-7),(s*(w+arm+3),7)])
    for side, s in (('left', -1), ('right', 1)):
        out += chain('leg_'+side, 'root', [(s*w*.45,6),(s*w*.6,leg*.55),(s*w*.8,leg)])
    return out


def quadruped():
    out = (('root',None,0,0),('shoulder','root',23,-3),('head','shoulder',37,-14),('hip','root',-22,0))
    for name, parent, pts in (
        ('fore_near','shoulder',[(21,13),(25,25),(28,35)]),
        ('fore_far','shoulder',[(30,12),(34,22),(35,31)]),
        ('hind_near','hip',[(-28,12),(-21,23),(-28,35)]),
        ('hind_far','hip',[(-35,10),(-28,20),(-34,30)]),
        ('tail','hip',[(-38,-5),(-48,-13)])):
        out += chain(name,parent,pts)
    return out


def wings(parent):
    return chain('wing_left',parent,[(-15,-26),(-35,-40),(-49,-28)]) + chain('wing_right',parent,[(15,-26),(35,-40),(49,-28)])


def many_legs(n):
    out = (('root',None,0,0),('head','root',0,-15))
    for i in range(n):
        y = -12+i*24/max(1,n-1)
        for side,s in (('left',-1),('right',1)):
            out += chain(f'leg_{side}_{i+1}','root',[(s*12,y),(s*24,y+6),(s*35,y+12)])
    return out


LAYOUTS = {
    'humanoid':biped(10,43,12), 'heavy_humanoid':biped(16,34,16),
    'quadruped':quadruped(), 'winged_biped':biped(10,37,10)+wings('chest'),
    'winged_quadruped':quadruped()+wings('root'),
    'serpent':(('root',None,0,0),('head','root',10,-7))+chain('body','root',[(-8,5),(-17,9),(-26,5),(-35,-3),(-44,-4),(-51,2)]),
    'arachnid':many_legs(4), 'insect':many_legs(3),
    'hydra':(('root',None,0,0),('body','root',0,-9))+chain('neck_left','body',[(-12,-17),(-23,-27),(-27,-40)])+chain('neck_center','body',[(0,-20),(0,-32),(0,-45)])+chain('neck_right','body',[(12,-17),(23,-27),(27,-40)])+chain('tail','root',[(12,8),(27,12),(40,5)]),
    'fish':(('root',None,0,0),('head','root',22,-2))+chain('tail','root',[(-14,0),(-29,2),(-43,0)])+chain('dorsal','root',[(-4,-13),(-15,-22)])+chain('ventral','root',[(4,13),(-7,21)])}
FAMILIES = tuple(LAYOUTS)


def number(x, lo, hi):
    return type(x) in (int,float) and math.isfinite(x) and lo <= x <= hi


def solve(source):
    """Compute from family, scale, length multipliers and local angle deltas only."""
    require(isinstance(source,dict) and set(source)=={'operation','family','scale','bone_length_multipliers','joint_delta_rad'} and source['operation']=='pose_planar_skeleton','invalid source')
    f,scale=source['family'],source['scale']
    require(f in LAYOUTS and number(scale,.34,.45),'invalid family or scale')
    layout=LAYOUTS[f];ids={j[0] for j in layout[1:]}
    multipliers,delta=source['bone_length_multipliers'],source['joint_delta_rad']
    require(isinstance(multipliers,dict) and isinstance(delta,dict) and set(multipliers)==set(delta)==ids,'joint keys mismatch')
    require(all(number(x,.9,1.1) for x in multipliers.values()) and all(number(x,-.18,.18) for x in delta.values()),'invalid lengths or angle limits')
    bind={'root':(0,0)};rest={'root':[.5,.5]};posed={'root':[.5,.5]};angles={'root':0.};world={'root':0.};bones=[];commands=[]
    require(layout[0]==('root',None,0,0),'invalid root')
    for joint,parent,x,y in layout[1:]:
        require(parent in bind and joint not in bind,'invalid hierarchy')
        px,py=bind[parent];bind[joint]=(x,y)
        dx,dy=x-px,y-py;angle=math.atan2(dy,dx)
        length=math.hypot(dx,dy)*scale*multipliers[joint]/100
        require(length>EPS,'zero bone')
        diff=angle-angles[parent];local=math.atan2(math.sin(diff),math.cos(diff))
        angles[joint]=angle;world[joint]=world[parent]+local+delta[joint]
        for positions,theta in ((rest,angle),(posed,world[joint])):
            a=positions[parent];b=[a[0]+length*math.cos(theta),a[1]+length*math.sin(theta)]
            require(all(.01<=v<=.99 for v in b) and math.isclose(math.dist(a,b),length,abs_tol=EPS),'clipped skeleton or length drift')
            positions[joint]=b
        bones.append({'id':joint,'parent':parent,'length':length,'rest_local_angle':local,'pose_local_angle':local+delta[joint],'delta_limit_rad':[-.18,.18]})
        commands.extend([{'op':'moveTo','args':posed[parent]},{'op':'lineTo','args':posed[joint]}])
    target={'schema':'A7_PLANAR_ARTICULATION_V1','root':'root','rest_joints_xy':rest,'posed_joints_xy':posed,'bones':bones,'pose_program':{'schema':'A7_CANVAS_GEOMETRY_V1','coordinates':'normalized_xy_y_down','commands':commands},'scope':'planar_forward_kinematics_no_skin_or_collision'}
    metrics={'bones':len(bones),'joints':len(posed),'max_length_error':max(abs(math.dist(posed[b['parent']],posed[b['id']])-b['length']) for b in bones)}
    return target,metrics
