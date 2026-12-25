"""Vier geparkte Wagen fuer das Nahstueck: schwarze staubige Stufenheck-Limousine (2 x, dazu dunkelblau), weisser kantiger
Fliessheck-Wagen mit Lufthutze, silberner Kleinwagen. Jeder Wagen ist EINE glatte Rechenflaeche F(p)=0; daraus werden Bleche,
Scheiben, Lampen mit Fugen und gerundeten Kanten geschnitten. Achsen wie autos_nah: vorn -x, z=0 Fahrbahn. Kennzeichen erfunden."""
from autos_nah import *
from autos_nah import smax,sst
smin=lambda a,b,r:-smax(-a,-b,r)
# ---------------------------------------------------------------- Netz aus Rechenflaeche
def grad(F,p,e=9e-4):
    return np.stack([F(p+np.eye(3)[i]*e)-F(p-np.eye(3)[i]*e) for i in range(3)],-1)/(2*e)
def huelle(F,lo,hi,h):
    """Oberflaechennetz (Naive Surface Nets), danach genau auf F=0 gezogen -> Ecken, Normalen, Dreiecke"""
    ax=[np.arange(lo[i],hi[i]+h,h) for i in range(3)]; nx,ny,nz=map(len,ax); v=np.empty((nx,ny,nz),'f4'); Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    for i,x in enumerate(ax[0]): v[i]=F(np.stack([np.full(Y.shape,x),Y,Z],-1))
    s=v<0; ecken_=[(a,b,c) for a in(0,1) for b in(0,1) for c in(0,1)]; sl=lambda o,n:slice(o,n-1+o); C=[v[sl(a,nx),sl(b,ny),sl(c,nz)] for a,b,c in ecken_]; k=sum((q<0).astype('i1') for q in C); akt=(k>0)&(k<8); idx=np.full(akt.shape,-1,'i4'); I=np.argwhere(akt); idx[akt]=np.arange(len(I)); W_=np.stack([q[akt] for q in C],1); P=np.zeros((len(I),3)); n=np.zeros(len(I))
    for i,a in enumerate(ecken_):
        for j,b in enumerate(ecken_):
            if j>i and sum(abs(a[q]-b[q]) for q in range(3))==1:
                m=(W_[:,i]<0)!=(W_[:,j]<0); t=np.where(m,W_[:,i]/np.where(m,W_[:,i]-W_[:,j],1),0); P+=(np.array(a)+t[:,None]*(np.array(b)-np.array(a)))*m[:,None]; n+=m
    p=np.array(lo)+(I+P/n[:,None])*h; Q=[]
    for d in range(3):
        e=np.argwhere(np.take(s,range(s.shape[d]-1),d)!=np.take(s,range(1,s.shape[d]),d)); a,b=[q for q in range(3) if q!=d]; e=e[(e[:,a]>0)&(e[:,b]>0)&(e[:,a]<s.shape[a]-1)&(e[:,b]<s.shape[b]-1)]; q=[]
        for da,db in((-1,-1),(0,-1),(0,0),(-1,0)): c=e.copy(); c[:,a]+=da; c[:,b]+=db; q.append(idx[c[:,0],c[:,1],c[:,2]])
        Q.append(np.stack(q,1))
    Q=np.concatenate(Q)
    for _ in range(5): g=grad(F,p); f=F(p); st=-f[:,None]*g/np.maximum((g*g).sum(-1,keepdims=True),1e-3); l=np.linalg.norm(st,axis=1,keepdims=True); p=p+st*np.minimum(1,h*.6/np.maximum(l,1e-9))
    N_=nrm(grad(F,p)); T=np.concatenate([Q[:,[0,1,2]],Q[:,[0,2,3]]]); return p,N_,dreht(p,N_,T)
def dreht(p,n,T):
    a=np.cross(p[T[:,1]]-p[T[:,0]],p[T[:,2]]-p[T[:,0]]); f=(a*(n[T[:,0]]+n[T[:,1]]+n[T[:,2]])).sum(1)<0; T=T.copy(); T[f]=T[f][:,::-1]; return T
def schnitt(M,f):
    """Netz M=(p,n,T,h) auf f>0 beschneiden"""
    p,n,T,hh=M; f=np.where(np.abs(f)<1e-9,1e-9,f); s=f>0; k=s[T].sum(1); aus=[T[k==3]]; ka=[]; 
    def kante(a,b): ka.append((a,b)); return ('k',len(ka)-1)
    X=[p];Xn=[n];Xh=[hh]; basis=len(p); neu={}
    alleA=[];alleB=[]; T1=T[k==1]; T2=T[k==2]
    def roll(t,eins): i=np.argmax(eins,1); r=np.arange(len(t)); return t[r,i],t[r,(i+1)%3],t[r,(i+2)%3]
    a1,b1,c1=roll(T1,s[T1]); a2,b2,c2=roll(T2,~s[T2]); E=np.concatenate([np.stack(q,1) for q in((a1,b1),(a1,c1),(b2,a2),(c2,a2))]) if len(T1)+len(T2) else np.zeros((0,2),int)
    if len(E):
        Eo=np.sort(E,1); u,inv=np.unique(Eo,axis=0,return_inverse=True); inv=inv.ravel(); fa,fb=f[u[:,0]],f[u[:,1]]; t=(fa/(fa-fb))[:,None]; X.append(p[u[:,0]]*(1-t)+p[u[:,1]]*t); Xn.append(nrm(n[u[:,0]]*(1-t)+n[u[:,1]]*t)); Xh.append(hh[u[:,0]]*(1-t[:,0])+hh[u[:,1]]*t[:,0]); i=inv+basis; m,q=len(T1),len(T2); ab1,ac1,ba2,ca2=i[:m],i[m:2*m],i[2*m:2*m+q],i[2*m+q:]
        aus+=[np.stack([a1,ab1,ac1],1),np.stack([b2,c2,ca2],1),np.stack([b2,ca2,ba2],1)]
    T=np.concatenate(aus); P=np.concatenate(X); Nn=np.concatenate(Xn); H=np.concatenate(Xh); u,inv=np.unique(T,return_inverse=True); return P[u],Nn[u],inv.reshape(-1,3).astype(int),H[u]
def feiner(M,F=None):
    p,n,T,h=M; E=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); u,i=np.unique(E,axis=0,return_inverse=True); i=i.ravel()+len(p); m=len(T); a,b,c=i[:m],i[m:2*m],i[2*m:]; q=(p[u[:,0]]+p[u[:,1]])/2; k=nrm(n[u[:,0]]+n[u[:,1]])
    if F is not None:
        for _ in range(2): q=q-k*(F(q)/np.maximum((grad(F,q)*k).sum(-1),.3))[:,None]
        k=nrm(grad(F,q))
    return np.concatenate([p,q]),np.concatenate([n,k]),np.concatenate([np.stack([T[:,0],a,c],1),np.stack([a,T[:,1],b],1),np.stack([c,b,T[:,2]],1),np.stack([a,b,c],1)]),np.concatenate([h,(h[u[:,0]]+h[u[:,1]])/2])
# ---------------------------------------------------------------- Felder (Umrisse in Projektionen)
def sd(pts):
    """vorzeichenbehafteter Abstand zum Vieleck, innen positiv"""
    a=np.array(pts,float); b=np.roll(a,-1,0); d=b-a; L=(d*d).sum(1); P=sg.Polygon(a)
    def f(u,v):
        o=np.empty(len(u))
        for i in range(0,len(u),40000):
            q=np.stack([u[i:i+40000],v[i:i+40000]],1)[:,None]; t=np.clip(((q-a)*d).sum(-1)/L,0,1); o[i:i+40000]=np.sqrt((((q-a)-t[...,None]*d)**2).sum(-1)).min(1)
        return np.where(shapely.contains_xy(P,u,v),o,-o)
    return f
def feld(proj,pts,r=.03,wo=None,rund=True):
    f=sd(ecken(pts,r) if rund else pts); wo=wo or(lambda p:9.)
    pr={'xz':lambda p:(p[:,0],p[:,2]),'xy':lambda p:(p[:,0],np.abs(p[:,1])),'yz':lambda p:(np.abs(p[:,1]),p[:,2]),'yz1':lambda p:(p[:,1],p[:,2])}.get(proj) or proj
    return lambda p:np.minimum(f(*pr(p)),wo(p))
