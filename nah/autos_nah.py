"""Stufenheck-Limousine der Achtziger fuer das Nahstueck: weiss privat und als Alexandria-Taxi (gelb-schwarz).
Karosserie als glatte Rechenflaeche, jedes Blech einzeln daraus geschnitten: echte Fugen mit Falz, Beulen, Innenraum, Unterboden.
Wagen-Achsen: x laengs (vorn -x), y quer (+y = in Fahrtrichtung rechts), z=0 Fahrbahn, Mitte im Ursprung.
Kennzeichen frei erfunden (beginnen mit Null, gibt es so nicht)."""
from basis import *
import numpy as np, random
import shapely, shapely.geometry as sg
from shapely.geometry.polygon import orient
from scipy.interpolate import PchipInterpolator as Pch
from mathutils.geometry import delaunay_2d_cdt
PI=math.pi
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12)
VR,HR,RA=-1.41,1.012,.322          # Achsen vorn/hinten, Radhausausschnitt
# ---------------------------------------------------------------- Rechenflaeche
S_=Pch([-2.1,-1.9,-1.4,-.8,0,.9,1.3,1.9,2.1],[.806,.824,.862,.893,.898,.901,.905,.890,.880]); S=lambda x:S_(np.clip(x,-2.1,2.1)) # Schulterhoehe
D_=Pch([.05,.15,.22,.30,.42,.56,.70,.762,.776,.87,1.2],[.09,.062,.043,.022,.007,0,.0015,.005,.0085,.0245,.06])
wx=lambda x:.806-.020*np.abs(np.minimum(x,0)/2)**2.4-.027*np.abs(np.maximum(x,0)/2)**2.4
def W(x,z):
    zz=z-(S(x)-.898)*np.clip((z-.3)/.5,0,1); w=wx(x)-D_(np.clip(zz,.05,1.2))
    for a in(VR,HR):
        r=np.hypot(x-a,(z-.272)*1.02); w=w+.007*np.exp(-((r-RA)/.02)**2)+.004*np.exp(-((r-RA)/.07)**2)
    return w
WG=lambda x,z:.738-.262*(z-.9)-.10*np.maximum(z-.9,0)**2-.012*((x-.05)/.85)**2
def smax(a,b,r): return np.minimum(np.maximum(a,b),-r)+np.sqrt(np.maximum(a+r,0)**2+np.maximum(b+r,0)**2)
sst=lambda t:(lambda t:t*t*(3-2*t))(np.clip(t,0,1))
def Hoch(x,y):
    a=np.abs(y); h=S(x)+.026*(1-(a/.74)**2)
    return h+.011*sst((.335-a)/.05)*sst((-x-.95)/.12)+.004*sst((.60-a)/.02)*sst((x-1.26)/.02)*sst((1.93-x)/.02) # Haubenfeld, Deckelfeld
