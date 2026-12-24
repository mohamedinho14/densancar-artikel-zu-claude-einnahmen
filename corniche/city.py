"""Baut das Corniche-Stueck. Blender: X=Ost, Y=Nord, Z=oben, Meter. Nullpunkt = Karte (-4800, 2880)."""
import json, math, random, sys, os
import bpy, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from mathutils import Matrix, Vector
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mats, modules, signs
from mb import MB, uv
OX,OZ=-4800,2880; H=os.path.dirname(os.path.abspath(__file__)); D=json.load(open(H+'/area.json'))
P=lambda r:[(r[i]-OX,OZ-r[i+1]) for i in range(0,len(r),2)]
KERB=.16
class City:
    def __init__(s): s.inst=[]; s.big=[]; s.r=random.Random(11)
    def put(s,mod,x,y,z,rot=0,col=(1,1,1,1),sc=1,M=None): s.inst.append((mod,M or Matrix.Translation((x,y,z))@Matrix.Rotation(rot,4,'Z')@Matrix.Diagonal((sc,sc,sc,1)),col))
def sweep(b,poly,prof,mat):
    """Profil [(aussen,z)] um einen CCW-Grundriss ziehen, mit Gehrung"""
    n=len(poly); mi=[]
    for i in range(n):
        a,p,c=Vector(poly[i-1]),Vector(poly[i]),Vector(poly[(i+1)%n]); d1=(p-a).normalized(); d2=(c-p).normalized(); n1=Vector((d1.y,-d1.x)); n2=Vector((d2.y,-d2.x)); m=(n1+n2); m=m/max(.3,m.dot(n1)) if m.length>1e-6 else n1; mi.append(m)
    k=len(prof); v=[(poly[i][0]+mi[i].x*o,poly[i][1]+mi[i].y*o,z) for i in range(n) for o,z in prof]
    b.add(v,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)],mat)