def flaechig(g,p,n):
    """Abstand laengs der Flaeche statt in der Projektion"""
    o=np.asarray(g(p),float)*np.ones(len(p)); i=np.where(np.abs(o)<.09)[0]; q,m=p[i],n[i]; t=nrm(np.cross(m,np.where(np.abs(m[:,2:])<.8,[[0,0,1.]],[[1.,0,0]]))); b=np.cross(m,t); e=2e-3; gu=(g(q+t*e)-g(q-t*e))/(2*e); gv=(g(q+b*e)-g(q-b*e))/(2*e); o[i]/=np.clip(np.hypot(gu,gv),.22,3); return o
class Wagen:
    def __init__(s,F,lo,hi,h,beule=None): s.F=F; s.p,s.n,s.T=huelle(F,lo,hi,h); s.netz=Netz(); s.beule=beule or(lambda p:0*p[:,0]); s.weg=np.full(len(s.p),9.) ; s.voll=lambda:None
    def h(s,g): return flaechig(g,s.p,s.n)
    def teil(s,g,mat,fuge=.002,r=.003,tief=.016,ab=0.,saum=None,fein=0,nimm=True,rand=True,n=None,innen=False):
        """Feld g als eigenes Teil ausschneiden; fuge halbe Fugenbreite, ab Versatz nach aussen (Zahl oder f(p)), saum=(Breite,Werkstoff)"""
        d=s.h(g) if g is not None else np.full(len(s.p),9.); f=np.minimum(d,s.weg)-fuge
        if nimm and g is not None: s.weg=np.minimum(s.weg,-d)
        s.setz(f,mat,r,tief,ab,saum,fein,rand,n or s.netz)
    def setz(s,f,mat,r,tief,ab,saum,fein,rand,N_):
        M=schnitt((s.p,s.n,s.T,f),f)
        if not len(M[2]): print('leer',mat); return
        for _ in range(fein): M=feiner(M,s.F)
        p,n,T,h=M; e1=p[T[:,1]]-p[T[:,0]]; e2=p[T[:,2]]-p[T[:,0]]; a=np.cross(e1,e2); A2=np.maximum((a*a).sum(1),1e-18)[:,None]; gT=(np.cross(a,e2)*-(h[T[:,1]]-h[T[:,0]])[:,None]+np.cross(a,e1)*(h[T[:,2]]-h[T[:,0]])[:,None])/A2; G=np.zeros_like(p); fl=np.sqrt(A2)
        for i in range(3): np.add.at(G,T[:,i],gT*fl)
        G=nrm(G-(G*n).sum(1,keepdims=True)*n); s._G=G
        o=(ab(p) if callable(ab) else np.full(len(p),float(ab)))+s.beule(p)
        nn=n
        if callable(ab):
            t=nrm(np.cross(n,np.where(np.abs(n[:,2:])<.8,[[0,0,1.]],[[1.,0,0]]))); b=np.cross(n,t); e=5e-4; nn=nrm(n-t*((ab(p+t*e)-ab(p-t*e))/(2*e))[:,None]-b*((ab(p+b*e)-ab(p-b*e))/(2*e))[:,None])
        else:
            e=3e-3; dd=np.stack([s.beule(p+np.eye(3)[i]*e)-s.beule(p-np.eye(3)[i]*e) for i in range(3)],-1)/(2*e) if s.beule else 0; nn=nrm(n-(dd-(dd*n).sum(-1,keepdims=True)*n))
        P=p+n*o[:,None]
        def lege(m,mat,extra=None):
            q=np.unique(m); k=np.full(len(P),-1); k[q]=np.arange(len(q)); return q,k[m]
        if rand and r>0:
            hi=T[(h[T]>=r).all(1)]; rest=T[(h[T]<r).any(1)]
            Ma=(P,nn,rest,h); 
            zus=np.concatenate([G,p*0+n],1) # Kanten: Streifen 0..r gesondert
            i1=schnitt((np.concatenate([P,nn,G],1),nn,rest,h),h-r); i2=schnitt((np.concatenate([P,nn,G],1),nn,rest,h),r-h)
            teile=[(P,nn,hi,h),(i1[0][:,:3],nrm(i1[0][:,3:6]),i1[2],i1[3])]; q=i2[0]; hq=np.clip(i2[3],0,r); w=(r-hq)/r; nb=nrm(q[:,3:6]); g2=nrm(q[:,6:9]); teile.append((q[:,:3]-nb*(r*(1-np.sqrt(np.maximum(1-w*w,0))))[:,None],nrm(nb*np.sqrt(np.maximum(1-(w*.92)**2,.02))[:,None]-g2*(w*.92)[:,None]),i2[2],i2[3]))
        else: teile=[(P,nn,T,h)]
        for j,(a_,b_,t_,h_) in enumerate(teile):
            if not len(t_): continue
            if saum:
                x=schnitt((a_,b_,t_,h_),h_-saum[0]); y=schnitt((a_,b_,t_,h_),saum[0]-h_)
                for z,m in((x,mat),(y,saum[1])):
                    if len(z[2]): N_.dazu(z[0],z[1],dreht(z[0],z[1],z[2]),m)
            else: q=np.unique(t_); k=np.full(len(a_),-1); k[q]=np.arange(len(q)); N_.dazu(a_[q],b_[q],dreht(a_[q],b_[q],k[t_]),mat)
        if rand:
            E=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); u,c=np.unique(np.sort(E,1),axis=0,return_counts=True); u=u[c==1]; u=u[(h[u]<1e-6).all(1)]
            if len(u):
                a,b=u[:,0],u[:,1]; V=np.concatenate([P[a]-n[a]*r,P[b]-n[b]*r,P[b]-n[b]*tief,P[a]-n[a]*tief]); m=np.concatenate([-G[a],-G[b],-G[b],-G[a]]); k=len(u); i=np.arange(k); Fq=np.stack([i,i+k,i+2*k,i+3*k],1); q=np.cross(V[Fq[:,1]]-V[Fq[:,0]],V[Fq[:,3]]-V[Fq[:,0]]); f_=(q*m[:k]).sum(1)<0; Fq[f_]=Fq[f_][:,::-1]; N_.dazu(V,m,Fq,saum[1] if saum else mat)
    def rest(s,mat,**k): s.teil(None,mat,**k)
    def punkt(s,x,z,seite): p,_=strahl(np.array([[x,0,z]],float),np.array([[0,seite,0]],float),s.F,1.2); return p[0],nrm(grad(s.F,p))[0]