def Xh(y,z): return 1.985-.022*(np.abs(y)/.74)**2.2-.030*np.maximum(z-.60,0)-.30*np.maximum(.50-z,0)**1.0*sst((.5-z)/.05)
def Xv(y,z): return 1.985-.040*(np.abs(y)/.74)**2.2-.10*np.maximum(z-.62,0)-.22*np.maximum(.46-z,0)
def FK(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; s=np.abs(y)-W(x,z); f=smax(smax(s,x-Xh(y,z),.042),-x-Xv(y,z),.05)
    return smax(f,z-Hoch(x,y),.026)
XF=lambda y,z:-.845+.92*(z-.90)+.085*(np.abs(y)/.62)**2.2      # Frontscheibe
XB=lambda y,z:1.205-.84*(z-.90)-.075*(np.abs(y)/.62)**2.2      # Heckscheibe
RO=lambda x,y:1.437-.030*(np.abs(x-.18)/.62)**2.2-.052*(np.abs(y)/.6)**2.4
def FG(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; s=np.abs(y)-WG(x,z); f=smax(smax(s,(XF(y,z)-x)*.74,.030),(x-XB(y,z))*.77,.034); return smax(f,z-RO(x,y),.045)
def strahl(o,d,F,t1):
    a=np.zeros(len(o)); b=np.full(len(o),float(t1)); G=lambda q:F(o+d*q[:,None])
    for _ in range(3): m=(a+b)/2; i=G(m)<0; a=np.where(i,m,a); b=np.where(i,b,m)
    fa,fb=G(a),G(b)
    for _ in range(9): # Regula falsi (Illinois)
        q=fb-fa; m=np.clip(np.where(np.abs(q)>1e-15,b-fb*(b-a)/np.where(np.abs(q)>1e-15,q,1),b),np.minimum(a,b),np.maximum(a,b)); f=G(m); w=f*fb<0; a=np.where(w,b,a); fa=np.where(w,fb,fa*.5); b,fb=m,f
    return o+d*b[:,None],d
# ---------------------------------------------------------------- Karten (u,v) -> Raum
A3=lambda *q:np.stack(np.broadcast_arrays(*q),-1).astype(float)
def bogen(t,R): L=R*PI/2; return np.clip(t/R,0,PI/2),np.maximum(t-L,0) # Winkel, Rest hinter dem Bogen
RE=.06; LE=RE*PI/2; XE=1.918
def k_ecke(q,s):
    """Kotfluegel: Seite, um die Schulter nach oben und um die Wagenecke. u=Laengsmass (q=1 hinten,-1 vorn), v=Hoehe, dann weiter ueber den Bogen"""
    def f(u,v):
        a,ru=bogen(u-XE,RE); xc=np.minimum(u,XE); zt=S(q*xc)-RE; b,rv=bogen(v-zt,RE); zc=np.minimum(v,zt); yc=.70-ru-rv
        return strahl(A3(q*xc,s*yc,zc),A3(q*np.sin(a)*np.cos(b),s*np.cos(a)*np.cos(b),np.sin(b)),FK,.35)
    return f
def k_deckel(q):
    """Haube/Heckdeckel: oben laengs, dann um die Kante nach unten"""
    def f(u,v):
        a,ru=bogen(u-XE,RE); xc=np.minimum(u,XE); return strahl(A3(q*xc,v,S(q*xc)-RE-ru),A3(q*np.sin(a),0*u,np.cos(a)),FK,.35)
    return f
def k_stirn(q): return lambda u,v:strahl(A3(q*1.7+0*u,u,v),A3(q+0*u,0*u,0*u),FK,.6)
_r=.026; _w=[(0,0,0)]+[(_r*a,_r*(1-math.cos(a)),_r*math.sin(a)) for a in np.linspace(.1,1.32,9)]
_e=_w[-1]; _w+=[(_e[0]+.016,_e[1]+.0155,_e[2]+.004)]
for a in np.linspace(.15,1.05,7): _l=_w[9+1]; _w.append((_l[0]+.009*a,_l[1]+.009*(math.sin(a+.25)-math.sin(.25)),_l[2]+.009*(math.cos(.25)-math.cos(a+.25))))
_l=_w[-1]; _w.append((_l[0]+.05,_l[1]+.05*.262,_l[2]+.05)); _w=np.array(_w); W_Y=Pch(_w[:,0],_w[:,1]); W_Z=Pch(_w[:,0],_w[:,2]); WE=_w[-2,0]; WD=_w[-2,1]; WH=_w[-2,2]
def k_seite(s):
    """Tueren: unten Karosserieseite, Absatz an der Guertellinie, oben Fensterrahmen"""
    def f(u,v):
        zs=S(u)-.026; w=v-zs; z=np.where(w<0,v,np.where(w<WE,zs+W_Z(np.clip(w,0,WE)),zs+WH+(w-WE))); y0=W(u,np.minimum(z,zs)); k=(y0-WG(u,zs+WH))/WD
        y=np.where(w<0,y0,np.where(w<WE,y0-k*W_Y(np.clip(w,0,WE)),WG(u,z))); return A3(u,s*y,z),A3(0*u,s+0*u,0*u)
    return f
VB=lambda x:S(x)-.026+WE # v der Fensterunterkante
def k_saeule(q,s):
    """A-/C-Saeule: w<0 Seite, dann um die Ecke zur Scheibe; v=Hoehe"""
    R=.04
    def f(w,z):
        xc=(XB(.62,z)-R if q>0 else -(XF(.62,z)+R)); a,r=bogen(w,R); yc=.0+WG(q*xc,z)-R; x0=xc+np.minimum(w,0)
        return strahl(A3(q*x0,s*(yc-r),z),A3(q*np.sin(a),s*np.cos(a),0*w),FG,.16)
    return f
def k_scheibe(q): return lambda u,v:strahl(A3(.2+0*u,u,v),A3(q+0*u,0*u,0*u),FG,1.4)
def k_dach():
    R=.10; xa,xb,ya=-.29,.70,.50
    def f(u,v):
        t=np.where(u>xb,u-xb,np.where(u<xa,u-xa,0)); a=t/R; b=np.where(np.abs(v)>ya,np.sign(v)*(np.abs(v)-ya),0)/R; n=nrm(A3(np.tan(np.clip(a,-1.45,1.45)),np.tan(np.clip(b,-1.45,1.45)),1+0*u))
        return strahl(A3(np.clip(u,xa,xb),np.clip(v,-ya,ya),1.29+0*u),n,FG,.5)
    return f
# ---------------------------------------------------------------- Beulen
class Beulen:
    def __init__(s,saat,liste=()):
        r=np.random.default_rng(saat); s.k=np.concatenate([r.normal(size=(14,3))*2.6,r.normal(size=(12,3))*7.5]); s.p=r.uniform(0,6.28,26); s.a=np.concatenate([np.full(14,.00042),np.full(12,.00010)]); s.l=liste
    def __call__(s,p):
        d=(np.sin(p@s.k.T+s.p)*s.a).sum(-1)
        for (x,y,z),r,t in s.l: d=d-t*np.exp(-(((p-np.array([x,y,z]))/np.array(r))**2).sum(-1))
        return d
# ---------------------------------------------------------------- Netzsammler mit eigenen Normalen
class Netz:
    def __init__(s,beule=None): s.V=[];s.NN=[];s.F=[];s.M=[];s.UV=[];s.n=0;s.mats=[];s.beule=beule or(lambda p:0)
    def mat(s,m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def dazu(s,V,Nn,F,mat,uv=None):
        F=np.asarray(F); s.V.append(V); s.NN.append(Nn); s.F.append((F+s.n)); s.M+=[s.mat(mat)]*len(F); s.UV.append(V[:,:2]*0 if uv is None else uv); s.n+=len(V)
    def punkt(s,ch,uv,ab=0.):
        O=lambda p,q:(np.asarray(ab(q[:,0],q[:,1]) if callable(ab) else ab+0*q[:,0])+s.beule(p))[:,None]; e=7e-4; k=len(uv); st=np.concatenate([uv,uv+[e,0],uv-[e,0],uv+[0,e],uv-[0,e]]); p,d=ch(st[:,0],st[:,1])
        n=nrm(np.cross(p[k:2*k]-p[2*k:3*k],p[3*k:4*k]-p[4*k:])); n*=np.sign((n*d[:k]).sum(-1,keepdims=True)+1e-9); p=p+np.tile(n,(5,1))*O(p,st); m=nrm(np.cross(p[k:2*k]-p[2*k:3*k],p[3*k:4*k]-p[4*k:])); m*=np.sign((m*n).sum(-1,keepdims=True)+1e-9); return p[:k],m
    def flaeche(s,ch,aussen,mat,loecher=(),g=.02,r=.0025,tief=.016,ab=0.,us=(),vs=(),rand=True,g2=None):
        """Blech: Umriss (u,v) mit Loechern, Kante gerundet (r) und nach innen gefalzt (tief)"""
        P=orient(sg.Polygon(aussen,loecher)); ringe=[dicht(np.array(q.coords)[:-1],g*.7) for q in(P.exterior,*P.interiors)]; R2=[]; E=[]; o=0
        for q in ringe: n2=linksnormale(q); R2.append(q+n2*r); E+=[(o+i,o+(i+1)%len(q)) for i in range(len(q))]; o+=len(q)
        rr=np.concatenate(R2); x0,y0,x1,y1=P.bounds; gu,gv=(g2 or(g,g)); U=np.unique(np.concatenate([np.arange(x0+gu/2,x1,gu),us])); Vv=np.unique(np.concatenate([np.arange(y0+gv/2,y1,gv),vs])); X,Y=np.meshgrid(U,Vv); X=X.ravel(); Y=Y.ravel()
        Pi=P.buffer(-r-min(gu,gv)*.3); i=shapely.contains_xy(Pi,X,Y); pts=np.concatenate([rr,np.stack([X[i],Y[i]],1)])
        v,_,f,*_=delaunay_2d_cdt([Vector(q) for q in pts],E,[],0,1e-6,False); v=np.array([tuple(q) for q in v]); f=np.array([q for q in f if len(q)==3]); c=v[f].mean(1); PP=P.buffer(-r*.9); f=f[shapely.contains_xy(PP,c[:,0],c[:,1])]
        p,n=s.punkt(ch,v,ab); a=np.cross(p[f[:,1]]-p[f[:,0]],p[f[:,2]]-p[f[:,0]]); fl=(a*n[f[:,0]]).sum(1)<0; f[fl]=f[fl][:,::-1]; s.dazu(p,n,f,mat,v)
        if not rand: return
        for q in ringe:
            n2=linksnormale(q); k=len(q); Pk=[];Nk=[]
            for t in np.linspace(0,PI/2,4):
                uv=q+n2*r*(1-math.sin(t)); p,n=s.punkt(ch,uv,ab); T=nrm(s.punkt(ch,uv+n2*2e-3,ab)[0]-p); Pk.append(p-n*r*(1-math.cos(t))); Nk.append(nrm(n*math.cos(t)-T*math.sin(t)))
            Pk+=[Pk[-1],Pk[-1]-n*(tief-r)]; Nk+=[Nk[-1]]*2; V=np.concatenate(Pk); Nn=np.concatenate(Nk); i=np.arange(k); j=(i+1)%k
            F=np.concatenate([np.stack([l*k+i,l*k+j,(l+1)*k+j,(l+1)*k+i],1) for l in(0,1,2,4)]); a=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,3]]-V[F[:,0]]); l=np.linalg.norm(a,axis=1); fl=(a*Nn[F[:,0]]).sum(1)<0; F[fl]=F[fl][:,::-1]; s.dazu(V,Nn,F,mat,np.concatenate([q]*6))
    def gitter(s,G,mat,zu=False,uv=None,knick=.8,um=False):
        """Punktgitter G[i,j] (i entlang, j Profil): Profilkanten ab Knickwinkel hart; um: Flaeche umdrehen"""
        n,m=G.shape[:2]; I=np.arange(n); di=(np.roll(G,-1,0)-np.roll(G,1,0)) if zu else np.gradient(G,axis=0); seg=[]
        for j in range(m-1): dj=G[:,j+1]-G[:,j]; seg.append((nrm(np.cross(di[:,j],dj)),nrm(np.cross(di[:,j+1],dj))))
        gz=np.linalg.norm(G[:,0]-G[:,-1],axis=-1).max()<1e-6
        for j in range(m-1):
            a,b=seg[j]; vo=seg[j-1][1] if j>0 or gz else None; na=seg[(j+1)%(m-1)][0] if j<m-2 or gz else None; w=math.cos(knick)
            A=a if vo is None else np.where((a*vo).sum(-1,keepdims=True)>w,nrm(a+vo),a); B=b if na is None else np.where((b*na).sum(-1,keepdims=True)>w,nrm(b+na),b)
            if um: A,B=-A,-B
            k=n if zu else n-1; i=np.arange(k); i2=(i+1)%n; F=np.stack([i,i2,n+i2,n+i],1); s.dazu(np.concatenate([G[:,j],G[:,j+1]]),np.concatenate([A,B]),F[:,::-1] if um else F,mat,None if uv is None else np.concatenate([uv[:,j],uv[:,j+1]]))
    def leiste(s,ch,weg,prof,mat,zu=False,g=.012,ab=0.,knick=.8):
        """Zierleiste/Dichtung/Rinne: Profil [(quer,hoch)] auf der Flaeche entlang eines Weges ziehen"""
        q=dicht(np.array(weg,float),g,zu); n2=linksnormale(q,zu); G=[]
        for a,hh in prof: p,n=s.punkt(ch,q+n2*a,ab); G.append(p+n*hh)
        G=np.stack(G,1); mitte=len(prof)//2; p,n=s.punkt(ch,q,ab); d=np.cross(np.gradient(G[:,mitte],axis=0),G[:,min(mitte+1,G.shape[1]-1)]-G[:,mitte-1]); s.gitter(G,mat,zu,um=(d*n).sum()<0,knick=knick)
    def zug(s,weg,prof,mat,oben=(0,0,1),zu=False,knick=.8,verzug=None,deckel=True):
        """Profil [(aussen,hoch)] geschlossen an einem Raumweg; aussen=weg x oben"""
        p=np.array(weg,float); t=nrm((np.roll(p,-1,0)-np.roll(p,1,0)) if zu else np.gradient(p,axis=0)); o=np.array(oben,float); a=nrm(np.cross(t,o)); o=nrm(np.cross(a,t)); pr=np.array(list(prof)+[prof[0]]); fl=sum(pr[i,0]*pr[i+1,1]-pr[i+1,0]*pr[i,1] for i in range(len(pr)-1))
        G=p[:,None]+a[:,None]*pr[None,:,:1]+o[:,None]*pr[None,:,1:]
        if verzug: G=verzug(G)
        s.gitter(G,mat,zu,um=fl>0,knick=knick)
        if deckel and not zu:
            for e,sg_ in((0,-1),(-1,1)):
                c=G[e,:-1]; k=len(c); M=c.mean(0); V=np.concatenate([c,M[None]]); F=np.stack([np.arange(k),(np.arange(k)+1)%k,np.full(k,k)],1); s.dazu(V,np.tile(t[e]*sg_,(k+1,1)),F,mat)
    def rund(s,weg,r,mat,seg=10,zu=False): s.zug(weg,[(r*math.cos(a),r*math.sin(a)) for a in np.arange(seg)/seg*2*PI],mat,oben=(0,.02,1) if abs(np.ptp(np.array(weg)[:,2]))<2*np.ptp(np.array(weg)[:,:2]) else (1,.02,0),zu=zu,knick=1.5)
    def dreh(s,prof,mat,ort,achse='y',seg=48,knick=.7,flip=1,beule=None):
        """Drehkoerper [(r,h)]; Achse zeigt mit flip nach +/-"""
        a=np.arange(seg)/seg*2*PI; pr=np.array(prof); X=pr[None,:,0]*np.cos(a)[:,None]; Z=pr[None,:,0]*np.sin(a)[:,None]; H=np.broadcast_to(pr[None,:,1],X.shape)*flip
        G=np.stack([X,H,Z] if achse=='y' else [H,X,Z] if achse=='x' else [X,Z,H],-1)
        if beule: G=beule(G)
        d=np.cross(G[1,1]-G[0,1],G[0,min(2,len(pr)-1)]-G[0,1]); s.gitter(G+np.array(ort),mat,True,knick=knick,um=s._um(G,pr))
    def _um(s,G,pr):
        # Aussen ist links vom Profil (r nach rechts, h nach oben): Normale=(dh,-dr)
        j=int(np.argmax(np.linalg.norm(np.diff(pr,axis=0),axis=1)*(pr[:-1,0]+pr[1:,0]))); dr,dh=pr[j+1]-pr[j]; m=(G[0,j]+G[0,j+1])/2; n=np.cross(G[1,j]-G[-1,j],G[0,j+1]-G[0,j]); eh=nrm(G[0,-1]*0+(G[:,j+1].mean(0)-G[:,j].mean(0))) if abs(dh)>1e-9 else None
        er=nrm(m-G[:,j:j+2].mean((0,1))) if pr[j:j+2,0].max()>1e-6 else np.zeros(3); w=er*abs(dh)*(1 if dh>0 else -1)
        if eh is not None: w=w-eh*dr*(1 if dh>0 else -1)
        else: ax=np.cross(G[1,j]-G[0,j],er); w=nrm(ax)*0-np.array([0,0,0]); return (n*s.vorne).sum()*(-dr)<0
        return (n*w).sum()<0
    vorne=np.array([0,1.,0])
    def polster(s,c,h,mat,n=(3.2,3.2,3.2),dreh=(0,0,0),falten=.004,seg=(36,22),formen=None,saat=1):
        """Polster: gerundeter Quader (Superellipsoid) mit Falten; h halbe Masse"""
        a=np.linspace(0,2*PI,seg[0],endpoint=False); b=np.linspace(-PI/2,PI/2,seg[1]); A,B=np.meshgrid(a,b,indexing='ij'); pw=lambda q,e:np.sign(q)*np.abs(q)**(2/e)
        G=np.stack([h[0]*pw(np.cos(B),n[2])*pw(np.cos(A),n[0]),h[1]*pw(np.cos(B),n[2])*pw(np.sin(A),n[1]),h[2]*pw(np.sin(B),n[2])],-1)
        if formen: G=formen(G)
        G=G*(1+falten*8*(np.sin(G@np.array([23.,31.,17.])+saat)*np.sin(G@np.array([-19.,11.,29.])+saat*2))[...,None]); M=np.array(Matrix.Rotation(dreh[2],3,'Z')@Matrix.Rotation(dreh[1],3,'Y')@Matrix.Rotation(dreh[0],3,'X')); s.gitter(G@M.T+np.array(c),mat,True,knick=1.4,um=False)
    def bildflaeche(s,a,b,c,d,mat):
        V=np.array([a,b,c,d],float); n=nrm(np.cross(V[1]-V[0],V[2]-V[0])); s.dazu(V,np.tile(n,(4,1)),[[0,1,2,3]],mat,np.array([[0,0],[1,0],[1,1],[0,1.]]))
    def netz(s,name):
        V=np.concatenate(s.V); Nn=np.concatenate(s.NN); uv=np.concatenate(s.UV); me=bpy.data.meshes.new(name); L=np.concatenate([f.ravel() for f in s.F]); t=np.concatenate([np.full(len(f),f.shape[1]) for f in s.F]); st=np.concatenate([[0],np.cumsum(t)[:-1]])
        me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(L)); me.loops.foreach_set('vertex_index',L); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',st)
        me.polygons.foreach_set('material_index',s.M); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth',[True]*len(t)); me.uv_layers.new(name='UVMap').data.foreach_set('uv',uv[L].ravel())
        for m in s.mats: me.materials.append(bpy.data.materials.get(m) or bpy.data.materials.new(m))
        me.normals_split_custom_set(Nn[L]); return me
