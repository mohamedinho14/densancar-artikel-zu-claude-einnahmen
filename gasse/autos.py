"""Autos aus einzelnen Blechen mit echten Spalten, Fensterausschnitten, Dichtungen und Innenraum. Ohne Marken und Logos. x = vorne, z = oben, Meter.
Formvorlagen der kantigen Limousine (Alexandria-Taxi): Fotos auf Wikimedia Commons von Trop86 (CC0), Le Anh Tuan (gemeinfrei), Ivmir 126 (CC BY-SA 4.0, nur angesehen)."""
import math,random,numpy as np,shapely
from shapely.geometry import Polygon,Point,box as SB
from shapely.ops import unary_union
from mathutils import Matrix,Vector,noise
from mathutils.geometry import delaunay_2d_cdt
from mb import MB
from tuktuk import grid,lin,rail,rrect,TAU
def ss(x,a,b): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def ip(P,x): return float(np.interp(x,[p[0] for p in P],[p[1] for p in P]))
def rund(p,r): return p.buffer(-r,join_style=1).buffer(r,quad_segs=8)
def teile(p): return [q for q in (p.geoms if hasattr(p,'geoms') else [p]) if q.geom_type=='Polygon' and q.area>1e-5]
def haut(b,poly,fn,mat,h=.035,sd=1,aus=None,rand=.012,fase=.0018,fein=None,hf=.008):
    """Blech: 2D-Umriss (mit Loechern) -> gewoelbte Flaeche fn(u,v). Kanten leicht gerundet und nach innen umgelegt"""
    for P in teile(poly):
        P=shapely.segmentize(P,h*.6); I=P.buffer(-.0035); V=[];E=[]
        def ring(co):
            c=list(co)[:-1]; o=len(V); V.extend(Vector(q) for q in c); E.extend((o+i,o+(i+1)%len(c)) for i in range(len(c)))
        R0=[P.exterior]+list(P.interiors)
        for q in R0: ring(q.coords)
        for g in teile(I):
            for q in [g.exterior]+list(g.interiors): ring(q.coords)
        x0,y0,x1,y1=P.bounds; xs=np.arange(x0+h/2,x1,h); ys=np.arange(y0+h/2,y1,h); G=np.array([(x+(h/2 if j%2 else 0),y) for j,y in enumerate(ys) for x in xs]) if len(xs) and len(ys) else np.zeros((0,2))
        if len(G): G=G[shapely.contains_xy(P.buffer(-.4*h),G[:,0],G[:,1])]; V.extend(Vector(q) for q in G)
        if fein is not None:
            for Q in [P.intersection(q_).buffer(-.004) for q_ in fein]:
              if Q.is_empty: continue
              x0,y0,x1,y1=Q.bounds; G=np.array([(x+(hf/2 if j%2 else 0),y) for j,y in enumerate(np.arange(y0,y1,hf*3 if x1-x0<y1-y0 else hf)) for x in np.arange(x0,x1,hf if x1-x0<y1-y0 else hf*3)]); G=G[shapely.contains_xy(Q,G[:,0],G[:,1])]; V.extend(Vector(q) for q in G)
        vo,_,fo,*_=delaunay_2d_cdt(V,E,[],0,1e-6); A=np.array([v[:] for v in vo]); C=np.array([A[list(f)].mean(0) for f in fo]); ok=shapely.contains_xy(P,C[:,0],C[:,1]); D=shapely.distance(shapely.points(A),P.boundary)
        def nor(u,v):
            e=.002; p=Vector(fn(u,v)); n=(Vector(fn(u+e,v))-Vector(fn(u-e,v))).cross(Vector(fn(u,v+e))-Vector(fn(u,v-e))); n.normalize()
            if aus is not None and n.dot(Vector(aus))<0: n=-n
            return p,n
        W=[]
        for (u,v),d in zip(A,D): p,n=nor(u,v); W.append(p-n*(fase if d<1e-5 else 0))
        q=[Vector((p.x,sd*p.y,p.z)) for p in W]; F=[]
        for f,o in zip(fo,ok):
            if o:
                a,c,e=(W[i] for i in f[:3]); m=(a+c+e)/3; u,v=A[list(f)].mean(0); n=nor(u,v)[1]; s=(c-a).cross(e-a).dot(n)>0; F.append(tuple(f) if s==(sd>0) else tuple(f)[::-1])
        b.add([tuple(p) for p in q],F,mat,True)
        if rand:
            for r in R0:
                co=list(r.coords)[:-1]; a=[];c=[]
                for u,v in co: p,n=nor(u,v); a.append(p-n*fase); c.append(p-n*rand)
                n=len(co); vv=[(p.x,sd*p.y,p.z) for p in a+c]; f=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]; b.add(vv,f+[t[::-1] for t in f][:0],mat,False)
def saum(b,poly,fn,r,mat,sd=1,h=.02,o=.0):
    P=shapely.segmentize(poly,h); c=[fn(u,v) for u,v in P.exterior.coords]; rail(b,[(p[0],sd*p[1],p[2]) for p in c],r,mat,7)
