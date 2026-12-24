"""Runde Alltagslimousine: Front, Seiten und Heck sind eine einzige gebogene Flaeche, in die alle Bleche, Leuchten und Spalten geschnitten werden.
Ohne Marke und Logo, Grill ist eigener Entwurf. Formvorlage: gemeinfreie Fotos von OSX und Bull-Doser (Wikimedia Commons), Kompaktlimousine der 90er wie in Aegypten ueblich."""
import math,random,numpy as np,shapely
from shapely.geometry import Polygon,Point,LineString,box as SB
from shapely.ops import unary_union
from mathutils import Matrix,Vector,noise
from mb import MB
from tuktuk import grid,lin,rail,rrect,TAU
from autos import haut,saum,rad,polster,sitz,ss,ip,rund,teile
class Form:
    """Grundriss, Hoehenprofile und Dachlinie einer runden Limousine"""
    def __init__(f,W=.835,XF=2.13,XR=-2.10,xv=1.0,xh=-1.05,nv=2.75,nh=3.1,zb=None,AF=1.29,AR=-1.23,schiene=None,seed=0,beulen=9):
        f.W,f.XF,f.XR,f.AF,f.AR=W,XF,XR,AF,AR; f.zb=zb or [(-2.1,.94),(-1.9,.965),(-1.5,.97),(-1.,.95),(0,.915),(.9,.885),(1.29,.85),(1.6,.80),(1.9,.735),(2.13,.665)]
        A=lin(0,math.pi/2,400); v=[(xv+(XF-xv)*math.cos(a)**(2/nv),W*math.sin(a)**(2/nv)) for a in A]; h=[(xh+(XR-xh)*math.cos(a)**(2/nh),W*math.sin(a)**(2/nh)) for a in A[::-1]]; m=[(x,W+.012*math.sin(math.pi*(xv-x)/(xv-xh))) for x in lin(xv,xh,200)[1:-1]]
        P=np.array(v+m+h); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; f.L=d[-1]; f.t=np.linspace(0,f.L,1600); f.X=np.interp(f.t,d,P[:,0]); f.Y=np.interp(f.t,d,P[:,1]); nx,ny=np.gradient(f.Y),-np.gradient(f.X); q=np.hypot(nx,ny); k=np.hanning(41); k/=k.sum(); gl=lambda a:np.convolve(np.pad(a,20,'edge'),k,'valid'); f.NX,f.NY=gl(nx/q),gl(ny/q); q=np.hypot(f.NX,f.NY); f.NX/=q; f.NY/=q; f.NX[0]=1; f.NY[0]=0; f.NX[-1]=-1; f.NY[-1]=0
        f.PS=[(.17,-.075),(.24,-.04),(.35,-.012),(.5,0),(.65,-.006),(.8,-.022)]; f.PF=[(.17,-.12),(.22,-.05),(.3,-.012),(.4,0),(.5,-.004),(.548,-.022),(.56,-.05),(.65,-.075),(.8,-.12)]; f.PH=[(.17,-.10),(.24,-.03),(.36,0),(.5,.0),(.56,-.022),(.575,-.05),(.65,-.055),(.8,-.07)]
        r=random.Random(seed); f.B=[(r.uniform(-1.9,1.9),r.choice((-1,1)),r.uniform(.33,.8),r.uniform(.05,.13),r.uniform(.004,.014)) for _ in range(beulen)]
        T=np.array([f.band(p,1.) for p in f.t[::4]]); f.TX,f.TY,f.TZ=T.T
        S=np.array(schiene or [(1.03,.915,.715),(.80,1.05,.685),(.33,1.315,.61),(.0,1.385,.585),(-.45,1.395,.575),(-.85,1.345,.575),(-1.17,1.215,.60),(-1.60,.985,.665)])
        for _ in range(4): S=np.vstack([S[:1],np.stack([S[:-1]*.75+S[1:]*.25,S[:-1]*.25+S[1:]*.75],1).reshape(-1,3),S[-1:]])
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S[:,:2],axis=0),axis=1))]; f.Q=d[-1]; f.sq=d; f.S=S
    def band(f,p,s,o=0.):
        sg=1
        if p<0: p=-p; sg=-1
        if p>f.L: p=2*f.L-p; sg=-sg
        x,y,nx,ny=(float(np.interp(p,f.t,a)) for a in(f.X,f.Y,f.NX,f.NY)); wv,wh=ss(x,1.40,1.98),ss(x,-1.45,-1.95); zb=ip(f.zb,x); u=min(1,max(0,(s-.8)/.2)); a=u*math.pi/2; q=min(s,.8)
        d=ip(f.PS,q)*(1-wv-wh)+ip(f.PF,q)*wv+ip(f.PH,q)*wh-(.085-.02*wv-.02*wh)*(1-math.cos(a)); z8=.55+(q-.55)/.45*(zb-.55) if q>.55 else q
        z=z8+(zb-z8)*math.sin(a)*1. if u else z8
        if s<.78:
            for ax in(f.AF,f.AR): e=math.hypot(x-ax,z-.288); d+=.014*math.exp(-((e-.335)/.035)**2)
        d+=.005*math.exp(-((s-.70)/.02)**2)*(1-wv-wh)
        for bx,bs,bz,br,bt in f.B:
            if bs==sg: e=((x-bx)**2+(z-bz)**2)/(br*br); d-=bt*math.exp(-e*2) if e<4 else 0
        return x+nx*(d+o),sg*(y+ny*(d+o)),z
    def px(f,x): return float(np.interp(-x,-f.X,f.t))
    def oben(f,x,y):
        n=len(f.TX); i=np.argsort(f.TX); yo=max(1e-3,float(np.interp(x,f.TX[i],f.TY[i]))); z=float(np.interp(x,f.TX[i],f.TZ[i])); t=min(1.,abs(y)/yo); xn=f.TX.max(); xh=f.TX.min(); cr=.072*ss(x,xn,xn-.75)**.8 if x>.5 else .028*ss(x,xh,xh+.3); z+=cr*(1-t**2.3)
        if x>.9: z+=.006*math.exp(-((abs(y)-.40-.1*(xn-x))/.05)**2)*ss(x,xn-.1,xn-.4)
        for bx,bs,bz,br,bt in f.B[:4]: z-=bt*.7*math.exp(-2*((x-bx)**2+(y-bs*.35)**2)/(br*br*2))
        return x,y,z
    def schiene(f,q): return tuple(float(np.interp(q,f.sq,f.S[:,k])) for k in range(3))
    def kuppel(f,q,t,o=0.):
        x,z,y=f.schiene(q); qw,qr=f.qx(.33),f.qx(-.92); w=math.radians(12+68*ss(q,0,qw)+20*ss(q,qw,qr)+66*ss(q,qr,f.Q)); bu=.15-.09*ss(q,0,qw)+.055*ss(q,qr,f.Q); g=(1-abs(t)**2.5)*bu+o; return x+math.cos(w)*g,y*t,z+math.sin(w)*g
    def qx(f,x): return float(np.interp(-x,-f.S[:,0],f.sq))
    def auf(f,x,z,o=0.):
        i=np.argsort(f.TX); yb=float(np.interp(x,f.TX[i],f.TY[i]))-.012; zb=float(np.interp(x,f.TX[i],f.TZ[i])); rz=float(np.interp(-x,-f.S[:,0],f.S[:,1])); ry=float(np.interp(-x,-f.S[:,0],f.S[:,2])); v=max(0,min(1,(z-zb)/max(.02,rz-zb))); return x,yb+(ry-yb)*v+.036*math.sin(math.pi*v)*min(1,(rz-zb)/.35)+o,z
