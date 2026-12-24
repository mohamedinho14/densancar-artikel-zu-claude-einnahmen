"""Menschen aus MakeHuman-Daten (CC0): Koerperform mischen, Kleidung anpassen, Haltung setzen. Eigene Kleidung: Galabeya, Kopftuch.
MakeHuman: x = links, y = oben, z = vorne, 1 = 10 cm. Ausgabe: x = vorne, z = oben, Meter."""
import os,json,re,math,glob
import numpy as np
import haare
HAARE={}; AUGE={}
HG=os.path.dirname(os.path.abspath(__file__)); MH=HG+'/mh'
def find(n):
    g=glob.glob(f'{MH}/**/{glob.escape(n)}',recursive=True); assert g,n; return g[0]
def obj(p):
    v=[];t=[];F=[];g='';G=[]
    for l in open(p,encoding='utf8',errors='ignore'):
        a=l.split()
        if not a: continue
        if a[0]=='v': v.append([float(q) for q in a[1:4]])
        elif a[0]=='vt': t.append([float(q) for q in a[1:3]])
        elif a[0]=='g': g=a[1] if len(a)>1 else ''
        elif a[0]=='f': q=[(b.split('/')+[''])[:2] for b in a[1:]]; F.append(([int(b[0])-1 for b in q],[int(b[1])-1 if b[1] else 0 for b in q])); G.append(g)
    return np.array(v),np.array(t) if t else np.zeros((1,2)),F,G
BV,BT,BF,BG=obj(find('base.obj')); SK=json.load(open(find('default.mhskel'))); WT=json.load(open(find('default_weights.mhw')))['weights']; BN=list(SK['bones']); BI={b:i for i,b in enumerate(BN)}
W0=np.zeros((len(BV),len(BN)),'f')
for b,l in WT.items():
    a=np.array(l); W0[a[:,0].astype(int),BI[b]]=a[:,1]
W0/=np.maximum(W0.sum(1,keepdims=True),1e-6)
def target(V,n,w):
    if abs(w)<1e-3: return
    for l in open(find(n)):
        if l[0]!='#' and l.strip(): a=l.split(); V[int(a[0])]+=w*np.array([float(q) for q in a[1:4]])
def body(sex='male',age='young',weight=0.,muscle=0.,afr=.35):
    V=BV.copy()
    for e,w in(('caucasian',1-afr),('african',afr)): target(V,f'{e}-{sex}-{age}.target',w)
    base=f'universal-{sex}-{age}-'; ws=[('averageweight',1-abs(weight)),('maxweight',max(0,weight)),('minweight',max(0,-weight))]; ms=[('averagemuscle',1-abs(muscle)),('maxmuscle',max(0,muscle)),('minmuscle',max(0,-muscle))]
    for m,a in ms:
        for w,c in ws: target(V,base+m+'-'+w+'.target',a*c)
    return V
def cloth(path,V):
    """mhclo: Kleidungspunkte aus Koerperpunkten"""
    d=os.path.dirname(path); sc=[1,1,1]; ob=mt=None; R=[]; dele=set(); mode=''
    for l in open(path,encoding='utf8',errors='ignore'):
        a=l.split()
        if not a or a[0][0]=='#': continue
        if a[0]=='verts': mode='v'; continue
        if a[0]=='delete_verts': mode='d'; continue
        if a[0] in('x_scale','y_scale','z_scale'): k='xyz'.index(a[0][0]); sc[k]=abs(V[int(a[1])][k]-V[int(a[2])][k])/float(a[3]); continue
        if a[0]=='obj_file': ob=a[1]; continue
        if a[0]=='material': mt=a[1]; continue
        if a[0][0].isalpha(): continue
        if mode=='v' and len(a) in(1,9): R.append((int(a[0]),0,0,1,0,0,0,0,0) if len(a)==1 else tuple([int(q) for q in a[:3]]+[float(q) for q in a[3:9]]))
        elif mode=='d':
            i=0
            while i<len(a):
                if i+2<len(a) and a[i+1]=='-': dele|=set(range(int(a[i]),int(a[i+2])+1)); i+=3
                else: dele.add(int(a[i])); i+=1
    R=np.array(R,float).reshape(-1,9); assert len(R),path; ix=R[:,:3].astype(int); w=R[:,3:6]; P=(V[ix]*w[:,:,None]).sum(1)+R[:,6:9]*np.array(sc); Wt=(W0[ix]*w[:,:,None]).sum(1); Wt=np.clip(Wt,0,None); Wt/=np.maximum(Wt.sum(1,keepdims=True),1e-6)
    v,t,F,_=obj(os.path.join(d,ob)); n=len(v); assert n<=len(P),(path,n,len(P)); dif=nor=None
    for l in open(os.path.join(d,mt)):
        a=l.split()
        if len(a)>1 and a[0]=='diffuseTexture': dif=os.path.join(d,os.path.basename(a[1]))
        if len(a)>1 and a[0]=='normalmapTexture': nor=os.path.join(d,os.path.basename(a[1]))
    return P[:n],Wt[:n],t,F,dif,nor,dele
def rot(a,b):
    a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); c=a@b; v=np.cross(a,b); K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c) if c>-.9999 else -np.eye(3)
