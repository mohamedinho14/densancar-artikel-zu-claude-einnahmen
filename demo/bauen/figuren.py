"""python figuren.py name1,name2 ZIEL : Figuren (MakeHuman CC0) in Ruhehaltung mit Knochengewichten, gebackenem Hautatlas, Haarstraehnen; dazu Bewegungen (stehen, gehen, rennen, fahren, sitzen)."""
import sys,os,json,math,time,numpy as np
HD=os.path.dirname(os.path.abspath(__file__)); HG=HD+'/../../gasse'; sys.path[:0]=[HG,HG+'/../corniche']; import bpy,mats,leute as L,haare; from PIL import Image; from mathutils import Vector
WEB=HD+'/../web/d'; namen,ZIEL=sys.argv[1].split(','),sys.argv[2]; t0=time.time()
# --- Bewegungen: Zielrichtungen der Knochen je Bild
def misch(a,b,t): return {k:(np.array(a.get(k,b.get(k)),float)*(1-t)+np.array(b.get(k,a.get(k)),float)*t) for k in {*a,*b} if k!='dreh'}
def gehen(ph,renn=0.):
    P={}; s=math.sin; c=math.cos
    for sd,o in(('L',0),('R',math.pi)):
        x=1 if sd=='L' else -1; a=ph+o; sw=s(a); A=.42+.42*renn; hoch=max(0,c(a)); kn=(.10+.16*max(0,-s(a-.5)))+hoch*(.62+.75*renn)*max(0,s(a+1.35))**.8*1.0; ob=sw*A+.06+renn*.18
        th=ob; un=th-kn-.02-renn*.25*max(0,-sw); P['upperleg01.'+sd]=(x*.05,-c(th),s(th)); P['lowerleg01.'+sd]=(x*.01,-c(un),s(un)); ft=-.12+(.45*max(0,sw)*(1 if sw>.6 else .4))-(.75*max(0,-sw)*(1-hoch)); P['foot.'+sd]=(x*.12,-.42+ft*.8,1)
        ar=-sw*(.40+.35*renn); el=.28+.15*max(0,-sw)+1.15*renn; P['upperarm01.'+sd]=(x*(.17+.05*renn),-c(ar),s(ar)-.02); P['lowerarm01.'+sd]=(-x*.02*(1+5*renn),-c(ar+el),s(ar+el))
    return P,(abs(s(ph))*.028-.022)*(1+1.2*renn)
def stehen(ph):
    P=dict(L.POSE['steht']); b=math.sin(ph)*.012; P['upperarm01.L']=(.2+b,-1,-.03); P['upperarm01.R']=(-.2-b,-1,-.03); P['lowerarm01.L']=(.09,-1,.2+b); P['lowerarm01.R']=(-.05,-1,.3-b); return P,0.
FO=[]; 
for n,f in((16,stehen),(28,gehen),(20,lambda p:gehen(p,1.))): FO+=[f(2*math.pi*i/n) for i in range(n)]
FO+=[(L.POSE['fahrer'],0.),(L.POSE['sitzt'],0.),(L.POSE['handy'],0.),(L.POSE['kocht'],0.),(L.POSE['huefte'],0.)]
CLIPS=dict(steht=[0,16],geht=[16,28],rennt=[44,20],faehrt=[64,1],sitzt=[65,1],handy=[66,1],kocht=[67,1],huefte=[68,1])
# --- Zuschlagen, einstecken, fluechten, reden, schimpfen
def bahn(t,*pk):
    for (a,p),(b,q) in zip(pk,pk[1:]):
        if t<=b: k=(t-a)/(b-a); k=k*k*(3-2*k); return np.array(p,float)*(1-k)+np.array(q,float)*k
    return np.array(pk[-1][1],float)
