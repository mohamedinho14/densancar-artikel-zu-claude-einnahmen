"""Mikrobus, wie er in Alexandria ueberall als Sammeltaxi faehrt: hoher Kasten, kurze Schnauze, Schiebetuer rechts. Eigene Form ohne Marke und Logo. x = vorne, z = oben, Meter.
Die ganze Aussenhaut ist eine einzige umlaufende Flaeche F.band(p,z); p laeuft vom Bug (0) ueber die linke Seite zum Heck (L)."""
import math,random,numpy as np,shapely
from shapely.geometry import Polygon,Point,box as SB
from shapely.ops import unary_union
from mathutils import Matrix,Vector
from mb import MB
from tuktuk import grid,lin,rail,rrect,TAU
from autos import haut,saum,rad,sitz,ss,ip,rund,teile
class Kasten:
    def __init__(f,W=.845,XF=2.36,XR=-2.34,H=1.97,seed=0,beulen=10,AF=1.53,AR=-1.04):
        f.W,f.XF,f.XR,f.H,f.AF,f.AR=W,XF,XR,H,AF,AR; A=lin(0,math.pi/2,400); nv,nh=3.6,7.; xv,xh=1.55,-1.9
        v=[(xv+(XF-xv)*math.cos(a)**(2/nv),W*math.sin(a)**(2/nv)) for a in A]; h=[(xh+(XR-xh)*math.cos(a)**(2/nh),W*math.sin(a)**(2/nh)) for a in A[::-1]]; m=[(x,W) for x in lin(xv,xh,200)[1:-1]]
        P=np.array(v+m+h); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; f.L=d[-1]; f.t=np.linspace(0,f.L,1600); f.X=np.interp(f.t,d,P[:,0]); f.Y=np.interp(f.t,d,P[:,1]); nx,ny=np.gradient(f.Y),-np.gradient(f.X); q=np.hypot(nx,ny); k=np.hanning(41); k/=k.sum(); gl=lambda a:np.convolve(np.pad(a,20,'edge'),k,'valid'); f.NX,f.NY=gl(nx/q),gl(ny/q); q=np.hypot(f.NX,f.NY); f.NX/=q; f.NY/=q; f.NX[0]=1; f.NY[0]=0; f.NX[-1]=-1; f.NY[-1]=0
        r=random.Random(seed); f.B=[(r.uniform(-2.1,2.),r.choice((-1,1)),r.uniform(.35,1.),r.uniform(.06,.16),r.uniform(.004,.015)) for _ in range(beulen)]
    def band(f,p,z,o=0.):
        sg=1
        if p<0: p=-p; sg=-1
        if p>f.L: p=2*f.L-p; sg=-sg
        x,y,nx,ny=(float(np.interp(p,f.t,a)) for a in(f.X,f.Y,f.NX,f.NY)); wv,wh=ss(x,1.1,2.25),ss(x,-1.9,-2.3); zd=f.H-.13; a=0.
        if z>zd: a=min(1,(z-zd)/.13)*math.pi/2; z=zd
        d=ip([(.17,-.05),(.26,-.012),(.45,0),(.95,0),(1.08,-.008),(1.5,-.045),(1.85,-.10)],z)*(1-wv-wh)+ip([(.17,-.10),(.25,-.02),(.38,0),(.55,-.004),(.6,-.03),(.9,-.055),(1.02,-.09)],z)*wv+ip([(.17,-.07),(.25,-.0),(.5,0),(.56,-.035),(1.1,-.04),(1.85,-.09)],z)*wh-(.12)*(1-math.cos(a)) # Woelbung je nach Seite
        x-=wv*max(0,z-1.02)*.80+wv*max(0,z-1.02)**2*.10; d-=.0*wv
        if .9<z<1.02: d+=.004*math.sin((z-.9)/.12*math.pi)*(1-wv-wh)
        for ax in(f.AF,f.AR): e=math.hypot(x-ax,z-.31); d+=.013*math.exp(-((e-.365)/.035)**2)*(1-wv-wh)
        for bx,bs,bz,br,bt in f.B:
            if bs==sg: e=((x-bx)**2+(z-bz)**2)/(br*br); d-=bt*math.exp(-e*2) if e<4 else 0
        return x+nx*(d+o),sg*(y+ny*(d+o)),z+.13*math.sin(a)
    def px(f,x): return float(np.interp(-x,-f.X,f.t))
