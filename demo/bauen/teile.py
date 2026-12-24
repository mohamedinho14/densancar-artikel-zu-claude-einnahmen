"""python teile.py gruppe ZIEL : Bauteile (Fenster, Balkone, Laeden, Schilder, Moebel) verkleinern, in einen Atlas auffalten und Farbe, Normale, Rauheit backen.
gruppe: bau | schild | ding | auto_<NAME>"""
import bpy,sys,os,re,json,time,math,collections,numpy as np
HD=os.path.dirname(os.path.abspath(__file__)); from PIL import Image; GR,ZIEL=sys.argv[1:3]; t0=time.time(); WEB=HD+'/../web/d'; bpy.ops.wm.open_mainfile(filepath=HD+'/../../gasse/out/'+os.environ.get('ORT','ekbal')+'.blend'); sc=bpy.context.scene
SCH={'plaster':0,'concrete':1,'ziegel':2,'ziegel2':3}; GLAS=('laub','glass','vitrine','autoglas','folie','scheibe_tt','windschutz','klarglas','glas_bronze'); AUTO=GR.startswith('auto_'); FEIN={'streuglas','blinkglas','ruecklicht','rueckfahr','reflektor','birne','lampengrund','klarglas','indicator','plate','tt_schild','taxi_nr','lb_nummer','lb_spruch','tt_heck','taillight','tacho'}
ZIEL_DR={'BAUM_PALME':3000,'FELS_':170,'EK_LAMPE':900,'EK_BANK':420,'EK_WELLE':400,'EK_BALU':2200,'EK_LOCH':1100,'EK_ERKER':420,'EK_LOGGIA':420,'EK_PALME':5200,'EK_MUETZEN':5000,'EK_FEIGEN':3200,'EK_TOR':700,'BM_':900,'SHOP_burger':700,'HB_eisen':900,'HT_zu':1100,'HT_auf':900,'HW_auf':900,'HW_zu':700,'AC':2000,'SHOP_cafe':9000,'SHOP_glass':9000,'SHOP_roll':600,'HW_gitter':440,'WAESCHE':3000,'FALAFEL':9000,'TEETISCH':1500,'MAST':900,'TANK':500,'DISH':260,'PH_covered_car':5000,'PH_':900}
def gruppe(b):
    if b.startswith(('SIGN_','NAME_','WAND_')): return 'schild'
    if b.startswith(('EK_PALME','EK_TOR','EK_CONTAINER','EK_TAFEL','EK_HALT','EK_FEIGEN','EK_MUETZEN','PH_','FALAFEL','TEETISCH','MAST','TANK','DISH','BAUM_PALME','FELS_','EK_LAMPE','EK_BANK')): return 'ding'
    if b.startswith('BAUM'): return 'baum'
    if b.startswith(('CAR_','TUK')): return 'auto_'+b
    if b.startswith(('P_','haus_')): return None
    return 'bau' if b.startswith(('H','S','A','W','EK_','BM_','DM_')) else None
inst=collections.defaultdict(list); ME={}
for o in sc.objects:
    if o.type!='MESH': continue
    b=o.name.rsplit('.',1)[0]
    if gruppe(b)!=GR: continue
    ME[b]=o.data; o.data.use_fake_user=True; inst[b].append([round(float(x),4) for r in np.array(o.matrix_world)[:3] for x in r]+[round(x,4) for x in o.color[:3]])
json.dump(inst,open(f'{ZIEL}/inst_{GR}.json','w')); bpy.data.batch_remove(list(sc.objects)); sc.world=None; dg=lambda:bpy.context.evaluated_depsgraph_get()
def objekt(n,me): o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
print(GR,len(ME),'Netze'); teile=[]; x=0
for b in sorted(ME):
    me=ME[b]; T=sum(len(p.vertices)-2 for p in me.polygons); z=next((v for k,v in sorted(ZIEL_DR.items(),key=lambda a:-len(a[0])) if b.startswith(k)),None)
    if AUTO: z={'TUKTUK':42000,'TUKTUK2':30000}.get(b,42000)
    fein=None
    if AUTO: # Lampen und Schilder nicht vereinfachen, sonst laufen die Farben ineinander
        import bmesh; ix={i for i,m in enumerate(me.materials) if m and m.name in FEIN}; me=me.copy(); fein=me.copy()
        for k_,drin in((me,False),(fein,True)):
            bm=bmesh.new(); bm.from_mesh(k_); bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.material_index in ix)!=drin],context='FACES'); bm.to_mesh(k_); bm.free()
        T=sum(len(p.vertices)-2 for p in me.polygons)
    o=objekt(b,me)
    if z and T>z*1.1:
        w=o.modifiers.new('w','WELD'); w.merge_threshold=.0004; d=o.modifiers.new('d','DECIMATE'); d.ratio=z/T
    r=bpy.data.meshes.new_from_object(o.evaluated_get(dg())); bpy.data.objects.remove(o); q=objekt('T_'+b,r)
    if fein and len(fein.polygons):
        q2=objekt('F_'+b,fein); bpy.ops.object.select_all(action='DESELECT'); q2.select_set(True); q.select_set(True); bpy.context.view_layer.objects.active=q; bpy.ops.object.join(); r=q.data
    a=r.attributes.new('teil','INT','FACE'); a.data.foreach_set('value',[len(teile)]*len(r.polygons)); br=max((v.co.x for v in r.vertices),default=0)-min((v.co.x for v in r.vertices),default=0); q.location.x=x; w_=[min((v.co[i] for v in r.vertices),default=0) for i in range(3)]; teile.append((b,x)); x+=(br+1.)*(0 if AUTO else 1)
    print(b,T,'->',sum(len(p.vertices)-2 for p in r.polygons),end='; ')