def ruecken(vor,seite=0.): return {b:(seite*k,1,vor*k) for b,k in(('spine04',.7),('spine03',.9),('spine02',1.))}
def schlag(t):
    P=dict(L.POSE['steht']); P.update(ruecken(0,0)); v=float(bahn(t,(0,[.12]),(.2,[.02]),(.42,[.42]),(.6,[.36]),(1,[.12]))[0]); P.update(ruecken(v,-.05))
    P['upperarm01.R']=bahn(t,(0,(-.28,-.95,.2)),(.2,(-.5,-.75,-.35)),(.42,(-.02,.02,1)),(.55,(-.02,.0,1)),(1,(-.28,-.95,.2))); P['lowerarm01.R']=bahn(t,(0,(.14,.8,.7)),(.2,(.1,.55,.85)),(.42,(.10,.04,1)),(.55,(.10,.02,1)),(1,(.14,.8,.7)))
    P['upperarm01.L']=bahn(t,(0,(.28,-.95,.3)),(.42,(.42,-.9,-.05)),(1,(.28,-.95,.3))); P['lowerarm01.L']=(-.2,.85,.6)
    P.update({'upperleg01.L':(.12,-1,.42+v*.3),'lowerleg01.L':(.0,-1,-.12-v*.2),'foot.L':(.05,-.3,1),'upperleg01.R':(-.16,-1,-.18-v*.3),'lowerleg01.R':(-.02,-1,-.42-v*.2),'foot.R':(-.35,-.75,1),'griff':1.55,'dreh':.5}); return P,0.
def treffer(t):
    P=dict(L.POSE['steht']); w=lambda a,b:bahn(t,(0,a),(.28,b),(1,a)); v=float(bahn(t,(0,[0]),(.25,[-.42]),(.6,[-.2]),(1,[0]))[0]); P.update(ruecken(v,.12*-v)); P['neck01']=(-v*.5,1,v*1.6)
    P['upperarm01.L']=w((.2,-1,-.03),(.8,-.5,.35)); P['lowerarm01.L']=w((.09,-1,.2),(.3,.3,.9)); P['upperarm01.R']=w((-.2,-1,-.03),(-.6,-.55,.6)); P['lowerarm01.R']=w((-.05,-1,.3),(.35,.8,.5))
    P['upperleg01.R']=w((-.1,-1,.02),(-.14,-1,-.35)); P['lowerleg01.R']=w((-.02,-1,-.03),(-.02,-1,-.45)); P['upperleg01.L']=w((.1,-1,.02),(.12,-1,.2)); return P,0.
def panik(p):
    P,dy=gehen(p,1.); w=math.sin(p*2)*.12; P.update(ruecken(.16)); P.update({'upperarm01.L':(.75,.25+w,.3),'lowerarm01.L':(-.25,1,.12+w),'upperarm01.R':(-.75,.25-w,.3),'lowerarm01.R':(.25,1,.12-w),'griff':.15}); return P,dy
def reden(p):
    P,_=stehen(p); a=math.sin(p); b=math.sin(2*p+.6); c=max(0,math.sin(p-.8)); P.update({'upperarm01.R':(-.3,-1,.28+.12*b),'lowerarm01.R':(.12+.18*a,.28+.32*b,1),'upperarm01.L':(.22,-1,.02+.3*c),'lowerarm01.L':(.05-.1*c,-1+1.25*c,.25+.7*c),'griff':.85}); P.update(ruecken(.02*a,.03*b)); return P,0.
def schimpfen(p):
    P,_=stehen(p); a=math.sin(p); b=math.sin(2*p); P.update(ruecken(.13+.03*b)); P.update({'upperarm01.R':(-.5,.12+.1*b,.75),'lowerarm01.R':(.1+.28*a,1,.45+.35*b),'upperarm01.L':(.4,-1,.2),'lowerarm01.L':(.15,.05+.25*a,1),'griff':.4,'neck01':(.05*a,1,.35)}); return P,0.
