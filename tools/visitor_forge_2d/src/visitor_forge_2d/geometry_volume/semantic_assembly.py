"""Semantic front layouts, editable Canvas parts and optional convex extrusion."""
import math
from .orthographic_geometry import area, sides, orient, project_mesh, require, EPS

# Registered curriculum templates: id, parent, outline, contact, detail leaf.
# Four numbers denote a rectangle; other outlines list vertices in order.
LAYOUTS={
'sword':[
('grip',None,[44,65,56,88],None,False),('guard','grip',[30,60,70,67],[50,65],False),('blade','guard',[(50,5),(61,22),(57,60),(43,60),(39,22)],[50,60],False),('pommel','grip',[(50,83),(59,89),(50,96),(41,89)],[50,88],True),('ridge','blade',[(50,16),(53,36),(50,55),(47,36)],[50,36],True)],
'shield':[
('body',None,[(15,15),(85,15),(85,56),(50,94),(15,56)],None,False),('boss','body',[(50,32),(65,47),(50,62),(35,47)],[50,47],True),('top_band','body',[25,20,75,27],[50,23],True),('stud_left','body',[(25,37),(29,41),(25,45),(21,41)],[25,41],True),('stud_right','body',[(75,37),(79,41),(75,45),(71,41)],[75,41],True)],
'staff':[
('shaft',None,[46,23,54,94],None,False),('gem','shaft',[(50,4),(65,18),(50,32),(35,18)],[50,26],False),('lower_cap','shaft',[43,86,57,94],[50,90],True),('collar','shaft',[40,30,60,38],[50,34],True)],
'helmet':[
('shell',None,[(18,72),(18,36),(32,15),(68,15),(82,36),(82,72)],None,False),('visor','shell',[24,47,76,62],[50,54],False),('nose_guard','visor',[46,50,54,76],[50,55],True),('crest','shell',[(44,15),(44,8),(56,8),(56,15)],[50,15],False),('rim','shell',[18,67,82,74],[50,70],True)],
'house':[
('walls',None,[15,40,85,92],None,False),('roof','walls',[(5,40),(50,8),(95,40)],[50,40],False),('chimney','roof',[63,15,72,32],[67,25],False),('door','walls',[43,62,57,92],[50,76],True),('window_left','walls',[22,50,37,65],[29,57],True),('window_right','walls',[63,50,78,65],[70,57],True)],
'arch':[
('pillar_left',None,[10,40,28,90],None,False),('spring_left','pillar_left',[(10,40),(28,40),(44,24),(35,8)],[19,40],False),('keystone','spring_left',[(35,8),(65,8),(56,24),(44,24)],[39.5,16],False),('spring_right','keystone',[(65,8),(56,24),(72,40),(90,40)],[60.5,16],False),('pillar_right','spring_right',[72,40,90,90],[81,40],False)],
 'tower':[
('shaft',None,[25,28,75,95],None,False),('parapet','shaft',[18,18,82,33],[50,30],False),('merlon_left','parapet',[20,8,34,18],[27,18],False),('merlon_mid','parapet',[43,8,57,18],[50,18],False),('merlon_right','parapet',[66,8,80,18],[73,18],False),('door','shaft',[43,72,57,95],[50,83],True),('window','shaft',[45,43,55,58],[50,50],True)],
'bridge':[
('deck',None,[8,40,92,53],None,False),('pier_left','deck',[18,53,30,90],[24,53],False),('pier_right','deck',[70,53,82,90],[76,53],False),('post_left','deck',[18,26,24,40],[21,40],False),('post_right','deck',[76,26,82,40],[79,40],False),('rail','post_left',[8,20,92,26],[21,26],False)],
'chest':[
('body',None,[15,40,85,85],None,False),('lid','body',[(15,40),(25,22),(75,22),(85,40)],[50,40],False),('strap_left','body',[25,40,32,85],[28,62],True),('strap_right','body',[68,40,75,85],[72,62],True),('latch','body',[43,36,57,51],[50,45],True)],
'lantern':[
('frame',None,[27,30,73,78],None,False),('cap','frame',[(22,30),(35,17),(65,17),(78,30)],[50,30],False),('foot','frame',[22,78,78,86],[50,78],False),('handle','cap',[45,8,55,17],[50,17],False),('window','frame',[34,37,66,71],[50,54],True),('mullion','frame',[47,37,53,71],[50,54],True)]}
FAMILIES=tuple(LAYOUTS)


