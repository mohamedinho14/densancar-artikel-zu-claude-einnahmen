"""python licht.py sonden|boden ZIEL : rechnet das indirekte Licht der Szene (Cycles) einmal vor.
sonden: Gitter aus Lichtwuerfeln (6 Richtungen), boden: Lichtkarte des Bodens von oben. Direkte Sonne ist nicht dabei, die macht das Spiel live."""
import bpy,sys,os,time,json,numpy as np
HD=os.path.dirname(os.path.abspath(__file__)); was,ZIEL=sys.argv[1:3]; t0=time.time(); bpy.ops.wm.open_mainfile(filepath=HD+'/../../gasse/out/'+os.environ.get('ORT','ekbal')+'.blend'); sc=bpy.context.scene
for o in list(sc.objects):
    if o.name.startswith(('TUKTUK','CAR_','P_')): bpy.data.objects.remove(o)
GX=np.arange(-88,89,2.); GY=np.arange(-108,129,2.); GZ=4*(np.exp(.2375*np.arange(12))-1)+.3
def unsichtbar(o):
    for a in('visible_diffuse','visible_glossy','visible_transmission','visible_volume_scatter','visible_shadow'): setattr(o,a,False)
m=bpy.data.materials.new('weiss'); m.use_nodes=True; n=m.node_tree.nodes; bs=next(x for x in n if x.type=='BSDF_PRINCIPLED'); d=n.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value=(1,1,1,1); m.node_tree.links.new(d.outputs[0],next(x for x in n if x.type=='OUTPUT_MATERIAL').inputs[0]); n.remove(bs)
if was=='sonden':
    X,Y,Z=np.meshgrid(GX,GY,GZ,indexing='ij'); P=np.c_[X.ravel(),Y.ravel(),Z.ravel()]; T=[]
    for ax in range(3):
        for sg in(1,-1):
            n_=np.zeros(3); n_[ax]=sg; u=np.roll(np.abs(n_),1); v=np.cross(n_,u); T.append(np.array([n_*.01+u*.012,n_*.01+(-.5*u+.87*v)*.012,n_*.01+(-.5*u-.87*v)*.012]))
    V=(P[:,None,None,:]+np.array(T)[None]).reshape(-1,3); me=bpy.data.meshes.new('s'); F=np.arange(len(V)).reshape(-1,3); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(len(V)); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,len(V),3)); me.update(calc_edges=True)
    a=me.color_attributes.new('L','FLOAT_COLOR','POINT'); me.color_attributes.active_color=a; sp=int(os.environ.get('SP','20'))
else:
    x0,y0,g=-70.,-105.,0; me=bpy.data.meshes.new('b'); me.from_pydata([(x0,y0,.17),(x0+140,y0,.17),(x0+140,y0+230,.17),(x0,y0+230,.17)],[],[(0,1,2,3)]); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); N=2048; im=bpy.data.images.new('L',N,N,float_buffer=True); im.colorspace_settings.name='Non-Color'; ti=n.new('ShaderNodeTexImage'); ti.image=im; n.active=ti; sp=int(os.environ.get('SP','14'))
me.materials.append(m); o=bpy.data.objects.new('sonde',me); sc.collection.objects.link(o); unsichtbar(o); bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
sc.render.engine='CYCLES'; sc.cycles.samples=sp; sc.cycles.use_adaptive_sampling=False; sc.cycles.use_denoising=False; sc.render.use_compositing=False; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=3; sc.cycles.sample_clamp_indirect=6; sc.render.bake.margin=0; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('KERNE','4')); aus=[]
for p in('INDIRECT','DIRECT'):
    bpy.data.objects['sonne'].hide_render=p=='DIRECT'
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={p},target='VERTEX_COLORS' if was=='sonden' else 'IMAGE_TEXTURES')
    if was=='sonden': r=np.empty(len(V)*4,'f'); me.color_attributes['L'].data.foreach_get('color',r); aus.append(r.reshape(len(GX),len(GY),len(GZ),6,3,4)[...,:3].mean(4))
    else: r=np.empty(N*N*4,'f'); im.pixels.foreach_get(r); aus.append(r.reshape(N,N,4)[:,:,:3].copy())
    print(was,p,aus[-1].mean(),round(time.time()-t0),'s',flush=True); np.save(f'{ZIEL}/{was}_{p}.npy',aus[-1].astype('f2'))
