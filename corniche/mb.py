"""Kleiner Netz-Baukasten. Einheit Meter. Bauteile: x entlang der Fassade, y nach aussen, z nach oben."""
import math, bpy, bmesh
from mathutils import Matrix, Vector
class MB:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.mats=[]; s.sm=[]; s.M=Matrix.Identity(4)
    def mat(s,n):
        if n not in s.mats: s.mats.append(n)
        return s.mats.index(n)
    def add(s,vs,fs,mat,smooth=False):
        o=len(s.v); s.v+= [tuple(s.M@Vector(p)) for p in vs]; k=s.mat(mat); fl=s.M.determinant()<0
        for f in fs: f=[o+i for i in f]; s.f.append(f[::-1] if fl else f); s.m.append(k); s.sm.append(smooth)
    def quad(s,a,b,c,d,mat): s.add([a,b,c,d],[(0,1,2,3)],mat)
    def box(s,x0,y0,z0,x1,y1,z1,mat,skip=''):
        v=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        F={'b':(3,2,1,0),'t':(4,5,6,7),'k':(0,1,5,4),'r':(1,2,6,5),'f':(2,3,7,6),'l':(3,0,4,7)}
        s.add(v,[F[k] for k in F if k not in skip],mat)
    def cbox(s,cx,cy,cz,w,d,h,mat,rx=0,ry=0,rz=0):
        O=s.M; s.M=O@Matrix.Translation((cx,cy,cz))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X'); s.box(-w/2,-d/2,-h/2,w/2,d/2,h/2,mat); s.M=O
    def prism(s,prof,x0,x1,mat,smooth=False):
        """Profil [(y,z)] entlang x ziehen"""
        n=len(prof); a=sum(prof[i][0]*prof[(i+1)%n][1]-prof[(i+1)%n][0]*prof[i][1] for i in range(n)); p=prof if a>0 else prof[::-1]
        v=[(x0,y,z) for y,z in p]+[(x1,y,z) for y,z in p]; s.add(v,[tuple(range(n))[::-1],tuple(range(n,2*n))],mat); s.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,smooth)
    def prismy(s,prof,y0,y1,mat):
        """Profil [(x,z)] entlang y ziehen"""
        n=len(prof); a=sum(prof[i][0]*prof[(i+1)%n][1]-prof[(i+1)%n][0]*prof[i][1] for i in range(n)); p=prof if a>0 else prof[::-1]
        v=[(x,y0,z) for x,z in p]+[(x,y1,z) for x,z in p]; s.add(v,[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[((i+1)%n,i,n+i,n+(i+1)%n) for i in range(n)],mat)
    def lathe(s,prof,mat,seg=16,at=(0,0,0),smooth=True):
        """Profil [(r,z)] um z drehen"""
        v=[];n=len(prof)
        for i in range(seg):
            a=i/seg*math.tau; v+=[(at[0]+r*math.cos(a),at[1]+r*math.sin(a),at[2]+z) for r,z in prof]
        f=[]
        for i in range(seg):
            j=(i+1)%seg
            for k in range(n-1): f.append((i*n+k,j*n+k,j*n+k+1,i*n+k+1))
        s.add(v,f,mat,smooth)
        if prof[0][0]>1e-4: s.add([v[i*n] for i in range(seg)][::-1],[tuple(range(seg))],mat)
        if prof[-1][0]>1e-4: s.add([v[i*n+n-1] for i in range(seg)],[tuple(range(seg))],mat)
    def tube(s,pts,r,mat,seg=8):
        P=[Vector(p) for p in pts]; v=[]; R=r if isinstance(r,(list,tuple)) else [r]*len(P)
        up=None
        for i,p in enumerate(P):
            t=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized()
            if up is None: up=t.orthogonal().normalized()
            up=(up-t*up.dot(t)).normalized(); b=t.cross(up)
            v+=[tuple(p+(up*math.cos(a)+b*math.sin(a))*R[i]) for a in (k/seg*math.tau for k in range(seg))]
        f=[(i*seg+k,i*seg+(k+1)%seg,(i+1)*seg+(k+1)%seg,(i+1)*seg+k) for i in range(len(P)-1) for k in range(seg)]
        s.add(v,f,mat,True); s.add(v,[tuple(range(seg))[::-1],tuple(range((len(P)-1)*seg,len(P)*seg))],mat)
    def mesh(s,name,bevel=0,mats=None):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); me.validate()
        for n in s.mats: me.materials.append(mats[n] if mats else bpy.data.materials.get(n) or bpy.data.materials.new(n))
        me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',s.sm)
        if bevel:
            bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.normal_update()
            E=[e for e in bm.edges if len(e.link_faces)==2 and e.calc_face_angle(0)>.7 and not(e.link_faces[0].smooth and e.link_faces[1].smooth) and e.calc_length()>bevel*2.5]
            bmesh.ops.bevel(bm,geom=E,offset=bevel,segments=1,profile=.5,affect='EDGES',clamp_overlap=True); bm.to_mesh(me); bm.free()
        uv(me); signuv(me); taxiuv(me); return me
def uv(me):
    """Weltmassstab-UV: 1 UV = 1 m, je nach Flaechenrichtung projiziert"""
    import numpy as np
    n=len(me.loops); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); li=np.empty(n,'i'); me.loops.foreach_get('vertex_index',li)
    pn=np.empty(len(me.polygons)*3,'f'); me.polygons.foreach_get('normal',pn); pn=np.abs(pn.reshape(-1,3)); lt=np.empty(len(me.polygons),'i'); me.polygons.foreach_get('loop_total',lt); N=np.repeat(pn,lt,0); C=co[li]
    U=np.where((N[:,2]>N[:,0])&(N[:,2]>N[:,1]),0,np.where(N[:,0]>N[:,1],1,2)); o=np.empty((n,2),'f'); o[:,0]=np.where(U==1,C[:,1],C[:,0]); o[:,1]=np.where(U==0,C[:,1],C[:,2])
    l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',o.ravel())

def signuv(me):
    l=me.uv_layers['UVMap'].data
    for p in me.polygons:
        if p.material_index<len(me.materials) and me.materials[p.material_index].name.startswith('sign_') and me.materials[p.material_index].name!='sign_side':
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l[i].uv=((1.62-c.x)/3.24,c.z/.72)

def taxiuv(me):
    l=me.uv_layers['UVMap'].data
    for p in me.polygons:
        if me.materials[p.material_index].name=='taxi_txt':
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l[i].uv=((c.y+.25)/.5,(c.z-1.44)/.13)