def mikrobus(seed=2,streif=1,traeger=1):
    f=Kasten(seed=seed); b=MB(); O=b.M; r=random.Random(seed); L,PX,B=f.L,f.px,f.band; AF,AR=f.AF,f.AR; R=.315; RA=.365; g=.003; GE='lack_auto'; Z1=f.H; ZF,ZG=1.10,1.72
    mv=lambda P:shapely.affinity.scale(P,-1,1,origin=(0,0)); mh=lambda P:shapely.affinity.scale(P,-1,1,origin=(L,0))
    kr=lambda ax,q:Polygon([(PX(ax+q*math.cos(k/72*TAU)),R+q*math.sin(k/72*TAU)) for k in range(72)])
    kv,kh=kr(AF,RA),kr(AR,RA); X=lambda a,z0,c,z1:SB(PX(a),z0,PX(c),z1) # Kasten von x=a nach hinten bis x=c
    # Scheiben: vorn, Fahrertuer, Schiebetuer, zwei hintere, Heck
    ws=rund(Polygon([(-.80,ZF+.03),(.80,ZF+.03),(.735,ZG+.05),(-.735,ZG+.05)]),.06); t0,t1=PX(1.62),PX(.76)
    f1=rund(Polygon([(PX(1.47),ZF),(t1-.03,ZF),(t1-.03,ZG),(PX(1.13),ZG)]),.04); f2=rund(X(.70,ZF,-.42,ZG),.05); f3=rund(X(-.52,ZF,-1.28,ZG),.05); f4=rund(X(-1.38,ZF,-2.10,ZG),.06); hs=rund(SB(L-.60,ZF+.02,L+.60,ZG),.07)
    tuer=rund(Polygon([(PX(1.60),.42),(PX(1.60),1.02),(PX(1.10),ZG+.05),(t1,ZG+.05),(t1,.30),(PX(1.13),.30)]),.03).difference(kr(AF,RA+.05)); sch=rund(X(.735,.30,-.46,ZG+.06),.03); klap=rund(SB(L-.70,.60,L+.70,ZG+.09),.05)
    lamp=rund(Polygon([(.44,.66),(.44,.85),(.70,.87),(.80,.84),(.79,.67)]),.03); bl=rund(Polygon([(.82,.67),(.83,.84),(.93,.82),(.92,.68)]),.015); gr=rund(SB(-.41,.67,.41,.84),.025); hl=rund(SB(L-.835,.70,L-.735,1.06),.02)
    stz=SB(-PX(1.98),.20,PX(1.98),.535); sth=SB(PX(-2.05),.20,2*L-PX(-2.05),.535)
    alle=[ws,gr,klap,hs]+[q for P in(lamp,bl) for q in(P,mv(P))]+[hl,mh(hl),stz,sth]; links=[tuer,f2,f3,f4,kv,kh]; rechts=[tuer,sch,f3,f4,kv,kh]
    def blech(P,m,h=.05,o=0.,rand=.018,fe=None):
        for q in teile(P.buffer(-g,join_style=1)): haut(b,q,lambda p,z:B(p,z,o),m,h,1,None,rand,fein=fe,hf=.016)
    fe=[SB(-L,Z1-.14,2*L,Z1),SB(-L,.88,2*L,1.04)]
    # Haut in vier Stuecken, damit Vorder- und Heckkante sauber liegen
    pv,ph=PX(1.62),PX(-2.13); voll=SB(-pv,.24,pv,Z1); blech(voll.difference(unary_union(alle+[tuer.buffer(.001),mv(tuer.buffer(.001)),kv,mv(kv)])),GE,fe=fe)
    for sd,cut in((1,links),(-1,rechts)):
        S=SB(pv,.24,ph,Z1).difference(unary_union([c.buffer(.001) for c in cut]+[sth,hl])); D=tuer.difference(f1)
        k=(lambda P:P) if sd>0 else mv
        blech(k(S),GE,fe=[k(q) for q in(SB(pv,Z1-.14,ph,Z1),SB(pv,.88,ph,1.04))]); blech(k(D),GE,fe=[k(SB(pv,.88,ph,1.04))])
        if sd<0: blech(mv(sch.difference(f2)),GE,o=.007); rail(b,[B(-PX(x),1.045,.006) for x in lin(-.5,-2.0,20)],.008,'kunststoff',6); rail(b,[B(-PX(x),1.062,.003) for x in lin(-.5,-2.0,20)],.005,'black',6)
        for i,q in enumerate((f1,f2,f3,f4)):
            o=.007 if sd<0 and i==1 else 0; haut(b,k(q),lambda p,z:B(p,z,-.010+o),'autoglas',.07,1,None,0,0); saum(b,k(q),lambda p,z:B(p,z,-.002+o),.009,'dichtung',1)
            if i in(1,2): p=PX(.14 if i==1 else -.9); haut(b,k(SB(p-.012,ZF,p+.012,ZG)),lambda p,z:B(p,z,-.004+o),'dichtung',.05,1,None,0,0)
        # Zierstreifen: verblichene Folie, wie bei fast allen Sammeltaxis
        if streif:
            for z0,z1,m in((.80,.872,'mb_streif1'),(.745,.785,'mb_streif2'),(.705,.728,'mb_streif1')):
                P=SB(PX(1.95),z0,PX(-2.2),z1).difference(unary_union([tuer.exterior.buffer(.006),sch.exterior.buffer(.006)]+[SB(PX(x)-.09,.74,PX(x)+.09,.9) for x in(.88,-.33)]))
                for q in teile(P): haut(b,k(q),lambda p,z:B(p,z,.0045+(.007 if sd<0 and sch.contains(Point(abs(p),z)) else 0)),m,.03,1,None,0,0)
        for x in(.88,)+((-.33,) if sd<0 else ()): # Griffe
            p=PX(x); c=k(rund(SB(p-.062,.915,p+.062,.965),.018)); haut(b,c,lambda p,z:B(p,z,.0015 if x>0 else .009),'black',.03,1,None,0,0); haut(b,k(rund(SB(p-.058,.937,p+.058,.961),.010)),lambda p,z:B(p,z,.017),'kunststoff',.03,1,None,.014,.003)
        for ax in(AF,AR):
            A=lin(-.2,math.pi+.2,30); grid(b,lambda t,y:(ax+(RA+.004)*math.cos(t),sd*y,R+(RA+.004)*math.sin(t)),A,(f.W-.03,.6,.42),'black',sd>0); b.add([(ax+RA*math.cos(t),sd*.42,R+RA*math.sin(t)) for t in A],[tuple(range(len(A)))],'black'); rad(b,ax,sd*.735,sd,R,.092,'felge_hell',.60,10)
        b.box(AR-RA-.012,sd*.70-.11,.12,AR-RA,sd*.70+.11,.40,'gummi')
        # Spiegel auf langem Arm
        p=B(sd*PX(1.52),1.12); rail(b,[(p[0],p[1],1.10),(p[0]+.04,p[1]+sd*.12,1.14),(p[0]+.03,p[1]+sd*.13,1.36)],.010,'kunststoff',7); b.M=O@Matrix.Translation((p[0]+.02,p[1]+sd*.13,1.30))@Matrix.Rotation(sd*.10,4,'Z'); q=rrect(0,0,.15,.24,.035,8); n=len(q)
        grid(b,lambda i,t:(.055*math.sin(t*math.pi/2),q[i%n][0]*math.cos(t*1.2),q[i%n][1]*math.cos(t*1.2)),range(n+1),lin(0,1,8),'kunststoff',False); b.add([(.055,y*math.cos(1.2),z*math.cos(1.2)) for y,z in q],[tuple(range(n))],'kunststoff'); b.add([(.002,y*.92,z*.94) for y,z in q],[tuple(range(n))[::-1]],'spiegel'); b.M=O
    # Dach
    n=161; ps=[2*L*i/(n-1) for i in range(n)]; rand=[B(p,Z1) for p in ps]; mx=(max(q[0] for q in rand)+min(q[0] for q in rand))/2
    grid(b,lambda i,t:(mx+(rand[i][0]-mx)*t,rand[i][1]*t,Z1+.045*(1-t**2.2)+(.004 if int(t*9)%2 and .1<t<.9 else 0)),range(n),lin(1,0,19),GE)
    for y in(-.45,-.15,.15,.45): rail(b,[(x,y,Z1+.045*(1-(abs(y)/.8)**2)+.004) for x in lin(.9,-1.9,16)],.011,GE,6) # Sicken
    # Bug: Scheibe, Wischer, Leuchten, Kuehlergitter, Stossstange
    haut(b,ws,lambda p,z:B(p,z,-.008),'windschutz',.05,1,None,0,0); saum(b,ws,lambda p,z:B(p,z,-.001),.012,'dichtung',1,.03); blech(rund(SB(-.80,ZG+.065,.80,ZG+.105),.01),'mb_streif1',o=.0015,rand=0)
    for s in(-.28,.42): a=Vector(B(s,ZF+.02,.012)); e=Vector(B(s-.33,ZF+.22,.012)); rail(b,[tuple(a),tuple(a.lerp(e,.5)+Vector((.02,0,.01))),tuple(e)],.0055,'kunststoff',6); rail(b,[B(s-.33+q*.30,ZF+.22+q*.18,.004) for q in lin(-1,1,9)],.006,'gummi',6)
    for sd in(1,-1):
        P=lamp if sd>0 else mv(lamp); Q=bl if sd>0 else mv(bl); haut(b,P.buffer(-.002),lambda p,z:B(p,z,-.003),'klarglas',.03,1,None,0,0); haut(b,P.buffer(.004),lambda p,z:B(p,z,-.075),'lampengrund',.03,1,None,0,0); saum(b,P,lambda p,z:B(p,z,-.002),.006,'chrome',1); haut(b,Q,lambda p,z:B(p,z,-.002),'blinkglas',.03,1,None,.01,.001)
        co=list(shapely.segmentize(P,.03).exterior.coords); c0=[B(p,z,-.004) for p,z in co]; c1=[B(p,z,-.075) for p,z in co]; m=len(co); b.add(c0+c1,[(i,(i+1)%m,m+(i+1)%m,m+i) for i in range(m)],'kunststoff',False)
        c=B(sd*.60,.76,-.052); b.M=O@Matrix.Translation(c)@Matrix.Rotation(math.pi/2,4,'Y'); b.lathe([(.072,.022),(.062,-.008),(.04,-.026),(.014,-.034),(0,-.034)],'reflektor',28); b.lathe([(0,-.03),(.013,-.026),(.013,0),(0,.008)],'birne',12); b.M=O
    haut(b,gr.buffer(.003),lambda p,z:B(p,z,-.035),'black',.05,1,None,0,0); saum(b,gr,lambda p,z:B(p,z,0),.008,'chrome',1)
    for z in(.698,.727,.756,.785,.814): rail(b,[B(p,z,-.008) for p in lin(-.395,.395,14)],.0062,'kunststoff',6)
    ein=rund(SB(-.50,.27,.50,.37),.02); neb=[rund(SB(s*.68-.07,.28,s*.68+.07,.36),.02) for s in(-1,1)]
    blech(stz.difference(unary_union([ein]+neb+[kv,mv(kv)])),'mb_stoss',o=.018,rand=.05); blech(sth,'mb_stoss',o=.022,rand=.05); haut(b,ein,lambda p,z:B(p,z,-.03),'black',.05,1,None,0,0); [rail(b,[B(p,z,-.005) for p in lin(-.48,.48,16)],.005,'kunststoff',6) for z in(.295,.32,.345)]
    for P in neb: haut(b,P,lambda p,z:B(p,z,-.002),'streuglas',.03,1,None,0,0); haut(b,P,lambda p,z:B(p,z,-.03),'reflektor',.03,1,None,0,0)
    # Heck
    blech(SB(ph,.24,2*L-ph,Z1).difference(unary_union([klap.buffer(.001),hl,mh(hl),sth])),GE,fe=[SB(ph,Z1-.14,2*L-ph,Z1)])
    blech(klap.difference(hs),GE); haut(b,hs,lambda p,z:B(p,z,-.010),'autoglas',.07,1,None,0,0); saum(b,hs,lambda p,z:B(p,z,-.002),.010,'dichtung',1)
    for P in(hl,mh(hl)):
        for a,c,m in((.70,.80,'rueckfahr'),(.804,.90,'blinkglas'),(.904,1.06,'ruecklicht')): haut(b,P.buffer(-.002).intersection(SB(0,a,2*L,c)),lambda p,z:B(p,z,.004),m,.03,1,None,.012,.002)
        haut(b,P.buffer(.003),lambda p,z:B(p,z,-.02),'reflektor',.04,1,None,0,0)
    x=B(L,.80)[0]; b.cbox(x-.008,0,.79,.01,.31,.158,'plate',ry=-.02); b.quad((x-.0138,.15,.716),(x-.0138,-.15,.716),(x-.0142,-.15,.864),(x-.0142,.15,.864),'tt_schild'); haut(b,rund(SB(L-.28,.90,L+.28,.94),.015),lambda p,z:B(p,z,.014),'kunststoff',.04,1,None,.02,.004)
    x=B(0,.46,.018)[0]; b.cbox(x+.006,0,.455,.008,.31,.158,'plate'); b.quad((x+.0115,-.15,.381),(x+.0115,.15,.381),(x+.0115,.15,.529),(x+.0115,-.15,.529),'tt_schild')
    if streif: # Spruch auf der Heckscheibe
        grid(b,lambda z,p:B(p,z,-.004),(ZG-.13,ZG-.08,ZG-.03),lin(L+.36,L-.36,14),'lb_spruch',True)
    # Boden, Innenraum: Fahrersitz und drei Baenke
    b.box(-2.2,-.5,.2,AR-RA,.5,.45,'black'); b.box(AR+RA,-.78,.2,AF-RA,.78,.27,'black'); b.box(AR-RA,-.42,.25,2.1,.42,.5,'black'); b.box(-2.2,-.74,.45,1.9,.74,.48,'teppich')
    sitz(b,1.12,.40,.5,'sitz_auto'); sitz(b,1.12,-.36,.62,'sitz_auto')
    for x in(.15,-.70,-1.55): b.M=O@Matrix.Translation((0,0,.12)); sitz(b,x,.08 if x>-1. else 0,1.25,'sitz_auto',False); b.M=O
    grid(b,lambda t,y:(1.62+.36*t,y,1.02+.05*math.sin(math.pi*min(1,t*1.1))),lin(0,1,8),lin(-.74,.74,24),'teppich'); b.box(1.60,-.74,.6,1.63,.74,1.02,'kunststoff')
    b.M=O@Matrix.Translation((1.50,.40,1.0))@Matrix.Rotation(-.75,4,'Y'); rail(b,[(.19*math.cos(a),.19*math.sin(a),0) for a in lin(0,TAU,30)],.014,'kunststoff',8); [rail(b,[(0,0,-.03),(.18*math.cos(a),.18*math.sin(a),0)],.013,'kunststoff',6) for a in(math.pi/2,-math.pi/2,math.pi)]; b.tube([(0,0,-.03),(0,0,-.3)],.03,'black',8); b.M=O
    grid(b,lambda x,y:(x,y,Z1-.05),lin(1.2,-2.2,6),lin(-.7,.7,6),'himmel'); b.tube([(-1.9,-.42,.2),(-2.36,-.44,.19)],.022,'rost',10)
    if traeger: # Dachgepaecktraeger
        for x in(.75,-.2,-1.15,-1.95): rail(b,[(x,-.74,Z1-.02),(x,-.72,Z1+.11),(x,.72,Z1+.11),(x,.74,Z1-.02)],.012,'eisen_tt',8)
        for y in(-.6,-.36,-.12,.12,.36,.6): rail(b,[(.85,y,Z1+.125),(-2.02,y,Z1+.125)],.009,'eisen_tt',7)
        rail(b,[(.85,-.72,Z1+.20),(.85,.72,Z1+.20),(-2.02,.72,Z1+.20),(-2.02,-.72,Z1+.20),(.85,-.72,Z1+.20)],.011,'eisen_tt',8); [rail(b,[(x,y,Z1+.11),(x,y,Z1+.20)],.009,'eisen_tt',6) for x in(.75,-.2,-1.15,-1.95) for y in(-.72,.72)]
    return b
def materialien():
    import tuktuk2
    tuktuk2.lack('mb_streif1','#27508c',.9,.4,1.); tuktuk2.lack('mb_streif2','#b8322a',.9,.4,1.); tuktuk2.lack('mb_stoss','#4a4d50',1.2,.55,1.)