s_=lambda b:b.split('.')[0]
def axis(d,a):
    d=d/np.linalg.norm(d); K=np.array([[0,-d[2],d[1]],[d[2],0,-d[0]],[-d[1],d[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
NEXT={'upperarm01':'lowerarm01','lowerarm01':'wrist','upperleg01':'lowerleg01','lowerleg01':'foot'}
def pose(V,sets,P):
    """P: Knochen -> Zielrichtung (x links, y oben, z vorne)"""
    J=lambda n:V[SK['joints'][n]].mean(0); hd={b:J(SK['bones'][b]['head']) for b in BN}; tl={b:J(SK['bones'][b]['tail']) for b in BN}; G={};T={}
    def go(b):
        if b in G: return
        p=SK['bones'][b]['parent']
        if p: go(p); g,t=G[p],T[p]; h=g@(hd[b]-hd[p])+t
        else: g=np.eye(3); h=hd[b].copy()
        if b in P:
            s=b.split('.'); e=NEXT.get(s[0]); d=(hd[e+'.'+s[1]] if e else tl[b])-hd[b]; g=rot(g@d,np.array(P[b],float))@g
        tw=P.get('dreh',0) if s_(b) in('lowerarm02','wrist') else 0
        if tw: d=g@(tl[b]-hd[b]); g=axis(d,tw*(1 if b.endswith('.L') else -1)*.5)@g
        if P.get('griff') and b.startswith('finger'): # Finger locker kruemmen und zusammenlegen
            sd=b[-1]; k=int(b[6]); j=int(b[8]); hd_=lambda n:hd[f'{n}.{sd}']; lang=hd_('finger3-1')-hd_('wrist'); quer=hd_('finger5-1')-hd_('finger2-1'); w_=P['griff']*{1:.35,2:.85,3:1.,4:1.1,5:1.2}[k]*{1:.8,2:1.15,3:.75}[j]; nrm=np.cross(quer,lang); nrm/=np.linalg.norm(nrm); innen=1. if np.dot(tl[f'finger3-3.{sd}']-hd_('finger3-1'),nrm)*1.>np.dot(lang,nrm) else -1.
            if j==1 and k>1: d=g@(tl[b]-hd[b]); z=G[SK['bones'][b]['parent']]@(tl[f'finger3-1.{sd}']-hd_('finger3-1')); d/=np.linalg.norm(d); z/=np.linalg.norm(z); m_=d*.35+z*.65; g=rot(d,m_)@g
            g=axis(G[SK['bones'][b]['parent']]@quer if j==1 else g@quer,w_*innen*P.get('griffsinn',1.))@g
        G[b]=g; T[b]=h
    for b in BN: go(b)
    A=np.array([G[b] for b in BN]); H=np.array([hd[b] for b in BN]); Q=np.array([T[b] for b in BN]); O=Q-np.einsum('bij,bj->bi',A,H); out=[]
    for v,w in sets: out.append(np.einsum('vb,bij,vj->vi',w,A,v,optimize=True)+w@O)
    return out
def arm(s,u,l): return {f'upperarm01.{s}':u,f'lowerarm01.{s}':l}
def leg(s,u,l,f): return {f'upperleg01.{s}':u,f'lowerleg01.{s}':l,f'foot.{s}':f}
FT=(.12,-.42,1); fr=lambda s:(FT[0]*(1 if s=='L' else -1),FT[1],FT[2])
ARM0={**arm('L',(.2,-1,-.03),(.07,-1,.22)),**arm('R',(-.2,-1,-.03),(-.07,-1,.22))}
ST={**leg('L',(.1,-1,.02),(.02,-1,-.03),fr('L')),**leg('R',(-.1,-1,.02),(-.02,-1,-.03),fr('R'))}
SI={**leg('L',(.2,-.12,1),(.03,-1,.08),fr('L')),**leg('R',(-.2,-.12,1),(-.03,-1,.08),fr('R'))}
POSE={'steht':{**ARM0,**ST},'geht':{**arm('L',(.16,-1,-.42),(.05,-1,.1)),**arm('R',(-.16,-1,.32),(-.03,-.8,.65)),**leg('L',(.04,-1,.45),(.0,-1,.1),(.05,-.1,1)),**leg('R',(-.04,-1,-.3),(0,-.86,-.62),(-.05,-.95,.7))},
 'fahrer':{**leg('L',(.2,.17,1),(.03,-1,-.08),fr('L')),**leg('R',(-.2,.17,1),(-.03,-1,-.08),fr('R')),**arm('L',(.42,-.9,.1),(.13,.1,1)),**arm('R',(-.42,-.9,.1),(-.13,.1,1))},'sitzt':{**SI,**arm('L',(.2,-1,.25),(-.15,-.35,1)),**arm('R',(-.2,-1,.25),(.15,-.35,1))},
 'handy':{**ST,**arm('L',(.2,-1,.0),(.05,-1,.2)),**arm('R',(-.25,-1,.25),(.35,1,.55))},'kocht':{**ST,**arm('L',(.2,-1,.25),(-.1,-.15,1)),**arm('R',(-.22,-.95,.4),(.1,-.05,1))},'ruft':{**ST,**arm('L',(.2,-1,.05),(.05,-1,.2)),**arm('R',(-.75,.45,.45),(-.15,1,.35))},'huefte':{**ST,**arm('L',(.62,-1,-.25),(-.75,-.5,.35)),**arm('R',(-.2,-1,.05),(-.05,-1,.25))}}
def region(keys): return [i for i,g in enumerate(BG) if any(g.startswith(k) for k in keys)]
def normals(v,F):
    n=np.zeros_like(v)
    for f,_ in F: a=np.cross(v[f[1]]-v[f[0]],v[f[2]]-v[f[0]]); n[f]+=a
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
def glatt(v,F,k,it,fest=None):
    nb=[set() for _ in v]
    for f,_ in F:
        for a in range(len(f)): nb[f[a]].add(f[a-1]); nb[f[a-1]].add(f[a])
    ids=[i for i in range(len(v)) if nb[i]]; L=[list(nb[i]) for i in ids]
    for _ in range(it): m=np.array([v[l].mean(0) for l in L]); v=v.copy(); v[ids]+=(m-v[ids])*k
    return v
def robe(V,laenge=1.,weit=.15,hals=True):
    """Galabeya/Abaya: Rock- und Koerperhuelle des Grundnetzes, geweitet und geglaettet"""
    y=V[:,1]; hip=V[SK['joints']['upperleg01.L____head']].mean(0)[1]; sk=[BF[i] for i in region(['helper-skirt'])]; ti=[BF[i] for i in region(['helper-tights'])]; top=max(y[q] for f,_ in sk for q in f); wr=V[SK['joints']['wrist.L____head']].mean(0); nk=V[SK['joints']['neck01____head']].mean(0)[1]
    T=[f for f in ti if min(y[q] for q in f[0])>top-1.1 or abs(V[f[0]][:,0]).min()>2.6]; F=T+sk; v=V.copy(); n=normals(v,F); idx=sorted({q for f,_ in F for q in f}); r=np.zeros(len(v)); r[idx]=weit; sk_=set(q for f,_ in sk for q in f)
    for q in idx:
        if q in sk_: r[q]=weit*(1.2+.8*(top-y[q])/max(1,top-min(y[a] for a in sk_)))
    v=v+n*r[:,None]; v=glatt(v,F,.5,6); return v,F
def kopftuch(V,NT=72,lang=18):
    """Tuch: Ringe um den Kopf bis unters Kinn, danach faellt der Stoff ueber Hals und Schultern"""
    J=lambda n:V[SK['joints'][n]].mean(0); eye=(J('eye.L____head')+J('eye.R____head'))/2; ids=np.array(sorted({q for i in region(['body']) for q in BF[i][0]})); ids=ids[(np.abs(V[ids][:,0])<2.6)&(V[ids][:,1]>eye[1]-6)]; B=V[ids]; top=B[:,1].max(); kopf=B[B[:,1]>eye[1]-.3]; cz=(kopf[:,2].max()+kopf[:,2].min())/2; kinn=eye[1]-1.12; th=np.arange(NT)/NT*2*np.pi; D=np.c_[np.sin(th),np.cos(th)]; H=np.c_[B[:,0],B[:,2]-cz]
    vo=D[:,1]; vorne=np.clip((vo-.35)/.5,0,1); vorne=vorne*vorne*(3-2*vorne); hinten=np.clip((-vo-.05)/.6,0,1); hinten=hinten*hinten*(3-2*hinten)
    R=[];n1=44; ys=[top+.1-(top+.1-(kinn-.42))*(k/n1)**1.35 for k in range(1,n1+1)]; r0=None; rate=.10+.42*vorne
    for k,y in enumerate(ys):
        m=np.abs(B[:,1]-min(y,top-.04))<.17; m&=np.hypot(B[:,0],B[:,2]-cz)<1.5; r=(H[m]@D.T).max(0)+.1 if m.any() else r0
        r=r+.30*hinten*math.exp(-((y-eye[1]+.05)/.55)**2) # Haarknoten unter dem Tuch
        if y>top-.25: r=r*math.sqrt(max(.03,1-((y-top+.25)/.36)**2))
        if r0 is not None and y<eye[1]+.2: r=np.maximum(r,r0-rate*(ys[k-1]-y))
        for _ in range(2): r=(np.roll(r,1)+2*r+np.roll(r,-1))/4
        R.append(np.c_[D[:,0]*r,np.full(NT,y),D[:,1]*r+cz]); r0=r
    y=np.full(NT,ys[-1]); r=r0; zu=.062+.055*vorne+.03*hinten
    zu=.088+.050*vorne+.022*hinten
    for k in range(lang):
        r=r+zu; p=D*r[:,None]; d=np.hypot(p[:,None,0]-H[None,:,0],p[:,None,1]-H[None,:,1]); hh=np.where((d<.32)&(B[None,:,1]<ys[-1]+.1),B[None,:,1],-99).max(1)+.22; y=np.minimum(np.maximum(hh+.10,y-.075),y-.004); y=(np.roll(y,1)+2*y+np.roll(y,-1))/4
        if k>2:
            q=y
            for _ in range(6*(k-2)): q=(np.roll(q,1)+2*q+np.roll(q,-1))/4
            y=np.maximum(q,np.where(hh>-50,hh-.05,-99))
        R.append(np.c_[p[:,0],y,p[:,1]+cz])
    v=np.concatenate([[[0,top+.12,cz]]]+R); F=[([0,1+a,1+(a+1)%NT],[0,0,0]) for a in range(NT)]; el=lambda c:np.sqrt((c[...,0]/.60)**2+((c[...,1]-eye[1]+.13)/.93)**2); weg=set(); da=set()
    for k in range(len(R)-1):
        for a in range(NT):
            f=[1+k*NT+a,1+(k+1)*NT+a,1+(k+1)*NT+(a+1)%NT,1+k*NT+(a+1)%NT]; c=v[f].mean(0)
            if c[2]>cz+.3 and el(c)<1: weg|=set(f); continue
            F.append((f,[0]*4)); da|=set(f)
    rd=np.array(sorted(weg&da)) # Rand der Gesichtsoeffnung genau auf die Ellipse ziehen
    if len(rd): e=el(v[rd]); my=eye[1]-.13; v[rd,0]/=e; v[rd,1]=my+(v[rd,1]-my)/e
    w=np.array([W0[ids[np.argsort(((B-q)**2).sum(1))[:6]]].mean(0) for q in v]); return v,w/np.maximum(w.sum(1,keepdims=True),1e-6),F
def netz(name,sets,mats_):
    import bpy
    me=bpy.data.meshes.new(name); vs=[];fs=[];uv=[];mi=[];o=0; ms=[]
    for (v,t,F,m) in sets:
        used=sorted({q for f,_ in F for q in f}); mp={q:i+o for i,q in enumerate(used)}; vs+=[(p[2]*.1,p[0]*.1,p[1]*.1) for p in v[used]]; fs+=[[mp[q] for q in f] for f,_ in F]; uv+=[tuple(t[min(q,len(t)-1)]) for _,u in F for q in u]; k=ms.index(m) if m in ms else (ms.append(m) or len(ms)-1); mi+=[k]*len(F); o+=len(used)
    me.from_pydata(vs,[],fs); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[c for u in uv for c in u]); me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',[True]*len(fs))
    for m in ms: me.materials.append(m)
    z=min(p[2] for p in vs); return me,z
def falten(r,art,E,koerper):
    """Legt echte Falten in den Stoff. E: Augenmitte, koerper: BVH der Haut (alles in Metern, x vorne, z oben)"""
    from mathutils import Vector
    n=len(r.vertices); P=np.empty(n*3); r.vertices.foreach_get('co',P); P=P.reshape(-1,3); N=np.empty(n*3); r.vertices.foreach_get('normal',N); N=N.reshape(-1,3); q=P-np.array(E); x,y,z=q.T; rn=haare.rausch; ss=haare.ss; grat=lambda a:(.5+.5*np.sin(a))**1.7
    if art=='tuch_':
        rho=np.sqrt((y/.060)**2+((z+.013)/.093)**2); kopf=ss(z,-.165,-.115); eng=ss(-rho,-1.55,-1.02)*ss(x,-.075,-.03)*kopf # nur am Gesicht liegt das Tuch an
        for i in np.nonzero(eng>.01)[0]:
            c,nn,_,d=koerper.find_nearest(Vector(P[i]),.08)
            if c is not None: P[i]+=(np.array(c)+np.array(nn)*.0045-P[i])*eng[i]
        xm=x+.085; th=np.arctan2(y,xm); hint=ss(-xm,.0,.06); runter=ss(-z,-.06,.10)
        w1=rho*9+rn(P,24,1)*.9+y*14; w3=th*8.5+rn(P*np.array([1,1,.5]),12,6)*1.5; a1=np.arctan2(z+.10,y-.085); r1=np.hypot(z+.10,y-.085); w2=np.hypot(y*.85,(z+.085)*1.15)*105+rn(P,11,2)*1.9+y*24
        h=.0022*grat(w1)*ss(rho,1.05,1.3)*(1-hint)*(1-runter)+.0020*grat(w3)*runter*np.maximum(hint,ss(np.abs(y),.05,.085))+.0016*grat(w2)*(1-kopf)*(1-hint)*(.4+.6*np.clip(rn(P,9,4)*.5+.5,0,1))*ss(-np.abs(y),-.11,-.05)+.0013*rn(P,46,5)
    else:
        t=ss(-z,.45,1.15); w=np.arctan2(y,x+.02)*13+rn(P*np.array([1,1,.35]),7,6)*2.4; h=.016*grat(w)*t+(1-.6*t)*.010*(1-np.abs(rn(P*np.array([1,1,.7]),13,7)))**2+.0025*rn(P,38,8)
    P+=N*h[:,None]; r.vertices.foreach_set('co',P.ravel()); r.update()
def fall(a,koerper,E,bilder=46):
    """Kopftuch als Stoff ueber Kopf und Schultern fallen lassen; am Gesicht und am Oberkopf festgesteckt"""
    import bpy,bmesh
    sc=bpy.context.scene; alt=(sc.frame_start,sc.frame_end,sc.frame_current); sc.frame_start,sc.frame_end=1,bilder; sc.frame_set(1)
    bm=bmesh.new(); bm.from_mesh(a); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=1,use_grid_fill=True); bm.to_mesh(a); rand={v.index for e in bm.edges if e.is_boundary for v in e.verts if v.co.z>E[2]-.19}; bm.free()
    k=bpy.data.objects.new('koll',koerper); sc.collection.objects.link(k); c=k.modifiers.new('c','COLLISION'); k.collision.thickness_outer=.012; k.collision.thickness_inner=.03; k.collision.cloth_friction=18
    o=bpy.data.objects.new('stoff',a); sc.collection.objects.link(o); g=o.vertex_groups.new(name='fest')
    for v in a.vertices:
        w=float(haare.ss(v.co.z-E[2],-.125,-.03)); w=1. if v.index in rand else w
        if w>0: g.add([v.index],w,'REPLACE')
    m=o.modifiers.new('t','CLOTH'); q=m.settings; q.quality=6; q.mass=.22; q.tension_stiffness=q.compression_stiffness=18; q.shear_stiffness=6; q.bending_stiffness=.06; q.air_damping=1.4; q.tension_damping=q.compression_damping=6; q.vertex_group_mass='fest'; q.pin_stiffness=1.
    m.collision_settings.distance_min=.004; m.collision_settings.collision_quality=3; m.collision_settings.use_self_collision=True; m.collision_settings.self_distance_min=.003; m.point_cache.frame_start=1; m.point_cache.frame_end=bilder
    for i in range(1,bilder+1): sc.frame_set(i)
    n=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); n.name=a.name+'f'; bpy.data.objects.remove(o); bpy.data.objects.remove(k); sc.frame_start,sc.frame_end=alt[:2]; sc.frame_set(alt[2]); return n
def saeume(a,n=45):
    """Offene Raender glatt ziehen, ohne dass sie schrumpfen (Taubin): sonst sieht der Saum ausgefranst aus"""
    import bmesh
    b=bmesh.new(); b.from_mesh(a); bmesh.ops.remove_doubles(b,verts=b.verts[:],dist=1e-5); N={v:[e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in b.verts if v.is_boundary}; N={v:q for v,q in N.items() if len(q)==2}; I={w for v in N for e in v.link_edges for w in[e.other_vert(v)] if w not in N}; I2={w for v in I for e in v.link_edges for w in[e.other_vert(v)] if w not in N and w not in I}
    for i in range(n):
        for k in(.5,-.52):
            c={v:v.co+((q[0].co+q[1].co)/2-v.co)*k for v,q in N.items()}
            for v,x in c.items(): v.co=x
        if i%5==0:
            for M in(I,I2):
                c={v:v.co+(sum((e.other_vert(v).co for e in v.link_edges),v.co*0)/max(1,len(v.link_edges))-v.co)*.5 for v in M}
                for v,x in c.items(): v.co=x
    b.to_mesh(a); b.free(); a.update(); return a
def mit_robe(name,S,E=(0,0,1.6)):
    """Stoffteile (Galabeya, Kopftuch) dick machen, neu vernetzen und glaetten; danach mit dem Rest verbinden"""
    import bpy,bmesh
    O=[x for x in S if not x[3].name.startswith(('robe_','tuch_'))]; sc=bpy.context.scene; me,z=netz(name,O,None); from mathutils.bvhtree import BVHTree; kb,_=netz('k_',S[:1],None); BV=BVHTree.FromPolygons([v.co[:] for v in kb.vertices],[p.vertices[:] for p in kb.polygons]); bm=bmesh.new(); bm.from_mesh(me)
    rb,_=netz('kr_',[x for x in S if x[3].name.startswith(('robe_','haut'))],None)
    for pre,dick,vox,it,rate in(('robe_',.012,.0075,10,.6),('tuch_',.005,.0036,12,.8)):
        R=[x for x in S if x[3].name.startswith(pre)]
        if not R: continue
        a,_=netz(name+pre,R,None); a=saeume(fall(a,rb,E)) if pre=='tuch_' else saeume(a); o=bpy.data.objects.new('tmp',a); sc.collection.objects.link(o); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=dick; q.offset=0; q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=vox; q.use_smooth_shade=True; q=o.modifiers.new('g','SMOOTH'); q.factor=.5; q.iterations=it; q=o.modifiers.new('d','DECIMATE'); q.ratio=rate
        r=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); falten(r,pre,E,BV); k=len(me.materials); me.materials.append(R[0][3]); vs=[bm.verts.new(v.co) for v in r.vertices]
        for p in r.polygons:
            try: f=bm.faces.new([vs[i] for i in p.vertices]); f.material_index=k; f.smooth=True
            except ValueError: pass
    bm.to_mesh(me); bm.free(); return me,min(v.co.z for v in me.vertices)
def bildmat(n,dif,nor=None,tint=(1,1,1,1),ro=.8,alpha=False,sub=0.):
    from mats import N; import bpy
    if n in bpy.data.materials: return bpy.data.materials[n]
    s=N(n); uv=s.n('ShaderNodeUVMap').outputs[0]
    if dif: im=bpy.data.images.load(dif,check_existing=True); t=s.n('ShaderNodeTexImage',{'Vector':uv},image=im); c=s.mix(1,t.outputs[0],tint,'MULTIPLY')
    else: g=s.n('ShaderNodeTexCoord').outputs['Object']; w=s.n('ShaderNodeTexWave',{'Vector':g,'Scale':14.,'Distortion':.6},bands_direction='Y').outputs[1] if tint[3]<1 else s.noise(g,6,5); c=s.mix(s.math('MULTIPLY',w,.35),tint[:3]+(1,),tuple(x*.55 for x in tint[:3])+(1,))
    nm=None
    if nor: i2=bpy.data.images.load(nor,check_existing=True); i2.colorspace_settings.name='Non-Color'; nm=s.n('ShaderNodeNormalMap',{'Color':s.n('ShaderNodeTexImage',{'Vector':uv},image=i2).outputs[0],'Strength':1.}).outputs[0]
    elif not dif: g=s.n('ShaderNodeTexCoord').outputs['Object']; nm=s.bump(s.math('ADD',s.noise(s.map(g,(1,1,.25)),7,4),s.math('MULTIPLY',s.noise(g,300,1),.03)),.3,.03)
    if n.startswith('kl_') and not alpha: # Stoff: Gewebe, Zugfalten, verwaschen, leichte Flecken
        g=s.n('ShaderNodeTexCoord').outputs['Object']; X=s.n('ShaderNodeSeparateXYZ',{0:uv}).outputs; ge=s.math('MULTIPLY',s.math('SINE',s.math('MULTIPLY',X[0],5200.)),s.math('SINE',s.math('MULTIPLY',X[1],5200.))); f1=s.math('ABSOLUTE',s.math('SUBTRACT',s.noise(s.map(g,(1.2,1.2,.75)),7.,4,.5),.5)); f2=s.noise(s.map(g,(1,1,.5)),16,4,.55)
        hh=s.math('ADD',s.math('ADD',s.math('MULTIPLY',s.math('MINIMUM',f1,.09),6.),s.math('MULTIPLY',f2,.5)),s.math('MULTIPLY',ge,.012)); q={'Height':hh,'Strength':.42,'Distance':.012}
        if nm is not None: q['Normal']=nm
        nm=s.n('ShaderNodeBump',q).outputs[0]; from mats import h; c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,3.5,6,.65),.4,.75),.28),c,s.mix(.6,c,h('#a89c8c'))); c=s.mix(s.math('MULTIPLY',s.math('SUBTRACT',.09,s.math('MINIMUM',f1,.09)),4.),c,s.mix(1,c,(.55,.55,.55,1),'MULTIPLY')); ro=.88
    p=s.pbr(c,ro,nm)
    if n.startswith('kl_') and not alpha: p.inputs['Sheen Weight'].default_value=.25; p.inputs['Sheen Roughness'].default_value=.5
    if alpha: s.t.links.new(t.outputs[1],p.inputs['Alpha'])
    if sub: p.inputs['Subsurface Weight'].default_value=sub; p.inputs['Subsurface Radius'].default_value=(.02,.008,.004); p.inputs['Subsurface Scale'].default_value=.6
    return s.m