FO+=[schlag(i/13) for i in range(14)]+[treffer(i/9) for i in range(10)]; PA=len(FO)
for n,f in((16,panik),(28,reden),(14,schimpfen)): FO+=[f(2*math.pi*i/n) for i in range(n)]
FO+=[({**L.POSE['steht'],'upperarm01.R':(-.10,-.10,1),'lowerarm01.R':(.10,.07,1),'griff':1.2,'dreh':.8},0.)]
CLIPS.update(zielt=[151,1],schlag=[69,14],treffer=[83,10],panik=[93,16],redet=[109,28],schimpft=[137,14])
def knochen(V,P):
    """Matrizen (3x4) je Knochen, gleiche Rechnung wie leute.pose"""
    e=np.zeros((4,3)); e[1:]=np.eye(3); W=np.eye(len(L.BN)); aus=[]
    q=L.pose(V,[(np.tile(p,(len(L.BN),1)),W) for p in e],P); o=q[0]; return np.stack([q[1]-o,q[2]-o,q[3]-o,o],2)
def starr(w):
    """Gesichtsknochen bewegen sich nur mit dem Kopf, Zehen nur mit dem Fuss: zusammenfassen, sonst reissen beim Kuerzen auf vier Knochen die Lippen"""
    w=w.copy(); hk={b:L.BN.index(b) for b in('head','foot.L','foot.R')}
    for i,b in enumerate(L.BN):
        p=b
        while p and p not in hk: p=L.SK['bones'][p]['parent']
        if p and p!=b: w[:,hk[p]]+=w[:,i]; w[:,i]=0
    return w
def unter_stoff(me,q,vers):
    """Haut unter der Kleidung etwas nach innen, damit sie nicht durchsticht"""
    from mathutils.bvhtree import BVHTree
    ha={i for i,x in enumerate(me.materials) if x.name.startswith('hautf')}; st=[p.vertices[:] for p in me.polygons if p.material_index not in ha and not me.materials[p.material_index].name.startswith(('auge','kl_eyel'))]; hv={v for p in me.polygons if p.material_index in ha for v in p.vertices}
    BV=BVHTree.FromPolygons([v.co[:] for v in me.vertices],st); n=0; neu={}
    for i in hv:
        v=me.vertices[i]
        if v.co.z>me_kinn: continue
        a=BV.ray_cast(v.co-v.normal*.001,v.normal,.03)[3]; b=BV.ray_cast(v.co+v.normal*.001,-v.normal,.014)[3]
        if a is not None or b is not None: neu[i]=v.co-v.normal*(.010+(b or 0)); n+=1
    for i,c in neu.items(): me.vertices[i].co=c
    me.update(); print('  Haut unter Stoff',n)
def nah(ref,w,q):
    from scipy.spatial import cKDTree
    d,i=cKDTree(ref).query(q,k=4); g=1/np.maximum(d,1e-4); g/=g.sum(1,keepdims=True); return (w[i]*g[:,:,None]).sum(1)
AUF={'galabeya':None}
def figur(name):
    D=dict(L.LEUTE[name]); D['haltung']='ruhe'; L.POSE['ruhe']={}; ganz={}
    alt=L.pose
    def pose0(V,sets,P,orient=None): ganz.setdefault('V',V); (len(sets)>1 or len(sets[0][0])>1) and ganz.setdefault('sets',sets); return [v.copy() for v,w in sets]
    L.pose=pose0; me=L.mensch(name,**D); L.pose=alt; V=ganz['V']; P=np.array([v.co[:] for v in me.vertices]); 
    ref=np.concatenate([v for v,w in ganz['sets'] if len(v)>1]); W=np.concatenate([w for v,w in ganz['sets'] if len(v)>1]); r=V[L.SK['joints']['upperleg01.L____head']].mean(0)*.1
    # Netz zurueck in Figurkoordinaten (x links, y oben, z vorne, Dezimeter); Verschiebung aus dem Augpunkt
    E=(V[L.SK['joints']['eye.L____head']].mean(0)+V[L.SK['joints']['eye.R____head']].mean(0))/2; dz=min(v[1] for v in V[[q for i in L.region(['body']) for q in L.BF[i][0]]]); auge=L.AUGE.get(name); vers=np.array(auge)-np.array([E[2],E[0],E[1]])*.1 if auge else np.array([0,0,-P[:,2].min()+0]); 
    q=(P-vers)[:,[1,2,0]]*10; w=nah(ref,W,q)
    return me,V,q,w,vers,E
