"""Tuktuk, zweite Fassung: Form und Proportionen nach Fotos der ueblichen Bauart, ohne Marke und Logo. x = vorne, z = oben, Meter.
Formvorlage: Biswarup Ganguly, Wikimedia Commons, CC BY 3.0 (Three-wheeler, New Delhi 2014-05-06 0889)."""
import math,random,numpy as np
from mathutils import Matrix,Vector,noise
from mb import MB
from tuktuk import grid,lin,rail,rrect,rpath,TAU
import cars
R=.215; AX=.98; HX=-1.0; XD=.38
def kurve(P):
    z=np.array([p[0] for p in P]); v=np.array([p[1] for p in P]); g=np.linspace(z[0]-.1,z[-1]+.1,600); f=np.interp(g,z,v); k=np.hanning(61); k/=k.sum(); q=np.convolve(np.pad(f,30,'edge'),k,'valid'); return lambda t:float(np.interp(t,g,q))
XF=kurve([(.25,.60),(.35,.70),(.5,.83),(.7,.94),(.9,1.0),(1.03,1.005),(1.12,.975),(1.3,.89),(1.55,.775),(1.64,.76),(1.7,.70)]); WF=kurve([(.25,.40),(.35,.49),(.5,.565),(.7,.605),(1.,.62),(1.3,.61),(1.6,.575),(1.7,.53)]); NF=kurve([(.25,2.),(.6,2.25),(1.,2.55),(1.3,2.9),(1.7,3.)])
def front(y,z,o=0.):
    w=WF(z); n=NF(z); q=min(.9999,abs(y)/w); x=XD+(XF(z)-XD)*(1-q**n)**(1/n); return Vector((x+o,y,z))
def fn(y,z):
    e=.004; a=front(y+e,z)-front(y-e,z); c=front(y,z+e)-front(y,z-e); n=a.cross(c).normalized(); return n if n.x>0 else -n
def schale(a,z):
    w=WF(z); n=NF(z); c,s=max(0,math.cos(a)),math.sin(a); return XD+(XF(z)-XD)*c**(2/n),w*math.copysign(abs(s)**(2/n),s),z
def ss(x,a,b): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def ztop(x): return .37+.37*ss(x,.22,.12)*(1-ss(x,-.1,-.2))+.53*ss(x,-.48,-.66) if x<.3 else .37
def rad(b,x,y,sd):
    O=b.M; b.M=O@Matrix.Translation((x,y,R))@Matrix.Rotation(-sd*math.pi/2,4,'X'); h=.053; f=R*.6
    ring=lambda P,m,n=56:grid(b,lambda a,i:(P[i][0]*math.cos(a),P[i][0]*math.sin(a),P[i][1]),lin(0,TAU,n),range(len(P)),m)
    ring([(f*.97,-h*.85),(f,-h),(R*.8,-h*1.08),(R*.95,-h*.9),(R*.992,-h*.62),(R,-h*.3),(R,h*.3),(R*.992,h*.62),(R*.95,h*.9),(R*.88,h*1.05),(R*.8,h*1.1),(R*.7,h*1.03),(f*1.02,h*.85)],'tyre')
    for q_ in(-.62,-.21,.21,.62): ring([(R*.999-abs(q_)*.004,h*q_-.0022),(R*1.0025-abs(q_)*.005,h*q_),(R*.999-abs(q_)*.004,h*q_+.0022)],'black')
    for k in range(64):
        a=k/64*TAU
        for e in(-1,1): b.cbox((R*.9775)*math.cos(a),(R*.9775)*math.sin(a),e*h*.8,.012,.0035,.016,'black',rz=a)
    ring([(f*1.03,h*.8),(f*1.0,h*.95),(f*.95,h*.93),(f*.92,h*.6),(f*.88,h*.12),(f*.8,h*.02),(f*.62,h*.3),(f*.45,h*.5),(f*.36,h*.42),(f*.3,h*.42),(.001,h*.42)],'felge')
    b.lathe([(f*.31,h*.4),(f*.3,h*.85),(f*.24,h*1.0),(0,h*1.04)],'felge',28)
    for k in range(4): a=k/4*TAU+.4; b.lathe([(.0095,h*.4),(.0095,h*.72),(.006,h*.78),(0,h*.78)],'chrome',6,(f*.44*math.cos(a),f*.44*math.sin(a),0))
    for k in range(8): a=k/8*TAU; b.lathe([(.011,h*.19),(0,h*.2)],'black',12,(f*.72*math.cos(a),f*.72*math.sin(a),0))
    b.M=O
