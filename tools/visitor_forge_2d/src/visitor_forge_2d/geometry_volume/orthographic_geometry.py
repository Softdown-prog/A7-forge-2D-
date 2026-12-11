"""Bounded convex-solid curriculum projection; no renderer or learned weights."""
import math
from collections import Counter
from .volume_geometry import cross, subtract

FAMILIES = ('box','triangular_prism','hexagonal_prism','roof_wedge','pyramid','frustum','cylinder_polygonal','cone_polygonal','octahedron','ellipsoid_polygonal')
EPS = 1e-9


def require(ok, msg):
    if not ok: raise ValueError(msg)


def dot(a,b): return sum(x*y for x,y in zip(a,b))
def area(poly): return sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(poly,poly[1:]+poly[:1]))/2


def ring(n,rx,ry,z):
    return [[rx*math.cos(i*math.tau/n),ry*math.sin(i*math.tau/n),z] for i in range(n)]


def sides(n,start=0):
    return [[start+i,start+(i+1)%n,start+n+(i+1)%n,start+n+i] for i in range(n)]


def mesh(f,dims):
    require(f in FAMILIES and set(dims)==({'width','depth','height','top_scale'} if f=='frustum' else {'width','depth','height'}),'invalid solid dimensions')
    require(all(type(v) in (int,float) and math.isfinite(v) and 0<v<=1 for v in dims.values()),'invalid dimension')
    w,d,h=(dims[k] for k in ('width','depth','height'));x,y,z=w/2,d/2,h/2
    if f=='octahedron':
        return ring(4,x,y,0)+[[0,0,z],[0,0,-z]],[[i,(i+1)%4,j] for j in (4,5) for i in range(4)],w*d*h/6
    if f=='ellipsoid_polygonal':
        vertices=[];faces=[]
        for j in range(1,8):
            a=-math.pi/2+j*math.pi/8;vertices.extend(ring(16,x*math.cos(a),y*math.cos(a),z*math.sin(a)))
        for j in range(6):faces.extend(sides(16,j*16))
        k=len(vertices);vertices.extend([[0,0,-z],[0,0,z]])
        faces.extend([[k,i,(i+1)%16] for i in range(16)]+[[k+1,96+i,96+(i+1)%16] for i in range(16)])
        return vertices,faces,None
    if f=='roof_wedge':
        base=[[-x,-z],[x,-z],[0,z]];height=d
    else:
        n={'triangular_prism':3,'hexagonal_prism':6,'cylinder_polygonal':24,'cone_polygonal':24}.get(f)
        base=[p[:2] for p in ring(n,x,y,0)] if n else [[-x,-y],[x,-y],[x,y],[-x,y]];height=h
    n=len(base);bottom=[[a,b,-height/2] for a,b in base];base_area=abs(area(base))
    if f in ('pyramid','cone_polygonal'):
        return bottom+[[0,0,height/2]],[list(range(n))]+[[i,(i+1)%n,n] for i in range(n)],base_area*height/3
    k=dims.get('top_scale',1.);vertices=bottom+[[a*k,b*k,height/2] for a,b in base]
    if f=='roof_wedge':vertices=[[a,c,b] for a,b,c in vertices]
    return vertices,[list(range(n)),list(range(n,2*n))]+sides(n),base_area*height*(1+k+k*k)/3