def ohne_futter(me,V,vers,E):
    """Kopftuch und Galabeya sind doppelwandig. Die Innenseite sieht niemand, sie blitzt nur durch: weg damit (ausser am Saum)"""
    import bmesh; from mathutils.bvhtree import BVHTree; from mathutils.kdtree import KDTree
    st=[i for i,x in enumerate(me.materials) if x.name.startswith(('robe_','tuch_'))]
    if not st: return
    ids=sorted({q for i in L.region(['body']) for q in L.BF[i][0]}); B=V[ids]; tr=lambda c:((c[1]-vers[1])*10,(c[2]-vers[2])*10,(c[0]-vers[0])*10); kd=KDTree(len(B)); [kd.insert(p,i) for i,p in enumerate(B)]; kd.balance(); weg=[]
    bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    for m in st:
        F=[f for f in bm.faces if f.material_index==m]; mi=[f.calc_center_median() for f in F]; wert={};rand=KDTree(len(F))
        for k,(f,c) in enumerate(zip(F,mi)):
            p=Vector(tr(c)); n=Vector((f.normal[1],f.normal[2],f.normal[0])); q=sum((Vector(x[0]) for x in kd.find_n(p,6)),Vector())/6; d=p-q; w=d.normalized().dot(n) if d.length>1e-6 else 1; wert[f.index]=w
            if abs(w)<.3 or (E is not None and m!=st[0] and p.z>E[2]-.3 and abs(p.x)<.95 and abs(p.y-E[1]+.1)<1.25): rand.insert(c,k)
        nb={f.index:[g.index for e in f.edges for g in e.link_faces if g is not f and g.index in wert] for f in F}
        for _ in range(8): wert={i:.4*w+.6*(sum(wert[j] for j in nb[i])/len(nb[i]) if nb[i] else w) for i,w in wert.items()} # Falten: Nachbarn entscheiden mit
        inn=[k for k,f in enumerate(F) if wert[f.index]<-.3]
        rand.balance(); weg+=[F[k] for k in inn if (rand.find(mi[k])[2] or 9)>.012]
    print('  Futter weg',len(weg),'von',len(bm.faces)); bmesh.ops.delete(bm,geom=weg,context='FACES'); bm.to_mesh(me); bm.free()
def stoff_kuerzen(me,ziel):
    """nur die Kleidung vereinfachen, Haut und Gesicht bleiben fein"""
    haut_=[i for i,x in enumerate(me.materials) if x.name.startswith(('hautf','auge'))]; ns=nh=0; o=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(o); g=o.vertex_groups.new(name='h'); hv=set()
    for p in me.polygons:
        k=len(p.vertices)-2
        if p.material_index in haut_: nh+=k; hv.update(p.vertices)
        else: ns+=k
    if ns<=ziel: bpy.data.objects.remove(o); return me
    import bmesh; teile_=[]
    for drin in(True,False):
        m2=me.copy(); bm=bmesh.new(); bm.from_mesh(m2); bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.material_index in haut_)!=drin],context='FACES'); bm.to_mesh(m2); bm.free(); q=bpy.data.objects.new('t',m2); bpy.context.scene.collection.objects.link(q)
        if not drin: w=q.modifiers.new('d','DECIMATE'); w.ratio=ziel/ns; m3=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); q.modifiers.clear(); q.data=m3
        teile_.append(q)
    bpy.data.objects.remove(o); bpy.ops.object.select_all(action='DESELECT'); [q.select_set(True) for q in teile_]; bpy.context.view_layer.objects.active=teile_[0]; bpy.ops.object.join(); r=teile_[0].data; bpy.data.objects.remove(teile_[0]); print('  Haut',nh,'Stoff',ns,'->',ziel); return r