def tri(b,g,z,mat):
    for q in getattr(g,'geoms',[g]):
        if q.geom_type!='Polygon' or q.area<.02: continue
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            c=list(shapely.geometry.polygon.orient(t).exterior.coords)[:3]; b.add([(x,y,z) for x,y in c],[(0,1,2)],mat)
C_CL=['#d9c7a3','#e3d6bb','#cdb48c','#dcc9b0','#c9a77f','#e6dcc8','#d2bda0']; C_MO=['#cfc3b0','#d8cfc0','#b9a88f','#c7b7a2','#d9d3c8','#bfa98a']
def building(c,poly,kind,floors,road,name=None,detail=2,seed=0):
    r=random.Random(seed); pg=shapely.geometry.polygon.orient(Polygon(poly).simplify(.25)); poly=list(pg.exterior.coords)[:-1]
    cl=kind=='classic'; col=mats.h(r.choice(C_CL if cl else C_MO)); gf=4.35; fh=3.75 if cl else 3.05; top=gf+floors*fh; sc=r.choice(('green','brown','blue','green')); b=MB(); n=len(poly); sg=r.randrange(16)
    for i in range(n):
        p,q=Vector(poly[i]),Vector(poly[(i+1)%n]); d=q-p; W=d.length; d.normalize(); out=Vector((d.y,-d.x)); X=-d
        F=Matrix(((X.x,out.x,0,q.x),(X.y,out.y,0,q.y),(0,0,1,0),(0,0,0,1))); b.M=F; mid=(p+q)/2; front=detail>1 and road.distance(Point(mid+out*3))<46
        bw=3.55 if cl else 3.75; nb=int((W-1.1)/bw)
        if nb<1: b.quad((0,0,0),(W,0,0),(W,0,top),(0,0,top)[:3],'plaster') if 0 else b.quad((W,0,0),(0,0,0),(0,0,top),(W,0,top),'plaster'); continue
        mg=(W-nb*bw)/2
        def wall(x0,x1,z0,z1,o=None):
            Q=lambda a,b_,c_,e:b.quad((b_,0,c_),(a,0,c_),(a,0,e),(b_,0,e),'plaster') if b_-a>1e-3 and e-c_>1e-3 else None
            if not o: return Q(x0,x1,z0,z1)
            a,b2,c2,e=o; Q(x0,a,z0,z1); Q(b2,x1,z0,z1); Q(a,b2,z0,c2); Q(a,b2,e,z1)
        wall(0,mg,0,top); wall(W-mg,W,0,top)
        P_=lambda m,x,z,dy=0:c.inst.append((m,F@Matrix.Translation((x,dy,z)),col))
        # Erdgeschoss
        for k in range(nb):
            x0=mg+k*bw; xc=x0+bw/2; w,hh=modules.SH; wall(x0,x0+bw,0,gf,(xc-w/2,xc+w/2,.0,hh)); t=r.random()
            P_('SHOP_glass' if t<.42 else 'SHOP_roll' if t<.78 else 'SHOP_cafe',xc,0)
            if t<.9 and not(name is not None and k==nb//2): P_('SIGN_%02d'%((sg+i*5+k)%15),xc,3.58)
            if name is not None and k==nb//2: P_('SIGN_%02d'%name,xc,3.58)
            if front and .78<=t and nb>2: [P_('PH_plastic_monobloc_chair_01',xc+dx,0.16,dy) for dx,dy in((-1.1,1.7),(.9,1.9),(-.2,2.7))]; P_('PH_outdoor_table_chair_set_01',xc+.2,.16,4.2)
            if front and r.random()<.3: P_('AWN_%d'%r.randrange(2),xc,3.5)
        colt=[]; 
        for k in range(nb):
            sym=min(k,nb-1-k); colt.append(((sym%3==1) if nb>3 else k==nb//2) if cl else (r.random()<.62))
        mk=r.choice(('wall','rail','wall'))
        for f in range(floors):
            z0=gf+f*fh; 
            for k in range(nb):
                x0=mg+k*bw; xc=x0+bw/2; t=r.random()
                if cl:
                    if colt[k]:
                        w,hh=modules.DC; z=z0+.12; wall(x0,x0+bw,z0,z0+fh,(xc-w/2,xc+w/2,z,z+hh)); P_(('DC_open_' if t<.45 else 'DC_closed_')+sc,xc,z); P_('SUR_D%d'%((2,3,1,1,0)[min(f,4)]),xc,z) if front else 0; P_('BAL_stone' if f<2 else 'BAL_iron',xc,z)
                    else:
                        w,hh=modules.WC; z=z0+.85; wall(x0,x0+bw,z0,z0+fh,(xc-w/2,xc+w/2,z,z+hh)); P_(('WC_open_' if t<.4 else 'WC_closed_' if t<.72 else 'WC_half_')+sc,xc,z); P_('SUR_W%d'%((2,1,3,0,0)[min(f,4)] if f<floors-1 else 0),xc,z) if front else 0
                        if r.random()<.14: P_('AC',xc+1.28,z0+.3)
                else:
                    if colt[k]:
                        w,hh=modules.DM; z=z0+.12; wall(x0,x0+bw,z0,z0+fh,(xc-w/2,xc+w/2,z,z+hh)); P_('DM_a' if t<.7 else 'DM_b',xc,z); e=r.random(); kk='box' if e<.2 else mk; P_('BM_'+kk,xc,z)
                        if e>.72 and front: P_('WASH',xc,z)
                        if r.random()<.25: P_('AC',xc-.9,z+2.3-.6) if 0 else P_('AC',xc+.9,z+.1,.1)
                    else:
                        w,hh=modules.WM; z=z0+.95; wall(x0,x0+bw,z0,z0+fh,(xc-w/2,xc+w/2,z,z+hh)); P_('WM_'+r.choice('aabccd'),xc,z)
                        if r.random()<.35: P_('AC',xc+r.choice((-.6,.6)),z0+.15)
        if cl and front:
            for zz in range(int((top-gf)/.5)): m='QUOIN_a' if zz%2 else 'QUOIN_b'; P_(m,.42 if zz%2 else .27,gf+zz*.5); P_(m,W-(.42 if zz%2 else .27),gf+zz*.5)
        if cl:
            m=max(1,int(W/.62)); [P_('DENT',(j+.5)*W/m,top-.42) for j in range(m)] if front else 0
            u=int((W-.8)/1.5); s0=(W-u*1.5)/2
            for j in range(u): P_('PARAPET',s0+j*1.5+.75,top+.1)
            for j in range(u+1): b.box(s0+j*1.5-.15,-.33,top,s0+j*1.5+.15,-.03,top+1.05,'trim')
            b.box(0,-.33,top,W,-.03,top+.22,'trim'); b.box(0,-.36,top+.92,W,.02,top+1.08,'trim')
        else: b.box(0,-.2,top,W,.02,top+1.05,'plaster'); b.box(0,-.24,top+1.05,W,.06,top+1.12,'concrete')
        if front and r.random()<.8: x=mg*.5; b.tube([(x,.09,.2),(x,.09,top)],.05,'pvc',6)
    b.M=Matrix.Identity(4)
    if cl:
        sweep(b,poly,[(0,gf-.32),(.06,gf-.32),(.08,gf-.18),(.2,gf-.12),(.26,gf-.03),(.26,gf+.05),(0,gf+.1)],'trim'); sweep(b,poly,[(0,top-.0),(.52,top-.02),(.55,top+.06),(.66,top+.13),(.7,top+.22),(.7,top+.27),(0,top+.34)],'trim'); sweep(b,poly,[(0,top-.62),(.07,top-.62),(.09,top-.48),(.02,top-.44),(0,top-.42)],'trim'); zt=gf+2*fh; sweep(b,poly,[(0,zt-.12),(.07,zt-.12),(.13,zt-.03),(.13,zt+.02),(0,zt+.05)],'trim'); sweep(b,poly,[(.03,0),(.03,.55),(0,.6)],'stone')
    else:
        for f in range(floors): z=gf+f*fh; sweep(b,poly,[(0,z-.12),(.05,z-.12),(.05,z+.06),(0,z+.07)],'concrete')
    tri(b,pg,top+.02,'roof')
    x0,y0,x1,y1=pg.bounds; inn=pg.buffer(-3)
    if not inn.is_empty:
        cc=inn.representative_point(); b.box(cc.x-2,cc.y-1.6,top,cc.x+2,cc.y+1.6,top+2.7,'plaster')
        for _ in range(int(3+pg.area/60)):
            x,y=r.uniform(x0,x1),r.uniform(y0,y1)
            if inn.contains(Point(x,y)): c.put(r.choice(('DISH','DISH','TANK')),x,y,top,r.uniform(-.3,.3)+math.pi*.8 if 1 else 0,col)
    me=b.mesh(f'haus_{seed}',0); c.big.append((me,col))
def cecil(c,poly):
    """Cecil-Hotel nach Fotos: weisse Fugenfassade, maurische Doppelfenster, vieleckige Balkone, Erdgeschossboegen."""
    pg=shapely.geometry.polygon.orient(Polygon(poly).simplify(.25)); poly=list(pg.exterior.coords)[:-1]; col=mats.h('#ddd8cc'); gf=4.7; fh=3.65; floors=6; top=gf+floors*fh; b=MB(); n=len(poly)
    for i in range(n):
        p,q=Vector(poly[i]),Vector(poly[(i+1)%n]); d=q-p; W=d.length; d.normalize(); out=Vector((d.y,-d.x)); X=-d; F=Matrix(((X.x,out.x,0,q.x),(X.y,out.y,0,q.y),(0,0,1,0),(0,0,0,1))); b.M=F; bw=3.9; nb=max(1,int((W-1.)/bw)); mg=(W-nb*bw)/2; pm='plaster_fuge'
        def wall(x0,x1,z0,z1,o=None):
            Q=lambda a,b_,c_,e:b.quad((b_,0,c_),(a,0,c_),(a,0,e),(b_,0,e),pm) if b_-a>1e-3 and e-c_>1e-3 else None
            if not o: return Q(x0,x1,z0,z1)
            a,b2,c2,e=o; Q(x0,a,z0,z1); Q(b2,x1,z0,z1); Q(a,b2,z0,c2); Q(a,b2,e,z1)
        P_=lambda m,x,z,dy=0:c.inst.append((m,F@Matrix.Translation((x,dy,z)),col)); wall(0,mg,0,top); wall(W-mg,W,0,top)
        for k in range(nb):
            x0=mg+k*bw; xc=x0+bw/2; e=k in(0,nb-1); mid=k==nb//2
            if mid and nb>3: w,hh=modules.SH; wall(x0,x0+bw,0,gf,(xc-w/2,xc+w/2,0,hh)); P_('SHOP_cafe',xc,0); P_('SIGN_15',xc,3.62)
            elif e: wall(x0,x0+bw,0,gf,(xc-1.2,xc+1.2,.9,3.8)); P_('CEC_OGEE',xc,.9)
            else: wall(x0,x0+bw,0,gf,(xc-.775,xc+.775,.3,2.86)); P_('CEC_BOGEN',xc,0)
            for f in range(floors): z=gf+f*fh+.14; r=c.r.random(); wall(x0,x0+bw,z-.14,z-.14+fh,(xc-.775,xc+.775,z,z+2.75)); P_('CEC_SHUT' if r<.35 else 'CEC_WIN',xc,z); P_('CEC_BAL',xc,z) if f or not e else P_('BAL_stone',xc,z)
            if k: [b.tube([(x0+dx,.1,.3),(x0+dx,.1,top)],.055,'trim',7) for dx in(-.08,.08)]
    b.M=Matrix.Identity(4); sweep(b,poly,[(0,gf-.25),(.1,gf-.2),(.16,gf-.05),(.16,gf+.05),(0,gf+.1)],'trim'); sweep(b,poly,[(0,top-.7),(.1,top-.6),(.14,top-.3),(.5,top-.1),(.55,top+.15),(0,top+.2)],'trim'); sweep(b,poly,[(0,top),(0,top+1.0),(.08,top+1.0),(.08,top+1.12),(-.25,top+1.12),(-.25,top)],'trim'); sweep(b,poly,[(.05,0),(.05,.5),(0,.55)],'stone'); tri(b,pg,top+.02,'roof'); cc=pg.representative_point(); b.box(cc.x-5,cc.y-4,top,cc.x+5,cc.y+4,top+3.4,pm); me=b.mesh('cecil',0); c.big.append((me,col))
def layers():
    E=[(e['c'],e['w'],LineString(P(e['p']))) for e in D['e'] if len(e['p'])>3]
    road=unary_union([l.buffer(w/2-(1.2 if c<=1 else .0),cap_style=1) for c,w,l in E if c<10])
    main=[l for c,w,l in E if c<=1]; land=unary_union([Polygon(P(l[0]),[P(q) for q in l[1:]]).buffer(0) for l in D['l']])
    return E,road.buffer(1.5).buffer(-1.5),unary_union(main),land
if __name__=='__main__':
    E,road,main,land=layers(); print(land.bounds,road.area); 
    for x in(-200,-100,0,100): 
        l=LineString([(x,-400),(x,400)]); print(x,[round(p.y,1) for p in getattr(main.intersection(l),'geoms',[])],[tuple(round(v,1) for v in (land.intersection(l).bounds))])