def tuktuk(deko=1,seed=0):
    b=MB(); r=random.Random(seed); LK='lack_tt'; O=b.M
    # Raeder: Stahlfelge, Profilbloecke
    for x,y,sd in((AX,0,1),(AX,0,-1),(HX,.545,1),(HX,-.545,-1)):
        rad(b,x,y,sd)
    # Vorderschale mit Scheibe
    A=[math.asin(max(-1,min(1,t)))*(1 if abs(t)<1 else 1) for t in np.sin(np.linspace(-math.pi/2,math.pi/2,170))]; Z=lin(.26,1.63,184); sb=rrect(0,1.325,1.07,.47,.09)
    def drin(y,z,cx=0,cz=1.325,w=1.07,h=.47,rd=.09): dx=max(0,abs(y-cx)-(w/2-rd)); dz=max(0,abs(z-cz)-(h/2-rd)); return math.hypot(dx,dz)<rd
    grid(b,schale,A,Z,lambda i,j,P:'scheibe_tt' if drin((P[i][j][1]+P[i+1][j+1][1])/2,(P[i][j][2]+P[i][j+1][2])/2) else LK,False)
    grid(b,lambda a,z:(lambda p:(p[0]-.02,p[1]*.965,p[2]))(schale(a,z)),A[::3],[z for z in Z[::3] if z<1.58],lambda i,j,P:None if drin(P[i][j][1],P[i][j][2],0,1.325,1.04,.44) else 'innen',True)
    q=[front(y,z,.004) for y,z in sb]; q2=[]; 
    for i in range(len(sb)):
        (y0,z0),(y1,z1)=sb[i],sb[(i+1)%len(sb)]; n=max(1,int(math.hypot(y1-y0,z1-z0)/.03)); q2+=[tuple(front(y0+(y1-y0)*k/n,z0+(z1-z0)*k/n,.003)) for k in range(n)]
    rail(b,q2+[q2[0]],.0145,'dichtung',8); 
    for sd in(-1,1): rail(b,[tuple(front(sd*.33,z,.004)) for z in lin(1.095,1.555,10)],.007,'dichtung',6)
    rail(b,[schale(a,.262) for a in A[::4]],.012,'dichtung',6)
    for sd in(-1,1): rail(b,[schale(sd*math.pi/2,z) for z in Z[::6]],.014,'dichtung',8)
    b.add([schale(a,.265) for a in A[::4]],[tuple(range(len(A[::4])))[::-1]],'black')
    # Zierlinie und Sicke unter der Scheibe
    for z,m,rr in((1.035,'dichtung',.006),): rail(b,[tuple(Vector(schale(a,z))+Vector((.002*math.cos(a),.002*math.sin(a),0))) for a in A[2:-2:2]],rr,m,6)
    grid(b,lambda a,z:(lambda p:(p[0]+.0025*math.cos(a),p[1]+.0025*math.sin(a),p[2]))(schale(a,z)),A,(.955,.975,.995),'streif')
    # schwarze Mittelblende mit Lueftungsschlitzen
    def blende(u,z): t=(z-.47)/.5; w=.062+.05*(1-t)**1.6; y=u*w; p=front(y,z,.028*(1-u**4)**.5*min(1,(1-t)*9)*min(1,t*9+.3)+.002); return tuple(p)
    grid(b,blende,lin(-1,1,14),lin(.47,.97,26),'kunststoff')
    for k in range(7): z=.6+k*.022; rail(b,[tuple(front(y,z,.031)) for y in(-.05,0,.05)],.0045,'black',5)
    for sd in(-1,1): p=front(sd*.2,.93); n=fn(sd*.2,.93); b.M=O@Matrix.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4(); b.lathe([(.017,0),(.017,.008),(.011,.014),(0,.016)],'chrome',14); b.M=O
    # Blinker seitlich, Kennzeichen
    for sd in(-1,1):
        p=front(sd*.47,.885); n=fn(sd*.47,.885); b.M=O@Matrix.Translation(p)@n.to_track_quat('X','Z').to_matrix().to_4x4(); b.cbox(.008,0,0,.03,.19,.082,'dichtung'); b.cbox(.022,0,0,.03,.17,.064,'indicator'); b.M=O
    p=front(-.0,1.0); b.cbox(p.x+.02,-.0,1.005,.008,.25,.115,'plate',ry=.12); b.quad((p.x+.034,-.12,.95),(p.x+.034,.12,.95),(p.x+.022,.12,1.06),(p.x+.022,-.12,1.06),'tt_schild')
    # Kotfluegel, Gabel, Scheinwerfer mit Buegel
    F=R+.05; kf=lambda a,v,o=0:(AX+(F+o-.022*v*v)*math.cos(a),v*(.098+.012*math.sin(a)),R+(F+o-.022*v*v)*math.sin(a)+.02)
    grid(b,kf,lin(.52,2.75,30),lin(-1,1,12),LK); grid(b,lambda a,v:kf(a,v,-.006),lin(.52,2.75,30),lin(-1,1,12),'black',True); [rail(b,[kf(a,sd) for a in lin(.52,2.75,30)],.006,LK,6) for sd in(-1,1)]; grid(b,lambda a,v:(kf(a,v,.004)[0]-.02*(a-2.6),v*.1,kf(a,v)[2]-.0),lin(2.6,3.35,8),(-1,0,1),'gummi'); grid(b,lambda a,v:(kf(a,v,.004)[0]-.02*(a-2.6),v*.1,kf(a,v)[2]-.0),lin(2.6,3.35,8),(-1,0,1),'gummi',True)
    b.box(AX+.08,-.13,.485,AX+.24,.13,.5,LK); rail(b,[(AX+.1,-.15,.5),(AX+.235,-.14,.5),(AX+.262,-.08,.5),(AX+.262,.08,.5),(AX+.235,.14,.5),(AX+.1,.15,.5)],.011,'chrome',8); rail(b,[(AX+.1,-.15,.53),(AX+.235,-.14,.53),(AX+.262,-.08,.53),(AX+.262,.08,.53),(AX+.235,.14,.53),(AX+.1,.15,.53)],.008,'chrome',8)
    b.M=O@Matrix.Translation((AX+.15,0,.63))@Matrix.Rotation(math.pi/2+.06,4,'Y'); b.lathe([(0,-.17),(.05,-.16),(.085,-.1),(.094,-.03),(.094,0)],'kunststoff',30); b.lathe([(.09,-.01),(.101,.0),(.101,.018),(.09,.026),(.083,.02)],'chrome',34); b.lathe([(.086,.012),(.07,-.03),(.045,-.06),(.02,-.072),(0,-.072)],'chrome',34); b.lathe([(0,-.05),(.012,-.045),(.014,-.03),(0,-.018)],'birne',12); b.lathe([(.086,.014),(.07,.028),(.04,.038),(0,.041)],'streuglas',40); b.M=O
    for sd in(-1,1): rail(b,[(AX+.02,sd*.1,.5),(AX+.12,sd*.125,.62),(AX+.2,sd*.115,.72),(AX+.235,sd*.05,.765),(AX+.24,0,.77)],.007,'chrome',7); rail(b,[(AX,sd*.085,R),(AX-.1,sd*.1,.36),(AX-.13,sd*.075,.5)],.02,'eisen_tt',8)
    rail(b,[(AX-.13,0,.4),(AX-.2,0,.75)],.032,'black',10); rail(b,[(AX-.02,-.075,R+.02),(AX-.09,-.1,.42)],.026,'gummi',10)
    # Seiten- und Heckblech aus einem Stueck: Einstiege, Mittelwand, Radlauf
    W=.62; path=rpath(XD+.02,-1.33,W,.11); path=[p for k,p in enumerate(path)]; L=len(path); V=lin(0,1,34); ra=.272
    def blech(i,t,o=0.):
        x,y=path[i]; hi=ztop(x); z=.275+(hi-.275)*t; q=(z-.275)/.62; f=1-.05*(1-min(1,q*3.2))**2-.02*max(0,q-.75)/.25; X=x if x>-1.15 else -1.15+(x+1.15)*(1-.04*(1-min(1,q*2.5))); si=0
        if x<-.62:
            for zr in(.60,.69,.78): si+=.009*math.exp(-((z-zr)/.012)**2)
        s=math.copysign(1,y) if abs(y)>.3 else 0; return X-(si if not s and x<-1.2 else 0)+(o if not s else 0),y*f+s*(si-o),z
    weg=lambda P,i,j:min(math.hypot(P[a][e][0]-HX,P[a][e][2]-R) for a in(i,i+1) for e in(j,j+1))<ra and abs(P[i][j][1])>.4
    grid(b,blech,range(L),V,lambda i,j,P:None if weg(P,i,j) else LK,True); grid(b,lambda i,t:blech(i,t,.012),range(L),V[::3],lambda i,j,P:None if weg(P,i,j) else 'innen',False); rail(b,[blech(i,1,.004) for i in range(L)],.011,LK,8); rail(b,[blech(i,0,.004) for i in range(L)],.01,'black',6)
    for sd in(-1,1):
        def bogen(a,v): d=ra-.004+.03*math.sin(v*math.pi/2); return HX+d*math.cos(a)*1.02,sd*(.592+.085*math.cos((1-v)*math.pi/2*.0+v*math.pi/2)*1.0+.0),R+d*math.sin(a)
        AA=lin(-.25,math.pi+.2,30); grid(b,lambda a,v:(HX+(ra+.035*v)*math.cos(a),sd*(.69-.1*v**2.2),R+(ra+.035*v)*math.sin(a)),AA,lin(0,1,8),LK,sd>0); grid(b,lambda a,y:(HX+(ra-.003)*math.cos(a),sd*y,R+(ra-.003)*math.sin(a)),AA,(.69,.55,.4),'black',sd>0); rail(b,[(HX+ra*math.cos(a),sd*.69,R+ra*math.sin(a)) for a in AA],.007,LK,6)
        rail(b,[(HX+.2,sd*.665,.545),(HX+.05,sd*.7,.548),(HX-.25,sd*.7,.548),(HX-.37,sd*.64,.548)],.02,'chrome',10); b.box(-1.34,sd*.55-.07,.1,-1.33,sd*.55+.07,.3,'gummi'); b.box(-1.3,sd*.4-.01,.3,-.7,sd*.4+.01,.56,'black')
        b.box(-.42,sd*.5-.05,.255,.33,sd*.5+.1,.272,'eisen_tt')
    b.box(-1.28,-.57,.25,.56,.57,.262,'black'); b.box(-.6,-.55,.262,.56,.55,.27,'gummi')
    # Verdeck: Kunstleder ueber drei Buegeln, durchhaengend, mit Falten
    def dach(x,t):
        xc=-1.05; s=max(0,(xc-x)/.31); k=max(0,1-s**4)**.25 if s<1 else 0; v=min(1,max(0,(x-.36)/.52)); w=.628*k*max(0,1-v**2.7)**(1/2.5); low=.875+(1.50-.875)*ss(x,-.66,-.585)+.085*ss(x,.38,.66); top=1.725-.035*ss(x,.35,.88)-.03*ss(x,-.7,-1.1); zt=low+(top-low)*k*max(.0,1-v**5)**.45; n=3.6; y=w*max(0,math.cos(t))**(2/n); z=low+(zt-low)*max(0,math.sin(t))**(2/n)
        bo=abs(math.sin((x-.36)*math.pi/.5)); ru=1-ss(x,.4,.6); d=.017*bo*math.sin(t)**2*ru; f=(noise.noise(Vector((x*2.6,t*1.3,3.)))*.013*(1-.5*(1-bo))+.0035*math.sin(x*34+3*noise.noise(Vector((x*3,t*3,1.))))*ss(t,.6,.0)*bo)*(.25+.75*ru); return x,y*(1+f*.9)+f*.4*math.cos(t)*(1 if v<1 else 0),z-d+f*math.sin(t)
    X=[.36+.52*math.sin(a) for a in lin(math.pi/2,0,40)]+lin(.35,-.575,60)+lin(-.585,-.66,8)+lin(-.675,-1.05,18)+[-1.05-.309*math.sin(a) for a in lin(.05,math.pi/2,26)]; T=lin(0,math.pi/2,40)
    for sd in(1,-1):
        grid(b,lambda x,t:(lambda p:(p[0],sd*p[1],p[2]))(dach(x,t)),X,T,'vinyl',sd<0); grid(b,lambda x,t:(lambda p:(p[0],sd*p[1]*.982,p[2]-.012))(dach(x,t)),X[:128:2],T[::2],'innen',sd>0); rail(b,[(lambda p:(p[0],sd*p[1],p[2]))(dach(x,0)) for x in X[:128]],.0085,'vinyl_naht',7)
        for x in(.34,-.14,-.6): rail(b,[(lambda p:(p[0],sd*(p[1]+.002),p[2]+.002))(dach(x,t)) for t in T],.006,'vinyl_naht',6)
        rail(b,[(-.6,sd*.585,1.52),(-.585,sd*.59,.7)],.015,'eisen_tt',8); rail(b,[(.02,sd*.585,1.66),(.02,sd*.585,.74)],.009,'eisen_tt',7)
        for z in(.95,1.12,1.29,1.44): p=dach(-.67,0); b.lathe([(.009,0),(.009,.005),(0,.007)],'chrome',10,(0,0,0)) if 0 else None
    for x in(.34,-.14,-.6): Q=[dach(x,t) for t in T[::3]]; rail(b,[(p[0],p[1]*.965,p[2]-.03) for p in Q]+[(p[0],-p[1]*.965,p[2]-.03) for p in Q[::-1][1:]],.012,'eisen_tt',7)
    # Heck: Fenster, Spruch, Leuchten, Motorklappe, Auspuff
    q=rrect(0,1.3,.74,.27,.09); hx=-1.366; b.add([(hx,y,z) for y,z in q][::-1],[tuple(range(len(q)))],'folie'); rail(b,[(hx,y,z) for y,z in q]+[(hx,q[0][0],q[0][1])],.009,'vinyl_naht',6); b.quad((hx-.004,.42,.91),(hx-.004,-.42,.91),(hx-.004,-.42,1.11),(hx-.004,.42,1.11),'tt_heck')
    for sd in(-1,1): b.cbox(-1.34,sd*.5,.73,.03,.115,.19,'dichtung'); b.cbox(-1.357,sd*.5,.765,.03,.095,.09,'taillight'); b.cbox(-1.357,sd*.5,.685,.03,.095,.055,'indicator')
    for k in range(9): b.cbox(-1.338,0,.40+.022*k,.016,.62,.008,'black',ry=.5)
    b.cbox(-1.346,0,.74,.012,.34,.17,'plate'); b.quad((-1.3535,.168,.657),(-1.3535,-.168,.657),(-1.3535,-.168,.823),(-1.3535,.168,.823),'tt_schild'); b.tube([(-1.1,.25,.25),(-1.25,.27,.23),(-1.42,.27,.23)],.022,'rost',10); rail(b,[(-1.22,-.6,.33),(-1.37,-.52,.33),(-1.41,-.3,.33),(-1.41,.3,.33),(-1.37,.52,.33),(-1.22,.6,.33)],.018,'chrome',8)
    # Innenraum
    def polster(x0,x1,y0,y1,z0,z1,m):
        def f(u,v): n=.008*noise.noise(Vector((u*5+x0*9,v*7,z0))); k=math.sin(v*math.pi*7)**2; return x0+(x1-x0)*u,y0+(y1-y0)*v,z0+(z1-z0)*(1-(2*u-1)**6)**.4*(1-(2*v-1)**10)**.4*(.94+.06*k)+n
        E_=lambda n:[.5-.5*math.cos(a) for a in lin(0,math.pi,n)]; grid(b,f,E_(16),E_(48),m)
    polster(-1.24,-.62,-.55,.55,.5,.66,'sitz_tt'); b.box(-1.22,-.54,.31,-.64,.54,.54,'black'); polster(.0,.36,-.3,.3,.52,.64,'sitz_tt'); b.box(.03,-.27,.31,.33,.27,.54,'black')
    b.M=O@Matrix.Translation((-1.15,0,.66))@Matrix.Rotation(-math.pi/2+.18,4,'Y'); polster(0,.5,-.55,.55,-.02,.1,'sitz_tt'); b.M=O@Matrix.Translation((-.03,0,.72))@Matrix.Rotation(-math.pi/2+.1,4,'Y'); polster(0,.26,-.24,.24,-.02,.05,'sitz_tt'); b.M=O
    rail(b,[(-.1,-.56,.41),(-.1,-.56,.98),(-.1,.56,.98),(-.1,.56,.41)],.014,'eisen_tt'); b.box(-.115,-.56,.31,-.1,.56,.72,'innen')
    grid(b,lambda x,y:(x,y*WF(1.05)*.93,1.05-.02*(1-abs(y))),lin(.72,.95,4),lin(-1,1,10),'kunststoff')
    b.M=O@Matrix.Translation((-.06,0,-.04))
    rail(b,[(.57,-.27,.968),(.56,-.2,.985),(.55,-.08,.99),(.55,.08,.99),(.56,.2,.985),(.57,.27,.968)],.013,'chrome'); [rail(b,[(.57,sd*.26,.969),(.53,sd*.43,.955)],.019,'gummi') for sd in(-1,1)]; rail(b,[(.55,0,.98),(.8,0,.42)],.026,'black'); b.cbox(.57,0,1.03,.1,.2,.09,'kunststoff',ry=-.5); b.cbox(.515,0,1.045,.008,.15,.05,'tacho',ry=-.5); b.M=O
    # Spiegel, Wischer, Schmuck
    for sd in(-1,1):
        p=schale(sd*1.35,1.12); rail(b,[(p[0],p[1],1.1),(p[0]+.05,sd*.68,1.13),(p[0]+.04,sd*.74,1.2)],.0065,'black',7); b.M=O@Matrix.Translation((p[0]+.04,sd*.755,1.26))@Matrix.Rotation(sd*.25,4,'Z')@Matrix.Diagonal((.35,1,1.2,1)); b.lathe([(0,-.07),(.045,-.06),(.068,-.03),(.072,0),(.068,.03),(.045,.06),(0,.07)],'kunststoff',22); b.M=O; b.cbox(p[0]+.012,sd*.755,1.26,.006,.115,.13,'chrome',rz=sd*.25)
    rail(b,[tuple(front(.02,1.055,.03)),tuple(front(-.06,1.16,.022)),tuple(front(-.24,1.4,.016))],.0055,'black',6); rail(b,[tuple(front(-.02,1.11,.012)),tuple(front(-.17,1.3,.011)),tuple(front(-.33,1.5,.011))],.006,'gummi',6); b.lathe([(.016,0),(.016,.03),(0,.034)],'black',10,tuple(front(.02,1.04,.0)))
    grid(b,lambda y,z:tuple(front(y,z,.006)),lin(-.3,.3,30),(1.503,1.53,1.557),'tt_front')
    if deko:
        for sd in(-1,1):
            for k in range(50): x=.36-k*.0185; p=dach(x,0); b.add([(x-.009,sd*p[1],p[2]-.006),(x+.009,sd*p[1],p[2]-.006),(x+.003,sd*(p[1]+.004),p[2]-.05-.008*(k%2)),(x-.003,sd*(p[1]+.004),p[2]-.05-.008*(k%2))],[(0,1,2,3) if sd<0 else (3,2,1,0)],('cloth0','cloth3')[k%2])
        for k in range(14): b.lathe([(0,-.007),(.007,0),(0,.007)],'perle' if k%3 else 'cloth3',8,(.7,.02*math.sin(k*.4),1.52-.0145*k))
        b.lathe([(0,-.022),(.02,-.01),(.022,0),(.02,.01),(0,.022)],'perle',14,(.7,0,1.3))
    return b