def bemalen(A,u,lm,me,q,m,E,D,ST,rng):
    """Augenbrauen, Bartstoppeln und Haaransatz Haar fuer Haar in die Hauttextur malen"""
    from scipy.spatial import cKDTree
    from PIL import ImageDraw
    NN=len(A); hf=[i for i,x in enumerate(m) if x.startswith('hautf')]; me.calc_loop_triangles(); T=[t for t in me.loop_triangles if lm[t.loops[0]] in hf and q[t.vertices[0],1]>E[1]-1.6 and u[t.loops[0],0]<.5]
    X=[];C=[]
    for t in T:
        a=u[list(t.loops)]*NN-.5; x0,y0=np.floor(a.min(0)).astype(int); x1,y1=np.ceil(a.max(0)).astype(int); gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1)); d=(a[1,1]-a[2,1])*(a[0,0]-a[2,0])+(a[2,0]-a[1,0])*(a[0,1]-a[2,1])
        if abs(d)<1e-9: continue
        l0=((a[1,1]-a[2,1])*(gx-a[2,0])+(a[2,0]-a[1,0])*(gy-a[2,1]))/d; l1=((a[2,1]-a[0,1])*(gx-a[2,0])+(a[0,0]-a[2,0])*(gy-a[2,1]))/d; ok=(l0>-.02)&(l1>-.02)&(l0+l1<1.02); w=np.stack([l0[ok],l1[ok],1-l0[ok]-l1[ok]],1); X.append(np.c_[gx[ok],gy[ok]]); C.append(w@q[list(t.vertices)])
    X=np.concatenate(X); C=np.concatenate(C); KT=cKDTree(C); r=C-E; x,y,z=np.abs(r[:,0]),r[:,1],r[:,2]; ss=haare.ss; rau=haare.rausch
    t=np.clip((x-.115)/.44,0,1); frau=D.get('sex')=='female'; mi=.175+.095*np.sin(t*2.2)-.035*t; br=.040*(.72 if frau else 1.)*(1-.65*t**2); mb=((x>.10)&(x<.58)&(z>-.45))*np.exp(-((y-mi)/br)**2*1.1)*np.clip((.57-x)/.10,0,1)*np.clip((x-.10)/.06,0,1)
    mund=((x/.27)**2+((y+.70)/.085)**2)<1; wange=ss(-y,np.interp(x,[0,.25,.45,.7],[.45,.50,.60,.42]),np.interp(x,[0,.25,.45,.7],[.50,.58,.75,.62])); mt_=np.where(mund,0,wange*ss(y,-1.42,-1.18)*(z>-.95)*(x<.80)*(.6+.4*np.clip(rau(C,9,8)+.6,0,1)))
    fa=np.array(D.get('haarfarbe',(.012,.008,.006))); gr=D.get('grau',0.); B=np.zeros((NN,NN),'f'); S_=3; G=np.zeros((NN,NN,3),'f')
    def striche(ma,n,lg,ri,al):
        P0=C[rng.choice(len(C),n,p=ma/ma.sum())]; Dn=np.array([ri(p-E) for p in P0])+rng.normal(size=(n,3))*.16; Dn/=np.linalg.norm(Dn,axis=1,keepdims=True); L_=lg*rng.uniform(.6,1.2,n); pt=[KT.query(P0+Dn*(L_*k/4)[:,None]) for k in range(5)]; im=Image.new('L',(NN*2,NN*2),0); d=ImageDraw.Draw(im)
        for i in range(n):
            w=[tuple((X[pt[k][1][i]]*2+1).tolist()) for k in range(5) if pt[k][0][i]<.03]
            w=[a for k,a in enumerate(w) if k==0 or math.dist(a,w[k-1])<24]
            if len(w)>1: d.line(w,fill=int(255*rng.uniform(.55,1.)),width=2 if NN>=2048 else 1)
        return np.asarray(im.resize((NN,NN),Image.LANCZOS),'f')/255*al
    k=striche(mb,520 if frau else 900,.075,lambda R:(np.sign(R[0]),.55-1.3*np.clip((abs(R[0])-.15)/.4,0,1),0),.92); g=np.zeros((NN,NN),'f'); g[X[:,1],X[:,0]]=mb*(.34 if frau else .45); B=np.maximum(k,g)
    if ST.get('bart'):
        v=ST.get('bartl',.022); k=striche(mt_,int(16000*(1. if v>.03 else .8)),max(.03,v*.9),lambda R:(R[0]*.2,-1,.1),.8); g=np.zeros((NN,NN),'f'); g[X[:,1],X[:,0]]=mt_*.42; B=np.maximum(B,np.maximum(k,g))
    f_=fa if gr<.3 else fa*(1-gr)+np.array([.45,.43,.40])*gr; B=np.clip(B,0,.95)[:,:,None]; A[:]=A*(1-B)+f_[None,None]*B; print('  bemalt',len(X),'Bildpunkte im Gesicht')
