"""Tuktuk als 3D-Modell: eigene Form nach der ueblichen Bauart in Aegypten, ohne Marke. x = vorne, z = oben, Meter."""
import sys,os,math,random
HG=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HG+'/../corniche')
from mb import MB
from mathutils import Matrix, Vector
import cars
TAU=math.tau
LAB={ # Material -> (Ursprung, u-Achse, v-Achse, Breite, Hoehe) fuer Aufkleber
 'tt_heck':((-1.36,.42,.86),(0,-1,0),(0,0,1),.84,.2),'tt_front':((.0,-.47,0),(0,1,0),(0,0,1),.94,.09)}
def grid(b,fn,U,V,mat,flip=False,smooth=True,keep=None):
    P=[[fn(u,v) for v in V] for u in U]; n=len(V); o=len(b.v); b.v+=[tuple(b.M@Vector(p)) for r in P for p in r]
    for i in range(len(U)-1):
        for j in range(n-1):
            if keep and not keep(i,j,P): continue
            f=[o+i*n+j,o+(i+1)*n+j,o+(i+1)*n+j+1,o+i*n+j+1]; m=mat(i,j,P) if callable(mat) else mat
            if m is None: continue
            b.f.append(f[::-1] if flip else f); b.m.append(b.mat(m)); b.sm.append(smooth)
lin=lambda a,b,n:[a+(b-a)*i/n for i in range(n+1)]
def rpath(x0,xe,w,r,n=10):
    """Grundriss: rechte Seite von x0 nach hinten xe, um die Ecke, zur linken Seite"""
    p=[(x,w) for x in lin(x0,xe+r,60)]+[(xe+r-r*math.sin(a),w-r+r*math.cos(a)) for a in lin(0,math.pi/2,n)[1:]]; p+=[(xe,y) for y in lin(w-r,0,14)[1:]]; return p+[(x,-y) for x,y in p[::-1][1:]]
def rail(b,pts,r,mat='black',seg=8): b.tube(pts,r,mat,seg)
def rrect(cx,cz,w,h,r,n=6):
    o=[]
    for sx,sz,a0 in((1,1,0),(-1,1,.25),(-1,-1,.5),(1,-1,.75)): o+=[(cx+sx*(w/2-r)+r*math.cos((a0+.25*k/n)*TAU),cz+sz*(h/2-r)+r*math.sin((a0+.25*k/n)*TAU)) for k in range(n+1)]
    return o