def labeluv(me):
    l=me.uv_layers['UVMap'].data
    for p in me.polygons:
        if me.materials[p.material_index].name=='tt_schild':
            for i,q in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1))): l[i].uv=q
    for p in me.polygons:
        n=me.materials[p.material_index].name
        if n in('tt_heck','tt_front'):
            for i in p.loop_indices: c=me.vertices[me.loops[i].vertex_index].co; l[i].uv=((.42-c.y)/.84,(c.z-.91)/.2) if n=='tt_heck' else ((c.y+.3)/.6,(c.z-1.503)/.054)
def dreck(s,c,o,ro,k=1.):
    from mats import h
    z=s.n('ShaderNodeSeparateXYZ',{0:o}).outputs[2]; lo=s.n('ShaderNodeMath',{0:s.math('DIVIDE',s.math('SUBTRACT',.95,z),.75),1:1.},operation='MINIMUM',use_clamp=True).outputs[0]; n=s.math('ADD',s.math('MULTIPLY',s.noise(o,3.2,9,.72),.8),s.math('MULTIPLY',s.noise(s.map(o,(6,6,1.5)),2.,6),.35)); m=s.math('MULTIPLY',s.ramp(s.math('MULTIPLY',s.math('ADD',lo,.25),n),.34,.85),.6*k); up=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; m=s.math('MAXIMUM',m,s.math('MULTIPLY',s.math('MULTIPLY',s.ramp(up,.2,.95),s.ramp(s.noise(o,7,8,.7),.35,.7)),.3*k)); sp=s.ramp(s.noise(o,60,3,.6),.68,.73); m=s.math('MAXIMUM',m,s.math('MULTIPLY',s.math('MULTIPLY',sp,lo),.8*k))
    return s.mix(m,c,h('#7d6f5c')),s.bw(s.mix(m,(ro,ro,ro,1) if not hasattr(ro,'links') else ro,(.85,.85,.85,1))),m