bpy.ops.object.select_all(action='SELECT'); bpy.context.view_layer.objects.active=sc.objects[0]
if len(teile)>1: bpy.ops.object.join()
o=bpy.context.view_layer.objects.active; bpy.ops.object.transform_apply(location=True,rotation=False,scale=False); me=o.data; o.color=(.5,.5,.5,1); print('\nzusammen',len(me.polygons),round(time.time()-t0),'s',flush=True)
# Auffalten: nur was gebacken wird. Schilder nach Flaeche groesser
alt=me.uv_layers.active.name if me.uv_layers else None; uv=me.uv_layers.new(name='ATLAS'); me.uv_layers.active=uv
mat=[m.name if m else '' for m in me.materials]; back=np.array([not(m in SCH and not AUTO) and not m.startswith(GLAS) for m in mat]+[False]); mi=np.empty(len(me.polygons),'i'); me.polygons.foreach_get('material_index',mi); sel=back[mi]
import bmesh
bpy.ops.object.mode_set(mode='EDIT'); bm=bmesh.from_edit_mesh(me); bm.faces.ensure_lookup_table(); bm.select_mode={'FACE'}
for f in bm.faces: f.select_set(bool(sel[f.index]))
bmesh.update_edit_mesh(me); NN={'bau':4096,'schild':4096,'ding':4096}.get(GR,2048); bpy.ops.uv.smart_project(angle_limit=math.radians(62),island_margin=1.5/NN,area_weight=0.,correct_aspect=True,scale_to_bounds=False)
bpy.ops.uv.select_all(action='SELECT')
def nur(): # nur gebackene Flaechen packen; alle anderen aus der Bildtafel schieben, sonst fressen sie den Platz
    bm=bmesh.from_edit_mesh(me); ul=bm.loops.layers.uv['ATLAS']; bm.faces.ensure_lookup_table(); bm.select_mode={'FACE'}
    for f in bm.faces:
        f.select_set(bool(sel[f.index]))
        if not sel[f.index]:
            for l in f.loops: l[ul].uv=(-9,-9)
    bmesh.update_edit_mesh(me)
nur()
if GR=='bau': # Rolltore: Lamellen als ein Stueck auffalten, einzeln waeren sie im Atlas duenner als ein Bildpunkt
    bm=bmesh.from_edit_mesh(me); ul=bm.loops.layers.uv['ATLAS']
    fl=lambda p: abs(sum(p[i][0]*p[i-1][1]-p[i-1][0]*p[i][1] for i in range(len(p))))/2
    gu=[(fl([l[ul].uv for l in f.loops]),f.calc_area()) for f in bm.faces if sel[f.index] and f.calc_area()>.2]; k_=1.3*math.sqrt(sum(a for a,_ in gu)/sum(a for _,a in gu)); print('Massstab',k_)
    rf=[f for f in bm.faces if mat[f.material_index]=='roller']; x0_=min(v.co.x for f in rf for v in f.verts)
    for f in rf:
        for l in f.loops: c_=l.vert.co; l[ul].uv=((c_.x-x0_)*k_,(c_.z+c_.y*.4)*k_)
    bmesh.update_edit_mesh(me)
if AUTO or GR=='schild': bpy.ops.uv.average_islands_scale()
if GR=='schild': # Rueckseiten und Kanten der Schilder brauchen kaum Platz
    bm=bmesh.from_edit_mesh(me); ul=bm.loops.layers.uv['ATLAS']
    for f in bm.faces:
        if mat[f.material_index]=='sign_side':
            for l in f.loops: l[ul].uv*=.1
    bmesh.update_edit_mesh(me)

if GR=='ding': # kleine Dinge sieht man aus der Naehe: mehr Bildpunkte als fuer Palmen und Tore
    bm=bmesh.from_edit_mesh(me); ul=bm.loops.layers.uv['ATLAS']; tl_=bm.faces.layers.int['teil']; fl_=collections.Counter()
    for f in bm.faces: fl_[f[tl_]]+=f.calc_area()
    for f in bm.faces:
        w_=min(1,max(.16,(1.6/max(fl_[f[tl_]],.01))**.6))
        for l in f.loops: l[ul].uv*=w_
    bmesh.update_edit_mesh(me)