def mensch(name,haltung='steht',sex='male',age='young',weight=0.,muscle=0.,afr=.35,kleid=(),haar=None,haut=None,braue='eyebrow001',bart=0,galabeya=None,tuch=None,tint={},alter=0.,hauttint=(.78,.62,.5,1),kopf=None,form={},stil=None,haarfarbe=(.012,.008,.006),grau=0.,fein=False,tlang=11,saum=0.):
    """kleid: Namen von mhclo-Teilen. galabeya/tuch: Farbe oder None"""
    from mats import h
    V=body(sex,age,weight,muscle,afr); V=V+(body(sex,'old',weight,muscle,afr)-V)*alter if alter else V; P={'dreh':1.2,**POSE[haltung]}; 
    if kopf: P['head']=kopf
    for k_,w_ in form.items():
        for n_ in (('l-'+k_[2:],'r-'+k_[2:]) if k_.startswith('b-') else (k_,)): target(V,n_+'.target',w_)
    if stil is not None: haar=None; braue=None
    parts=[]; dele=set()
    for c in list(kleid)+[haar,braue]+(['eyelashes01'] if stil is not None else [])+['low-poly']:
        if not c: continue
        p,w,t,F,di,no,de=cloth(find(c+'.mhclo'),V); dele|=de; parts.append((c,p,w,t,F,di,no))
    if haut is None: haut={'male':'young_lightskinned_male_diffuse','female':'young_lightskinned_female_diffuse'}[sex]
    body_=[BF[i] for i in region(['body'])]
    if galabeya:
        rv,rF=robe(V); kr=V[SK['joints']['neck01____head']].mean(0)[1]-.25
        if tuch: rF=[f for f in rF if V[f[0]][:,1].min()<kr]
        if saum: ys_=V[SK['joints']['foot.L____head']].mean(0)[1]+saum; rF=[f for f in rF if rv[f[0]][:,1].min()>ys_] # Tunika statt Galabeya: endet ueber dem Knie
        y0=min(V[q][1] for f,_ in rF for q in f); tight={q for f,_ in rF for q in f}; parts.append(('robe',rv,W0,BT,rF,None,None)); nk=V[SK['joints']['neck01____head']].mean(0)[1]; an=V[SK['joints']['foot.L____head']].mean(0)[1]; wx=abs(V[SK['joints']['wrist.L____head']].mean(0)[0]); body_=[f for f in body_ if V[f[0]][:,1].min()>nk-.35 and abs(V[f[0]][:,0]).max()<2.2 or V[f[0]][:,1].max()<an+1.2 or abs(V[f[0]][:,0]).min()>wx-.75]
    if tuch:
        hv,hw,hf=kopftuch(V,lang=tlang); parts.append(('tuch',hv,hw,np.zeros((1,2)),hf,None,None))
    body_=[f for f in body_ if not all(q in dele for q in f[0])]
    pv=pose(V,[(V,W0)]+[(p,w) for _,p,w,*_ in parts],P); S=[(pv[0],BT,body_,(haare.haut('hautf_'+haut+str(hauttint[0]),find(haut+'.png'),hauttint) if stil is not None else bildmat('haut_'+haut+str(hauttint[0]),find(haut+'.png'),None,hauttint,.55,sub=.12)))]
    for (c,p,w,t,F,di,no),q in zip(parts,pv[1:]):
        if c in('robe','tuch'): col=galabeya if c=='robe' else tuch; m=bildmat(f'{c}_{col}',None,None,h(col.strip('|'))[:3]+((.5,) if '|' in col else (1,)),.9)
        elif c=='eyelashes01': m=bildmat('kl_wimper',di,None,(.05,.04,.04,1),.6,alpha=True)
        elif c=='low-poly': m=bildmat('auge',find('brown_eye.png'),None,(.80,.76,.72,1),.16); w_=[x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'][0]; w_.inputs['Coat Weight'].default_value=1.; w_.inputs['Coat Roughness'].default_value=.015
        else: tt=tint.get(c,(1,1,1,1)); m=bildmat('kl_'+c+str(tt[0])+str(tt[2]),di,no,tt,.75 if c!=haar else .5,alpha=c in(haar,braue))
        S.append((q,t,F,m))
    me,z=netz(name,S,None); import mathutils
    E0=(V[SK['joints']['eye.L____head']].mean(0)+V[SK['joints']['eye.R____head']].mean(0))/2; e_=pose(V,[(np.array([E0]),W0[[int(np.argmin(((V-E0)**2).sum(1)))]])],P)[0][0]
    if galabeya or tuch: me,z=mit_robe(name,S,(e_[2]*.1,e_[0]*.1,e_[1]*.1))
    r=V[SK['joints']['upperleg01.L____head']].mean(0)*.1; vers=(0,0,-z) if haltung!='fahrer' else (-r[2],0,-r[1]) # Fahrer: Huefte auf Null
    me.transform(mathutils.Matrix.Translation(vers))
    if stil is not None:
        BO=[BF[i] for i in region(['body'])]; E=(V[SK['joints']['eye.L____head']].mean(0)+V[SK['joints']['eye.R____head']].mean(0))/2; rng=np.random.default_rng(len(name)*7+3); K=[f for f in BO if V[f[0]][:,1].min()>E[1]-2.2]; te=haare.straehnen(V,pv[0],K,E,haare.STIL[stil],rng,normals(V,BO),normals(pv[0],BO))
        HAARE[name]=haare.kurven('H_'+name,te,haare.haarmat('haar_'+name,haarfarbe,grau),vers)
        q=pose(V,[(np.array([E]),W0[[int(np.argmin(((V-E)**2).sum(1)))]])],P)[0][0]; AUGE[name]=(q[2]*.1+vers[0],q[0]*.1+vers[1],q[1]*.1+vers[2])
    return me
SHOE='shoes02'
DU=(.16,.13,.12,1)
KARIM={'nose-hump-incr':.45,'nose-scale-vert-incr':.25,'nose-width2-incr':.3,'nose-point-width-incr':.25,'b-eye-scale-incr':.25,'mouth-lowerlip-volume-incr':.45,'mouth-upperlip-volume-incr':.3,'chin-width-incr':.25,'b-cheek-bones-incr':.35,'b-cheek-volume-decr':.45,'head-oval':.4,'l-eye-corner2-down':.15,'mouth-angles-up':.15,'nose-trans-in':.12}
LEUTE={
 'karim':dict(stil='kurz',form=KARIM,hauttint=(.66,.49,.37,1),kleid=('namuhekam_male_polo_shirt','cortu_cargo_pants','shoes04'),haar='short04',weight=-.25,muscle=.1,tint={'namuhekam_male_polo_shirt':(.5,.1,.08,1),'short04':DU}),
 'karim_fahrer':dict(stil='kurz',form=KARIM,hauttint=(.66,.49,.37,1),haltung='fahrer',kleid=('namuhekam_male_polo_shirt','cortu_cargo_pants','shoes04'),haar='short04',weight=-.25,muscle=.1,tint={'namuhekam_male_polo_shirt':(.5,.1,.08,1),'short04':DU}),
 'fahrer2':dict(stil='kurz',form={'nose-scale-horiz-incr':.4,'head-round':.6,'head-fat-incr':.3,'nose-hump-incr':.2},hauttint=(.60,.44,.33,1),haltung='fahrer',kleid=('toigo_basic_tucked_t-shirt','toigo_wool_pants','shoes04'),haar='short04',weight=.2,tint={'toigo_basic_tucked_t-shirt':(.25,.3,.4,1),'short04':DU}),
 'mama':dict(stil='frau',form={'nose-width2-incr':.3,'b-cheek-volume-incr':.4,'mouth-angles-up':.3,'b-eye-scale-incr':.2},hauttint=(.70,.53,.42,1),haltung='kocht',sex='female',weight=.5,muscle=-.6,alter=.3,haut='middleage_lightskinned_female_diffuse',galabeya='#5c4270',tuch='#c9a3a8',tlang=15,kleid=('shoes03',)),
 'verkaeufer':dict(stil='kurz',form={'head-square':.5,'nose-width1-incr':.5,'nose-hump-incr':.5,'head-fat-incr':.4},hauttint=(.55,.40,.30,1),haltung='kocht',kleid=('toigo_basic_tucked_t-shirt','cortu_cargo_pants','shoes04'),haar='short01',weight=.45,afr=.45,tint={'toigo_basic_tucked_t-shirt':(.55,.52,.45,1),'short01':DU}),
 'mann1':dict(stil='kurz',form={'nose-hump-incr':.7,'head-rectangular':.5,'b-cheek-volume-decr':.4},hauttint=(.68,.51,.39,1),haltung='geht',kleid=('male_casualsuit03','shoes03'),haar='short04',weight=.2,tint={'short04':DU}),
 'mann2':dict(stil='alt',grau=.72,form={'nose-scale-vert-incr':.5,'nose-hump-incr':.5,'head-fat-incr':.3},hauttint=(.62,.46,.35,1),haltung='steht',haut='old_lightskinned_male_diffuse',age='old',galabeya='#b9b2a0|',kleid=('shoes03',),haar='short01',weight=.5,tint={'short01':(1.6,1.6,1.6,1)}),
 'mann3':dict(stil='alt',grau=.55,form={'nose-point-down':.5,'head-oval':.5,'b-eye-bag-incr':.5},hauttint=(.56,.41,.31,1),haltung='sitzt',haut='old_lightskinned_male_diffuse',age='old',galabeya='#7d8a94',kleid=('shoes03',),haar='short01',weight=.35,tint={'short01':(1.3,1.3,1.3,1)}),
 'mann4':dict(stil='locken',form={'nose-width2-incr':.5,'mouth-lowerlip-volume-incr':.4,'chin-prominent-incr':.3},hauttint=(.50,.36,.27,1),haltung='handy',kleid=('male_casualsuit06','shoes02'),haar='short01',afr=.5,tint={'short01':DU,'male_casualsuit06':(.8,.8,.78,1)}),
 'mann5':dict(stil='kurz',form={'head-diamond':.5,'nose-hump-incr':.35,'mouth-scale-horiz-incr':.4},hauttint=(.64,.47,.36,1),haltung='sitzt',kleid=('toigo_fisherman_sweater','toigo_wool_pants','shoes04'),haar='short04',weight=.1,tint={'toigo_fisherman_sweater':(.3,.5,.8,1),'short04':DU}),
 'frau1':dict(stil='frau',form={'nose-hump-incr':.3,'b-eye-scale-incr':.35,'mouth-upperlip-volume-incr':.3},hauttint=(.70,.53,.41,1),haltung='geht',sex='female',weight=.2,galabeya='#1c1b20',tuch='#b9a68a',kleid=('shoes03',)),
 'frau2':dict(stil='frau',form={'head-round':.4,'nose-point-width-incr':.3,'b-eye-scale-incr':.25},hauttint=(.64,.48,.37,1),haltung='steht',sex='female',weight=.1,galabeya='#4a2438',tuch='#cfc4b6',kleid=('shoes03',)),
 'frau3':dict(stil='frau',form={'nose-hump-incr':.2,'head-oval':.4,'b-eye-scale-incr':.4,'mouth-lowerlip-volume-incr':.3},hauttint=(.72,.55,.43,1),haltung='geht',sex='female',weight=-.05,galabeya='#7c5a4e',saum=5.6,tuch='#4a5468',tlang=9,kleid=('toigo_wool_pants','shoes04'),tint={'toigo_wool_pants':(1.3,2.1,4.2,1)}),
 'junge':dict(stil='junge',hauttint=(.68,.50,.38,1),haltung='geht',age='child',kleid=('toigo_fisherman_sweater','toigo_wool_pants','shoes06'),haar='short01',tint={'short01':DU,'toigo_fisherman_sweater':(.9,.8,.3,1)}),
 'bolya':dict(stil='locken',form={'head-square':.5,'nose-width1-incr':.4,'nose-scale-horiz-incr':.3,'chin-jaw-drop-incr':.3},hauttint=(.52,.38,.29,1),haltung='huefte',kleid=('male_casualsuit01','shoes05'),haar='afro01',weight=.3,afr=.45,tint={'male_casualsuit01':(.7,.7,.75,1),'afro01':DU}),
}