def atlas(me,name,NN,q=None,E=None):
    """je Material ein Feld im Atlas; Koerper bekommt das groesste"""
    bpy.ops.object.select_all(action='DESELECT'); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); m=[x.name for x in me.materials]; n=len(me.polygons); mi=np.empty(n,'i'); me.polygons.foreach_get('material_index',mi); uvn=me.uv_layers[0].name; at=me.uv_layers.new(name='ATLAS'); me.uv_layers.active=at; bpy.context.view_layer.objects.active=o; o.select_set(True)
    u=np.empty(len(me.loops)*2,'f'); me.uv_layers[uvn].data.foreach_get('uv',u); u=u.reshape(-1,2).copy(); lm=np.empty(len(me.loops),'i')
    for p in me.polygons: lm[p.loop_start:p.loop_start+p.loop_total]=p.material_index
    # Stoff ohne UV (Galabeya, Tuch): auffalten
    st=[i for i,x in enumerate(m) if x.startswith(('robe_','tuch_'))]
    if st:
        import bmesh; bpy.ops.object.mode_set(mode='EDIT'); bm=bmesh.from_edit_mesh(me); bm.select_mode={'FACE'}
        for f in bm.faces: f.select_set(f.material_index in st)
        bmesh.update_edit_mesh(me); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); z=np.empty(len(me.loops)*2,'f'); me.uv_layers['ATLAS'].data.foreach_get('uv',z); z=z.reshape(-1,2); s=np.isin(lm,st); u[s]=z[s]
    # Kopfhaut bekommt ein eigenes grosses Feld, Haende und Fuesse ein kleines
    hi=[i for i,x in enumerate(m) if x.startswith('hautf')]
    if hi and q is not None:
        vl=np.empty(len(me.loops),'i'); me.loops.foreach_get('vertex_index',vl); vf=np.array([(p.material_index in hi) and all(q[v][1]>E[1]-1.75 for v in p.vertices) and all(u[l][0]>.62 and .13<u[l][1]<.84 for l in p.loop_indices) for p in me.polygons]); lk=np.repeat(vf,[p.loop_total for p in me.polygons]); print('  Kopfflaechen',int(vf.sum())); lm=lm.copy(); lo=lm.copy(); lm[lk]=len(m); m=m+['kopf_']
    gr=lambda x:0 if x.startswith(('kopf_','robe_')) else 1; big=sorted([i for i,x in enumerate(m) if gr(x)==0],key=lambda i:m[i]!='kopf_'); kl=[i for i,x in enumerate(m) if gr(x) and not x.startswith(('auge','kl_shoes','kl_wimper','kl_eyel','haut'))]; mini=[i for i,x in enumerate(m) if i not in big and i not in kl]; F={}
    slots=[(0,.5,.5),(.5,.5,.5),(0,0,.5),(.5,0,.25),(.75,0,.25),(.5,.25,.25),(.75,.25,.25)]; hier=big+kl; k=0
    for i in hier[:3]: F[i]=slots[k]; k+=1
    k=3
    for i in hier[3:]+mini: F[i]=slots[min(k,6)]; k+=1
    for i,(x,y,s) in F.items():
        q_=lm==i
        if not q_.any(): continue
        a,b=u[q_].min(0),u[q_].max(0); f=lambda t:np.clip((t-a)/np.maximum(b-a,1e-6),0,1) if m[i]=='kopf_' or (a.min()<-.001 or b.max()>1.001 or (b-a).max()<.55) else np.clip(t,0,1); r=3/NN; u[q_]=np.array([x+r,y+r])+f(u[q_])*(s-2*r)
    if hi and q is not None: lm=lo; m=m[:-1]
    me.uv_layers['ATLAS'].data.foreach_set('uv',u.ravel()); me.uv_layers[uvn].active_render=True; sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=3; sc.cycles.use_denoising=False; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('KERNE','2')); im=bpy.data.images.new('b',NN,NN,float_buffer=True); im.colorspace_settings.name='Non-Color'; aus=[]
    for was in('Base Color','Normal'):
        tmp=[]
        for x in me.materials:
            t=x.node_tree; ti=t.nodes.new('ShaderNodeTexImage'); ti.image=im; t.nodes.active=ti; ti.select=True; b=next((y for y in t.nodes if y.type=='BSDF_PRINCIPLED'),None); out=next(y for y in t.nodes if y.type=='OUTPUT_MATERIAL'); vor=out.inputs[0].links[0].from_socket; em=None
            if was!='Normal':
                em=t.nodes.new('ShaderNodeEmission'); s=b.inputs[was]
                if s.is_linked: t.links.new(s.links[0].from_socket,em.inputs[0])
                else: em.inputs[0].default_value=s.default_value
                t.links.new(em.outputs[0],out.inputs[0])
            tmp.append((t,ti,em,out,vor))
        bpy.ops.object.bake(type='NORMAL' if was=='Normal' else 'EMIT',margin=5,uv_layer='ATLAS'); a=np.empty(NN*NN*4,'f'); im.pixels.foreach_get(a); aus.append(a.reshape(NN,NN,4)[:,:,:3].copy())
        for t,ti,em,out,vor in tmp: t.links.new(vor,out.inputs[0]); t.nodes.remove(ti); em and t.nodes.remove(em)
    if q is not None and MAL is not None: bemalen(aus[0],u,lm,me,q,m,E,*MAL)
    srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055)
    for a,s in((srgb(aus[0]),'a'),(aus[1],'n')): i=Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')[::-1]); i=i.resize((NN//2,)*2,Image.LANCZOS) if s=='n' else i; i.save(f'{WEB}/fig_{name}_{s}.jpg',quality=88)
    return u,lm,m
