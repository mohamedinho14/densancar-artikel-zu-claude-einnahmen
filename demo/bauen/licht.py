"""python licht.py sonden|boden ZIEL : rechnet das indirekte Licht der Szene (Cycles) einmal vor.
sonden: Gitter aus Lichtwuerfeln (6 Richtungen), boden: Lichtkarte des Bodens von oben. Direkte Sonne ist nicht dabei, die macht das Spiel live."""
import bpy,sys,os,time,json,numpy as np
HD=os.path.dirname(os.path.abspath(__file__)); was,ZIEL=sys.argv[1:3]; t0=time.time(); bpy.ops.wm.open_mainfile(filepath=HD+'/../../gasse/out/'+os.environ.get('ORT','ekbal')+'.blend'); sc=bpy.context.scene
for o in list(sc.objects):
    if o.name.startswith(('TUKTUK','CAR_','P_')): bpy.data.objects.remove(o)
NACHT=os.environ.get('MODUS')=='nacht'; SUF='_n' if NACHT else ''
if NACHT: # Mond aus, dunkler Stadthimmel, Laternen und Laeden an
    import random; from mathutils import Vector; rn=random.Random(5); bpy.data.lights['sonne'].energy=0; wt=sc.world.node_tree
    for b in [q for q in wt.nodes if q.type=='BACKGROUND']:
        for l in list(b.inputs[0].links): wt.links.remove(l)
        b.inputs[0].default_value=(.026,.030,.048,1); b.inputs[1].default_value=1.
    LAMPEN=[]
    def licht(p,ziel,e,f,gr,breit=2.6):
        l=bpy.data.lights.new('n','SPOT'); l.energy=e; l.color=f; l.shadow_soft_size=gr; l.spot_size=breit; l.spot_blend=.9; o=bpy.data.objects.new('n',l); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(ziel-p).to_track_quat('-Z','Y').to_euler(); LAMPEN.append([*p,*f,e])
    WARM,NEON,KALT=(1,.62,.30),(1,.86,.66),(.72,.88,1); bpy.context.view_layer.update()
    for o in list(sc.objects):
        n=o.name.split('.')[0]; M=o.matrix_world
        if n=='MAST': p=M@Vector((1.65,0,7.9)); licht(p,p-Vector((0,0,1)),2300,WARM,.12,2.85)
        elif n=='EK_LAMPE_C':
            for sd in(-1,1): p=M@Vector((sd*2.3,0,7.9)); licht(p,p+(M.to_3x3()@Vector((sd*.5,0,-1))),6200,(1,.80,.54),.15,2.95)
        elif n=='EK_LAMPE_P':
            for sd in(-1,1): p=M@Vector((sd*.52,0,3.6)); licht(p,p-Vector((0,0,1)),520,(1,.76,.48),.08,3.0)
        elif n.startswith('SIGN_') and M.translation.z<9:
            z=[M@Vector(c) for c in o.bound_box]; m=sum(z,Vector())/8; a=(M.to_3x3()@Vector((0,1,0))).normalized(); w=max((x-y).length for x in z for y in z); p=m+a*.9+Vector((0,0,-.25)); licht(p,p+a*.8-Vector((0,0,1)),92*min(w,6)**.8,rn.choice([NEON,NEON,WARM,KALT]),.45,2.9)
        elif n in('SHOP_glass','SHOP_burger','SHOP_cafe') and rn.random()<.75: a=(M.to_3x3()@Vector((0,1,0))).normalized(); p=M@Vector((0,0,0))+a*.7+Vector((0,0,2.3)); licht(p,p+a*1.2-Vector((0,0,1)),75,rn.choice([NEON,NEON,WARM,KALT]),.5,2.9)
    mj=os.path.join(HD,'../../gasse/out/meer.json')
    if os.path.exists(mj): bx,by,ba=json.load(open(mj))['bude']; p=Vector((bx,by,2.25)); licht(p,p-Vector((0,0,1)),220,NEON,.4,2.9)
    print('Lampen',len(LAMPEN),flush=True); json.dump(LAMPEN,open(ZIEL+'/lampen.json','w'))