nur(); bpy.ops.uv.pack_islands(rotate=True,margin=1.5/NN); bpy.ops.object.mode_set(mode='OBJECT'); print('UV',round(time.time()-t0),'s',flush=True)
# Backen
sc.render.engine='CYCLES'; sc.cycles.samples=5; sc.cycles.use_denoising=False; sc.render.use_compositing=False; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('KERNE','2')); sc.render.bake.margin=6
im=bpy.data.images.new('b',NN,NN,float_buffer=True); im.colorspace_settings.name='Non-Color'; U=[bpy.data.materials[m] for m in set(mat) if m]
def bsdf(m): return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
def backe(was,sp=5):
    tmp=[]; sc.cycles.samples=sp
    for m in U:
        t=m.node_tree; ti=t.nodes.new('ShaderNodeTexImage'); ti.image=im
        for n in t.nodes: n.select=False
        ti.select=True; t.nodes.active=ti; b=bsdf(m); out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); vor=out.inputs[0].links[0].from_socket if out.inputs[0].links else None; em=None
        if was!='Normal':
            em=t.nodes.new('ShaderNodeEmission'); s=b.inputs[was] if b else None
            if s is None: em.inputs[0].default_value=(.2,.2,.2,1)
            elif s.is_linked: t.links.new(s.links[0].from_socket,em.inputs[0])
            else: em.inputs[0].default_value=tuple(s.default_value) if hasattr(s.default_value,'__len__') else (s.default_value,)*3+(1,)
            t.links.new(em.outputs[0],out.inputs[0])
        tmp.append((t,ti,em,out,vor))
    me.uv_layers.active=me.uv_layers['ATLAS']; o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='NORMAL' if was=='Normal' else 'EMIT',margin=6,uv_layer='ATLAS'); a=np.empty(NN*NN*4,'f'); im.pixels.foreach_get(a)
    for t,ti,em,out,vor in tmp:
        vor and t.links.new(vor,out.inputs[0]); t.nodes.remove(ti); em and t.nodes.remove(em)
    print(was,round(time.time()-t0),'s',flush=True); return a.reshape(NN,NN,4)[:,:,:3].copy()
# Materialien ohne ausdrueckliche UV-Karte lesen die Render-UV: alte Karte bleibt fuers Lesen aktiv
if alt: me.uv_layers[alt].active_render=True
srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055)
def bild(a,f,q=88,n=1):
    i=Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')[::-1]); i=i.resize((NN//n,NN//n),Image.LANCZOS) if n>1 else i; i.save(f'{WEB}/{f}',quality=q)
if AUTO: o.color=(0,0,0,1); A=backe('Base Color'); o.color=(.5,.5,.5,1); B=np.clip((backe('Base Color')-A)/.5,0,1).mean(2)
else: A=backe('Base Color')
nor=backe('Normal'); ro=backe('Roughness',2)[:,:,0]; mt=backe('Metallic',1)[:,:,0]; bild(srgb(A),GR+'_a.jpg',90); kl=2 if NN>=2048 else 1
if AUTO: bild(np.dstack([srgb(B),ro,mt]),GR+'_o.jpg',88,2); bild(nor,GR+'_n.jpg',88,2)
else: nor[:,:,2]=ro; bild(nor,GR+'_n.jpg',88,kl)
# Netz ausgeben
me.calc_loop_triangles(); n=len(me.loop_triangles); g=lambda k,m,t:(lambda a:(me.loop_triangles.foreach_get(k,a),a)[1])(np.empty(n*m,t)); vi=g('vertices',3,'i'); li=g('loops',3,'i'); pi=g('polygon_index',1,'i'); mi=g('material_index',1,'i'); v=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',v); nn=np.empty(len(me.loops)*3,'f'); me.corner_normals.foreach_get('vector',nn); u=np.empty(len(me.loops)*2,'f'); me.uv_layers['ATLAS'].data.foreach_get('uv',u); u=u.reshape(-1,2).copy(); ua=np.empty(len(me.loops)*2,'f'); alt and (me.uv_layers[alt].data.foreach_get('uv',ua)); lb=np.repeat(np.array([m=='laub' for m in mat]+[False])[mi],3); u[li[lb]]=ua.reshape(-1,2)[li[lb]]; tl=np.empty(len(me.polygons),'i'); me.attributes['teil'].data.foreach_get('value',tl); tl=tl[pi]; P=v.reshape(-1,3)[vi].reshape(n,3,3); P[:,:,0]-=np.array([a for _,a in teile])[tl][:,None]; L=np.array([253 if AUTO and m in('ruecklicht','taillight','blinkglas','indicator','streuglas') else SCH[m] if m in SCH and not AUTO else 249 if m=='laub' else 247 if m=='klarglas' else 254 if m.startswith(GLAS) else 255 for m in mat]+[255])[mi]
RD=np.array([1 if m in('tyre','felge','felge_hell','kappe') else 0 for m in mat]+[0])[mi]
np.savez(f'{ZIEL}/teile_{GR}.npz',P=P.astype('f'),N=nn.reshape(-1,3)[li].reshape(n,3,3),U=u.reshape(-1,2)[li].reshape(n,3,2),L=L,T=tl,R=RD,namen=np.array([a for a,_ in teile])); print('fertig',n,round(time.time()-t0),'s')