def dicht(q,g,zu=True):
    r=[]; n=len(q)
    for i in range(n if zu else n-1): a,b=q[i],q[(i+1)%n]; k=max(1,int(math.ceil(np.linalg.norm(b-a)/g))); r+=[a+(b-a)*j/k for j in range(k)]
    if not zu: r.append(q[-1])
    return np.array(r)
def linksnormale(q,zu=True):
    a=(q-np.roll(q,1,0)); b=(np.roll(q,-1,0)-q)
    if not zu: a[0]=b[0]; b[-1]=a[-1]
    a=nrm(a); b=nrm(b); t=nrm(a+b); n=np.stack([-t[:,1],t[:,0]],1); c=np.maximum((n*np.stack([-a[:,1],a[:,0]],1)).sum(1),.5); return n/c[:,None]
def ecken(pts,r=.03,n=6):
    """Vieleck mit gerundeten Ecken; Punkt (x,y) oder (x,y,radius)"""
    o=[]; m=len(pts)
    for i in range(m):
        p=np.array(pts[i][:2],float); R=pts[i][2] if len(pts[i])>2 else r; a=np.array(pts[i-1][:2])-p; b=np.array(pts[(i+1)%m][:2])-p; la,lb=np.linalg.norm(a),np.linalg.norm(b); a/=la; b/=lb; w=math.acos(np.clip(a@b,-1,1))
        if R<=0 or w>3.10: o.append(tuple(p)); continue
        t=min(R/math.tan(w/2),la*.48,lb*.48); R=t*math.tan(w/2); m_=p+nrm(a+b)*R/math.sin(w/2); s0=p+a*t-m_; s1=p+b*t-m_; k=max(2,int(n*(PI-w)/1.57)+1)
        for j in range(k+1): q=s0*(1-j/k)+s1*j/k; o.append(tuple(m_+nrm(q)*R))
    return o