def tuktuk(deko=1,seed=0):
    b=MB(); rnd=random.Random(seed); R=.215; W=.64
    for x,y,sd in((1.02,0,1),(-.98,.56,1),(-.98,-.56,-1)): cars.wheel(b,x,y,R,.115,sd,'alu')
    cars.wheel(b,1.02,0,R,.115,-1,'alu')
    # Boden
    b.box(-1.28,-.58,.27,.62,.58,.31,'black'); b.box(-.32,-.55,.31,.6,.55,.325,'gummi')
    # Heckwanne mit Radlauf
    path=rpath(-.3,-1.33,W,.13); L=len(path); zs=lin(.3,.84,22); ra=.275; C=(-.98,.24)
    def tub(i,z):
        x,y=path[i]; q=(z-.3)/.54; f=1-.035*(1-math.sin(math.pi*min(1,.12+q*.95)))-.05*max(0,q-.93)/.07; X=-.8+(x+.8)*(f if x<-1.1 else 1); Y=y*f
        if x>-1.2 and abs(y)>.4:
            d=math.hypot(X-C[0],z-C[1])
            if ra-.022<d<ra+.022: X=C[0]+(X-C[0])*ra/d; z=max(.3,C[1]+(z-C[1])*ra/d)
            if d<ra+.07: Y+=math.copysign(.028*max(0,1-abs(d-ra)/.07),y)
        return X,Y,z
    def ok(i,j,P):
        if abs(path[i][1])<.4 or path[i][0]<-1.24: return True
        c=[(P[a][e][0]+P[a+1][e+1][0])/2 for a,e in((i,j),)][0],(P[i][j][2]+P[i+1][j+1][2])/2; return min(math.hypot(P[a][e][0]-C[0],P[a][e][2]-C[1]) for a in(i,i+1) for e in(j,j+1))>ra-.003
    grid(b,tub,range(L),zs,lambda i,j,P:'streif' if 13<=j<=14 else 'paint_c',True,True,ok)
    grid(b,lambda i,z:(path[i][0]+(.03 if path[i][0]<-1.1 else 0),path[i][1]*.955,z),range(L),lin(.3,.835,3),'interior')
    rail(b,[(path[i][0]*1.0,path[i][1]*.955,.838) for i in range(0,L,2)],.014)
    for sd in(-1,1):
        P=lambda a,y:(C[0]+ra*math.cos(a),sd*y,C[1]+ra*math.sin(a)); A=lin(-.2,math.pi+.2,20); grid(b,lambda a,y:P(a,y),A,(.63,.4),'black',sd>0); b.box(-1.27,sd*.4-.01,.3,-.7,sd*.4+.01,.56,'black')
        b.box(-1.3,sd*.5-.07,.1,-1.29,sd*.5+.07,.32,'gummi') # Schmutzfaenger
        # Einstieg: Schweller und Saeule
        b.prism([(sd*.52,.28),(sd*.63,.28),(sd*.645,.34),(sd*.63,.4),(sd*.52,.4)],-.31,.6,'paint_c',True); b.prism([(sd*.53,.4),(sd*.62,.4),(sd*.62,.408),(sd*.53,.408)],-.3,.58,'gummi')
    # Bug
    NL=.8; xs=[.42+NL*math.sin(a) for a in lin(0,math.pi/2,40)]; T=lin(0,math.pi/2,24)
    def cowl(x,t):
        s=min(1,(x-.42)/NL); w=.635*max(0,1-s**2.4)**.62; w=max(w,.01); zt=1.0-.2*s**1.4-.16*max(0,(s-.55)/.45)**2.2; z0=.36+.1*s**1.5; n=3.0+1.6*s; y=w*max(0,math.cos(t))**(2/n); z=z0+(zt-z0)*max(0,math.sin(t))**(2/n); return x,y,z
    for sd in(1,-1): grid(b,lambda x,t:(lambda p:(p[0],sd*p[1],p[2]))(cowl(x,t)),xs,T,lambda i,j,P:'paint_c',sd>0)
    def surf(y,z):
        best=.42
        for x in lin(.42,.42+NL,160):
            s_=min(1,(x-.42)/NL); w=max(1e-3,cowl(x,0)[1]); zb=cowl(x,0)[2]; zt=cowl(x,math.pi/2)[2]; n=3.0+1.6*s_
            if abs(y)<w and zb<z<zt and (abs(y)/w)**n+((z-zb)/(zt-zb))**n<1: best=x
        return best
    def yb(x,z):
        w=cowl(x,0)[1]; zb=cowl(x,0)[2]; zt=cowl(x,math.pi/2)[2]; n=3.0+1.6*min(1,(x-.42)/NL); q=(z-zb)/max(1e-6,zt-zb); return w*max(0,1-min(1,abs(q))**n)**(1/n) if 0<=q<1 else 0
    for sd in(-1,1): grid(b,lambda x,z:(x+.004*min(1,(x-.42)*4),sd*(yb(x,z)+.004),z),[x for x in xs if x<1.2195],(.6,.63),'streif',sd<0)
    grid(b,lambda x,y:(x,y*cowl(x,0)[1]*.97,cowl(x,0)[2]+.004),xs,(-1,0,1),'black',True)
    grid(b,lambda y,z:(.425,y,z),(-.6,.6),(.36,.96),'interior')
    # Scheinwerfer, Blinker, Kuehlergitter-Zierde, Emblem
    O=b.M
    def lampe(x,y,z,r,yaw,pit,mat='headlight'):
        b.M=O@Matrix.Translation((x,y,z))@Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(math.pi/2-pit,4,'Y'); b.lathe([(r*.8,-.07),(r*1.13,-.03),(r*1.16,.012),(r*1.08,.026),(r,.02)],'chrome',28); b.lathe([(r,.016),(r*.8,.034),(r*.4,.045),(0,.048)],mat,28); b.lathe([(r*.98,.0),(r*.3,-.03),(0,-.03)],'chrome',24); b.M=O
    for sd in(-1,1): lampe(surf(.27,.7)+.012,sd*.27,.7,.082,sd*.42,.1); lampe(surf(.47,.66)+.012,sd*.47,.66,.04,sd*.95,0,'indicator')
    x_=surf(0,.55); [b.cbox(x_+.006,0,.505+.018*k,.014,.24,.007,'black') for k in range(5)]; b.cbox(surf(0,.72)+.004,0,.72,.014,.13,.035,'chrome',ry=-.25)
    # Kotfluegel vorne, Gabel
    A=lin(.1,2.75,18); grid(b,lambda a,v:(1.02+(R+.045-.02*v*v)*math.cos(a),v*.085,R+(R+.045-.02*v*v)*math.sin(a)),A,lin(-1,1,6),'paint_c'); grid(b,lambda a,v:(1.02+(R+.038-.02*v*v)*math.cos(a),v*.083,R+(R+.038-.02*v*v)*math.sin(a)),A,lin(-1,1,6),'black',True)
    for sd in(-1,1): rail(b,[(1.02,sd*.1,R),(.93,sd*.1,.42),(.9,sd*.06,.52)],.018,'iron')
    # Stossbuegel vorn und hinten
    rail(b,[(1.0,-.36,.34),(1.2,-.3,.36),(1.31,-.15,.37),(1.33,0,.37),(1.31,.15,.37),(1.2,.3,.36),(1.0,.36,.34)],.016,'chrome'); 
    rail(b,[(-1.2,-.6,.36),(-1.36,-.52,.36),(-1.4,-.3,.36),(-1.4,.3,.36),(-1.36,.52,.36),(-1.2,.6,.36)],.018,'chrome')
    # Frontscheibe
    bx,tx,z0,z1=.71,.45,.99,1.6; sx=lambda z:bx+(tx-bx)*(z-z0)/(z1-z0); q=rrect(0,(z0+z1)/2,1.12,z1-z0,.1); fr=[(sx(z),y,z) for y,z in q]; rail(b,fr+[fr[0]],.02,'black',8); b.add(fr[::1],[tuple(range(len(fr)))],'frontglas'); O2=b.M
    an=math.atan2(tx-bx,z1-z0); b.quad((sx(1.485)+.012,-.47,1.485),(sx(1.485)+.012,.47,1.485),(sx(1.575)+.012,.47,1.575),(sx(1.575)+.012,-.47,1.575),'tt_front')
    rail(b,[(sx(1.02)+.02,.1,1.02),(sx(1.2)+.03,-.08,1.2),(sx(1.36)+.025,-.22,1.36)],.006,'black',5)
    grid(b,lambda x,y:(x,y,.985+.02*(1-abs(y/.6))-.05*max(0,(x-.7)/.12)),lin(.42,.75,6),lin(-.55,.55,8),'black')
    # Verdeck
    def dach(x,t):
        xc=-.94; e=5; s=max(0,(xc-x)/.4); k=max(0,1-s**e)**(1/e) if s<1 else 0; w=(.635-.05*max(0,(x+.1)/.55)**1.5)*k; low=.838 if x<-.72 else .838+(1.36-.838)*min(1,(x+.72)/.07)**.8; top=1.665+.03*math.cos((x+.3)*1.4); zt=low+(top-low)*k if s else top; n=4.2; y=w*max(0,math.cos(t))**(2/n); z=low+(zt-low)*max(0,math.sin(t))**(2/n); sag=.007*math.sin((x+.35)*TAU/.52)**2*math.sin(t); wr=.0035*math.sin(x*31+t*9)*math.cos(t*13+x*7); return x,y+wr,z-sag+wr
    X=lin(.44,-.62,34)+lin(-.63,-.74,8)+lin(-.76,-.94,8)[0:]+[-.94-.4*math.sin(a) for a in lin(.05,math.pi/2,26)]; T2=lin(0,math.pi/2,26)
    for sd in(1,-1):
        grid(b,lambda x,t:(lambda p:(p[0],sd*p[1],p[2]))(dach(x,t)),X,T2,lambda i,j,P:'canvas2' if (P[i][j][0]>.36 or -.66>P[i][j][0]>-.72 and 0) else 'canvas',sd<0); grid(b,lambda x,t:(lambda p:(p[0],sd*p[1]*.985,p[2]-.012))(dach(x,t)),X[:60],T2,'interior',sd>0)
        ed=[dach(x,0) for x in X[:44]]; rail(b,[(p[0],sd*p[1],p[2]) for p in ed],.011,'canvas2',6)
    for x in(.41,-.14,-.68): pts=[dach(x,t) for t in T2]; rail(b,[(p[0],p[1]*.97,p[2]-.03) for p in pts]+[(p[0],-p[1]*.97,p[2]-.03) for p in pts[::-1][1:]],.013,'iron',6)
    for sd in(-1,1): rail(b,[(-.66,sd*.6,1.38),(-.62,sd*.61,.9),(-.36,sd*.61,.84)],.016,'iron'); rail(b,[(.43,sd*.55,1.4),(.62,sd*.54,.98)],.017,'black'); [b.tube([(x_,sd*.6,1.36),(x_+.0,sd*.6,.41)],.012,'iron',6) for x_ in((.33,) if sd<0 else ())]
    # Heckfenster, Spruch, Leuchten, Klappe
    q=rrect(0,1.27,.72,.3,.07); b.add([(-1.347,y,z) for y,z in q][::-1],[tuple(range(len(q)))],'folie'); rail(b,[(-1.347,y,z) for y,z in q]+[(-1.347,q[0][0],q[0][1])],.009,'canvas2',5)
    b.quad((-1.349,.42,.88),(-1.349,-.42,.88),(-1.349,-.42,1.08),(-1.349,.42,1.08),'tt_heck')
    for sd in(-1,1): b.cbox(-1.335,sd*.51,.72,.03,.11,.17,'chrome'); b.cbox(-1.348,sd*.51,.75,.03,.09,.085,'taillight'); b.cbox(-1.348,sd*.51,.675,.03,.09,.05,'indicator')
    for k in range(9): b.cbox(-1.332,0,.42+.022*k,.016,.62-.0*k,.008,'black',ry=.5)
    b.cbox(-1.342,0,.73,.012,.34,.17,'plate'); b.cbox(-1.35,0,.785,.006,.33,.045,'plate_top')
    b.tube([(-1.1,.25,.27),(-1.25,.27,.25),(-1.42,.27,.25)],.022,'rost',9)
    # Innen: Sitze, Lenker, Trennstange
    def polster(x0,x1,y0,y1,z0,z1,m): 
        n=6; grid(b,lambda u,v:(x0+(x1-x0)*u,y0+(y1-y0)*v,z0+(z1-z0)*(1-(2*u-1)**6)**.4*(1-(2*v-1)**10)**.4),[.5-.5*math.cos(a) for a in lin(0,math.pi,14)],[.5-.5*math.cos(a) for a in lin(0,math.pi,18)],m)
    polster(-1.22,-.62,-.56,.56,.5,.66,'sitz'); b.box(-1.2,-.55,.31,-.64,.55,.54,'interior'); polster(.02,.36,-.3,.3,.56,.68,'sitz'); b.box(.04,-.27,.31,.34,.27,.58,'black')
    O=b.M; b.M=O@Matrix.Translation((-1.13,0,.66))@Matrix.Rotation(-math.pi/2+.18,4,'Y'); polster(0,.52,-.56,.56,-.02,.1,'sitz'); b.M=O
    O=b.M; b.M=O@Matrix.Translation((-.02,0,.72))@Matrix.Rotation(-math.pi/2+.1,4,'Y'); polster(0,.26,-.24,.24,-.02,.05,'sitz'); b.M=O
    rail(b,[(-.1,-.56,.41),(-.1,-.56,.98),(-.1,.56,.98),(-.1,.56,.41)],.016,'iron')
    rail(b,[(.57,-.27,.968),(.56,-.2,.985),(.55,-.08,.99),(.55,.08,.99),(.56,.2,.985),(.57,.27,.968)],.013,'chrome'); [rail(b,[(.57,sd*.26,.969),(.53,sd*.43,.955)],.019,'gummi') for sd in(-1,1)]; rail(b,[(.53,0,.98),(.72,0,.5)],.025,'black'); b.cbox(.56,0,1.03,.09,.2,.08,'black',ry=-.5); b.cbox(.51,0,1.04,.008,.15,.05,'tacho',ry=-.5)
    for sd in(-1,1):
        rail(b,[(.6,sd*.57,1.02),(.66,sd*.68,1.1),(.65,sd*.72,1.2)],.007,'chrome',6); b.M=O@Matrix.Translation((.65,sd*.73,1.27))@Matrix.Rotation(sd*.25,4,'Z')@Matrix.Diagonal((.35,1,1.25,1)); b.lathe([(0,-.07),(.045,-.06),(.068,-.03),(.072,0),(.068,.03),(.045,.06),(0,.07)],'black',18); b.M=O; b.cbox(.624,sd*.73,1.27,.006,.115,.13,'chrome',rz=sd*.25)
    # Schmuck wie in Aegypten: Fransen, Perlenkette, blaue Perle
    if deko:
        for sd in(-1,1):
            for k in range(44): x=.42-k*.0255; p=dach(x,0); b.add([(x-.012,sd*p[1],p[2]-.008),(x+.012,sd*p[1],p[2]-.008),(x+.004,sd*(p[1]+.004),p[2]-.07-.012*(k%2)),(x-.004,sd*(p[1]+.004),p[2]-.07-.012*(k%2))],[(0,1,2,3) if sd<0 else (3,2,1,0)],('cloth0','cloth3','cloth1')[k%3])
        for k in range(12): b.lathe([(0,-.008),(.008,0),(0,.008)],'cloth3' if k%2 else 'cloth0',8,(.5+.004*k,.03*math.sin(k),1.5-.016*k)) 
        b.lathe([(0,-.022),(.02,-.01),(.022,0),(.02,.01),(0,.022)],'perle',14,(.55,0,1.29))
        for sd in(-1,1): None
    return b
def labeluv(me):
    l=me.uv_layers['UVMap'].data
    for p in me.polygons:
        n=me.materials[p.material_index].name
        if n=='tt_heck': 
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l[i].uv=((.42-c.y)/.84,(c.z-.88)/.2)
        if n=='tt_front':
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l[i].uv=((c.y+.47)/.94,(c.z-1.485)/.09)