def turn(a,b,p):return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])


def contains(poly,p):
    signs=[turn(a,b,p) for a,b in zip(poly,poly[1:]+poly[:1])]
    return min(signs)>=-EPS or max(signs)<=EPS


def program(poly):
    return {'schema':'A7_CANVAS_GEOMETRY_V1','coordinates':'normalized_xy_y_down','commands':[{'op':'moveTo' if i==0 else 'lineTo','args':p} for i,p in enumerate(poly)]+[{'op':'closePath','args':[]}]}


def front(family,width,height,detail_scale):
    require(family in LAYOUTS and all(type(v) in (int,float) and math.isfinite(v) and 0<v<=1 for v in (width,height)),'invalid front dimensions')
    require(type(detail_scale) in (int,float) and .8<=detail_scale<=1,'invalid detail scale')
    def xy(p):return [.5+(p[0]/100-.5)*width,.5+(p[1]/100-.5)*height]
    parts=[];contacts=[];seen={}
    for role,parent,raw,anchor,detail in LAYOUTS[family]:
        if type(raw[0]) is int:
            x,y,X,Y=raw;raw=[(x,y),(X,y),(X,Y),(x,Y)]
        if detail:raw=[(anchor[0]+(x-anchor[0])*detail_scale,anchor[1]+(y-anchor[1])*detail_scale) for x,y in raw]
        poly=[xy(p) for p in raw];turns=[turn(a,b,c) for a,b,c in zip(poly,poly[1:]+poly[:1],poly[2:]+poly[:2])]
        require((min(turns)>EPS or max(turns)<-EPS) and all(.01<=v<=.99 for p in poly for v in p),'nonconvex or clipped outline')
        require(role not in seen and (parent is None if not parts else parent in seen),'invalid hierarchy')
        if parent is not None:
            pt=xy(anchor);require(contains(poly,pt) and contains(seen[parent],pt),'disconnected anchor')
            contacts.append({'parent':parent,'child':role,'anchor_xy':pt})
        seen[role]=poly;parts.append(({'id':role,'parent':parent,'layer':len(parts),'front_outline_xy':poly,'front_program':program(poly)},detail))
    probes=[xy(p) for p in {'arch':[(40,55),(50,35),(60,75)],'bridge':[(50,65),(50,82)]}.get(family,[])]
    require(all(not contains(poly,q) for q in probes for poly in seen.values()),'opening obstructed')
    return parts,contacts,probes


def solve(source):
    require(set(source)=={'operation','family','dimensions','camera','detail_scale'} and source['operation']=='construct_semantic_assembly','invalid source fields')
    d=source['dimensions'];require(set(d)=={'width','height','depth'} and type(d['depth']) in (int,float) and 0<d['depth']<=1,'invalid dimensions')
    parts,contacts,probes=front(source['family'],d['width'],d['height'],source['detail_scale']);out=[];total=0.
    for item,detail in parts:
        poly=item['front_outline_xy'];thickness=d['depth']*(.45 if detail else 1.);n=len(poly)
        v=[[x-.5,y,.5-z] for y in (-thickness/2,thickness/2) for x,z in poly]
        faces,normals,areas,volume=orient(v,[list(range(n)),list(range(n,2*n))]+sides(n))
        require(math.isclose(volume,abs(area(poly))*thickness,rel_tol=1e-8,abs_tol=EPS),'extruded volume mismatch')
        view,_=project_mesh(v,faces,normals,areas,source['camera']);total+=volume
        out.append({**item,'thickness':thickness,'vertices_xyz':v,'faces':faces,'face_normals_xyz':normals,'projection':view})
    for c in contacts:
        x,y=c['anchor_xy'];c['anchor_xyz']=[x-.5,0,.5-y]
    return {'schema':'A7_SEMANTIC_ASSEMBLY_V1','parts':out,'contacts':contacts,'opening_probes_xy':probes,'projection_scope':'per_part_no_global_occlusion','front_layer_order':[p['id'] for p in out]},{'parts':len(out),'contacts':len(contacts),'opening_probes':len(probes),'sum_part_volumes':total}
