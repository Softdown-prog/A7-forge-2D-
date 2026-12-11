"""Editable planar cubic contours bound to the curriculum skeleton."""
import math
from . import planar_articulation as rig

FAMILIES = rig.FAMILIES
EPS = rig.EPS
K = 4*(math.sqrt(2)-1)/3
require = rig.require


def offset(p, axis, distance):
    return [x + a*distance for x,a in zip(p,axis)]


def cubic(a,b,c):
    return {'op':'bezierCurveTo','args':[*a,*b,*c]}


def quarter(center,u,v,r):
    a,b=offset(center,u,r),offset(center,v,r)
    return cubic(offset(a,v,K*r),offset(b,u,K*r),b)


def closed(start, curves):
    require(math.dist(start,curves[-1]['args'][-2:])<EPS,'unclosed loop')
    # Tangent continuity (G1), including the final-to-first join.
    for i,c in enumerate(curves):
        end=c['args'][-2:];a=[x-y for x,y in zip(end,c['args'][2:4])]
        b=[x-y for x,y in zip(curves[(i+1)%len(curves)]['args'][:2],end)]
        require(abs(a[0]*b[1]-a[1]*b[0])<=EPS and sum(x*y for x,y in zip(a,b))>0,'invalid tangent join')
    commands=[{'op':'moveTo','args':start},*curves,{'op':'closePath','args':[]}]
    require(all(math.isfinite(x) and .01<=x<=.99 for c in commands for x in c['args']),'clipped control hull')
    return {'schema':'A7_CANVAS_GEOMETRY_V1','coordinates':'normalized_xy_y_down','commands':commands}


def disk(p,r):
    require(type(r) in (int,float) and math.isfinite(r) and r>EPS,'invalid radius')
    axes=((1,0),(0,1),(-1,0),(0,-1))
    return closed(offset(p,axes[0],r),[quarter(p,u,v,r) for u,v in zip(axes,axes[1:]+axes[:1])])


def tube(a,b,ra,rb):
    length=math.dist(a,b)
    require(length>EPS and all(type(r) in (int,float) and math.isfinite(r) and EPS<r<length/2 for r in (ra,rb)),'invalid tube radii or bone length')
    t=[(y-x)/length for x,y in zip(a,b)];n=[-t[1],t[0]]
    mt=[-v for v in t];mn=[-v for v in n]
    a0,b0=offset(a,n,ra),offset(b,n,rb)
    a1,b1=offset(a,mn,ra),offset(b,mn,rb)
    return closed(a0,[cubic(offset(a0,t,length/3),offset(b0,mt,length/3),b0),
        quarter(b,n,t,rb),quarter(b,t,mn,rb),
        cubic(offset(b1,mt,length/3),offset(a1,t,length/3),a1),
        quarter(a,mn,mt,ra),quarter(a,mt,n,ra)])


def parts(joints,bones,radii):
    out=[]
    for b in bones:
        p,j=b['parent'],b['id']
        out.append({'id':'bone:'+j,'kind':'bone_tube','joint_ids':[p,j],
                    'program':tube(joints[p],joints[j],radii[p],radii[j])})
    for j,xy in joints.items():
        out.append({'id':'joint:'+j,'kind':'joint_disk','joint_ids':[j],'program':disk(xy,radii[j])})
    return out


def solve(source):
    require(isinstance(source,dict) and set(source)=={'operation','family','scale','bone_length_multipliers','joint_delta_rad','joint_width_multipliers'} and source['operation']=='construct_articulated_contours','invalid contour input')
    request={k:v for k,v in source.items() if k!='joint_width_multipliers'}
    request['operation']='pose_planar_skeleton'
    skeleton,_=rig.solve(request)
    rest,posed,bones=(skeleton[k] for k in ('rest_joints_xy','posed_joints_xy','bones'))
    widths=source['joint_width_multipliers']
    require(isinstance(widths,dict) and widths.keys()==rest.keys() and all(rig.number(v,.18,.34) for v in widths.values()),'invalid width multipliers')
    incident={j:[] for j in rest}
    for b in bones:
        for j in (b['parent'],b['id']):incident[j].append(b['length'])
    radii={j:min(incident[j])*widths[j] for j in rest}
    rp,pp=parts(rest,bones,radii),parts(posed,bones,radii)
    contacts=[{'tube':'bone:'+b['id'],'joint':'joint:'+j,'anchor_xy':posed[j]} for b in bones for j in (b['parent'],b['id'])]
    result={'schema':'A7_ARTICULATED_CONTOURS_V1','skeleton':skeleton,'joint_radii':radii,'rest_parts':rp,'posed_parts':pp,'posed_contacts':contacts,'composition':'separate_filled_paths_union_intent_no_boolean_outline','scope':'planar_schematic_skin_no_collision_or_visibility'}
    metrics={'bones':len(bones),'closed_parts':len(pp),'contacts':len(contacts),'posed_cubics':sum(c['op']=='bezierCurveTo' for p in pp for c in p['program']['commands'])}
    return result,metrics