def rad(b,x,y,sd,R=.29,h=.082,rim='felge_hell',f=.66,loch=8):
    O=b.M; b.M=O@Matrix.Translation((x,y,R))@Matrix.Rotation(-sd*math.pi/2,4,'X'); f=R*f; TT=R-f
    def ring(P,m,n=60): grid(b,lambda a,i:(P[i][0]*math.cos(a),P[i][0]*math.sin(a),P[i][1]),lin(0,TAU,n),range(len(P)),m)
    ring([(f*.97,-h*.85),(f,-h),(f+TT*.4,-h*1.08),(R*.965,-h*.88),(R*.995,-h*.66),(R,-h*.3),(R,h*.3),(R*.995,h*.66),(R*.965,h*.88),(R*.93,h*1.0),(f+TT*.45,h*1.07),(f+TT*.42,h*1.085),(f+TT*.38,h*1.07),(f+TT*.15,h*1.0),(f*1.01,h*.88)],'tyre',72)
    for q in(-.55,-.18,.18,.55): ring([(R*.9985-abs(q)*.003,h*q-.0035),(R*1.0012-abs(q)*.003,h*q),(R*.9985-abs(q)*.003,h*q+.0035)],'black',72)
    for k in range(76):
        a=k/76*TAU
        for e in(-1,1): b.cbox(R*.981*math.cos(a),R*.981*math.sin(a),e*h*.82,.012,.003,.022,'black',rz=a)
    ring([(f*1.02,h*.84),(f*1.01,h*.97),(f*.97,h*.98),(f*.945,h*.8),(f*.93,h*.35),(f*.88,h*.22),(f*.82,h*.3),(f*.72,h*.52),(f*.56,h*.66),(f*.46,h*.62),(f*.4,h*.5),(f*.3,h*.5),(.0005,h*.5)],rim)
    for k in range(loch):
        a=k/loch*TAU; c,s=math.cos(a),math.sin(a); L=[]
        for t in range(18): p=t/18*TAU; r_=f*.735+f*.055*math.cos(p); w=f*.16*math.sin(p); L.append((r_*c-w*s,r_*s+w*c,h*(.505-.9*(r_/f-.735))+.0025))
        b.add(L,[tuple(range(18))],'black'); b.tube(L+[L[0]],.0028,rim,6)
    b.lathe([(f*.24,h*.5),(f*.23,h*.8),(f*.17,h*.95),(0,h*.97)],'kunststoff',26)
    for k in range(4): a=k/4*TAU+.4; b.lathe([(.0095,h*.5),(.0095,h*.64),(.005,h*.7),(0,h*.7)],'eisen_tt',6,(f*.34*math.cos(a),f*.34*math.sin(a),0))
    b.M=O
def leiste(b,path,prof,mat,sd=1):
    """Profil entlang eines Grundriss-Wegs (x,y): prof=[(aussen,z)]"""
    n=len(path); N=[]
    for i in range(n): a,c=Vector(path[max(0,i-1)]),Vector(path[min(n-1,i+1)]); t=(c-a).normalized(); q=Vector((t.y,-t.x)); N.append(q if q.dot(Vector(path[i]))>0 else -q)
    grid(b,lambda i,j:(path[i][0]+N[i].x*prof[j][0],path[i][1]+N[i].y*prof[j][0],prof[j][1]),range(n),range(len(prof)),mat,smooth=False)
def polster(b,x0,x1,y0,y1,z0,z1,m,naht=5):
    def f(u,v): n=.006*noise.noise(Vector((u*4+x0*9,v*5+y0*7,z0))); k=abs(math.sin(v*math.pi*naht))**.5; return x0+(x1-x0)*u,y0+(y1-y0)*v,z0+(z1-z0)*(1-(2*u-1)**6)**.4*(1-(2*v-1)**8)**.4*(.93+.07*k)+n
    E=lambda n:[.5-.5*math.cos(a) for a in lin(0,math.pi,n)]; grid(b,f,E(14),E(36),m)
def sitz(b,x,y,w,m,kopf=True):
    O=b.M; b.M=O@Matrix.Translation((x,y,.3)); polster(b,-.25,.25,-w/2,w/2,.0,.16,m); b.M=O@Matrix.Translation((x-.2,y,.42))@Matrix.Rotation(-math.pi/2-.28,4,'Y'); polster(b,-.02,.55,-w/2,w/2,-.06,.09,m); polster(b,-.02,.55,-w/2,w/2,-.04,-.09,m)
    if kopf:
        for e in ((0,) if w<.7 else (-w*.3,w*.3)): polster(b,.58,.74,e-.13,e+.13,-.03,.06,m,1); polster(b,.58,.74,e-.13,e+.13,-.02,-.06,m,1)
    b.M=O