def ring(p,i=0): p=max(p.geoms,key=lambda q:q.area) if hasattr(p,'geoms') else p; return np.array(orient(p).exterior.coords)[:-1]
# ---------------------------------------------------------------- Werkstoffe
def ok(s): return s.n('ShaderNodeTexCoord').outputs['Object']
def achse(s,v,i): return s.n('ShaderNodeSeparateXYZ',{'Vector':v}).outputs[i]
def dreck(s,c,staub=.5,unten=.6,sprenkel=0.,ton='#8f8168'):
    """-> (Farbe, Staubmaske): Staub auf waagrechten Flaechen, Spritzschmutz unten, Laufspuren"""
    P=ok(s); z=achse(s,P,2); n=achse(s,s.n('ShaderNodeTexCoord').outputs['Normal'],2)
    f=s.noise(3.1,8,.68,vec=P); f2=s.noise(26.,6,.7,vec=P); lauf=s.noise(9.,5,.6,vec=P,dehn=(1.6,1.6,.13))
    ob=s.ma('MULTIPLY',s.ramp(n,(.15,.10),(.95,1.)),s.ramp(f,(.25,.45),(.72,1.))); ob=s.ma('MULTIPLY',ob,s.ramp(f2,(.2,.72),(.75,1.))); ob=s.ma('MULTIPLY',ob,s.ma('ADD',s.ma('MULTIPLY',lauf,.8),.45))
    un=s.ma('MULTIPLY',s.ramp(s.ma('ADD',z,s.ma('MULTIPLY',s.ma('SUBTRACT',f,.5),.5)),(.12,1.),(.62,.0)),s.ramp(f2,(.25,.55),(.7,1.)))
    tr=s.ramp(s.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':105.}).outputs[0],(.18,.62),(.34,1.12),(.62,.9)); tr=s.mix(s.ramp(f,(.35,.25),(.6,1.)),(1,1,1,1),tr)
    la=s.ma('MULTIPLY',s.ramp(s.noise(16.,5,.62,vec=P,dehn=(1.5,1.5,.07)),(.50,0.),(.72,1.)),s.ma('MULTIPLY',s.ramp(n,(-.2,1.),(.6,0.)),s.ma('MULTIPLY',s.ramp(f,(.35,.2),(.65,1.)),min(.42,unten*.55)))) # Laufspuren an senkrechten Flaechen
    if sprenkel: # grober Staub: helle Koernchen und Tropfenraender
        ko=s.ma('ADD',s.ma('MULTIPLY',s.ramp(s.noise(210.,3,.65,vec=P),(.54,0.),(.66,1.)),.55),s.ma('MULTIPLY',s.ramp(s.noise(75.,5,.7,vec=P),(.50,0.),(.70,1.)),.45)); ob=s.ma('ADD',ob,s.ma('MULTIPLY',s.ma('MULTIPLY',ko,s.ramp(n,(.0,.15),(.85,1.))),sprenkel/max(staub,.01)))
    m=s.ma('MINIMUM',s.ma('MULTIPLY',s.ma('ADD',s.ma('ADD',s.ma('MULTIPLY',ob,staub),s.ma('MULTIPLY',un,unten)),la),tr),.92); return s.mix(m,c,h(ton)),m
def fugendreck(s,c,k=.75): return s.mix(s.ma('MULTIPLY',s.ramp(s.n('ShaderNodeAmbientOcclusion',{'Distance':.022},samples=2,only_local=True).outputs['AO'],(.35,1.),(.93,0.)),k),c,h('#3a3025'))
def lack(name,c,c2=None,staub=.34,unten=.6,rost=.0,c3=None,sprenkel=0.,ton='#8f8168'):
    s=N(name); P=ok(s); k=h(c)
    if c2: k=s.mix(s.ma('GREATER_THAN',achse(s,P,2),.888),k,h(c2))
    if c3: k=s.mix(s.ma('LESS_THAN',achse(s,P,2),.485),k,h(c3))
    k=s.mix(.26,k,s.ramp(s.noise(1.7,7,.6,vec=P),(.3,.55),(.7,1.)),'MULTIPLY'); k=s.mix(s.ma('MULTIPLY',s.ramp(s.noise(1.1,3,.5,vec=P),(.52,0.),(.60,1.)),.10),k,h('#7a5a20' if c2 or c3 else '#77756e')) # nachlackierte Felder
    kr=s.ramp(s.noise(1.,3,.8,vec=P,dehn=(6,6,190)),(.70,0.),(.735,1.)); kr=s.ma('MULTIPLY',kr,s.ramp(s.noise(2.3,4,vec=P),(.52,0.),(.66,.55))); k=s.mix(kr,k,h('#a9a59a' if c2 or c<'#5' else '#8d8b86'))
    vo=s.n('ShaderNodeTexVoronoi',{'Vector':P,'Scale':34.,'Randomness':1.}); st=s.ma('MULTIPLY',s.ma('LESS_THAN',vo.outputs[0],.075),s.ramp(s.noise(4.,6,.7,vec=P),(.54,0.),(.58,1.))); k=s.mix(st,k,h('#4b3a2e'))
    lk=s.ramp(s.noise(1.,2,.6,vec=s.n('ShaderNodeMapping',{'Vector':P,'Rotation':(.25,.35,.2),'Scale':(3,9,420)}).outputs[0]),(.735,0.),(.75,.5)); k=s.mix(s.ma('MULTIPLY',lk,s.ramp(s.noise(3.,4,vec=P),(.5,0.),(.62,1.))),k,h('#bdb7a8'))
    if rost:
        z=achse(s,P,2); ro=s.ramp(s.ma('ADD',s.noise(11.,9,.74,vec=P),s.ma('MULTIPLY',s.ramp(z,(.22,1.),(.52,0.)),.13*rost)),(.715,0.),(.74,1.)); k=s.mix(ro,k,s.mix(s.noise(60.,vec=P),h('#4a2413'),h('#8a4a20')))
    f,m=dreck(s,k,staub,unten,sprenkel,ton); f=fugendreck(s,f); s.p(Base_Color=f,Roughness=s.ma('ADD',.34,s.ma('MULTIPLY',m,.5)),Coat_Weight=s.ma('SUBTRACT',1.,s.ma('MULTIPLY',m,1.05)),Coat_Roughness=s.ma('ADD',.03,s.ma('MULTIPLY',s.ramp(s.noise(5.,8,.7,vec=P),(.35,0.),(.7,1.)),.20)),Coat_IOR=1.5)
    s.p(Coat_Normal=s.n('ShaderNodeBump',{'Height':s.noise(230.,2,vec=P),'Strength':.10,'Distance':.001}).outputs[0]); return s.m
def stoff(name,c,rau=.6,metall=0.,staub=.3,unten=.4,korn=0.,matt=.35,**p):
    s=N(name); P=ok(s); k=s.mix(.35,h(c),s.ramp(s.noise(6.,8,.7,vec=P),(.3,.45),(.7,1.)),'MULTIPLY'); f,m=dreck(s,k,staub,unten)
    s.p(Base_Color=f,Roughness=s.ma('ADD',s.ma('ADD',rau-.12,s.ma('MULTIPLY',s.noise(18.,7,vec=P),.24)),s.ma('MULTIPLY',m,matt)),Metallic=s.ma('MULTIPLY',metall,s.ma('SUBTRACT',1.,m)) if metall else 0.)
    if korn: s.p(Normal=s.n('ShaderNodeBump',{'Height':s.noise(korn,4,.7,vec=P),'Strength':.45,'Distance':.0015}).outputs[0])
    return s.p(**p).m
def chrom(name,rost=.35):
    s=N(name); P=ok(s); r=s.ramp(s.ma('ADD',s.noise(38.,8,.72,vec=P),s.ma('MULTIPLY',s.noise(3.5,4,vec=P),.32*rost)),(.70,0.),(.78,1.)); f,m=dreck(s,h('#c4c6c8'),.28,.36); k=s.mix(s.ma('MULTIPLY',r,rost*2),f,h('#5c3a22'))
    return s.p(Base_Color=k,Metallic=s.ma('SUBTRACT',1.,s.ma('MULTIPLY',m,.9)),Roughness=s.ma('ADD',s.ma('ADD',.06,s.ma('MULTIPLY',s.noise(9.,8,.7,vec=P),.14)),s.ma('MULTIPLY',m,.55)),Normal=s.n('ShaderNodeBump',{'Height':s.noise(21.,3,vec=P),'Strength':.12,'Distance':.002}).outputs[0]).m
def scheibe(name,ton,staub,wischer=False,oben=0.):
    s=N(name); P=ok(s); fr=s.n('ShaderNodeFresnel',{'IOR':1.52}).outputs[0]; tr=s.n('ShaderNodeBsdfTransparent',{'Color':h(ton)}); gl=s.n('ShaderNodeBsdfGlossy',{'Roughness':.012,'Color':(1,1,1,1)}); a=s.n('ShaderNodeMixShader',{0:s.ma('MINIMUM',s.ma('MULTIPLY',fr,1.7),1.),1:tr.outputs[0],2:gl.outputs[0]}).outputs[0]
    m=s.ma('MULTIPLY',s.ramp(s.noise(4.,9,.7,vec=P),(.28,.35),(.72,1.)),s.ma('ADD',s.ma('MULTIPLY',s.noise(12.,5,vec=P,dehn=(1.3,1.3,.12)),.9),.45))
    if wischer:
        w=0.
        for y in(-.50,.06): d=s.n('ShaderNodeVectorMath',{0:P,1:(-.80,y,.95)},operation='DISTANCE').outputs['Value']; e=s.ramp(d,(.0,0.),(.13,0.),(.15,1.),(.44,1.),(.455,0.)); w=e if w==0. else s.ma('MAXIMUM',w,e)
        m=s.ma('MULTIPLY',m,s.ma('SUBTRACT',1.,s.ma('MULTIPLY',w,.78)))
    e=s.n('ShaderNodeMixShader',{0:s.ma('MULTIPLY',m,staub),1:a,2:s.n('ShaderNodeBsdfDiffuse',{'Color':h('#a89a80')}).outputs[0]}).outputs[0]; s.t.links.new(e,s.out.inputs[0]); return s.m
def linse(name,c,trueb=.3,streu=None):
    """Lampenglas: farbig durchscheinend, dahinter Reflektor"""
    s=N(name); fr=s.n('ShaderNodeFresnel',{'IOR':1.5}).outputs[0]; tr=s.n('ShaderNodeBsdfTransparent',{'Color':h(c)}).outputs[0]; di=s.n('ShaderNodeBsdfTranslucent',{'Color':h(streu or c)}).outputs[0]; d2=s.n('ShaderNodeBsdfDiffuse',{'Color':h(streu or c)}).outputs[0]
    di=s.n('ShaderNodeMixShader',{0:.6,1:di,2:d2}).outputs[0]; a=s.n('ShaderNodeMixShader',{0:trueb,1:tr,2:di}).outputs[0]; gl=s.n('ShaderNodeBsdfGlossy',{'Roughness':.06}).outputs[0]; a=s.n('ShaderNodeMixShader',{0:s.ma('MULTIPLY',fr,1.2),1:a,2:gl}).outputs[0]
    P=ok(s); a=s.n('ShaderNodeMixShader',{0:s.ma('MULTIPLY',s.ramp(s.noise(5.,8,.7,vec=P),(.3,.2),(.75,1.)),.16),1:a,2:s.n('ShaderNodeBsdfDiffuse',{'Color':h('#8f8168')}).outputs[0]}).outputs[0]; s.t.links.new(a,s.out.inputs[0]); return s.m
GELB,SCHWARZ,WEISS='#ffcb08','#0c0c0f','#e9e9e4'
def werkstoffe():
    if 'au_chrom' in bpy.data.materials: return
    lack('au_gelb',GELB,staub=.17,unten=.42,rost=.5,c3=SCHWARZ); lack('au_gelb_tuer',GELB,SCHWARZ,staub=.17,unten=.45,rost=.5); lack('au_schwarz',SCHWARZ,staub=.15,unten=.40,rost=.4); lack('au_weiss',WEISS,staub=.30,unten=.6,rost=.8)
    chrom('au_chrom',.30); chrom('au_chrom_matt',.6); stoff('au_gummi','#141414',.62,staub=.45); stoff('au_plastik','#1b1b1c',.5,staub=.40,unten=.45,korn=420.); stoff('au_unter','#1c1916',.85,staub=.1,unten=.75,korn=60.); stoff('au_dunkel','#0b0b0b',.8,staub=.0,unten=.2)
    stoff('au_reflektor','#e2e2e2',.32,.75,staub=0.,unten=0.); stoff('au_guss','#4d443c',.7,.6,staub=.1,unten=.6,korn=90.); stoff('au_auspuff','#5a4636',.6,.7,staub=.1,unten=.4,korn=120.)
    scheibe('au_glas','#d3dcd6',.17); scheibe('au_glas_vorn','#d8dfd9',.24,True); scheibe('au_glas_hinten','#cad5d0',.13); linse('au_glas_lampe','#f4f6f6',.24,'#dfe4e6')
    linse('au_rot','#d8141a',.42,'#b00c12'); linse('au_amber','#f4560e',.46,'#d63e08'); linse('au_amber_vorn','#ffa030',.5,'#ff7c12'); linse('au_klar','#e4e4e0',.30,'#c9c9c4')
    stoff('au_sitz','#3a3634',.9,staub=.12,unten=0.,korn=300.,Sheen_Weight=.4); stoff('au_sitz_hell','#6d5b49',.92,staub=.12,unten=0.,korn=260.,Sheen_Weight=.4); stoff('au_vinyl','#26211d',.55,staub=.25,unten=0.,korn=350.); stoff('au_himmel','#b9ad97',.9,staub=0.,unten=0.); stoff('au_fell','#5b1a1c',1.,staub=.1,unten=0.,korn=90.,Sheen_Weight=.8)
    stoff('au_silber','#eef1f3',.35,.25,staub=0.,unten=0.); stoff('au_spiegel','#d8dcdc',.13,1.,staub=.1,unten=0.); stoff('au_papier','#dcd9cf',.8,staub=.1,unten=0.); stoff('au_perlen','#7a4a22',.35,staub=0.,unten=0.); stoff('au_felge','#8f9294',.45,.75,staub=.25,unten=.5); stoff('au_radkappe','#c4c6c8',.16,1.,staub=.25,unten=.35)
    # Reifen: grauer Staub auf der Flanke, Laufflaeche dunkler
    s=N('au_reifen'); P=ok(s); r=s.ramp(s.noise(7.,8,.7,vec=P),(.3,0.),(.7,1.)); s.p(Base_Color=s.mix(s.ma('MULTIPLY',r,.55),h('#1d1c1b'),h('#6e6453')),Roughness=.86,Normal=s.n('ShaderNodeBump',{'Height':s.noise(180.,4,vec=P),'Strength':.25,'Distance':.001}).outputs[0])
def schildbild(ziel,art,ziffern,buchst):
    """Kennzeichen: Farbband mit EGYPT/مصر, darunter Ziffern links, Buchstaben rechts"""
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    os.makedirs(os.path.dirname(ziel),exist_ok=True); B,H=1400,680; im=Image.new('RGB',(B,H),'#eeeeea'); d=ImageDraw.Draw(im); band={'privat':'#5fa8dc','taxi':'#f07a1c'}[art]; F=lambda n,g:ImageFont.truetype(f'{HG}/../corniche/fonts/{n}',g)
    d.rectangle((0,0,B,205),fill=band); d.text((300,100),'EGYPT',font=F('LalezarLat.ttf',150),fill='#16181c',anchor='mm'); d.text((B-240,86),'مصر',font=F('Cairo.ttf',170),fill='#16181c',anchor='mm',direction='rtl',stroke_width=4,stroke_fill='#16181c')
    for t,x,rt in((ziffern,360,'ltr'),(buchst,1040,'rtl')): d.text((x,430),t,font=F('Cairo.ttf',300),fill='#16181c',anchor='mm',direction=rt,stroke_width=8,stroke_fill='#16181c')
    d.line((700,235,700,H-40),fill='#16181c',width=10); d.rounded_rectangle((8,8,B-9,H-9),46,outline='#16181c',width=14); a=np.array(im.filter(ImageFilter.GaussianBlur(1.2))).astype(float); r=np.random.default_rng(len(ziffern)+ord(buchst[0])); k=np.zeros((H,B))
    for g in(4,9,30,80): k+=np.array(Image.fromarray((r.random((g//2+2,g+2))*255).astype('uint8')).resize((B,H),Image.BICUBIC)).astype(float)/255
    k=np.clip((k/4-.38)*1.5,0,.55)[...,None]; a=a*(1-k)+np.array([150,135,110])*k; Image.fromarray(a.astype('uint8')).save(ziel)
def schildstoff(name,pfad):
    s=N(name); i=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeTexCoord').outputs['UV']},image=bpy.data.images.load(pfad,check_existing=True)).outputs[0]; return s.p(Base_Color=i,Roughness=.38,Normal=s.n('ShaderNodeBump',{'Height':i,'Strength':.6,'Distance':-.0015}).outputs[0]).m
# ---------------------------------------------------------------- Bleche
UE=XE+LE # u am Ende des Eckbogens
FU=.0024 # halbe Fuge
bogenpkt=lambda cx,cz,r,a0,a1,n=18:[(cx+r*math.cos(a),cz+r*math.sin(a)) for a in np.linspace(a0,a1,n)]
def tueren():
    """Umrisse in der Seitenkarte (x,v)"""
    dv=float(VB(0))-(.898-.026+WH) # v minus z oberhalb der Guertellinie
    xa=lambda z:float(XF(.62,z))+.040+.030; xc=lambda z:float(XB(.62,z))-.04-(.205-.30*(z-.9)*.65)
    zo=1.323; o1=[(xa(z),z+dv) for z in(.935,1.05,1.18)]; yv=.905
    vorn=ecken([(-.792,.272,.035),(.112,.272,.02),(.112,zo+dv,.018),(xa(zo),zo+dv,.05)]+[(a,b,0) for a,b in o1[::-1]]+[(xa(.905)-.01,yv+dv*.6,.02),(-.792,.884,.012)])
    RB=RA+.050; a1=PI-math.asin((.272-.272)/RB+1e-9); bg=bogenpkt(HR,.272,RB,PI,PI-1.10,14); xr=.868
    hinten=ecken([(.118,.272,.02)]+[(bg[0][0],.272,.02)]+[(a,b,0) for a,b in bg[1:]]+[(xr,.675,.12),(xr,.885,.02),(xc(.94),.94+dv,.05),(xc(zo),zo+dv,.09),(.118,zo+dv,.018)])
    return sg.Polygon(vorn).buffer(-FU),sg.Polygon(hinten).buffer(-FU),dv,xr,bg
def fenster(p,unten,rand):
    b=p.bounds; q=p.buffer(-rand).intersection(sg.box(b[0],unten,b[2],b[3]+1)); return q.buffer(-.03).buffer(.03)
def karosse(art,saat):
    taxi=art=='taxi'; MT='au_gelb_tuer' if taxi else 'au_weiss'; MK='au_schwarz' if taxi else 'au_weiss'; MD='au_gelb' if taxi else 'au_weiss'
    R=random.Random(saat); dl=[((.45,-.80,.52),(.16,.3,.10),.006),((-.42,-.8,.45),(.10,.3,.13),.0045),((1.55,-.77,.55),(.12,.3,.09),.007),((1.72,-.77,.72),(.07,.3,.05),.0035),((1.3,.8,.66),(.13,.3,.08),.005),((.3,.8,.5),(.2,.3,.07),.005),((-1.75,.78,.6),(.1,.2,.08),.007),((1.5,.25,.93),(.16,.2,.3),.0035),((1.75,-.35,.92),(.11,.13,.3),.003),((-1.4,.2,.9),(.2,.2,.3),.003),((1.98,.1,.52),(.3,.2,.05),.006),((-.6,.8,.7),(.12,.3,.06),.003)]
    if not taxi: dl=[((-x*.6+.3 if abs(x)<1.2 else x,-y if abs(y)>.7 else y,z),r,t*1.5) for(x,y,z),r,t in dl]+[((1.98,-.62,.50),(.15,.2,.07),.010)]
    n=Netz(Beulen(saat,dl)); g=Netz(); fuge=n.beule
    tv,th,dv,xr,bg=tueren(); vb=float(VB(0))+.020; fv=fenster(tv,vb,.034); fh=fenster(th,vb,.034)
    schul=[.872+q for q in(-.004,0,.004,.008,.013,.018,.023,.028,.033,.038,.043,.048,.052,.056,.060,.066)]
    innen=.682; oben=lambda x:float(S(x))-RE+LE+(.70-innen) # v, bei dem die Fluegeloberseite y=innen erreicht
    Lu=lambda y:UE+.70-y
    for s in(-1,1):
        se=k_seite(s); eh=k_ecke(1,s); ev=k_ecke(-1,s)
        n.flaeche(se,ring(tv),MT,[ring(fv)],g=.022,vs=schul); n.flaeche(se,ring(th),MT,[ring(fh)],g=.022,vs=schul)
        # Seitenscheiben, Dichtung, Zierrahmen
        for f in(fv,fh):
            g.flaeche(se,ring(f.buffer(.006)),'au_glas',g=.03,r=.0005,ab=-.011,rand=False); w=ring(f)
            n.leiste(se,w,[(-.001,-.012),(-.001,.0015),(.0045,.002),(.0065,-.004),(.0065,-.013)],'au_gummi',True); n.leiste(se,w,[(-.0095,-.001),(-.0088,.0022),(-.005,.0030),(-.0015,.0022),(-.001,-.001)],'au_chrom',True)
            b=f.bounds; n.leiste(se,[(b[0]-.012,vb-.013),(b[2]+.012,vb-.013)],[(-.009,-.002),(-.0085,.004),(-.003,.0075),(.004,.006),(.009,.001)],'au_chrom') # Schachtleiste
        b=fh.bounds; xs=b[2]-.175; n.leiste(se,[(xs,b[1]+.002),(xs-.004,b[3]-.002)],[(-.010,-.013),(-.010,.0005),(0,.002),(.010,.0005),(.010,-.013)],'au_gummi')
        # Kotfluegel hinten samt Seitenwand
        ru=lambda z:(XE+LE+.70-.727)
        rf=ecken([(bg[0][0]+FU*2,.225,.004),(HR-RA,.225,.02)]+[(a,b,0) for a,b in bogenpkt(HR,.272,RA,PI,0,40)]+[(HR+RA+.004,.225,.02),(1.80,.30,.05),(1.90,.36,.03),(Lu(.727),.36,.004),(Lu(.727),.789,.004),(Lu(innen)-.0,.789,.004),(Lu(innen),float(S(1.9))-RE+.03,.0),(UE-.02,oben(1.9)+.0,.01)]+[(x,oben(x),0) for x in(1.7,1.5,1.3,1.1,1.0)]+[(xr+FU*2,oben(xr),.004),(xr+FU*2,.672,.12)]+[(a,b,0) for a,b in bogenpkt(HR,.272,RA+.050-FU*2,PI,PI-1.10,14)[1:][::-1]])
        sch=[.835+q*.008 for q in range(16)]; ek=[XE+q*LE/7 for q in range(8)]
        lo=[]
        if s>0: tk=ecken([(1.52,.655),(1.665,.655),(1.665,.80),(1.52,.80)],.022); lo=[tk]; n.flaeche(eh,ring(sg.Polygon(tk).buffer(-.0035)),MK,ab=-.0008,r=.002)
        n.flaeche(eh,rf,MK,lo,vs=sch,us=ek)
        # Kotfluegel vorn
        vf=ecken([(.797,.225,.01),(.797,.884,.01),(.80,oben(-.80),.004)]+[(x,oben(-x),0) for x in(1.0,1.2,1.4,1.6,1.8)]+[(UE-.055,oben(-1.89),.01),(UE-.055,.807,.006),(XE-.035,.800,.008),(XE-.035,.603,.008),(Lu(.70),.600,.004),(Lu(.70),.262,.004),(XE-.02,.262,.02),(1.79,.262,.03),(-VR+RA+.004,.240,.01)]+[(a,b,0) for a,b in bogenpkt(-VR,.272,RA,0,PI,40)]+[(-VR-RA,.225,.02)]); vf=[(a,b) for a,b in vf]
        n.flaeche(ev,vf,MK,vs=sch,us=ek)
        # Schweller
        n.flaeche(se,ecken([(-1.0,.175),(HR-RA+.02,.175),(HR-RA+.02,.2675),(-.80,.2675),(-1.0,.24)],.004),MK,vs=(.2,.22,.25))
        # Saeulen
        for q in(-1,1):
            c=k_saeule(q,s); L=.04*PI/2; z=np.linspace(.862,1.352,14); a=[(-.0265 if q<0 else -(.2035-.195*(t-.9)-.0),t) for t in z]
            if q>0: a=[(w if t<1.29 else w,t) for w,t in a]
            n.flaeche(c,[*a[::1],*[(L+(.045 if q<0 else .040),t) for t in z[::-1]]],MK,g=.02,r=.0015,ab=-.0005,us=[L*i/6 for i in range(7)])
        # Lueftungsgitter C-Saeule
        c=k_saeule(1,s); o=[(-.105,.945),(-.055,.945),(-.082,1.11),(-.118,1.11)]; n.flaeche(c,ecken(o,.01),'au_plastik',r=.002,ab=.004,tief=.006)
        for i in range(11): t=i/10; zz=.956+t*.142; n.leiste(c,[(-.100-.014*t,zz),(-.060-.024*t,zz)],[(-.004,.003),(-.002,.0085),(.004,.004)],'au_plastik')
        # Regenrinne ueber den Tueren, an A- und C-Saeule herunter
        zr=1.334; k=.040; w=[(float(XF(.62,z))+.058+.0,z+dv) for z in np.linspace(.90,1.29,12)]+[(-.24,zr+dv),(-.1,zr+dv+.002),(.3,zr+dv+.003),(.52,zr+dv)]+[(.585,zr+dv-.012),(.615,zr+dv-.035)]+[(float(XB(.62,z))-.04-(.205-.195*(z-.9))+.012,z+dv) for z in np.linspace(1.27,.905,10)]
        w=ecken([(a,b,.05) for a,b in w[:1]+w[1:]],.05)[0:] if False else glatt(w); n.leiste(se,w,[(-.007,-.004),(-.008,.007),(-.0065,.0125),(-.004,.0125),(-.003,.004),(.005,.003),(.008,-.004)],MK,knick=.6)
        n.leiste(se,w,[(-.012,-.016),(.050,-.020)],'au_dunkel'); n.leiste(se,[(.115,.27),(.115,zr+dv)],[(-.034,-.0175),(.034,-.0175)],'au_dunkel'); n.leiste(se,[(xr,.60),(xr,.90)],[(-.03,-.0175),(.03,-.0175)],'au_dunkel'); n.leiste(se,[(-.795,.26),(-.795,.90)],[(-.03,-.0175),(.03,-.0175)],'au_dunkel'); n.leiste(se,[(-.80,.27),(HR-RA-.02,.27)],[(-.03,-.0175),(.03,-.0175)],'au_dunkel')
        # Tuergriff: Mulde, Klappe, Schloss
        for x in(.012,.775):
            z=.800; n.flaeche(se,ecken([(x-.062,z-.019),(x+.058,z-.019),(x+.058,z+.019),(x-.062,z+.019)],.008),'au_plastik',ab=.0035,r=.003,tief=.008,g=.01); n.flaeche(se,ecken([(x-.055,z-.010),(x+.030,z-.010),(x+.030,z+.016),(x-.055,z+.016)],.006),'au_plastik',ab=lambda u,v,z=z:.0115-.25*np.maximum(z+.004-v,0),r=.003,tief=.012,g=.01)
            p,m=n.punkt(se,np.array([[x+.045,z]])); 
            if x<.5: n.dreh([(.0,.0095),(.0055,.0095),(.0065,.008),(.0065,0)][::-1],'au_chrom',p[0]-[0,0,0],flip=s,seg=16)
        # Seitenblinker
        n.flaeche(ev,ecken([(1.03,.655),(1.075,.655),(1.075,.683),(1.03,.683)],.006),'au_amber_vorn',ab=.010,r=.005,tief=.012,g=.01); n.flaeche(ev,ecken([(1.026,.651),(1.079,.651),(1.079,.687),(1.026,.687)],.008),'au_gummi',ab=.003,r=.002,tief=.006,g=.01)
    # Dach
    da=k_dach(); n.flaeche(da,ecken([(-.29-.100,-.618),(.70+.108,-.618),(.70+.108,.618),(-.29-.100,.618)],.03),MK,g=.026,us=[-.385+i*.012 for i in range(9)]+[.70+i*.012 for i in range(9)],vs=[q*(.5+i*.012) for i in range(10) for q in(-1,1)],r=.001)
    # Haube, Windlauf, Heckblech, Deckel
    hv=k_deckel(-1); hh=k_deckel(1); lip=XE+LE+.022
    n.flaeche(hv,ecken([(.908,-.6775,.02),(1.86,-.6775,.02),(XE+.0655,-.655,.02),(XE+.0655,.655,.02),(1.86,.6775,.02),(.908,.6775,.02)]),MD,g=.024,vs=[q*(.283+i*.009) for i in range(7) for q in(-1,1)],us=[XE+i*LE/7 for i in range(8)])
    n.flaeche(hv,[(.60,-.6795),(.903,-.6795),(.903,.6795),(.60,.6795)],MK,g=.03)
    for i in range(26): y=-.50+i*.04; n.flaeche(hv,ecken([(.845,y-.014),(.880,y-.014),(.880,y+.014),(.845,y+.014)],.005),'au_dunkel',ab=.0009,r=.0004,tief=.001,rand=False)
    n.flaeche(hh,[(1.00,-.6795),(1.225,-.6795),(1.225,.6795),(1.00,.6795)],MD,g=.03)
    ld=XE+LE+(float(S(1.93))-RE-.803); n.flaeche(hh,ecken([(1.230,-.6775,.05),(ld,-.6775,.010),(ld,.6775,.010),(1.230,.6775,.05)]),MD,g=.022,vs=[q*(.575+i*.007) for i in range(7) for q in(-1,1)],us=[XE+i*LE/7 for i in range(8)]+[1.255,1.265,1.275,1.285])
    # Heckblech mit Lampen- und Schildausschnitt
    st=k_stirn(1); LA=[(.330,.590),(.710,.590),(.710,.777),(.330,.777)]; LO=[ecken([(q*a,b) for a,b in LA],.012) for q in(-1,1)]; KZ=ecken([(-.318,.598),(.318,.598),(.318,.782),(-.318,.782)],.012)
    n.flaeche(st,ecken([(-.7225,.362),(.7225,.362),(.7225,.7955),(-.7225,.7955)],.006),MD,[*LO,KZ],g=.024,vs=(.48,.49,.50,.51))
    # Blende zwischen den Lampen: vertieft, dunkel
    n.flaeche(st,ring(sg.Polygon(KZ).buffer(.004)),MD if not taxi else MD,ab=-.022,g=.03,rand=False)
    n.zug([(1.972,y,.783) for y in(.30,0,-.30)],[(0,-.006),(.010,-.004),(.012,.004),(0,.006)],'au_chrom_matt',deckel=True) # Griffleiste
    for q in(-1,1): n.polster((1.968,q*.12,.777),(.010,.028,.005),'au_plastik') # Kennzeichenleuchten
    n.dreh([(.013,0),(.013,.006),(.010,.008),(.004,.008),(.004,.004),(0,.004)],'au_chrom',(1.977,0,.832),'x',24)
    n.flaeche(k_stirn(1),ecken([(.50,.828),(.64,.828),(.645,.842),(.505,.842)],.004),'au_chrom_matt',ab=.0035,r=.002,tief=.006,g=.01); n.flaeche(k_stirn(1),ecken([(-.64,.828),(-.535,.828),(-.53,.842),(-.635,.842)],.004),'au_plastik',ab=.003,r=.002,tief=.006,g=.01) # unbeschriftete Zeichen
    # Schild hinten
    zz=.681; sb='au_schild_'+art; X=1.970; b_,h_=.178,.0765; dr=-.012 if taxi else .018; e=lambda y,z:(X+.004*(z-zz)/.08+.003*math.sin(y*14),y*math.cos(dr)-(z-zz)*math.sin(dr),zz+(z-zz)*math.cos(dr)+y*math.sin(dr)); ny=8
    for i in range(ny):
        a,b=-b_+2*b_*i/ny,-b_+2*b_*(i+1)/ny; V=np.array([e(a,zz-h_),e(b,zz-h_),e(b,zz+h_),e(a,zz+h_)]); m=nrm(np.cross(V[1]-V[0],V[2]-V[0])); n.dazu(V,np.tile(m,(4,1)),[[0,1,2,3]],sb,np.array([[i/ny,0],[(i+1)/ny,0],[(i+1)/ny,1],[i/ny,1.]]))
    n.zug([e(y,zz-h_-.003) for y in np.linspace(-b_-.003,b_+.003,5)],[(-.004,-.003),(.004,-.003),(.004,.003),(-.004,.003)],'au_plastik')
    for q in(-1,1): p=e(q*.035,zz+h_-.016); n.dreh([(.007,0),(.007,.003),(.004,.0045),(0,.0045)],'au_chrom_matt',p,'x',14)
    # Rueckleuchten: Kammern, Reflektoren, geriffelte Glaeser, Rahmen
    for q in(-1,1):
        x0,x1,z0,z1=.330,.710,.590,.777; t=[.330,.446,.600,.710]; Q=lambda a,b,c,d:ring(sg.Polygon([(q*a,c),(q*b,c),(q*b,d),(q*a,d)]))
        rip=lambda u,v:.003+.0016*np.abs(np.sin(v*PI/.0115))
        def glasf(a,b,c,d,m,ab=rip): n.flaeche(st,ecken(Q(a+.0015,b-.0015,c+.0015,d-.0015),.004),m,ab=ab,r=.002,tief=.012,g2=(.012,.0019),g=.006)
        zm=.683; glasf(t[2],t[3]-.006,z0+.007,z1-.007,'au_amber'); glasf(t[1],t[2],zm,z1-.007,'au_rot'); glasf(t[0]+.006,t[1],zm,z1-.007,'au_rot'); glasf(t[0]+.006,t[1],z0+.007,zm,'au_klar')
        ref=lambda u,v:.0045+.0018*np.sin(u*PI/.007)*np.sin(v*PI/.007); glasf(t[1],t[2],z0+.007,zm,'au_rot',ref)
        n.leiste(st,ecken([(q*x0,z0),(q*x1,z0),(q*x1,z1),(q*x0,z1)],.012),[(-.004,-.002),(-.004,.004),(0,.0065),(.006,.0065),(.0085,.002),(.0085,-.02)],'au_plastik',True)
        for i in range(3):
            a,b=t[i]+.002,t[i+1]-.002; ym=(a+b)/2; zc=.685 # Kammer: Paraboloid-artige Wanne, verspiegelt, mit Birne
            U=np.linspace(-1,1,13); Y,Z=np.meshgrid(U,U,indexing='ij'); rr=np.maximum(np.abs(Y)**2.5,np.abs(Z)**2.5); G=np.stack([1.900+.050*rr**.8,q*(ym+(b-a)/2*Y),zc+.082*Z],-1); n.gitter(G,'au_reflektor',um=q<0,knick=3)
            n.polster((1.925,q*ym,zc),(.016,.012,.012),'au_papier',n=(2,2,2),falten=0,seg=(14,9))
        n.zug([(1.90,q*x0,.685),(1.96,q*x0,.685)],[(-.002,-.09),(.002,-.09),(.002,.09),(-.002,.09)],'au_dunkel',deckel=False)
    # Front: Schwarzes Feld, Scheinwerfer, Blinker, Kuehlergrill
    sv=k_stirn(-1); n.flaeche(sv,[(-.74,.595),(.74,.595),(.74,.80),(-.74,.80)],'au_dunkel',ab=-.045,rand=False,g=.03); n.flaeche(sv,ecken([(-.6975,.262),(.6975,.262),(.6975,.598),(-.6975,.598)],.01),MK if taxi else MD,[ecken([(-.30,.455),(.30,.455),(.30,.55),(-.30,.55)],.01)],g=.03)
    n.flaeche(sv,[(-.32,.44),(.32,.44),(.32,.57),(-.32,.57)],'au_dunkel',ab=-.03,rand=False,g=.04)
    for q in(-1,1):
        a,b,c,d=.305,.600,.612,.790; o=ecken([(q*a,c),(q*b,c),(q*b,d),(q*a,d)],.014)
        n.flaeche(sv,ring(sg.Polygon(o)),'au_glas_lampe',ab=lambda u,v:-.004+.0010*np.abs(np.sin(u*PI/.018)),g2=(.0045,.03),g=.01,r=.003,tief=.01)
        U=np.linspace(-1,1,17); Y,Z=np.meshgrid(U,U,indexing='ij'); rr=np.maximum(np.abs(Y)**2.2,np.abs(Z)**2.2); G=np.stack([-1.875-.075*rr,q*((a+b)/2+(b-a)/2*Y),(c+d)/2+(d-c)/2*Z],-1); n.gitter(G,'au_silber',um=q>0,knick=3); n.polster((-1.905,q*(a+b)/2,.70),(.028,.022,.022),'au_papier',n=(2,2,2),falten=0,seg=(14,9))
        n.leiste(sv,o,[(-.010,-.03),(-.010,.002),(-.006,.007),(0,.007),(.004,.003),(.004,-.012)],'au_chrom',True)
        # Blinker laeuft um die Ecke
        ev=k_ecke(-1,q); bl=ecken([(XE-.032,.606),(Lu(.612),.606),(Lu(.612),.797),(XE-.032,.797)],.006); n.flaeche(ev,bl,'au_amber_vorn',ab=lambda u,v:.002+.0013*np.abs(np.sin(v*PI/.012)),g2=(.012,.002),g=.006,r=.002,us=[XE+i*LE/7 for i in range(8)]); n.flaeche(ev,ring(sg.Polygon(bl)),'au_reflektor',ab=-.03,rand=False)
        n.leiste(ev,bl,[(-.003,-.01),(-.003,.004),(.001,.005),(.004,.001)],'au_plastik',True)
    y1,z0,z1=.292,.585,.838; o=ecken([(-y1,z0),(y1,z0),(y1,z1),(-y1,z1)],.016); gx=lambda y,z:-(float(Xv(0.,.62))+.030-.10*max(z-.62,0)-.018*(y/.3)**2); o=dicht(np.array(o),.02); P=[(gx(y,z),y,z) for y,z in o]
    n.zug(P,[(-.012,-.010),(.010,-.010),(.013,-.006),(.013,.012),(.008,.018),(-.008,.018),(-.012,.012)],'au_chrom',oben=(-1,0,0),zu=True)
    for i in range(33): y=-.272+i*.017; n.zug([(gx(y,z)+.004,y,z) for z in np.linspace(z0+.008,z1-.008,5)],[(-.0022,-.016),(.0022,-.016),(.0026,0),(0,.005),(-.0026,0)],'au_chrom' ,oben=(-1,0,0),deckel=False)
    n.zug([(gx(0,z)-.002,0,z) for z in np.linspace(z0,z1,5)],[(-.013,-.008),(.013,-.008),(.012,.006),(0,.010),(-.012,.006)],'au_chrom',oben=(-1,0,0)); n.polster((gx(0,.80)-.012,0,.795),(.006,.034,.020),'au_chrom',n=(2,2.4,2.4),falten=0); n.polster((gx(0,.80)-.016,0,.795),(.005,.027,.014),'au_fell',n=(2,2.4,2.4),falten=0)
    n.flaeche(sv,[(-.29,.59),(.29,.59),(.29,.80),(-.29,.80)],'au_dunkel',ab=-.012,rand=False,g=.05)
    n.gitter(np.array([[(gx(y,z)+.012,y,z) for z in(z0+.004,.70,z1+.002)] for y in np.linspace(-.288,.288,7)]),'au_dunkel')
    # Scheiben mit Gummi und Zierrahmen
    for q,m,(zu_,zo_,yu,yo) in((-1,'au_glas_vorn',(.930,1.345,.655,.552)),(1,'au_glas_hinten',(.951,1.352,.655,.565))):
        sc=k_scheibe(q); o=ecken([(y,zu_-.024*(y/yu)**2,.045 if abs(y)==yu else 0) for y in np.linspace(-yu,yu,9)]+[(y,zo_-.008*(y/yo)**2,.045 if abs(y)==yo else 0) for y in np.linspace(yo,-yo,7)],.045,8); gr=sg.Polygon(o); g.flaeche(sc,ring(gr.buffer(-.004)),m,ab=.004,rand=False,g=.03)
        n.leiste(sc,o,[(-.024,-.006),(-.022,.006),(-.012,.011),(-.001,.012),(.009,.009),(.0125,.0045),(.0125,-.002)],'au_gummi',True); n.leiste(sc,o,[(-.0165,.004),(-.0155,.0115),(-.009,.0155),(-.002,.0145),(.0005,.009)],'au_chrom',True)
        n.leiste(sc,ring(gr.buffer(-.016)),[(-.010,-.018),(-.010,-.004),(.012,-.006),(.014,-.02)],'au_gummi',True)
    # Innenhaut
    inn=Netz(); inn.flaeche(da,[(-.375,-.58),(.785,-.58),(.785,.58),(-.375,.58)],'au_himmel',ab=-.022,rand=False,g=.05)
    for s in(-1,1):
        se=k_seite(s)
        for p,f in((tv,fv),(th,fh)):
            v=p.buffer(-.012).intersection(sg.box(-2,.30,2,vb-.055)); inn.flaeche(se,ring(v),'au_vinyl',ab=-.055,rand=False,g=.04); b=v.bounds
            inn.flaeche(se,ring(p.buffer(-.004).intersection(sg.box(-2,vb-.06,2,3))),'au_vinyl',[ring(f.buffer(.002))],ab=-.030,rand=False,g=.03); inn.flaeche(se,[(b[0],vb-.06),(b[2],vb-.06),(b[2],vb-.003),(b[0],vb-.003)],'au_vinyl',ab=-.036,rand=False,g=.03)
            inn.polster((b[0]*.5+b[2]*.5,s*.70,.70),(.13,.028,.022),'au_plastik'); inn.rund([(b[0]+.12,s*.715,.60),(b[0]+.12,s*.69,.60),(b[0]+.15,s*.685,.65)],.006,'au_chrom_matt')
        for q in(-1,1): inn.flaeche(k_saeule(q,s),[(-.05 if q<0 else -.19,.87),(.10,.87),(.10,1.34),(-.05 if q<0 else -.12,1.34)],'au_himmel',ab=-.018,rand=False,g=.03)
    return n,g,inn,(fv,fh,vb)
def glatt(w,g=.012):
    w=np.array(w,float); t=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(w,axis=0),axis=1))]); u=np.arange(0,t[-1],g); q=np.stack([np.interp(u,t,w[:,0]),np.interp(u,t,w[:,1])],1)
    for _ in range(25): q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
    return q
# ---------------------------------------------------------------- Anbauteile
def stossstange(n,q,delle=False):
    """Chromprofil mit Gummileiste und schwarzen Eckkappen"""
    y=np.concatenate([np.linspace(-.66,.66,60)]); x=q*(2.050-.030*(np.abs(y)/.7)**2.4); z0=.478 if q>0 else .485; w=np.stack([x,y,0*y+z0],1); w=w[::-1] if q<0 else w
    pr=[(-.030,-.052),(.004,-.055),(.013,-.047),(.016,-.030),(.016,-.013),(.013,-.012),(.013,.012),(.016,.013),(.016,.030),(.012,.047),(.002,.055),(-.030,.052),(-.030,.049),(.0,.050),(.009,.043),(.009,-.043),(0,-.050),(-.030,-.049)]
    def vz(G):
        if not delle: G=G.copy(); G[...,0]+=.0025*np.sin(G[...,1]*9)*q; return G
        G=G.copy(); y=G[...,1]; e=np.exp(-((y+.06)/.24)**2); f=np.exp(-((y-.42)/.10)**2); h_=G[...,2]-z0; G[...,2]+=-.062*e*(1+.45*np.tanh(h_*30))+.022*(y-.05)-.014*f-.012+.0022*np.sin(y*19)+.004*np.exp(-((y+.33)/.03)**2); G[...,0]+=q*(-.030*e*(1-h_*9)-.026*f+.006*np.sin(y*11)+.007*np.exp(-((y-.12)/.04)**2)*(h_>0)); return G
    n.zug(w,pr,'au_chrom' if not delle else 'au_chrom_matt',verzug=vz,knick=.55)
    if not delle: n.zug(w,[(.012,-.0115),(.021,-.010),(.0235,-.005),(.0235,.005),(.021,.010),(.012,.0115)],'au_gummi',verzug=vz)
    for s in(-1,1):
        # Kappe: um die Ecke bis kurz vor das Radhaus
        R=.075; ex=2.050-.030*(.655/.7)**2.4; p=[(ex,.655),(ex-.004,.70)]+[(ex-.012-R+R*math.cos(a),.742+R*math.sin(a)) for a in np.linspace(.12,PI/2,10)]+[(1.80,.819),(1.70,.814)]; v=glatt(p,.012); w=np.stack([q*v[:,0],s*v[:,1],0*v[:,0]+z0],1); w=w[::-1] if q*s<0 else w
        ka=[(-.030,-.056),(.006,-.059),(.016,-.050),(.020,-.030),(.020,-.014),(.026,-.011),(.026,.011),(.020,.014),(.020,.030),(.015,.050),(.004,.059),(-.030,.056)]
        n.zug(w,ka,'au_plastik',verzug=(lambda G,s=s:G+np.array([0,0,(.022*(s*.7-.05)-(.0 if s<0 else .006)) if delle else 0])),knick=.5)
        n.zug([(q*1.90,s*.50,z0),(q*2.012,s*.50,z0)],[(-.02,-.02),(.02,-.02),(.02,.02),(-.02,.02)],'au_guss')
def innenraum(n,taxi):
    st='au_sitz_hell' if taxi else 'au_sitz'
    for y in(-.355,.355):
        form=lambda G:np.stack([G[...,0],G[...,1],G[...,2]+.022*np.clip(np.abs(G[...,1])/.2-.55,0,1)],-1)
        n.polster((-.10,y,.475),(.26,.245,.085),st,n=(4,4,2.6),dreh=(0,-.10,0),formen=form); fl=lambda G:np.stack([G[...,0]-.02*np.clip(np.abs(G[...,1])/.2-.6,0,1)*np.sign(-G[...,0]+.001),G[...,1]*(1-.16*np.clip(G[...,2]/.3,0,1)),G[...,2]],-1)
        n.polster((.205,y,.785),(.068,.235,.315),st,n=(2.6,3.4,4),dreh=(0,.24,0),formen=fl); n.polster((.335,y,1.150),(.045,.135,.075),st,n=(2.6,3,3),dreh=(0,.2,0))
        for a in(-.05,.05): n.rund([(.275,y+a,1.04),(.31,y+a,1.12)],.006,'au_chrom')
        for z in(.62,.74,.86): n.zug([(.150+(z-.785)*.24-.0,y-.17,z),(.150+(z-.785)*.24,y+.17,z)],[(-.003,-.003),(.003,-.003),(.003,.003),(-.003,.003)],'au_vinyl')
    n.polster((.70,0,.47),(.25,.64,.10),st,n=(4,8,2.8)); n.polster((.945,0,.745),(.075,.63,.235),st,n=(2.8,8,3.4),dreh=(0,.30,0))
    # Hutablage, Lautsprecher, Zeug
    b=MB(); b.box(.93,-.63,.890,1.20,.63,.905,'au_vinyl'); b.box(-1.05,-.745,.24,.66,.745,.27,'au_dunkel'); b.box(.66,-.60,.24,1.30,.60,.27,'au_dunkel'); b.box(-.98,-.66,.24,-.94,.66,.90,'au_dunkel'); b.box(.99,-.64,.27,1.02,.64,.90,'au_dunkel'); b.box(-.90,-.10,.27,-.15,.10,.40,'au_vinyl')
    b.box(-.78,-.655,.62,-.52,.655,.87,'au_vinyl'); b.box(-.55,-.55,.76,-.505,-.20,.90,'au_plastik'); b.box(-.525,.18,.66,-.512,.56,.75,'au_plastik'); b.box(-.525,-.12,.55,-.50,.12,.83,'au_plastik'); b.box(-.504,-.09,.76,-.496,.09,.81,'au_dunkel')
    for i in range(5): b.cbox(-.503,-.09+.045*i,.69,.012,.028,.012,'au_chrom_matt')
    for y in(-.42,.42): n.dreh([(.085,0),(.085,.016),(.078,.022),(.06,.016),(.0,.006)],'au_plastik',(1.06,y,.905),'z',28)
    if taxi: b.cbox(1.05,.10,.94,.11,.22,.07,'au_papier',rz=.2); b.cbox(1.02,-.16,.912,.20,.14,.012,'au_papier',rz=-.4)
    else: b.cbox(1.08,-.1,.915,.16,.24,.018,'au_perlen',rz=.35)
    # Fell auf dem Armaturenbrett: kurze Zotteln
    r=random.Random(5); n.polster((-.665,0,.868),(.155,.645,.022),'au_fell' if taxi else 'au_sitz',n=(3,9,2),falten=.012,seg=(80,14))
    if taxi:
        V=[];F=[];Nn=[]
        for i in range(4200):
            x=-.665+r.uniform(-.15,.155); y=r.uniform(-.64,.64); z=.886-(.03 if x>-.525 else 0); a=r.uniform(0,6.28); l=r.uniform(.010,.022); dx,dy=.35*l*math.cos(a),.35*l*math.sin(a); wx_,wy_=-.0011*math.sin(a),.0011*math.cos(a); k=len(V); V+=[(x-wx_,y-wy_,z),(x+wx_,y+wy_,z),(x+dx,y+dy,z+l)]; F.append((k,k+1,k+2)); Nn+=[(dx*9,dy*9,1)]*3
        n.dazu(np.array(V),nrm(np.array(Nn)),F,'au_fell')
    # Lenkrad mit Bezug
    c=Vector((-.385,-.355,.835)); M=Matrix.Rotation(-1.13,3,'Y'); k=[c+M@Vector((.192*math.cos(a),.192*math.sin(a),0)) for a in np.arange(40)/40*2*PI]; n.zug([tuple(q) for q in k],[(.0135*math.cos(a),.0135*math.sin(a)) for a in np.arange(9)/9*2*PI],'au_vinyl',oben=tuple(M@Vector((0,0,1))),zu=True,knick=1.5)
    for a in(0,PI,PI*1.5): n.zug([tuple(c+M@Vector((.03*math.cos(a+1.57),.03*math.sin(a+1.57),-.015))),tuple(c+M@Vector((.185*math.cos(a+1.57),.185*math.sin(a+1.57),0)))],[(-.014,-.003),(.014,-.003),(.014,.003),(-.014,.003)],'au_plastik',oben=tuple(M@Vector((0,0,1))))
    n.polster(tuple(c),(.055,.055,.025),'au_plastik',dreh=(0,-1.13,0),n=(3,3,2.5)); n.rund([tuple(c),(-.56,-.355,.70)],.022,'au_plastik'); n.rund([(-.33,0,.40),(-.32,0,.62)],.008,'au_plastik'); n.polster((-.32,0,.635),(.022,.022,.028),'au_perlen',n=(2,2,2))
    # Innenspiegel mit Anhaenger
    n.polster((-.375,0,1.27),(.012,.115,.032),'au_plastik',n=(2.5,3,3),dreh=(0,-.15,.12)); n.rund([(-.40,0,1.30),(-.375,0,1.36)],.006,'au_plastik'); n.rund([(-.37,.01,1.245),(-.368,.012,1.13)],.0012,'au_perlen',6)
    for i in range(9): n.polster((-.369,.0115,1.235-i*.0115),(.005,.005,.005),'au_perlen',n=(2,2,2),falten=0,seg=(8,6))
    n.polster((-.367,.012,1.105),(.004,.022,.026),'au_papier',n=(2,2,2),falten=0,seg=(16,10))
    for y in(-.33,.33): n.flaeche(k_dach(),ecken([(-.33,y-.17),(-.20,y-.17),(-.20,y+.17),(-.33,y+.17)],.02),'au_himmel',ab=-.045,r=.006,tief=.012,g=.03)
    return b
def anbau(n,taxi):
    """Spiegel, Wischer, Antenne, Schmutzfaenger, Unterboden, Radhaeuser, Auspuff"""
    for s in(-1,):
        y=s*.752; n.rund([(-.640,y-s*.015,.925),(-.650,y+s*.030,.945),(-.655,y+s*.055,.965)],[.0] and .009,'au_plastik'); n.polster((-.652,s*.838,.985),(.030,.076,.047),'au_plastik',n=(2.4,3.6,3.6),dreh=(0,.05,s*.16),falten=0,seg=(40,26))
        n.polster((-.6235,s*.838,.985),(.004,.066,.037),'au_spiegel',n=(4,4,4),dreh=(0,.05,s*.16),falten=0,seg=(40,20))
    for y0,y1 in((-.50,-.10),(.06,.47)):
        p=lambda y,z,a:(float(XF(y,z))-a,y,z); n.dreh([(.013,0),(.013,.02),(.009,.026),(0,.026)],'au_plastik',(-.86,y0,.925),'z',16); n.rund([(-.862,y0,.945),p(y0+.05,.955,.030),p(y0*.45+y1*.55,.966,.024)],.004,'au_plastik'); n.zug([p(y,.950+.028*(y-y0)/.45,.016) for y in np.linspace(y0+.02,y1+.05,14)],[(-.004,-.010),(.004,-.010),(.0015,.012),(-.0015,.012)],'au_gummi',oben=(-.7,0,.7))
    n.rund([(-1.02,.735,.90),(-1.0,.737,1.10),(-.965,.739,1.52)],.0016,'au_chrom',6); n.dreh([(.012,0),(.011,.010),(.004,.016),(0,.016)],'au_plastik',(-1.02,.735,.888),'z',16)
    # Radhaeuser
    for ax in(VR,HR):
        for s in(-1,1):
            a=np.linspace(-.10,PI+.10,40); ri=RA+.006
            G=np.array([[(ax+ri*math.cos(t),s*y,.272+ri*math.sin(t)) for y in(.775,.70,.60,.45)] for t in a]); n.gitter(G,'au_unter',um=s>0,knick=2); G=np.array([[(ax+r*math.cos(t),s*.47,.272+r*math.sin(t)) for r in(ri,.02)] for t in a]); n.gitter(G,'au_unter',um=s>0,knick=2)
            # Schmutzfaenger
            x=ax+RA+.035; G=np.array([[(x+.03*(1-(z-.10)/.25)**2+.006*math.sin(y*40),s*y,z) for z in np.linspace(.125,.36,7)] for y in np.linspace(.60,.760,8)]); n.gitter(G,'au_gummi',knick=2); n.gitter(G+np.array([.004,0,0]),'au_gummi',um=True,knick=2)
    b=MB(); b.box(-1.0,-.60,.185,.62,.60,.245,'au_unter'); b.box(-1.74,-.42,.24,-1.0,.42,.40,'au_unter'); b.box(.62,-.46,.27,1.42,.46,.44,'au_unter'); b.box(1.40,-.68,.42,1.88,.68,.47,'au_unter'); n.dreh([(0,-.09),(.27,-.09),(.30,-.06),(.30,.10)],'au_unter',(1.56,.33,.40),'z',40); b.box(-1.88,-.60,.40,-1.80,.60,.60,'au_dunkel'); b.box(1.10,-.70,.44,1.90,.70,.50,'au_dunkel'); b.box(-1.80,-.46,.55,-1.1,.46,.60,'au_dunkel')
    for s in(-1,1): b.box(-1.0,s*.66-.05,.18,.68,s*.66+.05,.23,'au_unter')
    b.box(-.95,-.10,.17,.6,.10,.20,'au_unter'); b.cbox(-1.75,0,.24,.10,.95,.05,'au_unter')
    n.rund([(HR,-.66,.285),(HR,.66,.285)],.036,'au_guss'); n.polster((HR,0,.285),(.13,.13,.125),'au_guss',n=(2.2,2.2,2.2)); n.rund([(VR,-.62,.22),(VR,.62,.22)],.030,'au_guss')
    for s in(-1,1): n.rund([(HR-.02,s*.50,.26),(HR+.0,s*.49,.52)],.045,'au_guss',12); n.rund([(HR+.06,s*.45,.24),(HR+.13,s*.40,.50)],.022,'au_unter',10); n.rund([(HR,s*.44,.25),(HR-.45,s*.40,.29)],.015,'au_guss',8)
    n.rund([(-1.2,-.16,.21),(-.4,-.18,.155),(.35,-.20,.155)],.022,'au_auspuff'); n.dreh([(.0,-.28),(.075,-.27),(.082,-.25),(.082,.25),(.075,.27),(0,.28)],'au_auspuff',(1.50,-.30,.265),'x',24); n.rund([(.35,-.20,.155),(.70,-.24,.17),(.90,-.30,.36),(1.12,-.31,.36),(1.24,-.30,.27)],.020,'au_auspuff')
    w=glatt([(1.76,-.30),(1.90,-.33),(2.0,-.335)],.02); wg=[(a,b_,.265-.02*(a-1.76)) for a,b_ in w]; n.zug(wg,[(.0205*math.cos(a),.0205*math.sin(a)) for a in np.arange(14)/14*2*PI],'au_auspuff',knick=1.5,deckel=False); n.zug(wg,[(.0175*math.cos(a),.0175*math.sin(a)) for a in np.arange(14)[::-1]/14*2*PI],'au_dunkel',knick=1.5,deckel=False)
    return b
def rad():
    """Reifen 13 Zoll mit Blockprofil, Stahlfelge mit Lochkranz, Nabenkappe; Achse y, aussen +y"""
    n=Netz(); n.vorne=np.array([0,1.,0]); R=.297; B=.083; sg_=240
    pr=[(.170,-.068),(.176,-.077),(.195,-.0835),(.225,-.0865),(.250,-.0845),(.270,-.0785),(.283,-.0715),(.2905,-.064)]; m=np.linspace(-.0625,.0625,38); pr+=[(R-.0045*(abs(y)/.0625)**2.5,y) for y in m]; pr+=[(r,-y) for r,y in pr[:8][::-1]]; pr=np.array(pr); a=np.arange(sg_)/sg_*2*PI; X=np.repeat(pr[None],sg_,0); r=X[...,0].copy(); y=X[...,1]; A=a[:,None]
    lauf=np.abs(y)<.0626; ril=(np.abs(np.abs(y)-.012)<.0036)|(np.abs(np.abs(y)-.038)<.0034); t=(A*R+.012*np.sin(y*50)+.35*np.abs(y))%(2*PI*R/60); quer=(t<.0075)&(np.abs(y)>.040); quer2=((A*R-.5*y+.007)%(2*PI*R/60)<.003)&(np.abs(y)<.038)&(np.abs(y)>.014); r-=lauf*np.where(ril|quer,.0065,np.where(quer2,.004,0)) # Profil
    sch=(np.abs(y)>.063)&(r>.270); r-=sch*(t<.0075)*.003; r+=.0011*np.exp(-((r-.244)/.004)**2)+.0009*np.exp(-((r-.205)/.003)**2)+(.0008*(np.sin(A*160)>0)*np.exp(-((r-.228)/.008)**2)*(np.sin(A*2.5)>.55))
    x=r*np.cos(A); z=r*np.sin(A); pl=-R+.0085; dr_=np.maximum(pl-z,0); y=y*(1+.10*np.exp(-((z+R)/.05)**2)*(np.abs(y)>.05)); z=np.maximum(z,pl); G=np.stack([x,y,z],-1); n.gitter(G,'au_reifen',True,knick=.75,um=n._um(G,pr))
    fe=[(.0,.030),(.030,.030),(.052,.034),(.070,.040),(.085,.038),(.098,.030),(.112,.020),(.124,.017),(.134,.024),(.141,.042),(.147,.060),(.158,.064),(.169,.066),(.1755,.070),(.178,.076),(.1755,.080),(.171,.078)]
    n.dreh(fe[::-1],'au_felge',(0,0,0),seg=96,knick=1.2); n.dreh([(.171,-.075),(.16,-.06),(.150,-.02),(.143,.045)],'au_felge',(0,0,0),seg=48,knick=1.2)
    for i in range(12): # Lochkranz als dunkle Langloecher
        t=(i+.5)/12*2*PI; c=np.array([.117*math.cos(t),.0205,.117*math.sin(t)]); q=np.arange(14)/14*2*PI; er=np.array([math.cos(t),-.05,math.sin(t)]); et=np.array([-math.sin(t),0,math.cos(t)]); V=c+np.outer(np.cos(q)*.0085,er)+np.outer(np.sin(q)*.0125,et); n.dazu(np.concatenate([V,c[None]]),np.tile([0,1.,0],(15,1)),[[j,(j+1)%14,14] for j in range(14)],'au_dunkel')
    for i in range(4): t=i/4*2*PI+.4; n.dreh([(.0095,0),(.0095,.012),(.008,.015),(0,.015)],'au_chrom_matt',(.049*math.cos(t),.033,.049*math.sin(t)),seg=6)
    n.dreh([(.034,.030),(.034,.050),(.031,.058),(.022,.063),(0,.065)],'au_radkappe',(0,0,0),seg=36,knick=1.2); n.dreh([(.10,-.06),(.115,-.05),(.115,-.005),(.03,.0)],'au_guss',(0,0,0),seg=32)
    n.rund([(.150,.062,.0),(.158,.078,.0)],.0035,'au_gummi',8); return n
# ---------------------------------------------------------------- Zusammenbau
def mb_dazu(b,name): return b.mesh(name,.004)
def lada(farbe='taxi',name='au_wagen',saat=None):
    werkstoffe(); taxi=farbe=='taxi'; art='taxi' if taxi else 'privat'; sc=bpy.context.scene.collection; e=bpy.data.objects.new(name,None); e.empty_display_size=.5; sc.objects.link(e)
    if 'au_schild_'+farbe not in bpy.data.materials: p=f'{HG}/tex/au_schild/{farbe}.png'; schildbild(p,art,*(('٠٣٧٤','ط ع') if taxi else('٠٥١٨','ه ل'))); schildstoff('au_schild_'+farbe,p)
    if f'au_{farbe}_blech' not in bpy.data.meshes:
        n,g,inn,_=karosse(farbe,3 if taxi else 8); stossstange(n,-1); stossstange(n,1,not taxi); b2=anbau(n,taxi)
        if taxi: # Aufkleber auf der Heckscheibe
            c=k_scheibe(1)
            for y,z,r,w in((-.50,1.02,.042,1.),(.50,1.03,.030,1.5)): g.flaeche(c,[(y+r*w*math.cos(a),z+r*math.sin(a)) for a in np.arange(28)/28*2*PI],'au_papier',ab=.0046,rand=False,g=.02)
        else: g.flaeche(k_scheibe(1),ecken([(.44,1.0),(.55,1.0),(.545,1.055),(.435,1.055)],.01),'au_papier',ab=.0046,rand=False,g=.02)
        b1=innenraum(inn,taxi)
        for k,x in(('blech',n),('glas',g),('innen',inn)): x.netz(f'au_{farbe}_{k}')
        b1.mesh(f'au_{farbe}_kasten',.006).name=f'au_{farbe}_kasten'; b2.mesh(f'au_{farbe}_boden',.006).name=f'au_{farbe}_boden'
    if 'au_rad' not in bpy.data.meshes: rad().netz('au_rad')
    for k in('blech','glas','innen','kasten','boden'):
        o=bpy.data.objects.new(f'{name}_{k}',bpy.data.meshes[f'au_{farbe}_{k}']); sc.objects.link(o); o.parent=e
    for i,(x,s) in enumerate(((VR,-1),(VR,1),(HR,-1),(HR,1))):
        o=bpy.data.objects.new(f'{name}_rad{i}',bpy.data.meshes['au_rad']); sc.objects.link(o); o.parent=e; o.location=(x,s*(.683 if x<0 else .672),.2885); o.rotation_euler=(0,0,PI if s<0 else 0)
    return e
def bauen():
    for f,n,x,y,w in(('weiss','au_weiss_1',-20.5,3.0,.012),('taxi','au_taxi_1',-17,7.2,0),('taxi','au_taxi_2',-34,6.6,-.01)): e=lada(f,n); e.location=(x,y,-.14); e.rotation_euler=(0,0,w)