# Gitter an die schraege Strasse geschert: x' = x + SCHER*y
SCHER,GX0,GX1,GY0,GY1=json.loads(os.environ.get('GITTER','[0.692,-80,80,-392,400]')); BX0,BY0,BB,BH=GX0-2.,GY0+3.,GX1-GX0+4.,GY1-GY0-3.; json.dump(dict(scher=SCHER,x0=GX0,y0=GY0,boden=[BX0,BY0,BB,BH]),open(ZIEL+'/gitter.json','w'))
GX=np.arange(GX0,GX1+1,2.); GY=np.arange(GY0,GY1+1,2.); GZ=4*(np.exp(.2375*np.arange(12))-1)+.3
def unsichtbar(o):
    for a in('visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow'): setattr(o,a,False)
m=bpy.data.materials.new('weiss'); m.use_nodes=True; n=m.node_tree.nodes; bs=next(x for x in n if x.type=='BSDF_PRINCIPLED'); d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); m.node_tree.links.new(d.outputs[0],next(x for x in n if x.type=='OUTPUT_MATERIAL').inputs[0]); n.remove(bs)
if was=='sonden':
    X,Y,Z=np.meshgrid(GX,GY,GZ,indexing='ij'); P=np.c_[X.ravel()-SCHER*Y.ravel(),Y.ravel(),Z.ravel()]; T=[]
    for ax in range(3):
        for sg in(1,-1):
            n_=np.zeros(3); n_[ax]=sg; u=np.roll(np.abs(n_),1); v=np.cross(n_,u); T.append(np.array([n_*.01+u*.012,n_*.01+(-.5*u+.87*v)*.012,n_*.01+(-.5*u-.87*v)*.012]))
    V=(P[:,None,None,:]+np.array(T)[None]).reshape(-1,3); me=bpy.data.meshes.new('s'); F=np.arange(len(V)).reshape(-1,3); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(V)); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(V),3)); me.update(calc_edges=True)
    a=me.color_attributes.new('L','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a; sp=int(os.environ.get('SP','20'))
else:
    E_=lambda u,v:(u-SCHER*v,v,.17); me=bpy.data.meshes.new('b'); me.from_pydata([E_(BX0,BY0),E_(BX0+BB,BY0),E_(BX0+BB,BY0+BH),E_(BX0,BY0+BH)],[],[(0,1,2,3)]); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); N=2048; N2=4096; im=bpy.data.images.new('L',N,N2,float_buffer=True); im.colorspace_settings.name='Non-Color'; ti=n.new('ShaderNodeTexImage'); ti.image=im; n.active=ti; sp=int(os.environ.get('SP','14'))
me.materials.append(m); o=bpy.data.objects.new('sonde',me); sc.collection.objects.link(o); unsichtbar(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
sc.render.engine='CYCLES'; sc.cycles.samples=sp; sc.cycles.use_adaptive_sampling=False; sc.cycles.use_denoising=False; sc.render.use_compositing=False; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=3; sc.cycles.sample_clamp_indirect=6; sc.render.bake.margin=0; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('KERNE','4')); aus=[]
for p in('INDIRECT','DIRECT'):
    bpy.data.objects['sonne'].hide_render=p=='DIRECT'
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={p},target='VERTEX_COLORS' if was=='sonden' else 'IMAGE_TEXTURES')
    if was=='sonden': r=np.empty(len(V)*4,'f'); me.color_attributes['L'].data.foreach_get('color',r); aus.append(r.reshape(len(GX),len(GY),len(GZ),6,3,4)[...,:3].mean(4))
    else: r=np.empty(N*N2*4,'f'); im.pixels.foreach_get(r); aus.append(r.reshape(N2,N,4)[:,:,:3].copy())
    print(was,p,aus[-1].mean(),round(time.time()-t0),'s',flush=True); np.save(f'{ZIEL}/{was}{SUF}_{p}.npy',aus[-1].astype('f2'))