def limousine(taxi=1,seed=0,traeger=None):
    """Kantige Limousine der 80er, in Alexandria das klassische schwarz-gelbe Taxi"""
    b=MB(); O=b.M; r=random.Random(seed); XF,XR=1.86,-2.03; AF,AR,R=1.245,-1.18,.288; RA=.338; W=.79; traeger=taxi if traeger is None else traeger
    GE,SW=('lack_gelb','lack_schwarz') if taxi else ('lack_auto','lack_auto')
    belt=lambda x:ip([(XR,.905),(-1.4,.925),(-.9,.915),(.7,.905),(1.0,.9),(XF,.835)],x); wid=lambda x:W-.02*ss(x,1.0,XF)-.022*ss(x,-1.2,XR); rk=.035
    def ecke(x):
        d=0
        for e,s in((XF,1),(XR,-1)):
            t=(x-(e-s*rk))*s/rk
            if t>0: d+=rk*(1-math.sqrt(max(0,1-min(1,t)**2)))
        return d
    def seite(x,s):
        z=s+(belt(x)-.9)*ss(s,.3,.9); y=wid(x)-ecke(x)-.03*max(0,(.52-s)/.33)**1.6-.022*max(0,(s-.6)/.3)**1.5+.0035*math.exp(-((s-.845)/.012)**2)-.0045*ss(s,.415,.395)
        for a in(AF,AR): d=math.hypot(x-a,z-R); y+=.013*math.exp(-((d-RA)/.03)**2) if s<.75 else 0
        c=.9-rk
        if s>c:
            a=min((s-c)/rk,math.pi/2); y0=wid(x)-ecke(x)-.022*((c-.6)/.3)**1.5; zc=c+(belt(x)-.9)*ss(c,.3,.9); y=y0-rk*(1-math.cos(a))-max(0,s-c-rk*math.pi/2); z=zc+(rk-ecke(x))*math.sin(a)
        return x,y,z
    ST=.9-rk+rk*math.pi/2; Yo=lambda x:seite(x,ST)[1]; Zo=lambda x:seite(x,ST)[2]
    K=lambda a,q:Point(a,R).buffer(q,quad_segs=24)
    unten=Polygon([(XR,.30),(AR-.3,.24),(AR-.3,.2),(AF+.3,.2),(AF+.3,.27),(XF,.3),(XF,ST+.03),(XR,ST+.03)]).difference(unary_union([K(AF,RA),K(AR,RA)])); g=.0028
    TV,TM,TH=.665,-.135,-.985; schw=SB(AR+.1,.19,AF-.1,.262)
    tv=rund(SB(TM,.265,TV,ST+.03),.02); th=rund(SB(TH,.265,TM,ST+.03).difference(K(AR,RA+.05)),.02)
    kf=unten.intersection(SB(TV,.0,XF,2)).difference(schw); vi=unten.intersection(SB(XR,0,TM,2)).difference(th.buffer(.0001)).difference(schw).intersection(SB(XR,0,TM-.0,2)); vi=unary_union([q for q in teile(vi) if q.bounds[0]<-1.3])
    FS=[SB(XF-rk-.004,0,XF,2),SB(XR,0,XR+rk+.004,2),SB(XR+rk+.004,.9-rk-.004,XF-rk-.004,ST+.02)]
    for sd in(1,-1):
        for P,m in((kf,GE),(tv,SW),(th,SW),(vi,GE),(unten.intersection(schw),SW)): 
            for q in teile(P.buffer(-g,join_style=2)): haut(b,q,seite,m,.034,sd,(0,1,0),.02,fein=FS)
        # Radhaus
        for a in(AF,AR):
            A=lin(-.25,math.pi+.25,30); grid(b,lambda t,y:(a+(RA+.004)*math.cos(t),sd*y,R+(RA+.004)*math.sin(t)),A,(.785,.6,.42),'black',sd>0); b.add([(a+RA*math.cos(t),sd*.42,R+RA*math.sin(t)) for t in A],[tuple(range(len(A)))],'black')
            b.box(a-RA-.012,sd*.68-.1,.12,a-RA-.002,sd*.68+.1,.42,'gummi')
        rad(b,AF,sd*.695,sd); rad(b,AR,sd*.685,sd)
    b.box(XR+.05,-.7,.2,AR-RA,.7,.5,'black'); b.box(AR+RA,-.72,.19,AF-RA,.72,.24,'black'); b.box(AF+RA*.7,-.7,.25,XF-.08,.7,.5,'black'); b.box(AF-RA-.02,-.42,.24,XF-.1,.42,.6,'black'); b.box(XR+.05,-.42,.24,AR+RA,.42,.45,'black')
    # Haube, Windlauf, Kofferdeckel
    def oben(x,y):
        yo=Yo(max(XR+rk,min(XF-rk,x))); t=abs(y)/yo; z=Zo(max(XR,min(XF,x)))+.022*(1-t**2.2)
        if x>.8: z+=.010*ss(abs(y),.40,.34)*ss(x,.85,1.0)
        for e,s in((XF,1),(XR,-1)):
            t=(x-(e-s*rk))*s/rk
            if t>0: a=min(t,math.pi/2); x=e-s*rk+s*rk*math.sin(a); z-=rk*(1-math.cos(a))+max(0,t-math.pi/2)*rk
        return x,y,z
    yk=lambda x:Yo(x)-.03; bogen=rk*(math.pi/2-1)
    hau=Polygon([(x,yk(min(x,XF-rk))) for x in lin(.83,XF+bogen+.01,14)]+[(x,-yk(min(x,XF-rk))) for x in lin(.83,XF+bogen+.01,14)[::-1]]); kof=Polygon([(x,yk(max(x,XR+rk))) for x in lin(-1.42,XR-bogen-.02,14)]+[(x,-yk(max(x,XR+rk))) for x in lin(-1.42,XR-bogen-.02,14)[::-1]])
    haut(b,rund(hau,.012).buffer(-g),oben,GE,.034,1,(0,0,1),fein=[SB(XF-rk-.004,-1,XF+.1,1)]); haut(b,rund(kof,.012).buffer(-g),oben,GE,.034,1,(0,0,1),fein=[SB(XR-.1,-1,XR+rk+.004,1)])
    for sd in(1,-1): # Rand zwischen Seite und Deckeln
        haut(b,SB(-1.42,.55,.83,1).intersection(Polygon([(x,Yo(x)-.028) for x in lin(-1.42,.83,20)]+[(x,Yo(x)-.09) for x in lin(-1.42,.83,20)[::-1]])),lambda x,y:oben(x,y),SW,.03,sd,(0,0,1),.01)
    grid(b,lambda x,y:(x,y,oben(.83,y*.7)[2]-.012),(.72,.835),lin(-.71,.71,24),'kunststoff')
    for k in range(9):
        for sd in(-1,1): b.cbox(.79,sd*(.2+.022*k),oben(.83,.3)[2]-.008,.05,.008,.006,'black')
    # Aufbau: Seitenflaechen mit Fensterausschnitten
    ZB,ZT=.915,1.352
    def auf(x,z): q=(z-ZB)/(ZT-ZB); return x,.735-.135*q+.016*math.sin(math.pi*max(0,min(1,q)))-.02*ss(x,-.95,-1.45)-.012*ss(x,.2,.8),z
    ax=lambda z:.80-(z-ZB)/(ZT-ZB)*.44; cx=lambda z:-1.44+(z-ZB)/(ZT-ZB)*.50
    seit=Polygon([(ax(ZB),ZB),(ax(ZT),ZT),(cx(ZT),ZT),(cx(ZB),ZB)]); zu,zo=.945,1.327
    f1=rund(Polygon([(ax(zu)-.075,zu),(ax(zo)-.062,zo),(TM+.03,zo),(TM+.03,zu)]),.022); f2=rund(Polygon([(TM-.03,zu),(TM-.03,zo),(-.80,zo),(-.955,zu+.1),(-.965,zu)]),.022)
    for sd in(1,-1):
        sp=SB(TM-.0025,ZB,TM+.0025,ZT); tuer=Polygon([(-1.005,ZB),(-1.005,1.05),(-.845,ZT-.012),(ax(ZT)-.03,ZT-.012),(ax(ZB)-.035,ZB)])
        haut(b,seit.difference(tuer).buffer(0),auf,SW,.03,sd,(0,1,0)); haut(b,tuer.buffer(-g).difference(unary_union([f1,f2,sp])),auf,SW,.03,sd,(0,1,0),.018)
        for f in(f1,f2): haut(b,f,lambda x,z:(auf(x,z)[0],auf(x,z)[1]-.012,z),'autoglas',.06,sd,(0,1,0),0,0); saum(b,f,lambda x,z:(auf(x,z)[0],auf(x,z)[1]-.005,z),.0065,'dichtung',sd); saum(b,f.buffer(.009),auf,.0038,'chrome',sd)
        b.box(.33,sd*.69-.004,zu,.345,sd*.69+.004,zu+.01,'black') if 0 else None
        rail(b,[(p[0],sd*p[1],p[2]) for p in[(lambda q:(q[0],q[1]-.002,q[2]))(auf(-.70,z)) for z in lin(zu,zo,5)]],.006,'dichtung',6)
        # Regenrinne, Zierluefter
        rail(b,[(ax(z)-.004,sd*(auf(ax(z),z)[1]+.004),z) for z in lin(ZB+.02,ZT,12)]+[(x,sd*(auf(x,ZT)[1]+.007),ZT+.002) for x in lin(ax(ZT)-.03,cx(ZT)+.02,24)]+[(cx(z)+.02,sd*(auf(cx(z),z)[1]+.004),z) for z in lin(ZT,1.05,8)],.0062,'chrome',7)
        P=[auf(x,z) for x,z in((-1.075,1.0),(-1.03,1.0),(-.99,1.085),(-1.03,1.085))]; b.add([(p[0],sd*(p[1]+.004),p[2]) for p in P],[(0,1,2,3) if sd<0 else (3,2,1,0)],'kunststoff')
        # Tuergriffe, Leuchte, Schloss, Leisten, Spiegel
        for x in(TM+.07,TH+.12): p=seite(x,.8); b.cbox(x,sd*(p[1]+.002),p[2],.105,.012,.036,'chrome'); b.cbox(x,sd*(p[1]+.007),p[2],.088,.006,.022,'black'); b.cbox(x,sd*(p[1]+.012),p[2]+.004,.08,.006,.012,'chrome')
        p=seite(TM+.075,.72); b.M=O@Matrix.Translation((TM+.075,sd*p[1],p[2]))@Matrix.Rotation(-sd*math.pi/2,4,'X'); b.lathe([(.009,0),(.008,.003),(0,.003)],'chrome',14); b.M=O
        p=seite(1.66,.70); b.cbox(1.66,sd*(p[1]+.004),p[2],.052,.014,.03,'indicator')
        leiste(b,[(x,sd*seite(x,.3)[1]) for x in lin(AR+RA+.02,AF-RA-.02,20)][::-sd],[(0,.268),(.007,.27),(.009,.277),(.007,.284),(0,.286)],'chrome')
        p=auf(.60,1.0); rail(b,[(.60,sd*(p[1]-.0),.955),(.61,sd*(p[1]+.05),.985)],.01,'kunststoff',8); b.M=O@Matrix.Translation((.605,sd*(p[1]+.125),1.005))@Matrix.Rotation(sd*.16,4,'Z'); q=rrect(0,0,.17,.105,.022); grid(b,lambda i,t:(.045*math.sin(t*math.pi/2)*1.0,q[i%len(q)][0]*(1-.35*t**3),q[i%len(q)][1]*(1-.35*t**3)),range(len(q)+1),lin(0,1,8),'kunststoff',False); b.add([(.045,y*.65,z*.65) for y,z in q],[tuple(range(len(q)))],'kunststoff'); b.add([(-.001,y*.93,z*.9) for y,z in q],[tuple(range(len(q)))[::-1]],'spiegel'); rail(b,[(0,y,z) for y,z in q]+[(0,q[0][0],q[0][1])],.004,'kunststoff',6); b.M=O
    # Scheiben vorn und hinten
    def sch(vorn):
        X=ax if vorn else cx; s=1 if vorn else -1
        def f(y,q): z=ZB+(ZT-ZB)*q; hw=auf(X(z),z)[1]; return X(z)+s*.05*(1-(y)**2)*(1-.35*q),y*hw,z+.03*(1-y*y)*q-.0*(1-q)
        return f
    for vorn in(1,0):
        f=sch(vorn); P=SB(-1,-.02,1,1.0); L=rund(Polygon([(-.925,.045),(.925,.045),(.905,.925),(-.905,.925)]),.05); m=SW; n=(1,0,.6) if vorn else(-1,0,.6)
        haut(b,P.difference(L),f,m,.05,1,n); haut(b,L,lambda y,q:tuple(Vector(f(y,q))-Vector((.006 if vorn else -.006,0,.004))),'autoglas' if vorn else 'autoglas',.07,1,n,0,0); saum(b,L,f,.0095,'dichtung',1,.03); saum(b,L.buffer(-.012),lambda y,q:tuple(Vector(f(y,q))+Vector((.004 if vorn else -.004,0,.003))),.0032,'chrome',1,.03)
    f=sch(1)
    for y0 in(-.02,.46): # Wischer
        a=Vector(f(y0,-.01)); e=Vector(f(y0-.36,.30)); n=Vector((.018,0,.014)); rail(b,[tuple(a),tuple(a+n*1.3),tuple(a.lerp(e,.55)+n)],.005,'eisen_tt',6); rail(b,[tuple(Vector(f(y0-.36+.0+t*.44,.30-.27*t+.0))+n*.45) for t in lin(-.12,.8,8)],.005,'gummi',6); b.lathe([(.013,-.01),(.013,.014),(0,.02)],'kunststoff',10,tuple(a))
    # Dach
    yr=lambda x:auf(x,ZT)[1]; XA,XE=ax(ZT),cx(ZT)
    def dach(x,t):
        w=yr(x); s=abs(t); r0=.05; z=ZT+.052+.03*(1-(min(s,w)/w)**2)-.028*ss(x,XA-.22,XA)**2-.02*ss(x,XE+.25,XE)**2; c=w-r0
        z0=ZT+.0; 
        if s>c: a=(s-c)/r0; a=min(a,math.pi/2); zc=ZT+.052+.03*(1-(c/w)**2)-.028*ss(x,XA-.22,XA)**2-.02*ss(x,XE+.25,XE)**2; y=c+r0*math.sin(a); z=zc+(z0-zc)*(1-math.cos(a))
        else: y=s
        v=(1-(y/w)**2); fx=.05*v*.65; 
        if x>XA-.12: u=(x-(XA-.12))/.12; return x+fx*u*1.0,math.copysign(y,t),z*(1-u**3)+(ZT+.03*v)*u**3
        if x<XE+.12: u=((XE+.12)-x)/.12; return x-fx*u,math.copysign(y,t),z*(1-u**3)+(ZT+.03*v)*u**3
        return x,math.copysign(y,t),z
    ym=lambda x:yr(x)-.05+.05*math.pi/2; haut(b,Polygon([(x,ym(x)) for x in lin(XE,XA,24)]+[(x,-ym(x)) for x in lin(XE,XA,24)[::-1]]),dach,SW,.034,1,(0,0,1),0,0); grid(b,lambda x,t:(x,t*yr(x)*.93,dach(x,t*yr(x)*.9)[2]-.03),lin(XE+.03,XA-.03,10),lin(-1,1,10),'himmel')
    # Front: Blende mit Oeffnungen, Grill, Scheinwerfer
    zf=belt(XF)-rk
    def front(y,z): t=abs(y)/.75; return XF+.012*(1-t*t),y,z
    def heck(y,z): t=abs(y)/.75; return XR-.012*(1-t*t),y,z
    yw=wid(XF)-rk; lz0,lz1,gy=.592,.772,.338; FP=SB(-yw-.002,.36,yw+.002,zf+.004); LO=[SB(s*.545-.185,lz0,s*.545+.185,lz1) for s in(-1,1)]; GO=SB(-gy,.548,gy,.80)
    haut(b,FP.difference(unary_union([rund(q,.014) for q in LO]+[GO])),front,GE,.034,1,(1,0,0),.03)
    b.box(XF-.12,-.74,.4,XF-.1,.74,.79,'black')
    for s in(-1,1):
        y0,y1=s*.545-.185,s*.545+.185; ya=y1 if s>0 else y0; yb=ya-s*.115; yi=y0 if s>0 else y1 # aussen Blinker, innen Licht
        b.box(XF-.09,min(y0,y1),lz0,XF-.085,max(y0,y1),lz1,'kunststoff')
        grid(b,lambda u,v:(XF-.075+.05*((2*u-1)**2*.9+(2*v-1)**2*.35),yi+(yb-yi)*u,lz0+.008+(lz1-lz0-.016)*v),lin(0,1,18),lin(0,1,10),'reflektor',s<0); b.lathe([(0,-.02),(.012,-.012),(.012,.012),(0,.02)],'birne',10,(XF-.05,(yi+yb)/2,(lz0+lz1)/2))
        grid(b,lambda y,z:(XF+.004-.012*(abs(y)/.75)**2+.006*(1-(2*(z-lz0)/(lz1-lz0)-1)**4),y,z),lin(min(yi,yb),max(yi,yb),20),lin(lz0+.004,lz1-.004,8),'streuglas',False); grid(b,lambda y,z:(XF+.004-.012*(abs(y)/.75)**2+.006*(1-(2*(z-lz0)/(lz1-lz0)-1)**4),y,z),lin(min(ya,yb),max(ya,yb),8),lin(lz0+.004,lz1-.004,8),'blinkglas',False); b.box(XF-.06,min(ya,yb),lz0,XF-.055,max(ya,yb),lz1,'reflektor'); b.box(XF-.06,yb-.002,lz0,XF-.006,yb+.002,lz1,'kunststoff')
        saum(b,rund(LO[(s+1)//2],.014).buffer(-.003),lambda y,z:(front(y,z)[0]-.001,y,z),.0045,'dichtung',1)
    gx=XF+.018; b.box(XF-.06,-gy,.55,XF-.055,gy,.80,'black')
    for z,h_ in((.822,.034),(.549,.013)): b.box(XF-.03,-gy-.012,z-h_/2,gx+.012,gy+.012,z+h_/2,'chrome')
    for s in(-1,1): b.box(XF-.03,s*(gy+.004)-.009,.545,gx+.008,s*(gy+.004)+.009,.82,'chrome')
    for k in range(7): z=.576+k*.0325; b.box(XF-.04,-gy,z-.003,gx-.004,gy,z+.003,'chrome'); b.box(XF-.05,-gy,z-.008,gx-.01,gy,z-.003,'kunststoff')
    for k in range(-5,6): b.box(XF-.05,k*.06-.0025,.555,gx-.016,k*.06+.0025,.795,'kunststoff')
    b.cbox(gx+.001,0,.68,.012,.04,.052,'kunststoff')
    # Heck: Leuchten, Klappe, Schild
    yh=wid(XR)-rk; HO=[SB(s*.55-.165,.60,s*.55+.165,.765) for s in(-1,1)]; zh=belt(XR)-rk-.018; haut(b,SB(-yh-.002,.36,yh+.002,zh).difference(unary_union([rund(q,.012) for q in HO])),heck,GE,.034,1,(-1,0,0),.03); rail(b,[(XR-.003,y,.565) for y in(-.36,.36)],.003,'black',5); [rail(b,[(XR-.003,s*.362,.565),(XR-.003,s*.362,zh)],.003,'black',5) for s in(-1,1)]
    for s in(-1,1):
        y0,y1=s*.55-.163,s*.55+.163
        for a,c,m in((.685,.763,'ruecklicht'),(.602,.683,None)):
            if m: T_=[(y0,y1,m)]
            else: ym_=s*.55+s*.02; T_=[(min(ym_,s*.55+s*.163),max(ym_,s*.55+s*.163),'blinkglas'),(min(ym_,s*.55-s*.163),max(ym_,s*.55-s*.163),'rueckfahr')]
            for p,q,mm in T_: grid(b,lambda y,z:(XR-.004-.010*(1-((2*(z-a)/(c-a)-1))**6)*(1-(2*(y-p)/(q-p)-1)**12),y,z),lin(p,q,16),lin(a,c,8),mm,True); b.box(XR+.03,p,a,XR+.035,q,c,'reflektor')
        saum(b,rund(HO[(s+1)//2],.012),heck,.005,'dichtung',1)
    b.M=O@Matrix.Translation((XR-.004,0,.845)); b.lathe([(.013,0),(.011,.0)],'chrome',12) if 0 else None; b.M=O
    b.cbox(XR-.008,0,.665,.008,.40,.15,'plate'); b.quad((XR-.0135,.195,.592),(XR-.0135,-.195,.592),(XR-.0135,-.195,.738),(XR-.0135,.195,.738),'tt_schild'); b.cbox(XF+.155,0,.415,.006,.31,.155,'plate'); b.quad((XF+.1595,-.15,.342),(XF+.1595,.15,.342),(XF+.1595,.15,.488),(XF+.1595,-.15,.488),'tt_schild')
    # Stossstangen: Metall mit schwarzen Ecken und Gummilippe
    for e,s in((XF,1),(XR,-1)):
        y_=W+.012; pa=[(e+s*(.135-.02*(y/y_)**2),y) for y in lin(-.70,.70,24)]; ec=lambda q:[(e+s*(.045+.07*math.cos(a)),q*(.70+.10*math.sin(a))) for a in lin(0,math.pi/2,10)]+[(e-s*t,q*(.80-.012*max(0,t-.10)/.09)) for t in lin(-.03,.19,8)]
        pr=[(-.13,.535),(-.012,.545),(0,.535),(.004,.50),(0,.485)]; pk=[(0,.485),(.010,.478),(.012,.43),(.006,.40),(-.13,.395)]; P=pa if s<0 else pa[::-1]; leiste(b,P,pr,'chrome'); leiste(b,P,pk,'kunststoff')
        for q in(-1,1): E_=ec(q); E_=E_ if (q*s<0) else E_[::-1]; leiste(b,E_,[(-.10,.542),(-.006,.549),(.002,.543),(.006,.53),(.008,.5),(.012,.478),(.012,.43),(.006,.4),(-.10,.392)],'kunststoff')
        for q in(-.42,.42): b.cbox(e+s*.04,q,.47,.14,.05,.07,'black')
    # Innenraum
    st='sitz_auto'; sitz(b,.02,.34,.5,st); sitz(b,.02,-.34,.5,st); sitz(b,-.80,0,1.22,st,False); b.box(-1.4,-.68,.24,.62,.68,.27,'black'); b.box(-1.42,-.66,.86,-1.02,.66,.885,'innen')
    grid(b,lambda t,y:(.50+.26*t,y,.885+.055*math.sin(math.pi*min(1,t*1.1))-.03*t+(.035*math.exp(-((y-.34)/.17)**2)*(1-t))),lin(0,1,8),lin(-.68,.68,30),'kunststoff'); b.box(.49,-.68,.55,.51,.68,.9,'kunststoff'); b.box(.6,-.68,.3,.62,.68,.9,'black')
    b.M=O@Matrix.Translation((.36,.34,.86))@Matrix.Rotation(-1.05,4,'Y'); rail(b,[(.185*math.cos(a),.185*math.sin(a),0) for a in lin(0,TAU,36)],.0125,'kunststoff',8); [rail(b,[(0,0,-.03),(.18*math.cos(a),.18*math.sin(a),0)],.012,'kunststoff',6) for a in(math.pi/2+.2,-math.pi/2-.2,math.pi)]; b.lathe([(0,-.05),(.05,-.045),(.05,-.01),(0,0)],'kunststoff',16); b.tube([(0,0,-.03),(0,0,-.3)],.025,'black',8); b.M=O
    p=sch(1)(0,.86); rail(b,[(p[0]-.03,0,p[2]),(p[0]-.06,0,p[2]-.03)],.007,'kunststoff',6); b.cbox(p[0]-.07,0,p[2]-.05,.02,.22,.058,'kunststoff')
    for sd in(1,-1): grid(b,lambda x,z:(x,sd*(seite(x,z)[1]-.05),z),lin(-1.2,.7,8),lin(.27,.9,5),'innen',sd>0)
    b.tube([(-1.8,.38,.22),(-2.06,.4,.215),(-2.12,.4,.21)],.021,'rost',10)
    rail(b,[(.62,-.70,.94),(.50,-.705,1.45),(.40,-.71,1.75)],.0022,'chrome',5)
    if traeger: # Dachgepaecktraeger wie bei vielen aegyptischen Taxis
        for x in(.08,-.62): rail(b,[(x,-.6,ZT+.01),(x,-.57,ZT+.13),(x,.57,ZT+.13),(x,.6,ZT+.01)],.011,'eisen_tt',8)
        for y in(-.52,-.26,0,.26,.52): rail(b,[(.22,y,ZT+.145),(-.78,y,ZT+.145)],.008,'eisen_tt',7)
        rail(b,[(.22,-.55,ZT+.20),(.22,.55,ZT+.20),(-.78,.55,ZT+.20),(-.78,-.55,ZT+.20),(.22,-.55,ZT+.20)],.01,'eisen_tt',8); [rail(b,[(x,y,ZT+.13),(x,y,ZT+.2)],.008,'eisen_tt',6) for x in(.22,-.28,-.78) for y in(-.55,.55)]
    if taxi:
        for sd in(1,-1): # Taxinummer auf der Vordertuer
            q=[seite(x,z) for x,z in((.10,.50),(.46,.50),(.46,.70),(.10,.70))]; b.add([(p[0],sd*(p[1]+.004),p[2]) for p in q],[(0,1,2,3) if sd<0 else(1,0,3,2)],'taxi_nr')
    return b
def labeluv(me):
    l=me.uv_layers['UVMap'].data
    for p in me.polygons:
        if me.materials[p.material_index].name in('tt_schild','taxi_nr'):
            for i,q in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): l[i].uv=q
def materialien():
    from mats import N,h; import tuktuk2,os,bpy,schrift; from PIL import Image,ImageDraw
    tuktuk2.lack('lack_auto',None,1.1,0,1.); tuktuk2.lack('lack_gelb','#c78300',1.1,0,1.); tuktuk2.lack('lack_schwarz','#0c0c0d',.9,0,1.)
    ob=lambda s:s.n('ShaderNodeTexCoord').outputs['Object']
    for n,c0,ro,me,k in(('felge_hell','#a9a48f',.42,.1,1.),('sitz_auto','#2a2624',.75,0,.3),('himmel','#b9b0a0',.9,0,.2)): s=N(n); o=ob(s); c,r_,m=tuktuk2.dreck(s,h(c0),o,ro,k); s.pbr(c,r_,s.bump(s.noise(o,200,2),.2,.002),me)
    s=N('spiegel'); s.pbr(h('#d5dadd'),.03,None,1.); s=N('reflektor'); s.pbr(h('#d9dcdd'),.16,None,1.)
    for n,c in(('ruecklicht','#a80d08'),('blinkglas','#e07812'),('rueckfahr','#d9d6cf')):
        s=N(n); o=ob(s); x=s.n('ShaderNodeSeparateXYZ',{0:o}).outputs; w=s.math('ADD',s.math('SINE',s.math('MULTIPLY',x[1],700.)),s.math('SINE',s.math('MULTIPLY',x[2],700.))); p=s.pbr(h(c),.08,s.n('ShaderNodeBump',{'Height':w,'Strength':.25,'Distance':.002}).outputs[0],0.,**{'Coat Weight':1.,'Coat Roughness':.03}); p.inputs['Transmission Weight'].default_value=.45; p.inputs['IOR'].default_value=1.3
    s=N('autoglas'); o=ob(s); g=s.n('ShaderNodeBsdfGlossy',{'Roughness':.015,'Color':(1,1,1,1)}); tr=s.n('ShaderNodeBsdfTransparent',{'Color':(.70,.76,.73,1)}); di=s.n('ShaderNodeBsdfDiffuse',{'Color':h('#a99c88')}); L=s.n('ShaderNodeFresnel',{'IOR':1.5}); m1=s.n('ShaderNodeMixShader',{0:s.math('MULTIPLY',L.outputs[0],.85),1:tr.outputs[0],2:g.outputs[0]}); st=s.math('ADD',.03,s.math('MULTIPLY',s.ramp(s.noise(o,4,8,.7),.42,.8),.14)); m2=s.n('ShaderNodeMixShader',{0:st,1:m1.outputs[0],2:di.outputs[0]}); au=[x for x in s.t.nodes if x.type=='OUTPUT_MATERIAL'] or [s.n('ShaderNodeOutputMaterial')]; s.t.links.new(m2.outputs[0],au[0].inputs[0])
    HG=os.path.dirname(os.path.abspath(__file__)); im=Image.new('RGBA',(900,500),'#e8e3d400'); d=ImageDraw.Draw(im); schrift.txt(d,(20,10,880,220),'أجرة الإسكندرية','Amiri-Bold.ttf','#e8e3d4',170,2,'#e8e3d4'); schrift.txt(d,(20,240,880,490),'٣٨١٥','Amiri-Bold.ttf','#e8e3d4',230,3,'#e8e3d4'); im.save(HG+'/tex/taxi_nr.png')
    s=N('taxi_nr'); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=bpy.data.images.load(HG+'/tex/taxi_nr.png',check_existing=True)); p=s.pbr(t.outputs[0],.5); s.t.links.new(s.math('MULTIPLY',t.outputs[1],s.math('SUBTRACT',1,s.math('MULTIPLY',s.ramp(s.noise(ob(s),30,8,.7),.5,.62),.7))),p.inputs['Alpha'])
