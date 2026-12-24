"""python welt.py ZIEL : Haeuser, Boden, Kabel -> Dreiecke mit Material-Schicht; dazu kachelbare Texturen (Farbe, Normale+Rauheit) aus den Blender-Materialien."""
import bpy,sys,os,re,json,time,numpy as np
HD=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HD+'/../../unreal'); import export as X; from PIL import Image; from types import SimpleNamespace as NS
ZIEL=sys.argv[1]; t0=time.time(); bpy.ops.wm.open_mainfile(filepath=HD+'/../../gasse/out/'+os.environ.get('ORT','ekbal')+'.blend'); sc=bpy.context.scene; X.SC=sc; WEB=HD+'/../web/d'
SCH=['plaster','concrete','ziegel','ziegel2','asphalt','roof','farwall','gehweg']; GR=[8.,6.,3.8,4.,12.,6.,12.,6.8]; NUR=os.environ.get('NUR','0,4,7').split(',')
obs=[NS(name=o.name,data=o.data,color=tuple(o.color),M=np.array(o.matrix_world)) for o in sc.objects if o.type=='MESH' and (o.name.startswith('haus_') or o.name.split('.')[0] in('gassenboden','mauern','gehweg','kabel_wimpel','kleinmuell','umgebung','pfuetzen','bahn','strand'))]
bod=next(o for o in obs if o.name.startswith('gassenboden')); 
for o in obs: o.data.use_fake_user=True
bpy.data.batch_remove(list(sc.objects)); sc.world=None; sc.render.engine='CYCLES'; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.render.use_compositing=False; sc.render.threads_mode='FIXED'; sc.render.threads=2
def dec(me,q):
    o=bpy.data.objects.new('d',me); sc.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=q; r=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return r
bod.data=dec(bod.data,.6)
FL={}
BUNT={}
def flach(m,col):
    # haengt das Material von der Objektfarbe ab (z. B. Gesimse in Hausfarbe)? Dann je Farbe einmal
    if m.name not in BUNT: BUNT[m.name]=None; a_,b_=flach_(m,(.2,.2,.2,1)),flach_(m,(.8,.5,.3,1)); BUNT[m.name]=bool(np.abs(a_-b_).max()>.02)
    k=m.name+('|'+','.join(f'{c:.2f}' for c in col[:3]) if BUNT[m.name] else '')
    if k not in FL: FL[k]=flach_(m,col)
    return FL[k]
def flach_(m,col):
    o=X.plane(False,1.,0,col); o.data.materials.append(m)
    try: c=X.backen(m,o,16,'Base Color').mean((0,1))
    except Exception as e: print('flach',m.name,e); c=np.array([.3,.3,.3])
    bpy.data.objects.remove(o); return c
P=[];N=[];C=[];L=[];O=[]
for o in obs:
    me=o.data; me.calc_loop_triangles(); n=len(me.loop_triangles); vi=np.empty(n*3,'i'); me.loop_triangles.foreach_get('vertices',vi); mi=np.empty(n,'i'); me.loop_triangles.foreach_get('material_index',mi); li=np.empty(n*3,'i'); me.loop_triangles.foreach_get('loops',li); v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); v=v.reshape(-1,3)@o.M[:3,:3].T+o.M[:3,3]; nn=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',nn); nn=nn.reshape(-1,3)@np.linalg.inv(o.M[:3,:3]); p=v[vi]; q=nn[li]; q/=np.maximum(np.linalg.norm(q,axis=1,keepdims=True),1e-6)
    lay=np.full(n*3,250,'u1'); col=np.zeros((n*3,3)); m3=np.repeat(mi,3)
    for i,m in enumerate(me.materials):
        s=m3==i
        if m is None or not s.any(): continue
        if m.name=='gasse': lay[s]=4; continue
        if m.name=='plaster_fuge': lay[s]=0; col[s]=o.color[:3]; continue
        if m.name=='trim': f_=np.array(o.color[:3]); f_=f_*min(1.1,.84/f_.max()); lay[s]=0; col[s]=f_*(np.array((.97,.95,.91)) if f_.min()>.8 else 1); continue
        if m.name in SCH: lay[s]=SCH.index(m.name); col[s]=o.color[:3]
        elif m.name=='pfuetze': lay[s]=251
        else: col[s]=flach(m,o.color)
    if o.name.startswith('umgebung'):
        a=me.color_attributes['c']; c=np.empty(len(me.vertices)*4,'f'); a.data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3][vi]; s=lay==6; col[s]=c[s]
        s=(col.sum(1)<0) if os.path.exists(HD+'/../../gasse/out/meer.json') else (lay==4)|(col.sum(1)<0); ok=~s; p,q,lay,col=p[ok],q[ok],lay[ok],col[ok]  # Unterboden macht das Spiel selbst
    h=int(re.sub(r'\D','',o.name.split('.')[0]) or 0) if o.name.startswith('haus_') else 0
    P.append(p);N.append(q);C.append(col);L.append(lay);O.append(np.full(len(p),(h*37)%251,'u1'))
P,N,C,L,O=map(np.concatenate,(P,N,C,L,O)); print('Ecken',len(P),{(SCH+['flach'])[min(k,8)]:int((L==k).sum()//3) for k in np.unique(L)},round(time.time()-t0),'s',flush=True)
np.savez(ZIEL+'/welt.npz',P=P.astype('f'),N=N.astype('f'),C=C.astype('f'),L=L,O=O)
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055)
def bild(a,f,q=88): Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')[::-1]).save(f,quality=q,subsampling=0 if '_n' in f else 2)
def backe(mn,T,col,was,NN=2048,sp=4):
    m=bpy.data.materials[mn]; o=X.plane(mn in('asphalt','roof','gehweg'),T,.25,col); o.data.materials.append(m); sc.cycles.samples=sp; a=X.kachelbar(X.backen(m,o,int(NN*1.25),was),NN); bpy.data.objects.remove(o); return a
info={}
for i,(mn,T) in enumerate(zip(SCH,GR)):
    if str(i) not in NUR: continue
    if mn=='plaster':
        A=backe(mn,T,(0,0,0,1),'Base Color'); B=backe(mn,T,(.5,.5,.5,1),'Base Color'); k=(B-A)/.5; bild(srgb(A),f'{WEB}/k{i}_a.jpg'); bild(np.clip(srgb(np.clip(k,0,None)/2),0,1),f'{WEB}/k{i}_b.jpg'); print('faktor',np.percentile(k,(5,50,95,99.5)))
    else:
        A=backe(mn,T,(.5,.5,.5,1),'Base Color')
        if mn=='farwall': A=A/np.array([.46,.33,.22]); print('farwall',np.percentile(A,(5,50,95))); A=np.clip(A/2,0,1)
        bild(srgb(A),f'{WEB}/k{i}_a.jpg')
    nr=backe(mn,T,(.5,.5,.5,1),'Normal',1024 if mn in('farwall','roof','ziegel2') else 2048); r=backe(mn,T,(.5,.5,.5,1),'Roughness',nr.shape[0],1); nr=nr.copy(); nr[:,:,2]=r[:,:,0]; bild(nr,f'{WEB}/k{i}_n.jpg',86); print(mn,A.mean((0,1)).round(3),round(time.time()-t0),'s',flush=True)
json.dump(dict(schichten=SCH,groesse=GR,flach={k:[float(x) for x in v] for k,v in FL.items()}),open(ZIEL+'/welt.json','w'))