_str=haare.straehnen
def _merk(*a,**k): o=_str(*a,**k); haare.LETZT=[len(x[0]) for x in o]; return o
haare.straehnen=_merk
bpy.ops.wm.read_factory_settings(use_empty=True); mats.build()
for name in namen:
    MAL=None
    ST=haare.STIL.get(L.LEUTE[name].get('stil'),{}); held=name=='karim'; alt=dict(ST); f=.42 if held else .16; br=1.55 if held else 2.6
    for k in('kopf','bart'):
        if ST.get(k): ST[k]=int(ST[k]*f)
    ST['braue']=620 if held else 260; ST['brd']=.0017
    if 'dick' not in ST: ST['dick']=.0042*br
    me,V,q,w,vers,E=figur(name); ST.clear(); ST.update(alt); D=sum(len(p.vertices)-2 for p in me.polygons); hc=L.HAARE.get(name)
    ohne_futter(me,V,vers,E); q0,w0=q,w; me=stoff_kuerzen(me,30000 if held else 15000); q=(np.array([v.co[:] for v in me.vertices])-vers)[:,[1,2,0]]*10; me_kinn=(E[1]-1.55)*.1+vers[2]; unter_stoff(me,q,vers); q=(np.array([v.co[:] for v in me.vertices])-vers)[:,[1,2,0]]*10; w=starr(nah(q0,w0,q)); MAL=(L.LEUTE[name],alt,np.random.default_rng(7+len(name)))
    if False:
        o=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=22000/D; r=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q0,w0=q,w; me=r; q=(np.array([v.co[:] for v in me.vertices])-vers)[:,[1,2,0]]*10; w=nah(q0,w0,q)
    u,lm,m=atlas(me,name,2048,q,E); me.calc_loop_triangles(); li=np.array([t.loops[:] for t in me.loop_triangles]); vi=np.array([t.vertices[:] for t in me.loop_triangles]); N=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3)[:,[1,2,0]]
    top=np.argsort(-w,1)[:,:4]; tw=np.take_along_axis(w,top,1); tw/=np.maximum(tw.sum(1,keepdims=True),1e-6); mt=np.array([dict(auge=1).get(x,2 if x.startswith('hautf') else 0) for x in m]); alpha=np.array([x.startswith('kl_wimper') for x in m]); keep=~alpha[lm[li[:,0]]]; li,vi=li[keep],vi[keep]
    out=dict(P=q[vi]*.1,N=N[li],U=u[li],J=top[vi],W=tw[vi],M=mt[lm[li]])
    if hc:
        pn=np.array([c.points_length for c in hc.curves]); st=np.r_[0,np.cumsum(pn)[:-1]]; pt=np.empty(pn.sum()*3,'f'); hc.position_data.foreach_get('vector',pt); pt=((pt.reshape(-1,3)-vers)[:,[1,2,0]]); rd=np.empty(pn.sum(),'f'); hc.attributes['radius'].data.foreach_get('value',rd); rw=starr(nah(q,w,pt[st]*10)); rt=np.argsort(-rw,1)[:,:4]; rg=np.take_along_axis(rw,rt,1); rg/=rg.sum(1,keepdims=True); hp=[];hs=[];hj=[]
        kat=np.repeat(np.arange(len(haare.LETZT)),haare.LETZT); AR=[k for k in('kopf','bart','braue') if (k=='braue' or alt.get(k))]; KA=[]
        for i,(a,k) in enumerate(zip(st,pn)):
            if AR[kat[i]]=='braue' and not held: continue
            KA.append(AR[kat[i]]=='kopf')
            idx=np.unique(np.linspace(0,k-1,4 if k>5 else 2).round().astype(int)); hp.append(pt[a+idx]); hs.append(rd[a+idx]); hj+=[i]
        LN=np.array([len(x) for x in hp])
        if hp: out.update(HP=np.concatenate(hp),HR=np.concatenate(hs),HL=LN,HJ=rt[hj],HW=rg[hj],HA=np.array(KA))
    Hz=min(q[:,1]); KN=[]
    for i_,(P,dy) in enumerate(FO): P={**(dict(dreh=.42,griff=.64) if i_<44 else dict(dreh=.3,griff=.75) if i_<64 else dict(dreh=1.2,griff=.8) if i_==64 else dict(dreh=.9,griff=.4) if i_==65 else dict(dreh=.9,griff=.5)),**P}; K=knochen(V,P); K[:,:,3]*=.1; KN.append((K,dy))
    # Fuesse auf den Boden: tiefster Punkt je Bild
    A=[]
    for i,(K,dy) in enumerate(KN):
        sub=np.arange(0,len(q),3); pq=np.einsum('vk,vkij,vj->vi',tw[sub],K[top[sub]][:,:,:,:3],q[sub]*.1)+np.einsum('vk,vkij->vij',tw[sub],K[top[sub]][:,:,:,3:])[:,:,0]; lo=np.percentile(pq[:,1],.3); K=K.copy()
        if i<64 or PA<=i<PA+16: K[:,1,3]-=pq[:,1].min()-(max(0,dy) if i>=44 else 0)
        elif i==64: r=V[L.SK['joints']['upperleg01.L____head']].mean(0)*.1; K[:,1,3]-=r[1]; K[:,2,3]-=r[2]
        else: K[:,1,3]-=pq[:,1].min()
        A.append(K)
    out['K']=np.array(A,'f'); hk=L.BN.index('head'); out['kopf']=np.array([hk]); np.savez(f'{ZIEL}/fig_{name}.npz',**out); print(name,len(li),'Dreiecke',len(out.get('HL',[])),'Haare',out['K'].shape,q[:,1].min()*.1,q[:,1].max()*.1,round(time.time()-t0),'s',flush=True)
json.dump(CLIPS,open(ZIEL+'/clips.json','w'))