def lack(name,farbe=None,staub=1.,flick=0.,alt=0.):
    from mats import N,h
    s=N(name); o0=s.n('ShaderNodeTexCoord').outputs['Object']; oi=s.n('ShaderNodeObjectInfo'); zu=s.n('ShaderNodeCombineXYZ',{0:s.math('MULTIPLY',oi.outputs['Random'],37.),1:s.math('MULTIPLY',oi.outputs['Random'],91.)}).outputs[0]; o=s.n('ShaderNodeVectorMath',{0:o0,1:zu},operation='ADD').outputs[0]; c0=h(farbe) if farbe else oi.outputs['Color']
    if flick: c0=s.mix(.35,c0,h('#b7b2a6'))
    c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(o,1.6,5),.35,.7),.22),c0,s.mix(.5,c0,h('#b9b9b0'))); kr=s.math('MAXIMUM',s.ramp(s.noise(s.map(o,(1.2,3,60)),4,3,.6),.7,.73),s.ramp(s.noise(s.map(o,(25,8,2)),5,3,.6),.73,.76)); kr=s.math('MULTIPLY',kr,s.ramp(s.noise(o,2.4,4),.45,.6)); c=s.mix(s.math('MULTIPLY',kr,.45),c,h('#c9ccd0')); ab_=s.ramp(s.noise(o,11,9,.74),.705,.715); c=s.mix(ab_,c,s.mix(s.noise(o,40,3),h('#5a3320'),h('#8f9194')))
    ro0=s.math('ADD',.13,s.math('MULTIPLY',s.noise(o,5,8,.7),.24)); extra=0.
    if alt:
        z=s.n('ShaderNodeSeparateXYZ',{0:o0}).outputs[2]; tief=s.n('ShaderNodeMath',{0:s.math('DIVIDE',s.math('SUBTRACT',.75,z),.6),1:1.},operation='MINIMUM',use_clamp=True).outputs[0]
        gr=s.math('MULTIPLY',s.ramp(s.noise(o,1.9,4,.45),.655,.665),alt); c=s.mix(s.math('MULTIPLY',gr,.8),c,s.mix(s.noise(o,9,5),h('#8d8a84'),h('#77736c'))) # Grundierung, nachgebesserte Stellen
        rn=s.math('ADD',s.noise(o,4.4,11,.74),s.math('MULTIPLY',tief,.085)); rr=s.math('MULTIPLY',s.ramp(rn,.635,.655),alt); rh=s.math('MULTIPLY',s.ramp(rn,.60,.64),.55*alt); c=s.mix(rh,c,h('#7a4a2c')); c=s.mix(rr,c,s.mix(s.noise(o,34,6,.7),h('#3d1d10'),h('#8a4a22')))
        la=s.math('MULTIPLY',s.ramp(s.noise(s.map(o,(5,5,.7)),3.,6,.6),.52,.75),s.math('MULTIPLY',tief,.45*alt)); c=s.mix(la,c,h('#6d5f4c')) # Schlieren
        ro0=s.math('MAXIMUM',ro0,s.math('MAXIMUM',s.math('MULTIPLY',gr,.75),s.math('MULTIPLY',rr,.95))); extra=s.math('MULTIPLY',rr,s.math('SUBTRACT',s.math('MULTIPLY',s.noise(o,40,6),.12),.05))
    c,ro,m=dreck(s,c,o0,ro0,staub); hh=s.math('ADD',s.math('MULTIPLY',s.noise(o,2.6,2,.4),1.),s.math('SUBTRACT',s.math('MULTIPLY',s.noise(o,220,1),.004),s.math('MULTIPLY',ab_,.03))); hh=s.math('ADD',hh,extra) if alt else hh; p=s.pbr(c,ro,s.n('ShaderNodeBump',{'Height':hh,'Strength':.55,'Distance':.02}).outputs[0],0.,**{'Coat Weight':s.math('MULTIPLY',s.math('SUBTRACT',1,s.math('MAXIMUM',m,s.math('MAXIMUM',rr,gr)) if alt else m),.7),'Coat Roughness':.09})