def rund_limousine(taxi=0,seed=1,deko=1,kappen=(1,1,1,0)):
    f=Form(seed=seed); b=MB(); O=b.M; r=random.Random(seed); L=f.L; PX=f.px; AF,AR=f.AF,f.AR; R=.288; RA=.335; g=.0028
    GE,SW,FL=('lack_gelb','lack_schwarz','lack_schwarz') if taxi else ('lack_auto','lack_auto','lack_flick')
    def kreis(ax,q): # Radausschnitt in Blechkoordinaten
        o=[]
        for k in range(72):
            a=k/72*TAU; x=ax+q*math.cos(a); z=R+q*math.sin(a); s=z if z<.55 else .55+(z-.55)/(ip(f.zb,x)-.55)*.45; o.append((PX(x),s))
        return Polygon(o)
    kv,kh=kreis(AF,RA),kreis(AR,RA); mv=lambda P:shapely.affinity.scale(P,-1,1,origin=(0,0)); mh=lambda P:shapely.affinity.scale(P,-1,1,origin=(L,0))
    TV,TM,TH=PX(.70),PX(-.17),PX(-1.03); pav,pah=PX(AF+.25),PX(AR-.25); SCH=.262
    # Oeffnungen
    lamp=rund(Polygon([(.33,.61),(.345,.76),(.44,.90),(.62,.965),(.80,.95),(.86,.85),(.80,.70),(.66,.61)]),.045); gr=rund(Polygon([(-.29,.60),(.29,.60),(.255,.80),(-.255,.80)]),.055)
    hl=rund(Polygon([(L-.47,.66),(L-.45,.88),(L-.56,.93),(L-.80,.90),(L-.88,.80),(L-.80,.68),(L-.62,.63)]),.04)
    ein=rund(SB(-.46,.235,.46,.325),.03); neb=[rund(SB(s*.62-.075,.25,s*.62+.075,.315),.03) for s in(-1,1)]
    dv=Polygon([(TV-.01,.27),(TV+.01,.6),(TV-.005,.998),(TM,.998),(TM,.27)]); dv=rund(dv,.02) ; dh=rund(SB(TM,.27,TH,.998).difference(kreis(AR,RA+.045)),.02)
    fro=SB(-TV,.2,TV,.996).difference(unary_union([SB(-pav,0,pav,.552),SB(TV-.4,0,TV+1,.266).intersection(SB(0,0,9,.266)),mv(SB(TV-.4,0,TV+1,.266)),kv,mv(kv),dv.buffer(.0005),mv(dv.buffer(.0005)),lamp,mv(lamp),gr]))
    stv=SB(-PX(AF),.175,PX(AF),.549).difference(unary_union([kv,mv(kv),ein]+neb)); stv=max(teile(stv),key=lambda q:q.area)
    hin=SB(TM+.02,.2,2*L-TM-.02,.996).difference(unary_union([SB(pah,0,2*L-pah,.569),SB(0,0,TH+.6,.266).intersection(SB(0,0,PX(AR),1)),mh(SB(0,0,PX(AR),.266)),kh,mh(kh),dh.buffer(.0005),mh(dh.buffer(.0005)),hl,mh(hl)]))
    klap=rund(Polygon([(L-.475,.62),(L-.44,.89),(L-.43,1.2),(L+.43,1.2),(L+.44,.89),(L+.475,.62)]),.02).intersection(SB(0,0,2*L,.996)); hin=hin.difference(klap); hin=unary_union([q for q in teile(hin) if q.area>.01])
    sth=SB(PX(AR),.175,2*L-PX(AR),.566).difference(unary_union([kh,mh(kh)])); sth=max(teile(sth),key=lambda q:q.area)
    fein=[SB(-TV,.8,2*L,1)]; B=f.band; A3=None
    def blech(P,m,fn=B,h=.032,sd=1,rand=.02,fe=None):
        for q in teile(P.buffer(-g,join_style=1)): haut(b,q,fn,m,h,sd,None,rand,fein=fe,hf=.012)
    vf=[SB(-1.1,.79,1.1,1),SB(-.95,.535,.95,.575)]; hf_=[SB(L-1.1,.79,L+1.1,1)]
    blech(fro,GE,fe=vf); blech(stv,SW,fe=[SB(-1.1,.49,1.1,.55),SB(-1.1,.17,1.1,.25)]); blech(hin,GE,fe=hf_); blech(klap,GE,fe=[SB(L-.5,.79,L+.5,1)]); blech(sth,SW,fe=[SB(L-1.1,.5,L+1.1,.57),SB(L-1.1,.17,L+1.1,.25)])
    for sd in(1,-1):
        sp=lambda p,s,sd=sd:(lambda q:(q[0],q[1],q[2]))(B(p,s)) if sd>0 else (lambda q:(q[0],-q[1],q[2]))(B(-p,s))
        for P,m in((dv,SW if sd>0 or taxi else FL),(dh,SW)): blech(P,m,sp,sd=sd,fe=[SB(TV-.05,.8,TH+.05,1)])
        blech(SB(PX(AF-RA-.0),.18,PX(AR+RA+.0),.263),SW,sp,sd=sd)
        for a0,a1 in((TV+.015,TM-.012),(TM+.012,TH-.06)): haut(b,rund(SB(a0,.485,a1,.532),.012),lambda p,s,sp=sp,sd=sd:(lambda q:(q[0],q[1]+.007,q[2]))(sp(p,s)),'kunststoff',.03,sd,(0,1,0),.012,.003)
        for a in(AF,AR):
            A=lin(-.25,math.pi+.25,30); grid(b,lambda t,y:(a+(RA+.006)*math.cos(t),sd*y,R+(RA+.006)*math.sin(t)),A,(f.W-.03,.6,.42),'black',sd>0); b.add([(a+RA*math.cos(t),sd*.42,R+RA*math.sin(t)) for t in A],[tuple(range(len(A)))],'black')
        b.box(AR-RA-.0,sd*.70-.1,.13,AR-RA+.01,sd*.70+.1,.40,'gummi')
        k0=kappen[(0 if sd>0 else 1)]; k1=kappen[2 if sd>0 else 3]
        for ax,kk in((AF,k0),(AR,k1)): kappe(b,ax,sd*.735,sd,R) if kk else rad(b,ax,sd*.735,sd,R,.084,'eisen_tt')
        # Tuergriffe: Mulde und Buegel
        for x in(-.05,-.93):
            p,s=PX(x),.80; q=rund(SB(p-.062,s-.035,p+.062,s+.035),.03); haut(b,q,lambda u,v,sp=sp:(lambda c:(c[0],c[1]+.0015,c[2]))(sp(u,v)),'black',.03,sd,(0,1,0),0,0); haut(b,rund(SB(p-.058,s-.004,p+.058,s+.028),.014),lambda u,v,sp=sp:(lambda c:(c[0],c[1]+.012,c[2]))(sp(u,v)),'kunststoff',.03,sd,(0,1,0),.012,.004)
        p=PX(1.52); haut(b,Point(p,.77).buffer(.024).intersection(SB(p-.03,.75,p+.03,.79)),lambda u,v,sp=sp:(lambda c:(c[0],c[1]+.006,c[2]))(sp(u,v)),'blinkglas',.03,sd,(0,1,0),.008,.002)
    # Boden
    b.box(-1.80,-.52,.2,AR-RA,.52,.5,'black'); b.box(AR+RA,-.76,.17,AF-RA,.76,.24,'black'); b.box(AF+RA*.8,-.44,.2,1.80,.44,.5,'black'); b.box(AF-RA-.02,-.42,.22,AF+RA,.42,.6,'black'); b.box(-1.8,-.42,.22,AR+RA,.42,.5,'black')
    # Haube, Kofferdeckel, Rand
    T=[(x,y) for x,y in zip(f.TX,f.TY)]; ganz=Polygon(T+[(x,-y) for x,y in T[::-1]]).buffer(0); hb=ganz.buffer(-.004).intersection(SB(.98,-1,3,1)); kb=ganz.buffer(-.004).intersection(SB(-3,-1,-1.50,1)); fu=unary_union([LineString([(.98,s*.72),(1.35,s*.70),(1.62,s*.62),(1.80,s*.50),(1.93,s*.40)]) for s in(-1,1)])
    haut(b,rund(hb,.02),f.oben,GE,.034,1,(0,0,1),.015); haut(b,rund(kb,.02),f.oben,GE,.034,1,(0,0,1),.015)
    haut(b,ganz.buffer(-.002).intersection(SB(-1.505,.45,.985,1)),f.oben,SW,.03,1,(0,0,1),0,0); haut(b,ganz.buffer(-.002).intersection(SB(-1.505,.45,.985,1)),f.oben,SW,.03,-1,(0,0,1),0,0)
    grid(b,lambda x,y:(x,y,f.oben(.98,y)[2]-.012),(.85,1.0),lin(-.72,.72,30),'kunststoff')
    # Seitenscheiben
    xs=lin(-1.59,1.02,90); gz=lambda x:float(np.interp(-x,-f.S[:,0],f.S[:,1])); tz=lambda x:f.oben(x,.9)[2]
    seit=Polygon([(x,tz(x)-.002) for x in xs]+[(x,gz(x)) for x in xs[::-1]]).buffer(0); seit=max(teile(seit),key=lambda q:q.area); xm=-.17
    dlo=Polygon([(x,tz(x)+.028) for x in xs]+[(x,gz(x)) for x in xs[::-1]]).buffer(0).intersection(seit.buffer(-.036)).intersection(Polygon([(2,0),(2,2),(-1.02,2),(-1.24,0)])); dlo=max(teile(dlo),key=lambda q:q.area)
    f1=rund(dlo.intersection(SB(xm+.03,0,.73,2)),.02); f2=rund(dlo.intersection(SB(-3,0,xm-.035,2)),.03); drei=rund(dlo.intersection(SB(.742,0,2,2)),.008); tuer=dlo.buffer(.026).intersection(SB(-3,0,2,2)).union(SB(-1.0,.88,.7,1.0)).intersection(seit)
    for sd in(1,-1):
        haut(b,seit.difference(tuer),f.auf,SW,.03,sd,(0,1,0),.012); haut(b,tuer.buffer(-g).difference(unary_union([f1,f2,drei,SB(xm-.0025,0,xm+.0025,2)])),f.auf,SW,.03,sd,(0,1,0),.018)
        haut(b,SB(xm-.032,.945,xm+.027,gz(xm)-.03),lambda x,z:f.auf(x,z,.0025),'kunststoff',.03,sd,(0,1,0),0,0); haut(b,drei,lambda x,z:f.auf(x,z,-.004),'kunststoff',.03,sd,(0,1,0),0,0)
        for q in(f1,f2): haut(b,q,lambda x,z:f.auf(x,z,-.012),'autoglas',.05,sd,(0,1,0),0,0); saum(b,q,lambda x,z:f.auf(x,z,-.004),.006,'dichtung',sd)
        rail(b,[(lambda p:(p[0],sd*p[1],p[2]))(f.auf(x,tz(x)+.018,.003)) for x in lin(-1.15,.74,30)],.0055,'dichtung',6)
        # Spiegel
        p=f.auf(.76,.985); b.M=O@Matrix.Translation((.76,sd*(p[1]+.095),.99))@Matrix.Rotation(sd*.12,4,'Z'); q=rrect(0,0,.175,.115,.045,8); grid(b,lambda i,t:(.07*math.sin(t*math.pi/2),q[i%len(q)][0]*math.cos(t*1.25),q[i%len(q)][1]*math.cos(t*1.25)),range(len(q)+1),lin(0,1,10),'kunststoff',False); b.add([(.07*math.sin(math.pi/2),y*math.cos(1.25),z*math.cos(1.25)) for y,z in q],[tuple(range(len(q)))],'kunststoff'); b.add([(.004,y*.9,z*.86) for y,z in q],[tuple(range(len(q)))[::-1]],'spiegel'); rail(b,[(0,y,z) for y,z in q]+[(0,q[0][0],q[0][1])],.0045,'kunststoff',6); b.M=O; rail(b,[(.77,sd*p[1],.965),(.785,sd*(p[1]+.06),.955)],.016,'kunststoff',8)
    # Kuppel: Windschutzscheibe, Dach, Heckscheibe in einer Flaeche
    qw,qr,Q=f.qx(.33),f.qx(-.90),f.Q; W1=rund(Polygon([(.028,-.955),(.028,.955),(qw-.035,.925),(qw-.035,-.925)]),.05); W2=rund(Polygon([(qr+.035,-.90),(qr+.035,.90),(Q-.045,.93),(Q-.045,-.93)]),.09); K=lambda q,t,o=0:f.kuppel(q,t,o)
    # t auf Meter strecken, damit das Gitter gleichmaessig ist
    st=.62; KK=lambda q,v,o=0:f.kuppel(q,v/st,o); sk=lambda P:shapely.affinity.scale(P,1,st,origin=(0,0)); W1,W2=sk(W1),sk(W2); kup=SB(0,-st,Q,st)
    haut(b,kup.difference(unary_union([W1,W2])),KK,SW,.034,1,(0,0,1),.012,.001)
    for P,m in((W1,'windschutz'),(W2,'autoglas')): haut(b,P,lambda q,v:KK(q,v,-.007),m,.045,1,(0,0,1),0,0); saum(b,P,lambda q,v:KK(q,v,-.001),.0085,'dichtung',1,.03)
    grid(b,lambda q,v:KK(q,v,-.035),lin(qw,qr,12),lin(-st*.93,st*.93,12),'himmel')
    for sd in(1,-1): rail(b,[(lambda p:(p[0],sd*(p[1]+.001),p[2]+.002))((lambda s_:(s_[0],s_[2],s_[1]))(f.schiene(q))) for q in lin(.02,Q-.05,60)],.0045,SW,6)
    for v0 in(.05,.50): # Wischer
        a=Vector(KK(.012,v0*st/.62)); e=Vector(KK(.27,v0-.36)); n=Vector((.012,0,.016)); rail(b,[tuple(a),tuple(a+n*1.3),tuple(a.lerp(e,.55)+n*.9)],.0055,'kunststoff',6); rail(b,[tuple(Vector(KK(.27-.24*t,v0-.36+.42*t))+n*.35) for t in lin(-.12,.85,10)],.0055,'gummi',6); b.lathe([(.014,-.012),(.014,.014),(0,.02)],'kunststoff',10,tuple(a))
    # Leuchten vorn
    for sd in(1,-1):
        P=lamp if sd>0 else mv(lamp); haut(b,P.buffer(-.002),lambda p,s:B(p,s,-.003),'klarglas',.03,1,None,0,0); haut(b,P.buffer(.004),lambda p,s:B(p,s,-.085),'lampengrund',.03,1,None,0,0); saum(b,P,lambda p,s:B(p,s,-.004),.0045,'dichtung',1)
        for q_ in (P,): c0=[B(p,s,-.004) for p,s in shapely.segmentize(q_,.03).exterior.coords]; c1=[B(p,s,-.085) for p,s in shapely.segmentize(q_,.03).exterior.coords]; n=len(c0); b.add(c0+c1,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'kunststoff',False)
        for p,s,q,m in((.475,.76,.050,'birne'),(.625,.80,.047,'birne'),(.755,.845,.030,'blinkglas')): c=B(sd*p,s,-.062); b.M=O@Matrix.Translation(c)@Matrix.Rotation(math.pi/2,4,'Y'); b.lathe([(q,.018),(q*.86,-.008),(q*.55,-.026),(q*.2,-.034),(0,-.034)],'reflektor',28); b.lathe([(q*1.08,.016),(q*1.08,.022),(q,.022),(q,.016)],'kunststoff',28); b.lathe([(0,-.03),(.012,-.026),(.012,.0),(0,.008)],m,12); b.M=O
        P=neb[(sd+1)//2]; haut(b,P,lambda p,s:B(p,s,-.018),'streuglas',.03,1,None,0,0); haut(b,P,lambda p,s:B(p,s,-.045),'reflektor',.03,1,None,0,0)
    haut(b,gr.buffer(.004),lambda p,s:B(p,s,-.045),'black',.04,1,None,0,0); saum(b,gr,lambda p,s:B(p,s,.0),.0095,'chrome',1)
    for k in range(6):
        s=.632+k*.028; q=LineString([(-.4,s),(.4,s)]).intersection(gr); x0,_,x1,_=q.bounds; rail(b,[B(p,s,-.012) for p in lin(x0,x1,16)],.0052,'chrome',7)
    haut(b,ein.buffer(.004),lambda p,s:B(p,s,-.04),'black',.04,1,None,0,0); [rail(b,[B(p,s,-.015) for p in lin(-.44,.44,20)],.004,'kunststoff',6) for s in(.258,.280,.302)]
    # Leuchten hinten
    for P in(hl,mh(hl)):
        sg=1 if P is hl else -1
        for a,c,m in((.60,.735,'rueckfahr'),(.739,.815,'blinkglas'),(.819,1,'ruecklicht')): haut(b,P.buffer(-.002).intersection(SB(0,a,2*L,c)),lambda p,s:B(p,s,-.002),m,.03,1,None,.006,.001)
        haut(b,P.buffer(.003),lambda p,s:B(p,s,-.03),'reflektor',.04,1,None,0,0); saum(b,P,lambda p,s:B(p,s,-.004),.004,'dichtung',1)
    # Schilder, Griffleiste, Schrammen-Leisten
    x=B(L,.72)[0]; b.cbox(x-.008,0,.755,.01,.31,.158,'plate',ry=-.12); b.quad((x-.0135,.15,.681),(x-.0135,-.15,.681),(x-.0155,-.15,.829),(x-.0155,.15,.829),'tt_schild'); haut(b,rund(SB(L-.25,.865,L+.25,.905),.018),lambda p,s:B(p,s,.012),'kunststoff',.03,1,None,.02,.004)
    x=B(0,.42)[0]; b.cbox(x+.006,0,.43,.008,.31,.158,'plate'); b.quad((x+.0115,-.15,.356),(x+.0115,.15,.356),(x+.0115,.15,.504),(x+.0115,-.15,.504),'tt_schild')
    # Heckspruch
    if deko:
        q0,q1=Q-.20,Q-.10; grid(b,lambda q,v:KK(q,v,-.003),(q0,(q0+q1)/2,q1),lin(-.30,.30,14),'lb_spruch',True)
    # Innenraum
    st_='sitz_auto'; sitz(b,-.02,.36,.5,st_); sitz(b,-.02,-.36,.5,st_); sitz(b,-.88,0,1.22,st_,False); b.box(-1.5,-.70,.24,.72,.70,.27,'black'); b.box(-1.50,-.62,.90,-1.10,.62,.915,'innen')
    grid(b,lambda t,y:(.52+.42*t,y,.86+.05*math.sin(math.pi*min(1,t*1.1))+.0*t+(.03*math.exp(-((y-.36)/.17)**2)*(1-t))),lin(0,1,8),lin(-.70,.70,30),'teppich' if taxi else 'kunststoff'); b.box(.51,-.70,.55,.53,.70,.87,'kunststoff'); b.box(.7,-.7,.3,.72,.7,.86,'black')
    b.M=O@Matrix.Translation((.38,.36,.86))@Matrix.Rotation(-1.05,4,'Y'); rail(b,[(.185*math.cos(a),.185*math.sin(a),0) for a in lin(0,TAU,36)],.0145,'kunststoff',8); [rail(b,[(0,0,-.03),(.18*math.cos(a),.18*math.sin(a),0)],.014,'kunststoff',6) for a in(math.pi/2+.2,-math.pi/2-.2,math.pi)]; b.lathe([(0,-.06),(.07,-.05),(.07,-.01),(0,0)],'kunststoff',18); b.tube([(0,0,-.03),(0,0,-.3)],.03,'black',8); b.M=O
    p=KK(qw-.07,0,-.02); rail(b,[p,(p[0]-.05,0,p[2]-.045)],.007,'kunststoff',6); b.cbox(p[0]-.055,0,p[2]-.07,.02,.23,.06,'kunststoff')
    for k in range(16): b.lathe([(0,-.006),(.006,0),(0,.006)],'perle',8,(p[0]-.05,.012*math.sin(k*.5),p[2]-.105-.0125*k)) # Gebetskette am Spiegel
    for sd in(1,-1): grid(b,lambda x,z:(x,sd*(f.W-.075),z),lin(-1.3,.75,8),lin(.27,.9,4),'innen',sd>0)
    b.tube([(-1.8,.42,.2),(-2.04,.44,.195),(-2.13,.44,.19)],.02,'rost',10); rail(b,[(1.12,-.60,.93),(1.05,-.60,1.25),(.93,-.60,1.6)],.002,'chrome',5)
    if taxi:
        for x in(.05,-.62): rail(b,[(x,-.6,1.40),(x,-.57,1.52),(x,.57,1.52),(x,.6,1.40)],.011,'eisen_tt',8)
        for y in(-.5,-.25,0,.25,.5): rail(b,[(.2,y,1.535),(-.78,y,1.535)],.008,'eisen_tt',7)
        rail(b,[(.2,-.53,1.59),(.2,.53,1.59),(-.78,.53,1.59),(-.78,-.53,1.59),(.2,-.53,1.59)],.01,'eisen_tt',8); [rail(b,[(x,y,1.52),(x,y,1.59)],.008,'eisen_tt',6) for x in(.2,-.29,-.78) for y in(-.53,.53)]
        for sd in(1,-1):
            grid(b,lambda x,s:(lambda c:(c[0],sd*(c[1]+.0025),c[2]))(B(PX(x),s)),lin(.10,.44,14),lin(.56,.76,8),'lb_nummer',sd>0)
    return b
def kappe(b,x,y,sd,R,h=.084):
    """Reifen mit gewoelbter Plastik-Radkappe, 9 Loecher"""
    rad(b,x,y,sd,R,h,'eisen_tt',.655,6); O=b.M; b.M=O@Matrix.Translation((x,y,R))@Matrix.Rotation(-sd*math.pi/2,4,'X'); f=R*.655
    P=shapely.geometry.Point(0,0).buffer(f*.985,quad_segs=20); n=9; lo=[]
    for k in range(n):
        a=k/n*TAU; lo.append(rund(Polygon([((r_*f)*math.cos(a+w/r_),(r_*f)*math.sin(a+w/r_)) for r_,w in((.52,-.07),(.88,-.17),(.88,.17),(.52,.07))]),.006))
    pr=[(0,1.08),(.16,1.10),(.24,1.02),(.35,.98),(.6,1.0),(.85,1.03),(.94,1.02),(1.,.86)]; fn=lambda u,v:(u,v,h*ip(pr,math.hypot(u,v)/f)); haut(b,P.difference(unary_union(lo)),fn,'kappe',.016,1,(0,0,1),.012,.0012); b.M=O
def labeluv(me):
    l=me.uv_layers['UVMap'].data
    for mi,m in enumerate(me.materials):
        if not m.name.startswith('lb_'): continue
        L=[i for p in me.polygons if p.material_index==mi for i in p.loop_indices]; co=[me.vertices[me.loops[i].vertex_index].co for i in L]
        if not L: continue
        y0,y1,z0,z1=min(c.y for c in co),max(c.y for c in co),min(c.z for c in co),max(c.z for c in co)
        if m.name=='lb_nummer':
            x0,x1=min(c.x for c in co),max(c.x for c in co)
            for i,c in zip(L,co): l[i].uv=((x1-c.x)/(x1-x0) if c.y>0 else (c.x-x0)/(x1-x0),(c.z-z0)/(z1-z0))
            continue
        for i,c in zip(L,co): l[i].uv=((y1-c.y)/(y1-y0),(c.z-z0)/(z1-z0))
def materialien():
    from mats import N,h; import tuktuk2,os,bpy,schrift; from PIL import Image,ImageDraw
    ob=lambda s:s.n('ShaderNodeTexCoord').outputs['Object']; HG=os.path.dirname(os.path.abspath(__file__))
    tuktuk2.lack('lack_flick',None,1.1,.35,1.)
    s=N('kappe'); o=ob(s); c,r_,m=tuktuk2.dreck(s,s.mix(s.ramp(s.noise(o,30,6,.7),.6,.66),h('#a7a9a8'),h('#4d4b47')),o,.38,1.); s.pbr(c,r_,None,.35)
    s=N('lampengrund'); s.pbr(h('#c4c6c4'),.33,None,.45)
    s=N('teppich'); o=ob(s); s.pbr(s.mix(s.noise(o,60,4),h('#5e1216'),h('#8c2226')),.95,s.bump(s.noise(o,300,3),.8,.006))
    s=N('klarglas'); o=ob(s); g=s.n('ShaderNodeBsdfGlossy',{'Roughness':.03,'Color':(1,1,1,1)}); tr=s.n('ShaderNodeBsdfTransparent',{'Color':(.93,.94,.92,1)}); di=s.n('ShaderNodeBsdfDiffuse',{'Color':h('#cfc6a8')}); F=s.n('ShaderNodeFresnel',{'IOR':1.6}); m1=s.n('ShaderNodeMixShader',{0:s.math('ADD',.06,F.outputs[0]),1:tr.outputs[0],2:g.outputs[0]}); st=s.math('ADD',.07,s.math('MULTIPLY',s.ramp(s.noise(o,9,8,.7),.4,.75),.26)); m2=s.n('ShaderNodeMixShader',{0:st,1:m1.outputs[0],2:di.outputs[0]}); au=[x for x in s.t.nodes if x.type=='OUTPUT_MATERIAL'] or [s.n('ShaderNodeOutputMaterial')]; s.t.links.new(m2.outputs[0],au[0].inputs[0]) # vergilbtes Scheinwerferglas
    # Windschutzscheibe: Staub, nur im Wischerbereich sauber
    s=N('windschutz'); o=ob(s); X=s.n('ShaderNodeSeparateXYZ',{0:o}).outputs; M=lambda op,a,b_:s.math(op,a,b_); D=None
    for y0 in(.05,.50): d=M('POWER',M('ADD',M('POWER',M('SUBTRACT',X[1],y0),2.),M('POWER',M('MULTIPLY',M('SUBTRACT',X[2],.95),1.45),2.)),.5); D=d if D is None else M('MINIMUM',D,d)
    st=M('ADD',M('MULTIPLY',s.ramp(D,.47,.485),M('ADD',.16,M('MULTIPLY',s.noise(o,6,8,.7),.4))),M('ADD',.025,M('MULTIPLY',s.ramp(s.noise(s.map(o,(1,1,1)),9,8,.7),.5,.8),.1)))
    g=s.n('ShaderNodeBsdfGlossy',{'Roughness':.015,'Color':(1,1,1,1)}); tr=s.n('ShaderNodeBsdfTransparent',{'Color':(.72,.78,.75,1)}); di=s.n('ShaderNodeBsdfDiffuse',{'Color':h('#a08f76')}); F=s.n('ShaderNodeFresnel',{'IOR':1.5}); m1=s.n('ShaderNodeMixShader',{0:M('MULTIPLY',F.outputs[0],.85),1:tr.outputs[0],2:g.outputs[0]}); m2=s.n('ShaderNodeMixShader',{0:st,1:m1.outputs[0],2:di.outputs[0]}); au=[x for x in s.t.nodes if x.type=='OUTPUT_MATERIAL'] or [s.n('ShaderNodeOutputMaterial')]; s.t.links.new(m2.outputs[0],au[0].inputs[0])
    im=Image.new('RGBA',(1500,260),'#f2efe600'); schrift.txt(ImageDraw.Draw(im),(20,8,1480,252),'الصبر مفتاح الفرج','ArefRuqaa-Bold.ttf','#f2efe6',240,2,'#f2efe6'); im.save(HG+'/tex/lb_spruch.png')
    s=N('lb_spruch'); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=bpy.data.images.load(HG+'/tex/lb_spruch.png',check_existing=True)); p=s.pbr(t.outputs[0],.5); s.t.links.new(t.outputs[1],p.inputs['Alpha'])
    s=N('lb_nummer'); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=bpy.data.images.load(HG+'/tex/taxi_nr.png',check_existing=True)); p=s.pbr(t.outputs[0],.5); s.t.links.new(s.math('MULTIPLY',t.outputs[1],s.math('SUBTRACT',1,s.math('MULTIPLY',s.ramp(s.noise(ob(s),30,8,.7),.5,.62),.7))),p.inputs['Alpha'])
