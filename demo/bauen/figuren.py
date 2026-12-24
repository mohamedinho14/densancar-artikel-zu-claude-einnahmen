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
def knochen(V,P):
    """Matrizen (3x4) je Knochen, gleiche Rechnung wie leute.pose"""
    e=np.zeros((4,3)); e[1:]=np.eye(3); W=np.eye(len(L.BN)); aus=[]
    q=L.pose(V,[(np.tile(p,(len(L.BN),1)),W) for p in e],P); o=q[0]; return np.stack([q[1]-o,q[2]-o,q[3]-o,o],2)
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
    q=(P-vers)[:,[1,2,0]]*10; w=nah(ref,W,q); return me,V,q,w,vers,E
def atlas(me,name,NN):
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
    gr=lambda x:0 if x.startswith('hautf') or x.startswith('haut_') or x.startswith('robe_') else 1; big=[i for i,x in enumerate(m) if gr(x)==0]; kl=[i for i,x in enumerate(m) if gr(x) and not x.startswith(('auge','kl_shoes','kl_wimper'))]; mini=[i for i,x in enumerate(m) if i not in big and i not in kl]; F={}
    slots=[(0,.5,.5),(.5,.5,.5),(0,0,.5),(.5,0,.25),(.75,0,.25),(.5,.25,.25),(.75,.25,.25)]; hier=big+kl; k=0
    for i in hier[:3]: F[i]=slots[k]; k+=1
    k=3
    for i in hier[3:]+mini: F[i]=slots[min(k,6)]; k+=1
    for i,(x,y,s) in F.items():
        q=lm==i
        if not q.any(): continue
        a,b=u[q].min(0),u[q].max(0); f=lambda t:np.clip((t-a)/np.maximum(b-a,1e-6),0,1) if (a.min()<-.001 or b.max()>1.001 or (b-a).max()<.55) else np.clip(t,0,1); r=3/NN; u[q]=np.array([x+r,y+r])+f(u[q])*(s-2*r)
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
    srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055)
    for a,s in((srgb(aus[0]),'a'),(aus[1],'n')): i=Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')[::-1]); i=i.resize((NN//2,)*2,Image.LANCZOS) if s=='n' else i; i.save(f'{WEB}/fig_{name}_{s}.jpg',quality=88)
    return u,lm,m
bpy.ops.wm.read_factory_settings(use_empty=True); mats.build()
for name in namen:
    ST=haare.STIL.get(L.LEUTE[name].get('stil'),{}); held=name=='karim'; alt=dict(ST); f=.42 if held else .16; br=1.55 if held else 2.6
    for k in('kopf','bart'):
        if ST.get(k): ST[k]=int(ST[k]*f)
    ST['braue']=620 if held else 260; ST['brd']=.0017
    if 'dick' not in ST: ST['dick']=.0042*br
    me,V,q,w,vers,E=figur(name); ST.clear(); ST.update(alt); D=sum(len(p.vertices)-2 for p in me.polygons); hc=L.HAARE.get(name)
    if D>26000 and name!='karim':
        o=bpy.data.objects.new('d',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=22000/D; r=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q0,w0=q,w; me=r; q=(np.array([v.co[:] for v in me.vertices])-vers)[:,[1,2,0]]*10; w=nah(q0,w0,q)
    u,lm,m=atlas(me,name,2048 if held else 1024); me.calc_loop_triangles(); li=np.array([t.loops[:] for t in me.loop_triangles]); vi=np.array([t.vertices[:] for t in me.loop_triangles]); N=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',N); N=N.reshape(-1,3)[:,[1,2,0]]
    top=np.argsort(-w,1)[:,:4]; tw=np.take_along_axis(w,top,1); tw/=np.maximum(tw.sum(1,keepdims=True),1e-6); mt=np.array([dict(auge=1).get(x,2 if x.startswith('hautf') else 0) for x in m]); alpha=np.array([x.startswith('kl_wimper') for x in m]); keep=~alpha[lm[li[:,0]]]; li,vi=li[keep],vi[keep]
    out=dict(P=q[vi]*.1,N=N[li],U=u[li],J=top[vi],W=tw[vi],M=mt[lm[li]])
    if hc:
        pn=np.array([c.points_length for c in hc.curves]); st=np.r_[0,np.cumsum(pn)[:-1]]; pt=np.empty(pn.sum()*3,'f'); hc.position_data.foreach_get('vector',pt); pt=((pt.reshape(-1,3)-vers)[:,[1,2,0]]); rd=np.empty(pn.sum(),'f'); hc.attributes['radius'].data.foreach_get('value',rd); rw=nah(q,w,pt[st]*10); rt=np.argsort(-rw,1)[:,:4]; rg=np.take_along_axis(rw,rt,1); rg/=rg.sum(1,keepdims=True); hp=[];hs=[];hj=[]
        for i,(a,k) in enumerate(zip(st,pn)):
            idx=np.unique(np.linspace(0,k-1,4 if k>5 else 2).round().astype(int)); hp.append(pt[a+idx]); hs.append(rd[a+idx]); hj+=[i]
        LN=np.array([len(x) for x in hp]); out.update(HP=np.concatenate(hp),HR=np.concatenate(hs),HL=LN,HJ=rt,HW=rg)
    Hz=min(q[:,1]); KN=[]
    for P,dy in FO: P={'dreh':1.2,**P}; K=knochen(V,P); K[:,:,3]*=.1; KN.append((K,dy))
    # Fuesse auf den Boden: tiefster Punkt je Bild
    A=[]
    for i,(K,dy) in enumerate(KN):
        sub=np.arange(0,len(q),3); pq=np.einsum('vk,vkij,vj->vi',tw[sub],K[top[sub]][:,:,:,:3],q[sub]*.1)+np.einsum('vk,vkij->vij',tw[sub],K[top[sub]][:,:,:,3:])[:,:,0]; lo=np.percentile(pq[:,1],.3); K=K.copy()
        if i<64: K[:,1,3]-=pq[:,1].min()-(max(0,dy) if i>=44 else 0)
        elif i==64: r=V[L.SK['joints']['upperleg01.L____head']].mean(0)*.1; K[:,1,3]-=r[1]; K[:,2,3]-=r[2]
        else: K[:,1,3]-=pq[:,1].min()
        A.append(K)
    out['K']=np.array(A,'f'); hk=L.BN.index('head'); out['kopf']=np.array([hk]); np.savez(f'{ZIEL}/fig_{name}.npz',**out); print(name,len(li),'Dreiecke',len(out.get('HL',[])),'Haare',out['K'].shape,q[:,1].min()*.1,q[:,1].max()*.1,round(time.time()-t0),'s',flush=True)
json.dump(CLIPS,open(ZIEL+'/clips.json','w'))