def materialien():
    """Lack mit Beulen, feinen Kratzern, Ausbleichen, Dreck von unten; Kunstleder; Gummi. Alles im Raum des Fahrzeugs, damit es beim Fahren mitwandert"""
    from mats import N,h
    ob=lambda s:s.n('ShaderNodeTexCoord').outputs['Object']
    lack('lack_tt')
    for n,c0,ro,fl in(('vinyl','#19191a',.45,.7),('vinyl_naht','#101011',.5,.3),('sitz_tt','#3b1512',.38,.2)):
        s=N(n); o=ob(s); c,r_,m=dreck(s,s.mix(s.ramp(s.noise(o,3,6),.4,.75),h(c0),tuple(min(1,x*2.1+.01) for x in h(c0)[:3])+(1,)),o,s.math('ADD',ro-.08,s.math('MULTIPLY',s.noise(o,6,6),.2)),.75 if n!='sitz_tt' else .35); nar=s.n('ShaderNodeTexVoronoi',{'Vector':o,'Scale':420.}).outputs[0]; fa=s.math('ABSOLUTE',s.math('SUBTRACT',s.noise(s.map(o,(1,.6,1.4)),5.5,3,.5),.5)); s.pbr(c,r_,s.n('ShaderNodeBump',{'Height':s.math('ADD',s.math('MULTIPLY',nar,.03),s.math('MULTIPLY',s.math('MINIMUM',fa,.06),3.*fl)),'Strength':.6,'Distance':.007}).outputs[0])
    for n,c0,ro,me,k in(('dichtung','#141414',.6,0,.5),('kunststoff','#1b1b1c',.48,0,.6),('innen','#4a4744',.8,0,.5),('felge','#8d9194',.42,.7,1.),('eisen_tt','#1a1a1b',.5,.2,.6)): s=N(n); o=ob(s); c,r_,m=dreck(s,h(c0),o,ro,k); s.pbr(c,r_,s.bump(s.noise(o,160,2),.15,.002),me)
    s=N('tyre'); o=ob(s); c,r_,m=dreck(s,h('#1c1b1a'),o,.86,.9); s.pbr(c,r_,s.bump(s.noise(o,90,4),.4,.003))
    s=N('streuglas'); o=ob(s); w=s.math('SINE',s.math('MULTIPLY',s.n('ShaderNodeSeparateXYZ',{0:o}).outputs[1],520.)); p=s.pbr(h('#f2f6f6'),.03,s.n('ShaderNodeBump',{'Height':w,'Strength':.35,'Distance':.002}).outputs[0]); p.inputs['Transmission Weight'].default_value=1.; p.inputs['IOR'].default_value=1.12
    s=N('birne'); s.pbr(h('#dfe3e4'),.15)
    from PIL import Image,ImageDraw; import os,bpy,schrift
    # acht erfundene Kennzeichen uebereinander, jedes Fahrzeug bekommt zufaellig eines
    HG=os.path.dirname(os.path.abspath(__file__)); ganz=Image.new('RGB',(1000,4000))
    for q,(bu,za,fa) in enumerate((('ط ر','٤٧٢١','#d9761c'),('ق ص ع','٣٩٥','#5fa3c9'),('ر ب ل','٦١٨٤','#5fa3c9'),('س ن','٢٧٣٦','#5fa3c9'),('ع م ط','٨٥٢','#5fa3c9'),('ن ق ر','٩٤١٧','#5fa3c9'),('د ص','١٣٦٨','#5fa3c9'),('ل ج ب','٧٢٩','#5fa3c9'))):
        im=Image.new('RGB',(1000,500),'#e9e9e3'); d=ImageDraw.Draw(im); d.rectangle((0,0,1000,140),fill=fa); schrift.txt(d,(560,15,960,125),'مصر','Amiri-Bold.ttf','#141414',110,0,'#141414'); schrift.txt(d,(40,20,440,120),'EGYPT','Amiri-Bold.ttf','#141414',100,0,'#141414'); schrift.txt(d,(515,170,980,480),bu,'Amiri-Bold.ttf','#141414',250,0,'#141414'); schrift.txt(d,(20,170,485,480),za,'Amiri-Bold.ttf','#141414',250,0,'#141414'); d.line((500,150,500,490),fill='#141414',width=8); d.rectangle((3,3,996,496),outline='#141414',width=9); ganz.paste(im,(0,500*q))
    ganz.save(HG+'/tex/tt_schild.png')
    s=N('tt_schild'); uv=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeUVMap').outputs[0]}).outputs; nr=s.n('ShaderNodeMath',{0:s.math('MULTIPLY',s.n('ShaderNodeObjectInfo').outputs['Random'],7.99)},operation='FLOOR').outputs[0]; ve=s.n('ShaderNodeCombineXYZ',{0:uv[0],1:s.math('DIVIDE',s.math('ADD',s.math('ADD',.004,s.math('MULTIPLY',uv[1],.992)),nr),8.)}).outputs[0]; t=s.n('ShaderNodeTexImage',{'Vector':ve},image=bpy.data.images.load(HG+'/tex/tt_schild.png',check_existing=True)); s.pbr(s.mix(s.math('MULTIPLY',s.ramp(s.noise(ob(s),14,8,.7),.4,.75),.5),t.outputs[0],h('#7d6f5c')),.45)
    s=N('scheibe_tt'); o=ob(s); g=s.n('ShaderNodeBsdfGlossy',{'Roughness':.02,'Color':(1,1,1,1)}); tr=s.n('ShaderNodeBsdfTransparent',{'Color':(.86,.9,.89,1)}); di=s.n('ShaderNodeBsdfDiffuse',{'Color':h('#a99c88')}); L=s.n('ShaderNodeFresnel',{'IOR':1.45}); z=s.n('ShaderNodeSeparateXYZ',{0:o}).outputs[2]; m1=s.n('ShaderNodeMixShader',{0:s.math('MULTIPLY',L.outputs[0],.6),1:tr.outputs[0],2:g.outputs[0]}); st=s.math('ADD',.02,s.math('MULTIPLY',s.ramp(s.noise(o,5,8,.7),.45,.8),.13)); m2=s.n('ShaderNodeMixShader',{0:st,1:m1.outputs[0],2:di.outputs[0]}); au=[x for x in s.t.nodes if x.type=='OUTPUT_MATERIAL'] or [s.n('ShaderNodeOutputMaterial')]; s.t.links.new(m2.outputs[0],au[0].inputs[0])