def orient(vertices,faces):
    center=[sum(p[j] for p in vertices)/len(vertices) for j in range(3)];edges=Counter();normals=[];areas=[];out=[];volume=0.
    for f in faces:
        p=vertices[f[0]];tri=[cross(subtract(vertices[i],p),subtract(vertices[j],p)) for i,j in zip(f[1:],f[2:])]
        a=[sum(v[k] for v in tri) for k in range(3)];length=math.sqrt(dot(a,a));require(length>EPS,'degenerate face')
        if dot(a,subtract(p,center))<0:f=f[::-1];a=[-v for v in a];p=vertices[f[0]]
        normal=[v/length for v in a];normals.append(normal);areas.append(length/2);out.append(f)
        require(all(abs(dot(normal,subtract(vertices[i],p)))<EPS for i in f),'nonplanar face')
        require(all(dot(normal,subtract(q,p))<=EPS for q in vertices),'nonconvex mesh')
        edges.update(zip(f,f[1:]+f[:1]))
        volume+=sum(dot(p,cross(vertices[i],vertices[j]))/6 for i,j in zip(f[1:],f[2:]))
    require(all(n==1 and edges[j,i]==1 for (i,j),n in edges.items()) and len(vertices)-len(edges)//2+len(faces)==2 and volume>EPS,'invalid closed volume')
    return out,normals,areas,volume


def hull(points):
    def half(seq):
        result=[]
        for p in seq:
            while len(result)>1:
                a,b=result[-2:];turn=(b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
                if turn>EPS:break
                result.pop()
            result.append(p)
        return result
    pts=sorted(set(map(tuple,points)));return [list(p) for p in half(pts)[:-1]+half(reversed(pts))[:-1]]


def solve(source):
    """Only dimensions, family and camera. Return geometry and independent measurements."""
    require(set(source)=={'operation','family','dimensions','camera'} and source['operation']=='construct_and_project','invalid source fields')
    f,d=source['family'],source['dimensions'];v,faces,expected=mesh(f,d);faces,normals,areas,volume=orient(v,faces)
    if expected is not None:require(math.isclose(volume,expected,abs_tol=EPS),'volume mismatch')
    else:
        ideal=math.pi*d['width']*d['depth']*d['height']/6;require(.8*ideal<volume<ideal,'ellipsoid approximation')
    view,silhouette=project_mesh(v,faces,normals,areas,source['camera'])
    return {'schema':'A7_CONVEX_SOLID_PROJECTION_V1','vertices_xyz':v,'faces':faces,'face_normals_xyz':normals,**view},{'mesh_volume':volume,'surface_area':sum(areas),'silhouette_area':silhouette,'visible_face_count':len(view['visible_faces']),'vertex_count':len(v)}


def project_mesh(v,faces,normals,areas,c):
    """Project an already validated convex mesh into Canvas paths."""
    require(set(c)=={'yaw','elevation','scale'} and all(type(x) in (int,float) and math.isfinite(x) for x in c.values()),'invalid camera')
    yaw,elev,scale=(c[k] for k in ('yaw','elevation','scale'));require(abs(yaw)<=math.pi and 0<=elev<=math.pi/2 and 0<scale<=2,'camera bounds')
    sy,cy,se,ce=math.sin(yaw),math.cos(yaw),math.sin(elev),math.cos(elev)
    right=(cy,-sy,0);down=(sy*se,cy*se,-ce);toward=(sy*ce,cy*ce,se)
    xy=[[.5+scale*dot(p,right),.5+scale*dot(p,down)] for p in v];depth=[dot(p,toward) for p in v]
    require(all(.01<=x<=.99 for p in xy for x in p),'projection clipped');visible=[];total=0.
    for i,(face,normal,a) in enumerate(zip(faces,normals,areas)):
        facing=dot(normal,toward)
        if facing<=EPS:continue
        poly=[xy[j] for j in face];projected_area=abs(area(poly));require(math.isclose(projected_area,a*facing*scale*scale,abs_tol=EPS),'projected area mismatch');total+=projected_area
        commands=[{'op':'moveTo' if k==0 else 'lineTo','args':p} for k,p in enumerate(poly)]+[{'op':'closePath','args':[]}]
        visible.append({'face_id':i,'vertex_ids':face,'normal_xyz':normal,'vertex_depth':[depth[j] for j in face],'program':{'schema':'A7_CANVAS_GEOMETRY_V1','coordinates':'normalized_xy_y_down','commands':commands}})
    outline=hull(xy);silhouette=abs(area(outline));require(visible and math.isclose(total,silhouette,abs_tol=1e-8),'visible coverage mismatch')
    return {'projected_xy':xy,'depth':depth,'visible_faces':visible,'silhouette_xy':outline},silhouette