# ---------------------------------------------------------------- gemeinsame Teile
def werkstoffe_park():
    werkstoffe()
    if 'ap_schwarz' in bpy.data.materials: return
    lack('ap_schwarz','#08090e',staub=.04,unten=.07,rost=0,sprenkel=.17,ton='#8f8d88'); lack('ap_schwarz2','#0a0e1c',staub=.02,unten=.07,rost=0,sprenkel=.04,ton='#8f8d88'); lack('ap_blau','#0a1130',staub=.05,unten=.2,rost=0); lack('ap_weiss','#ecece8',staub=.30,unten=.6,rost=.6,c3=None); lack('ap_silber','#9fa3a6',staub=.30,unten=.6,rost=0)
    s=N('ap_silber') # Metalliclack
    c=lack('ap_silber','#a4a8ab',staub=.30,unten=.55,rost=0); b=next(q for q in c.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Metallic'].default_value=.55
    scheibe('ap_glas','#cfd8d3',.075); scheibe('ap_glas_hinten','#dbe3df',.05); scheibe('ap_glas_vorn','#c4cdc8',.05,False); scheibe('ap_glas_dunkel','#5c6662',.07); stoff('ap_gummi','#0c0c0c',.5,staub=.08,unten=.1); stoff('ap_plastik','#131313',.45,staub=.12,unten=.16,korn=420.); stoff('ap_steg','#08080a',.22,staub=.05,unten=.05)
    linse('ap_rot','#e00a10',.17,'#c4060c'); linse('ap_klar','#eef0f0',.10,'#d4d8da'); linse('ap_amber','#ff9a28',.45,'#f07a10')
    stoff('ap_grau','#5b5654',.92,staub=.1,unten=0.,korn=280.,Sheen_Weight=.4); stoff('ap_rotgrau','#6a4a4a',.92,staub=.1,unten=0.,korn=280.,Sheen_Weight=.4); stoff('ap_rotpack','#d01208',.35,staub=.05,unten=0.); stoff('ap_gelbpack','#f0a010',.35,staub=0.,unten=0.); stoff('ap_folie','#e9e9ea',.25,staub=.05,unten=0.)
    stoff('ap_kappe','#a9adb0',.32,.6,staub=.25,unten=.45); stoff('ap_gruen','#bfe6d8',.6,staub=.05,unten=0.); stoff('ap_himmelblau','#4f9ad0',.5,staub=.05,unten=0.); stoff('ap_grill','#101010',.45,staub=.3,unten=.4)
def radkappe(name,sp=5,R=.180,mat='ap_kappe'):
    """Reifen aus autos_nah plus Radblende mit Speichen"""
    if 'au_rad' not in bpy.data.meshes: rad().netz('au_rad')
    if name in bpy.data.meshes: return
    n=Netz(); r=np.concatenate([[0,.012,.024],np.linspace(.03,.150,22),np.linspace(.156,R,8)]); a=np.arange(240)/240*2*PI; Rr,A=np.meshgrid(r,a); t=np.abs(((A*sp/(2*PI))%1)-.5)*2 # 1=Speiche
    b=.52+.20*(Rr/.15)**1.5; loch=sst((b-t)/.10)*sst((Rr-.052)/.016)*sst((.153-Rr)/.012); y=.074+.012*np.exp(-(Rr/.09)**2)-.010*sst((Rr-.15)/.03)-.034*loch-.004*np.exp(-((Rr-.156)/.004)**2); G=np.stack([Rr*np.cos(A),y,Rr*np.sin(A)],-1); n.gitter(G,mat,True,knick=2,um=False)
    q=np.concatenate(n.NN); 
    if q[:,1].mean()<0: n.NN=[-w for w in n.NN]; n.F=[f[:,::-1] for f in n.F]
    n.dreh([(.026,.084),(.026,.092),(.020,.095),(0,.096)],'au_chrom_matt',(0,0,0),seg=28); n.dreh([(.02,.030),(.150,.030)],'au_dunkel',(0,0,0),seg=40); n.netz(name)
def raeder(e,name,kappe,vr,hr,spur,rr,lenk=0.):
    for i,(x,s) in enumerate(((vr,-1),(vr,1),(hr,-1),(hr,1))):
        for m in('au_rad',*([kappe] if kappe else[])):
            o=bpy.data.objects.new(f'{name}_{m}{i}',bpy.data.meshes[m]); bpy.context.scene.collection.objects.link(o); o.parent=e; f=rr/.2885; o.scale=(f,1.06,f); o.location=(x,s*spur,rr); o.rotation_euler=(0,0,(PI if s<0 else 0)+(lenk if x==vr else 0))
def radkasten(n,ax,ra,zc,y0,y1):
    for a_ in ax:
        for s in(-1,1):
            a=np.linspace(-.12,PI+.12,40); ri=ra+.004; G=np.array([[(a_+ri*math.cos(t),s*y,zc+ri*math.sin(t)) for y in(y1,(y0+y1)/2,y0)] for t in a]); n.gitter(G,'au_unter',um=s>0,knick=2); G=np.array([[(a_+r*math.cos(t),s*(y0+.02),zc+r*math.sin(t)) for r in(ri,.02)] for t in a]); n.gitter(G,'au_unter',um=s>0,knick=2)
def unterbau(n,vr,hr,L0,L1,b,zb=.20):
    k=MB(); k.box(vr+.36,-b+.06,zb-.02,hr-.36,b-.06,zb+.05,'au_unter'); k.box(L0+.18,-.48,zb,vr+.36,.48,zb+.12,'au_unter'); k.box(hr-.36,-.48,zb+.05,L1-.12,.48,zb+.18,'au_unter'); k.box(L1-.45,-b+.14,zb+.10,L1-.14,b-.14,zb+.2,'au_unter')
    n.rund([(hr,-b+.12,.29),(hr,b-.12,.29)],.035,'au_guss'); n.rund([(vr,-b+.12,.25),(vr,b-.12,.25)],.03,'au_guss'); n.dreh([(0,-.22),(.08,-.21),(.085,.21),(0,.22)],'au_auspuff',(L1-.42,-.36,zb+.05),'x',24); n.rund([(L1-.25,-.38,zb+.04),(L1-.03,-.40,zb+.03)],.021,'au_auspuff',14); return k
def sitze(n,xv,xh,zs,yb,st,kopf,lehne=.60):
    """Vordersitze, Rueckbank mit Kopfstuetzen, Lenkrad, Armaturenbrett"""
    for y in(-.36,.36):
        n.polster((xv,y,zs),(.26,.245,.085),st,n=(4,4,2.6),dreh=(0,-.10,0)); q=lambda G:np.stack([G[...,0]-.022*np.clip(np.abs(G[...,1])/.2-.6,0,1)*np.sign(-G[...,0]+.001),G[...,1]*(1-.18*np.clip(G[...,2]/.3,0,1)),G[...,2]],-1)
        n.polster((xv+.31,y,zs+.32),(.065,.235,.32),st,n=(2.6,3.4,4),dreh=(0,.26,0),formen=q); n.polster((xv+.435,y,zs+.70),(.045,.125,.085),kopf,n=(2.6,3,3),dreh=(0,.22,0))
        for a in(-.045,.045): n.rund([(xv+.38,y+a,zs+.56),(xv+.42,y+a,zs+.66)],.006,'au_chrom')
    n.polster((xh,0,zs),(.25,yb-.12,.10),st,n=(4,8,2.8)); n.polster((xh+.25,0,zs+.28),(.075,yb-.13,.28),st,n=(2.8,8,3.4),dreh=(0,.34,0))
    for y in(-.36,.36): n.polster((xh+.37,y,zs+.615),(.050,.135,.085),kopf,n=(2.6,3.2,3),dreh=(0,.25,0))
def lenkrad(n,x,y,z):
    c=Vector((x,y,z)); M=Matrix.Rotation(-1.1,3,'Y'); n.zug([tuple(c+M@Vector((.185*math.cos(a),.185*math.sin(a),0))) for a in np.arange(40)/40*2*PI],[(.014*math.cos(a),.014*math.sin(a)) for a in np.arange(9)/9*2*PI],'au_vinyl',oben=tuple(M@Vector((0,0,1))),zu=True,knick=1.5); n.polster(tuple(c),(.06,.085,.028),'au_plastik',dreh=(0,-1.1,0),n=(3,3,2.5))
    for a in(0,PI): n.polster(tuple(c+M@Vector((.12*math.sin(a+.0),.12*math.cos(a),-.006))),(.020,.07,.010),'au_plastik',dreh=(0,-1.1,0),n=(4,3,3),falten=0,seg=(16,8))
def spiegel(n,x,y,z,s,mat):
    n.polster((x,s*y,z),(.050,.100,.062),mat,n=(2.3,2.8,2.8),dreh=(0,0,s*.22),falten=0,seg=(44,26)); n.polster((x+.044,s*y-s*.004,z),(.006,.082,.047),'au_spiegel',n=(4,3,3),dreh=(0,0,s*.22),falten=0,seg=(40,20)); n.polster((x-.005,s*(y-.10),z-.045),(.035,.055,.022),'au_plastik',n=(2.5,3,2.5),falten=0,seg=(24,12))
def wischer(n,F_scheibe,paare,z0,mat='au_gummi'):
    for y0,y1 in paare:
        p=lambda y,z,a:(float(F_scheibe(y,z))-a,y,z); n.rund([p(y0,z0-.02,.012),p(y0*.7+y1*.3,z0+.015,.026),p(y0*.4+y1*.6,z0+.03,.020)],.0045,'au_plastik'); n.zug([p(y,z0+.012+.04*(y-y0)/(y1-y0),.012) for y in np.linspace(y0,y1,14)],[(-.004,-.010),(.004,-.010),(.0015,.012),(-.0015,.012)],mat,oben=(-.6,0,.8))
def griff(w,x,z,mat,ab=.022,s_=(-1,1)):
    for s in s_:
        p,n=w.punkt(x,z,s); ry=math.atan2(n[2],1); w.netz.polster(p-n*.004,(.062,.008,.026),'au_dunkel',n=(2.4,2,2.4),dreh=(s*ry,0,0),falten=0,seg=(32,14)); w.netz.polster(p+n*ab*.75+np.array([.006,0,.004]),(.074,.010,.0125),mat,n=(4,2.5,2.6),dreh=(s*ry,0,0),falten=0,seg=(40,14))
def schild(n,x,z,farbe,neig=0.,vorn=1):
    b,h_=.178,.0765; e=lambda y,q:(x-neig*q+.002*math.sin(y*16),vorn*y,z+q); 
    for i in range(6): a,c=-b+2*b*i/6,-b+2*b*(i+1)/6; V=np.array([e(a,-h_),e(c,-h_),e(c,h_),e(a,h_)]); m=nrm(np.cross(V[1]-V[0],V[2]-V[0])); n.dazu(V,np.tile(m,(4,1)),[[0,1,2,3]],farbe,np.array([[i/6,0],[(i+1)/6,0],[(i+1)/6,1],[i/6,1.]]))
def kennzeichen(k,z,b):
    p=f'{HG}/tex/au_schild/{k}.png'; m='ap_schild_'+k
    if m not in bpy.data.materials: schildbild(p,'privat',z,b); schildstoff(m,p)
    return m
def innenhaut(w,feld_,scheiben,zg,mo='au_himmel',mu='au_vinyl'):
    d=np.minimum(w.h(feld_),np.min([-w.h(g) for g in scheiben],0)); 
    for m,f in((mo,np.minimum(d,w.p[:,2]-zg)),(mu,np.minimum(d,zg-w.p[:,2]))): w.setz(f,m,.0,.0,-.030,None,0,False,w.netz)
def fertig(name,teile):
    for k,x in teile.items(): (x.netz(f'{name}_{k}') if isinstance(x,Netz) else setattr(x.mesh(f'{name}_{k}',.006),'name',f'{name}_{k}'))
def stelle(name,typ,teile,lackwechsel=None):
    sc=bpy.context.scene.collection; e=bpy.data.objects.new(name,None); e.empty_display_size=.5; sc.objects.link(e)
    for k in teile:
        o=bpy.data.objects.new(f'{name}_{k}',bpy.data.meshes[f'{typ}_{k}']); sc.objects.link(o); o.parent=e
        for i,m in enumerate(o.data.materials):
            if lackwechsel and m.name in lackwechsel: o.material_slots[i].link='OBJECT'; o.material_slots[i].material=bpy.data.materials[lackwechsel[m.name]]
    return e
# ================================================================ 1: rundliche Stufenheck-Limousine
class A_:
    VR,HR,RA,ZC=-1.325,1.21,.338,.305
    D=Pch([.1,.2,.30,.45,.60,.72,.80,.88,.96,1.1,1.3],[.10,.055,.028,.008,0,.003,.012,.032,.066,.14,.28])
    ZT=Pch([-2.4,-2.2,-1.9,-1.5,-1.05,-.6,.8,1.4,1.8,2.15,2.4],[.70,.745,.835,.925,.985,.99,1.03,1.068,1.066,1.045,1.02])
    @staticmethod
    def W(x,z): return .855-.040*np.abs(np.minimum(x,0)/2.2)**2.6-.040*np.abs(np.maximum(x,0)/2.2)**2.6-A_.D(np.clip(z,.1,1.3))
    @staticmethod
    def Xh(y,z): a=np.abs(y)/.8; return 2.215-.13*a**2.6-.16*np.maximum(z-.80,0)+.035*sst((.648-z)/.05)-.25*np.maximum(.36-z,0)
    @staticmethod
    def Xv(y,z): a=np.abs(y)/.8; return 2.255-.26*a**2.4-.55*np.maximum(z-.60,0)**1.15-.25*np.maximum(.36-z,0)+.018*sst((.56-z)/.03)
    XF=staticmethod(lambda y,z:-1.10+1.72*(z-.97)+.16*(np.abs(y)/.7)**2.2)
    XB=staticmethod(lambda y,z:1.70-2.02*(z-1.04)-.17*(np.abs(y)/.62)**2.2)
    WG=staticmethod(lambda x,z:.752-.25*(z-.98)-.36*np.maximum(z-.98,0)**2-.040*(np.minimum(x-.1,0)/1.2)**2-.085*(np.maximum(x-.1,0)/1.25)**2)
    @staticmethod
    def F(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; a=np.abs(y); q=np.clip(x,-2.4,2.4); k=smax(smax(a-A_.W(q,z),x-A_.Xh(y,z),.13),-x-A_.Xv(y,z),.17); top=z-(A_.ZT(q)-.045*(a/.8)**2.2+.010*sst((.52-np.abs(a-.0))/.16)*sst((-x-1.1)/.2)); k=smax(k,top,.055); k=smax(k,.17-z,.03)
        ro=z-(1.458-.062*((x-.20)/.98)**2-.055*(a/.6)**2.4); g=smax(smax(a-A_.WG(x,z),(A_.XF(y,z)-x)*.50,.05),(x-A_.XB(y,z))*.44,.055); g=smax(smax(g,ro,.085),.90-z,.01)
        return smin(k,g,.030)
def limousine():
    if 'ap_a_blech' in bpy.data.meshes: return
    A=A_; r=random.Random(4); w=Wagen(A.F,(-2.36,-.95,.12),(2.36,.95,1.50),.0125,Beulen(21,[((.7,.82,.62),(.15,.3,.10),.004),((-1.9,-.6,.55),(.12,.2,.08),.006),((1.9,.75,.80),(.10,.2,.08),.004),((1.75,-.2,1.05),(.2,.2,.3),.0025)])); m='ap_schwarz'; n=w.netz
    seite=lambda p:np.abs(p[:,1])-.50; vorn=lambda p:-p[:,0]-.0; heck=lambda p:p[:,0]-.0
    for ax in(A.VR,A.HR): w.weg=np.minimum(w.weg,-w.h(lambda p,ax=ax:np.minimum(A.RA-np.hypot(p[:,0]-ax,p[:,2]-A.ZC),np.abs(p[:,1])-.4)))
    w.weg=np.minimum(w.weg,w.p[:,2]-.200)
    DLO=sg.Polygon(ecken([(-.965,.985),(-.60,1.185),(-.30,1.300),(.02,1.352),(.36,1.354),(.74,1.300),(1.04,1.200),(1.27,1.098),(1.24,1.070),(.30,1.022)],.10,8)); bx=lambda a,b,c=0:sg.Polygon([(a,0),(b,0),(b-c,2),(a-c,2)])
    fv=ring(DLO.intersection(bx(-2,.175))); fh=ring(DLO.intersection(bx(.245,1.183,.36))); fd=ring(DLO.intersection(bx(1.208,4,.36))); sch=[]
    for q in(fv,fh,fd): g=feld('xz',ring(sg.Polygon(q).buffer(-.012).buffer(.012)),0,seite,False); w.teil(g,'ap_glas',fuge=.0012,r=.002,tief=.010,ab=-.0015,saum=(.013,'ap_gummi')); sch.append(g)
    fs=feld('yz',[(-.70,.90),(.70,.90),(.715,.985),(.575,1.362),(.30,1.384),(-.30,1.384)],.05,lambda p:-p[:,0]-.1); fs=(lambda q:(lambda p:q(p)))(feld('yz1',[(-.700,1.004),(-.35,1.000),(0,.998),(.35,1.000),(.700,1.004),(.592,1.366),(.30,1.388),(-.30,1.388),(-.592,1.366)],.045,lambda p:-p[:,0]-.1)); w.teil(fs,'ap_glas_vorn',fuge=.001,r=.002,tief=.01,ab=.001,saum=(.011,'ap_gummi')); sch.append(fs)
    hs=feld('yz1',[(-.605,1.104),(-.33,1.094),(0,1.090),(.33,1.094),(.605,1.104),(.495,1.355),(.26,1.376),(-.26,1.376),(-.495,1.355)],.055,lambda p:p[:,0]-.3); w.teil(hs,'ap_glas_hinten',fuge=.001,r=.002,tief=.01,ab=.001,saum=(.015,'ap_gummi')); sch.append(hs)
    # B-Saeule und Fensterstege schwarz
    w.teil(feld('xz',ring(DLO.buffer(.007)),0,seite,False),'ap_steg',fuge=0,r=.0,rand=False,ab=-.001)
    # Dachzierleisten
    w.teil(lambda p:np.minimum(np.minimum(.0065-np.abs(np.abs(p[:,1])-(.532-.045*((p[:,0]-.1)/.9)**2)),p[:,2]-1.33),9),'ap_gummi',fuge=0,r=.001,tief=.006,ab=-.002)
    t=lambda p:(np.abs(p[:,1])+np.maximum(2.215-p[:,0],0)*.92,p[:,2]); la=[(.475,.955),(.72,.968),(1.03,.915),(1.10,.86),(.99,.735),(.80,.672),(.62,.676),(.555,.74)]; hk=lambda p:p[:,0]-1.55
    kl=feld(t,[(.40,1.0),(.70,1.0),(.70,.86),(.585,.80),(.40,.80)],.02,hk); lam=feld(t,la,.03,hk); rot=lambda p:np.minimum(lam(p),-kl(p)); klar=lambda p:np.minimum(lam(p),kl(p))
    rk=lambda p:-.030-.007*np.cos(np.hypot(t(p)[0]-.80,p[:,2]-.80)*105)-.0022*np.sin(t(p)[0]*330)-.018*np.exp(-((t(p)[0]-.79)**2+(p[:,2]-.82)**2)/.0025)
    w.teil(lam,'au_reflektor',ab=rk,rand=False,fuge=0,fein=2,nimm=False); fl=lambda p:.002+.0008*np.sin(t(p)[0]*420); w.teil(klar,'ap_klar',ab=.002,fuge=.0006,r=.0025,tief=.02,fein=1); w.teil(rot,'ap_rot',ab=.002,fuge=.0006,r=.0025,tief=.02,fein=1)
    for s in(-1,1):
        for a,b in((.62,.86),(.80,.79),(.93,.84)): y=min(a,.70); n.polster((2.12-max(a-.62,0)*.42,s*y,b),(.016,.018,.018),'ap_folie',n=(2,2,2),falten=0,seg=(16,10))
    # Heckdeckel, Haube
    lid=feld('yz1',[(-.655,1.5),(-.655,.985),(-.462,.955),(-.545,.74),(-.60,.690),(-.595,.657),(.595,.657),(.60,.690),(.545,.74),(.462,.955),(.655,.985),(.655,1.5)],.02,lambda p:np.minimum(p[:,0]-(1.625+.10*(1-(np.abs(p[:,1])/.66)**2)*.6),1.115-p[:,2])); w.teil(lid,m,fuge=.0022)
    w.teil(feld('xy',[(-1.115,-.1),(-1.085,.30),(-1.02,.685),(-1.45,.715),(-1.90,.66),(-2.005,.40),(-2.04,.0),(-2.04,-.1)],.04,lambda p:p[:,2]-.66),m,fuge=.0024)
    # Tueren
    tu=DLO.buffer(.029).union(sg.Polygon([(-.835,.295),(1.0,.295),(1.06,.62),(1.10,.80),(1.235,1.09),(.9,1.12),(-.93,1.0),(-.875,.80)])).difference(sg.Point(A.HR,A.ZC).buffer(A.RA+.045,40)).buffer(-.02).buffer(.04).buffer(-.02)
    for a,b in((-2,.208),(.208,3)): q=ring(tu.intersection(bx(a,b))); w.teil(feld('xz',q,0,seite,False),m,fuge=.0022)
    # Front: Scheinwerfer, Grill, Stossfaenger
    tv=lambda p:(np.abs(p[:,1])+np.maximum(2.255+p[:,0],0)*.8,p[:,2]); vk=lambda p:-p[:,0]-1.5; sw=feld(tv,[(.42,.655),(.70,.645),(1.08,.72),(1.17,.815),(.90,.80),(.45,.735)],.03,vk); w.teil(sw,'ap_folie',ab=lambda p:-.035-.02*np.cos((tv(p)[0]-.62)*26)*np.cos((p[:,2]-.715)*22),rand=False,fuge=0,fein=2,nimm=False); w.teil(sw,'au_glas_lampe',ab=.002,fuge=.001,r=.003,tief=.02,fein=1)
    w.teil(feld('yz1',[(-.38,.600),(.38,.600),(.40,.690),(-.40,.690)],.02,vk),'ap_grill',ab=lambda p:-.010-.006*np.sign(np.sin(p[:,2]*260)),fuge=.001,r=.003,tief=.02,saum=(.010,'au_chrom'),fein=1); w.teil(feld('yz1',[(-.52,.33),(.52,.33),(.46,.45),(-.46,.45)],.03,vk),'ap_grill',ab=-.03,r=.006,tief=.04); 
    w.teil(lambda p:np.minimum(.652-p[:,2],np.maximum(p[:,0]-A.HR-.20,-p[:,0]+A.VR-.20)),m,fuge=.0018)
    w.teil(feld('xz',[(-.6,.20),(.86,.20),(.86,.288),(-.97,.288),(-.97,.20)],.004,seite),m,fuge=.0012)
    w.rest(m,fuge=0,r=.004,tief=.02)
    kb=feld('xz',[(-1.02,.34),(-1.02,1.0),(-.3,1.42),(.9,1.42),(1.56,1.09),(1.56,.8),(.85,.34)],.01); innenhaut(w,kb,sch,1.03)
    for x in(.09,.965): griff(w,x,.845+.03*(x>.5),m)
    spiegel(n,-.80,.910,1.030,1,m); n.polster((-.80,-.835,1.00),(.095,.045,.060),m,n=(2.8,2.3,2.8),dreh=(0,0,.10),falten=0,seg=(44,26)); n.polster((-.80,-.79,.975),(.05,.05,.025),'au_plastik',falten=0,seg=(24,12)) # links eingeklappt
    p,q=w.punkt(-1.66,.70,-1); n.polster(p,(.030,.006,.014),'ap_amber',falten=0,seg=(24,10)); p,q=w.punkt(-1.66,.70,1); n.polster(p,(.030,.006,.014),'ap_amber',falten=0,seg=(24,10))
    wischer(n,A.XF,((-.58,.02),(-.02,.60)),.985)
    # Zeichen hinten: Raute ohne Schrift, kurze Leiste; Kennzeichen
    X=lambda y,z:float(A.Xh(y,z)); V=np.array([(X(0,.92)+.001,0,.970),(X(0,.92)+.004,-.027,.92),(X(0,.92)+.007,0,.870),(X(0,.92)+.004,.027,.92),(X(0,.92)+.018,0,.92)]); Fr=[(0,1,4),(1,2,4),(2,3,4),(3,0,4)]
    for f in Fr: a=V[list(f)]; k=nrm(np.cross(a[1]-a[0],a[2]-a[0])); k=k*np.sign(k[0]); n.dazu(a,np.tile(k,(3,1)),[[0,1,2]] if np.cross(a[1]-a[0],a[2]-a[0])[0]>0 else [[0,2,1]],'au_chrom')
    for i in range(5): y=-.30+i*.045; n.polster((X(y,.80)+.002,y,.80),(.004,.016,.011),'au_chrom_matt',n=(4,4,4),falten=0,seg=(16,8))
    n.polster((X(0,.755)-.002,0,.772),(.022,.26,.014),m,n=(3,8,3),falten=0,seg=(40,12)); schild(n,X(0,.69)+.024,.690,kennzeichen('a','٠٦٢٣','ص ك')); schild(n,-X(0,.5)-.052,.49,kennzeichen('a','٠٦٢٣','ص ك'),0,-1)
    # Innenraum
    sitze(n,-.08,.78,.50,.72,'ap_grau','ap_rotgrau'); lenkrad(n,-.52,-.36,.90); n.polster((-.83,0,.90),(.27,.70,.085),'au_vinyl',n=(3,9,2.5),falten=.002,seg=(60,16)); n.polster((-.42,0,1.315),(.012,.115,.032),'au_plastik',n=(2.5,3,3))
    b=unterbau(n,A.VR,A.HR,-2.25,2.2,.80); b.box(1.08,-.62,1.000,1.60,.62,1.020,'au_vinyl'); b.box(1.10,-.70,.4,1.13,.70,1.0,'au_dunkel'); b.box(-1.0,-.70,.3,-.98,.70,.95,'au_dunkel')
    for s in(-1,1): n.polster((1.23,s*.40,1.022),(.09,.12,.022),'au_plastik',falten=0) # Lautsprecher
    # Papiere, rote Packung, Tuete auf der Ablage
    def blatt(x,y,z,lx,ly,dreh_,mat,wel=.006):
        U,Vv=np.meshgrid(np.linspace(-.5,.5,9),np.linspace(-.5,.5,9),indexing='ij'); c,s=math.cos(dreh_),math.sin(dreh_); a,b_=U*lx,Vv*ly; G=np.stack([x+a*c-b_*s,y+a*s+b_*c,z+wel*(1+np.sin(U*5+dreh_*9)*np.cos(Vv*4))+.012*np.maximum(U,0)**2],-1); n.gitter(G,mat,knick=2); 
        if n.NN[-1][:,2].mean()<0:
            for i in range(-8,0): n.NN[i]=-n.NN[i]; n.F[i]=n.F[i][:,::-1]
    blatt(1.43,-.44,1.024,.21,.30,.25,'au_papier'); blatt(1.40,-.40,1.034,.20,.28,.05,'ap_folie'); blatt(1.49,-.22,1.026,.09,.20,.1,'ap_folie'); blatt(1.37,.10,1.03,.22,.30,-.25,'au_papier',.014); blatt(1.38,.07,1.046,.20,.24,.15,'ap_folie',.016); blatt(1.51,.40,1.026,.07,.13,.05,'ap_folie')
    n.polster((1.33,-.22,1.066),(.050,.135,.045),'ap_rotpack',n=(3,5,3),dreh=(0,0,.12),falten=.006)
    for y in(-.295,-.14): n.dreh([(.028,-.001),(.028,.0015),(0,.0015)],'ap_gelbpack',(1.377,y,1.068),'x',24)
    n.polster((1.35,.27,1.05),(.07,.10,.030),'ap_folie',n=(2.6,3,2.4),dreh=(0,0,.5),falten=.02)
    # Pruefzettel an der Frontscheibe rechts innen
    for z,h_ in((1.30,.040),(1.21,.033)):
        for s in(1,): V=np.array([(float(A.XF(y,q))+.010,y,q) for y,q in((s*.545,z-h_),(s*.465,z-h_),(s*.465,z+h_*.9),(s*.545,z+h_*.9))]); V[:,1]*=1-(V[:,2]-1.25)*.25; k=nrm(np.cross(V[1]-V[0],V[2]-V[0])); k*=np.sign(-k[0]); n.dazu(V,np.tile(k,(4,1)),[[0,1,2,3]],'ap_gruen')
    radkasten(n,(A.VR,A.HR),A.RA,A.ZC,.50,.80); fertig('ap_a',{'blech':n,'boden':b}); radkappe('ap_kappe_a',7,.186)
# ================================================================ 2: kantiger Fliessheck-Wagen
class B_:
    VR,HR,RA,ZC=-1.345,1.165,.325,.285
    D=Pch([.1,.2,.30,.42,.55,.70,.725,.86,.95,1.2],[.09,.048,.020,.004,0,.002,.009,.028,.046,.12])
    ZT=Pch([-2.3,-2.05,-1.5,-.95,-.4,1.0,1.8,2.2],[.735,.757,.838,.908,.925,.945,.955,.945])
    XF=staticmethod(lambda y,z:-1.000+1.62*(z-.90)+.09*(np.abs(y)/.65)**2.2)
    XB=staticmethod(lambda y,z:1.900-2.05*(z-.94)-.06*(np.abs(y)/.65)**2.2)
    WG=staticmethod(lambda x,z:.755-.25*(z-.93)-.12*np.maximum(z-.93,0)**2-.022*((x-.2)/1.1)**2)
    Xh=staticmethod(lambda y,z:2.085-.025*(np.abs(y)/.8)**2.2-.10*np.maximum(z-.62,0)-.2*np.maximum(.4-z,0))
    Xv=staticmethod(lambda y,z:2.170-.040*(np.abs(y)/.8)**2.2-.10*np.maximum(z-.58,0)-.2*np.maximum(.4-z,0))
    @staticmethod
    def F(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; a=np.abs(y); q=np.clip(x,-2.3,2.2); W=.832-.026*np.abs(np.minimum(x,0)/2.1)**2.4-.026*np.abs(np.maximum(x,0)/2.1)**2.4-B_.D(np.clip(z,.1,1.2)); k=smax(smax(a-W,x-B_.Xh(y,z),.045),-x-B_.Xv(y,z),.035)
        k=smax(k,z-(B_.ZT(q)-.018*(a/.8)**2+.007*sst((.60-a)/.02)*sst((-x-1.0)/.05)),.014); k=smax(k,.17-z,.02); g=smax(smax(a-B_.WG(x,z),(B_.XF(y,z)-x)*.525,.022),(x-B_.XB(y,z))*.456,.04); g=smax(g,z-(1.372-.022*((x-.38)/.8)**2-.026*(a/.6)**2.4),.028); g=smax(g,.86-z,.01); return smin(k,g,.012)
def fliessheck():
    if 'ap_b_blech' in bpy.data.meshes: return
    A=B_; w=Wagen(A.F,(-2.2,-.90,.12),(2.2,.90,1.46),.0125,Beulen(33,[((-.3,-.8,.55),(.2,.3,.1),.006),((1.7,.8,.6),(.12,.3,.1),.007),((-1.6,-.3,.88),(.2,.15,.3),.004)])); m='ap_weiss'; n=w.netz; seite=lambda p:np.abs(p[:,1])-.50; vk=lambda p:-p[:,0]-1.6; hk=lambda p:p[:,0]-1.6
    for ax in(A.VR,A.HR): w.weg=np.minimum(w.weg,-w.h(lambda p,ax=ax:np.minimum(A.RA-np.hypot(p[:,0]-ax,p[:,2]-A.ZC),np.abs(p[:,1])-.4)))
    w.weg=np.minimum(w.weg,w.p[:,2]-.205); bx=lambda a,b,c=0:sg.Polygon([(a,.93),(b,.93),(b-c,1.33),(a-c,1.33)]).buffer(.0)
    DLO=sg.Polygon(ecken([(-.800,.950),(-.265,1.282),(.98,1.280),(1.40,1.090),(1.48,.968)],.03)); sch=[]
    for q in(bx(-2,.165),bx(.235,.985,.02),bx(1.05,3,.02)): q=DLO.intersection(q).buffer(-.015).buffer(.015); g=feld('xz',ring(q),0,seite,False); w.teil(g,'ap_glas',fuge=.0012,r=.002,tief=.012,ab=-.004,saum=(.013,'ap_gummi')); sch.append(g)
    fs=feld('yz1',[(-.675,.930),(0,.922),(.675,.930),(.590,1.315),(0,1.328),(-.590,1.315)],.04,lambda p:-p[:,0]); w.teil(fs,'ap_glas_vorn',fuge=.001,r=.002,ab=.001,saum=(.018,'ap_gummi')); hs=feld('yz1',[(-.63,1.0),(0,.995),(.63,1.0),(.565,1.300),(0,1.316),(-.565,1.300)],.04,lambda p:p[:,0]-.3); w.teil(hs,'ap_glas_dunkel',fuge=.001,r=.002,ab=.001,saum=(.018,'ap_gummi')); sch+=[fs,hs]
    # Hutze, Haube, Heckklappe
    w.teil(feld('xy',[(-1.245,-.1),(-1.245,.175),(-1.150,.215),(-1.140,-.1)],.012,lambda p:p[:,2]-.7),'au_dunkel',fuge=0,r=.002,tief=.012,ab=lambda p:.004+.028*np.clip((p[:,0]+1.235)/.08,0,1)); w.teil(feld('xy',[(-1.36,-.1),(-1.36,.20),(-1.125,.245),(-1.110,-.1)],.02,lambda p:p[:,2]-.7),m,fuge=0,r=.006,tief=.03,ab=lambda p:.002+.018*np.clip((p[:,0]+1.36)/.12,0,1))
    w.teil(feld('xy',[(-1.04,-.1),(-.965,.70),(-2.09,.70),(-2.115,.0),(-2.115,-.1)],.02,lambda p:p[:,2]-.74),m,fuge=.0026)
    # Front: vertiefte schwarze Blende mit runden Scheinwerfern
    bl=feld('yz1',[(-.740,.575),(.740,.575),(.740,.718),(-.740,.718)],.02,vk); w.teil(bl,'ap_grill',ab=lambda p:-.040-.004*np.sign(np.sin(p[:,2]*230))*(np.abs(p[:,1])<.33),r=.006,tief=.045,fuge=.001,fein=1)
    for s in(-1,1):
        for y,R in((.625,.067),(.462,.063)): n.dreh([(R+.006,-.02),(R+.006,.014),(R,.016),(R-.003,.010)],'au_chrom',(-2.115+.012*(y>.5),s*y,.646),'x',44,flip=-1); n.dreh([(0,.017),(R*.5,.0145),(R-.001,.008)][::-1],'au_glas_lampe',(-2.115+.012*(y>.5),s*y,.646),'x',44,flip=-1); n.dreh([(R-.002,.0),(R*.75,-.03),(R*.4,-.045),(0,-.05)],'au_silber',(-2.115+.012*(y>.5),s*y,.646),'x',44,flip=-1); n.polster((-2.09,s*y,.646),(.02,.012,.012),'ap_folie',falten=0,seg=(12,8))
    # Stossfaenger schwarz, Seitenleiste, Heckleuchten
    for f_ in(lambda p:-p[:,0]+A.VR-.36,lambda p:p[:,0]-A.HR-.36): w.teil(lambda p,f_=f_:np.minimum(np.minimum(p[:,2]-.385,.545-p[:,2]),f_(p)),'ap_plastik',fuge=0,r=.012,tief=.06,ab=.042)
    w.teil(feld('xz',[(-.98,.445),(.80,.445),(.80,.500),(-.98,.500)],.006,seite),'ap_plastik',fuge=0,r=.004,tief=.012,ab=.010)
    la=feld('yz',[(.36,.660),(.745,.660),(.745,.800),(.36,.800)],.010,hk); w.teil(la,'au_reflektor',ab=lambda p:-.03+.01*np.cos(p[:,1]*50),rand=False,fuge=0,nimm=False,fein=1); w.teil(lambda p:np.minimum(la(p),np.abs(p[:,1])-.64),'ap_amber',ab=.003,fuge=.001,r=.003,fein=1); w.teil(la,'ap_rot',ab=.003,fuge=.001,r=.003,fein=1); w.teil(feld('yz1',[(-.36,.660),(.36,.660),(.36,.800),(-.36,.800)],.006,hk),'au_plastik',ab=-.004,fuge=.001)
    w.teil(feld('yz1',[(-.675,.835),(.675,.835),(.675,1.5),(-.675,1.5)],.02,lambda p:p[:,0]-1.02),m,fuge=.0024)
    tu=DLO.buffer(.034).union(sg.Polygon([(-.86,.285),(.90,.285),(1.03,.60),(1.06,.945),(-.86,.945)])).difference(sg.Point(A.HR,A.ZC).buffer(A.RA+.045,40)).intersection(sg.Polygon([(-2,0),(1.075,0),(1.075,.93),(1.035,1.5),(-2,1.5)])).buffer(-.012).buffer(.024).buffer(-.012)
    for a,b in((-2,.20),(.20,3)): w.teil(feld('xz',ring(tu.intersection(sg.box(a,0,b,2))),0,seite,False),m,fuge=.0024)
    w.rest(m,fuge=0,r=.004,tief=.02); innenhaut(w,feld('xz',[(-.95,.34),(-.9,.95),(-.30,1.33),(1.05,1.33),(1.75,1.02),(1.75,.8),(.85,.34)],.01),sch,.955)
    for x in(.055,.86): griff(w,x,.80,'au_plastik',.014)
    for s in(-1,1): spiegel(n,-.70,.860,.985,s,'ap_steg'); p,q=w.punkt(-2.03,.65,s); n.polster(p,(.045,.008,.045),'ap_amber',n=(5,3,5),falten=0,seg=(24,12))
    wischer(n,A.XF,((-.50,.02),(.02,.55)),.932); sitze(n,.02,.86,.47,.70,'au_sitz','au_sitz'); lenkrad(n,-.42,-.35,.86); n.polster((-.70,0,.875),(.22,.66,.065),'au_vinyl',n=(3,9,2.5),falten=.002); n.polster((-.42,0,1.225),(.012,.11,.03),'au_plastik',n=(2.5,3,3)); n.polster((-.70,-.12,.95),(.05,.10,.012),'ap_folie',falten=.02)
    for z in(1.255,1.195): # runde blaue Zettel
        c=np.array([float(A.XF(.52,z))+.008,.515-(z-1.25)*.25,z]); t=nrm(np.array([1.62,0,1.])); a=np.arange(20)/20*2*PI; V=np.concatenate([c+np.outer(np.cos(a)*.026,[0,1,0])+np.outer(np.sin(a)*.026,t),c[None]]); n.dazu(V,np.tile(nrm(np.array([-1.,0,1.62])),(21,1)),[[i,(i+1)%20,20] for i in range(20)],'ap_himmelblau')
    schild(n,2.086,.735,kennzeichen('b','٠١٩٦','د ق')); schild(n,-2.222,.465,kennzeichen('b','٠١٩٦','د ق'),0,-1)
    b=unterbau(n,A.VR,A.HR,-2.14,2.05,.77); b.box(1.12,-.62,.92,1.78,.62,.935,'au_vinyl'); b.box(-.93,-.68,.3,-.91,.68,.9,'au_dunkel'); radkasten(n,(A.VR,A.HR),A.RA,A.ZC,.47,.775); fertig('ap_b',{'blech':n,'boden':b})
# ================================================================ 3: kleiner Fuenftuerer
class C_:
    VR,HR,RA,ZC=-1.15,1.225,.312,.275
    D=Pch([.1,.2,.30,.45,.60,.74,.82,.92,1.02,1.2],[.09,.05,.024,.006,0,.004,.014,.030,.055,.13])
    ZT=Pch([-1.9,-1.7,-1.45,-1.1,-.8,1.0,1.9],[.72,.80,.90,.99,1.02,1.06,1.05])
    XF=staticmethod(lambda y,z:-1.115+1.42*(z-1.0)+.13*(np.abs(y)/.65)**2.2)
    XB=staticmethod(lambda y,z:1.640-.42*(z-1.0)-.55*np.maximum(z-1.3,0)-.12*(np.abs(y)/.65)**2.2)
    WG=staticmethod(lambda x,z:.735-.20*(z-1.0)-.28*np.maximum(z-1.0,0)**2-.035*((x-.1)/1.2)**2)
    Xh=staticmethod(lambda y,z:1.700-.10*(np.abs(y)/.75)**2.4-.10*np.maximum(z-.75,0)+.045*sst((.652-z)/.05)-.2*np.maximum(.36-z,0))
    Xv=staticmethod(lambda y,z:1.750-.24*(np.abs(y)/.75)**2.4-.40*np.maximum(z-.60,0)-.2*np.maximum(.36-z,0))
    @staticmethod
    def F(p):
        x,y,z=p[...,0],p[...,1],p[...,2]; a=np.abs(y); q=np.clip(x,-1.9,1.9); W=.797-.035*np.abs(np.minimum(x,0)/1.75)**2.4-.025*np.abs(np.maximum(x,0)/1.75)**2.4-C_.D(np.clip(z,.1,1.2))
        for ax in(C_.VR,C_.HR): W=W+.012*np.exp(-((np.hypot(x-ax,z-.275)-.33)/.05)**2)
        k=smax(smax(a-W,x-C_.Xh(y,z),.11),-x-C_.Xv(y,z),.14); k=smax(k,z-(C_.ZT(q)-.04*(a/.75)**2.2),.05); k=smax(k,.17-z,.03); g=smax(smax(a-C_.WG(x,z),(C_.XF(y,z)-x)*.576,.05),(x-C_.XB(y,z))*.90,.07); g=smax(g,z-(1.490-.055*((x-.15)/.95)**2-.045*(a/.6)**2.4),.075); g=smax(g,.93-z,.01); return smin(k,g,.022)
def kleinwagen():
    if 'ap_c_blech' in bpy.data.meshes: return
    A=C_; w=Wagen(A.F,(-1.85,-.88,.12),(1.85,.88,1.55),.0125,Beulen(44,[((.5,-.8,.6),(.15,.3,.1),.004)])); m='ap_silber'; n=w.netz; seite=lambda p:np.abs(p[:,1])-.48; vk=lambda p:-p[:,0]-1.2; hk=lambda p:p[:,0]-1.2
    for ax in(A.VR,A.HR): w.weg=np.minimum(w.weg,-w.h(lambda p,ax=ax:np.minimum(A.RA-np.hypot(p[:,0]-ax,p[:,2]-A.ZC),np.abs(p[:,1])-.4)))
    w.weg=np.minimum(w.weg,w.p[:,2]-.205); sch=[]; DLO=sg.Polygon(ecken([(-.86,1.02),(-.42,1.305),(.0,1.378),(.55,1.385),(.95,1.335),(1.10,1.24),(1.085,1.13),(.60,1.075)],.05)); bx=lambda a,b,c=0:sg.Polygon([(a,0),(b,0),(b-c,2),(a-c,2)])
    for q in(bx(-3,.145),bx(.225,3)): q=DLO.intersection(q).buffer(-.02).buffer(.02); g=feld('xz',ring(q),0,seite,False); w.teil(g,'ap_glas_dunkel',fuge=.0012,r=.002,tief=.01,ab=-.003,saum=(.013,'ap_gummi')); sch.append(g)
    fs=feld('yz1',[(-.665,1.02),(0,1.005),(.665,1.02),(.575,1.385),(0,1.42),(-.575,1.385)],.05,lambda p:-p[:,0]-.2); hs=feld('yz1',[(-.58,1.075),(.58,1.075),(.50,1.385),(0,1.405),(-.50,1.385)],.06,hk)
    w.teil(fs,'ap_glas_vorn',fuge=.001,r=.002,ab=.001,saum=(.014,'ap_gummi')); w.teil(hs,'ap_glas_dunkel',fuge=.001,r=.002,ab=.001,saum=(.018,'ap_gummi')); sch+=[fs,hs]
    t=lambda p:(np.abs(p[:,1])+np.maximum(1.66-p[:,0],0)*.8,p[:,2]); la=feld(t,[(.615,1.10),(.80,1.13),(.92,1.10),(.90,.86),(.84,.755),(.60,.775),(.585,.90)],.04,hk); ws=lambda p:np.minimum(la(p),.030-np.abs(p[:,2]-.905)); w.teil(la,'au_reflektor',ab=lambda p:-.03+.012*np.cos((p[:,2]-.9)*45),rand=False,fuge=0,nimm=False,fein=1); w.teil(ws,'ap_klar',ab=.003,fuge=.0008,r=.003,fein=1); w.teil(la,'ap_rot',ab=.003,fuge=.0008,r=.003,fein=1)
    w.teil(feld('yz1',[(-.585,.665),(.585,.665),(.575,1.10),(.545,1.46),(-.545,1.46),(-.575,1.10)],.03,hk),m,fuge=.0024); w.teil(feld('xy',[(-1.12,-.1),(-1.0,.63),(-1.30,.66),(-1.58,.50),(-1.64,0),(-1.64,-.1)],.03,lambda p:p[:,2]-.7),m,fuge=.0024)
    tv=lambda p:(np.abs(p[:,1])+np.maximum(1.75+p[:,0],0)*.8,p[:,2]); sw=feld(tv,[(.44,.665),(.72,.65),(1.0,.76),(1.06,.90),(.86,.875),(.50,.76)],.04,vk); w.teil(sw,'ap_folie',ab=lambda p:-.035-.02*np.cos((tv(p)[0]-.66)*26)*np.cos((p[:,2]-.75)*20),rand=False,fuge=0,fein=1,nimm=False); w.teil(sw,'au_glas_lampe',ab=.002,fuge=.001,r=.003,fein=1); w.teil(feld('yz1',[(-.40,.31),(.40,.31),(.36,.46),(-.36,.46)],.03,vk),'ap_grill',ab=-.025,r=.006,tief=.04); w.teil(feld('yz1',[(-.30,.62),(.30,.62),(.34,.68),(-.34,.68)],.02,vk),'ap_grill',ab=-.012,r=.004,tief=.02)
    w.teil(feld('xz',[(-.80,.500),(.80,.500),(.80,.548),(-.80,.548)],.008,seite),'au_plastik',fuge=0,r=.004,tief=.012,ab=.010)
    w.teil(lambda p:np.minimum(.658-p[:,2],np.maximum(p[:,0]-A.HR-.22,-p[:,0]+A.VR-.22)),m,fuge=.0018)
    tu=DLO.buffer(.036).union(sg.Polygon([(-.86,.29),(.90,.29),(1.05,.70),(1.10,1.10),(-.90,1.03)])).difference(sg.Point(A.HR,A.ZC).buffer(A.RA+.045,40)).buffer(-.02).buffer(.04).buffer(-.02)
    for a,b in((-2,.185),(.185,3)): w.teil(feld('xz',ring(tu.intersection(sg.box(a,0,b,2))),0,seite,False),m,fuge=.0024)
    w.rest(m,fuge=0,r=.004,tief=.02); innenhaut(w,feld('xz',[(-1.0,.34),(-1.0,1.05),(-.4,1.45),(1.3,1.45),(1.55,.95),(1.5,.7),(.85,.34)],.01),sch,1.06)
    for x in(.05,.95): griff(w,x,.905,m)
    for s in(-1,1): spiegel(n,-.72,.875,1.07,s,m); n.zug([(x,s*(.565-.03*((x-.15)/.95)**2),float(1.490-.055*((x-.15)/.95)**2-.045*(.565/.6)**2.4)+.022) for x in np.linspace(-.35,.95,24)],[(-.010,-.010),(.010,-.010),(.008,.010),(-.008,.010)],'au_plastik')
    wischer(n,A.XF,((-.50,.05),(.0,.52)),1.03); sitze(n,.02,.80,.55,.68,'ap_grau','ap_grau'); lenkrad(n,-.45,-.34,.95); n.polster((-.80,0,.96),(.24,.64,.07),'au_vinyl',n=(3,9,2.5),falten=.002); schild(n,1.707,.80,kennzeichen('c','٠٧٣٥','و ر')); schild(n,-1.80,.50,kennzeichen('c','٠٧٣٥','و ر'),0,-1); n.polster((1.692,0,.92),(.006,.034,.022),'au_chrom',falten=0)
    b=unterbau(n,A.VR,A.HR,-1.7,1.66,.75); b.box(-1.0,-.66,.3,-.98,.66,.98,'au_dunkel'); radkasten(n,(A.VR,A.HR),A.RA,A.ZC,.47,.755); fertig('ap_c',{'blech':n,'boden':b}); radkappe('ap_kappe_c',6,.178)
def wagen(art,name,ort,dreh=0.,wechsel=None,lenk=0.):
    werkstoffe_park(); f,typ,k,A,sp,rr=dict(a=(limousine,'ap_a','ap_kappe_a',A_,.715,.303),b=(fliessheck,'ap_b',None,B_,.690,.290),c=(kleinwagen,'ap_c','ap_kappe_c',C_,.680,.275))[art]
    if 'au_rad' not in bpy.data.meshes: rad().netz('au_rad')
    f(); e=stelle(name,typ,('blech','boden'),wechsel); raeder(e,name,k,A.VR,A.HR,sp,rr,lenk); e.location=ort; e.rotation_euler=(0,0,dreh); return e
# Lage aus den Fotos 7 und 10 zurueckgerechnet (mind. 4 Punkte je Wagen, Kameras f7/f10): alle drei Laengsparker stehen bei y=2.17..2.30, Drehung ~0.
# Der Bordstein (GW in strasse.py) ist danach auf 1.35 gesetzt. ANS_FOTO=False stellt die Wagen stattdessen sauber an den Bordstein.
ANS_FOTO=True
def bauen():
    z=-.14; import strasse; y0=0. if ANS_FOTO else max(0.,strasse.GW+.83-2.17)
    wagen('a','ap_schwarz_1',(12.73,2.17+y0,z),.045); wagen('a','ap_schwarz_2',(-6.34,2.235+y0,z),.022,{'ap_schwarz':'ap_schwarz2'}); wagen('b','ap_weiss_1',(-1.46,2.295+y0,z),-.02)
    wagen('c','ap_silber_1',(6.3,-.57,z),1.72); wagen('a','ap_blau_1',(1.9,-1.45,z),-1.4,{'ap_schwarz':'ap_blau'})
