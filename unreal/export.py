"""gasse/out/gasse.blend -> unreal/daten/*.glb (Netze mit gebackenen PBR-Texturen) + aufstellung.json (Platzierung in Unreal-Koordinaten).
Blender: Meter, z oben, rechtshaendig. Unreal: Zentimeter, linkshaendig -> (100x, -100y, 100z)."""
import bpy,os,sys,json,time,re
import numpy as np
from mathutils import Matrix
HU=os.path.dirname(os.path.abspath(__file__)); OUT=HU+'/daten'; TX=OUT+'/tex'; os.makedirs(TX,exist_ok=True); t0=time.time(); SC=None
FARBIG={'plaster','paint_c'}  # Farbe kommt vom Objekt -> eigene Variante je Farbe
KACHEL={'ziegel':(3.8,1024),'ziegel2':(4.,1024),'gasse':(12.,2048),'plaster':(4.,1024),'concrete':(4.,1024),'farwall':(12.,1024),'roof':(6.,512),'blech':(3.2,512)}
def nodes(m): return m.node_tree.nodes
def bsdf(m): return next((n for n in nodes(m) if n.type=='BSDF_PRINCIPLED'),None)
def hexf(c): return '%02x%02x%02x'%tuple(int(max(0,min(1,v))**(1/2.2)*255+.5) for v in c[:3])
def art(m):
    ty={n.type for n in nodes(m)}; im=[n for n in nodes(m) if n.type=='TEX_IMAGE' and n.image]
    if ty&{'BSDF_GLASS','BSDF_TRANSPARENT'}: return 'glas'
    if im and 'NEW_GEOMETRY' not in ty: return 'uv' if 'UVMAP' in ty else 'fertig'
    return 'pos'
def plane(boden,T,ov,col):
    a=T*(1+ov); me=bpy.data.meshes.new('b'); z=3.; v=[(0,0,.03),(a,0,.03),(a,a,.03),(0,a,.03)] if boden else [(0,0,z),(a,0,z),(a,0,z+a),(0,0,z+a)]
    me.from_pydata(v,[],[(0,1,2,3)]); l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',[.46,.33,.22,1]*4); o=bpy.data.objects.new('b',me); o.color=col; SC.collection.objects.link(o); return o
def backen(m,o,N,was):
    t=m.node_tree; b=bsdf(m); out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); alt=out.inputs[0].links[0].from_socket; im=bpy.data.images.new('b',N,N,float_buffer=True); im.colorspace_settings.name='Non-Color'; ti=t.nodes.new('ShaderNodeTexImage'); ti.image=im
    for n in t.nodes: n.select=False
    ti.select=True; t.nodes.active=ti; tmp=[ti]
    if was!='Normal':
        em=t.nodes.new('ShaderNodeEmission'); tmp.append(em); s=b.inputs[was]
        if s.is_linked: t.links.new(s.links[0].from_socket,em.inputs[0])
        else: em.inputs[0].default_value=tuple(s.default_value) if was=='Base Color' else (s.default_value,)*3+(1,)
        t.links.new(em.outputs[0],out.inputs[0])
    bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.bake(type='NORMAL' if was=='Normal' else 'EMIT',margin=0); a=np.empty(N*N*4,'f'); im.pixels.foreach_get(a); t.links.new(alt,out.inputs[0]); [t.nodes.remove(n) for n in tmp]; bpy.data.images.remove(im); return a.reshape(N,N,4)[:,:,:3]
def kachelbar(a,N):
    n=a.shape[0]; k=n-N; w=np.linspace(0,1,k)[:,None,None]; r=a[:N].copy(); r[:k]=a[:k]*w+a[N:]*(1-w); w=w.transpose(1,0,2); q=r[:,:N].copy(); q[:,:k]=r[:,:k]*w+r[:,N:]*(1-w); return q
def speichern(a,name,srgb,alpha=None):
    N,M_=a.shape[:2]; f=f'{TX}/{name}'+('.png' if alpha is not None else '.jpg')
    if srgb: a=np.where(a<=.0031308,a*12.92,1.055*np.clip(a,1e-6,None)**(1/2.4)-.055)
    d=(np.clip(a,0,1)*255+.5).astype('uint8')[::-1]; from PIL import Image
    if alpha is not None: Image.fromarray(np.dstack([d,(np.clip(alpha,0,1)*255+.5).astype('uint8')[::-1]]),'RGBA').save(f)
    else: Image.fromarray(d).save(f,quality=88)
    im=bpy.data.images.load(f); im.colorspace_settings.name='sRGB' if srgb else 'Non-Color'; return im
def pixel(im,mx=1024):
    w,h=im.size; a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a); a=a.reshape(h,w,4); k=max(1,int(np.ceil(max(w,h)/mx))); a=a[:h//k*k,:w//k*k].reshape(h//k,k,w//k,k,4).mean((1,3)) if k>1 else a; return a
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def neu(name,farbe=(1,1,1),rau=.8,metall=0.,bild=None,normal=None,alpha=None,emit=None,maske=False):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; b=bsdf(m); b.inputs['Base Color'].default_value=(*farbe[:3],1); b.inputs['Roughness'].default_value=rau; b.inputs['Metallic'].default_value=metall
    if bild: ti=t.nodes.new('ShaderNodeTexImage'); ti.image=bild; t.links.new(ti.outputs[0],b.inputs['Base Color'])
    if maske: r=t.nodes.new('ShaderNodeMath'); r.operation='GREATER_THAN'; r.inputs[1].default_value=.45; t.links.new(ti.outputs[1],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Alpha'])
    if normal: tn=t.nodes.new('ShaderNodeTexImage'); tn.image=normal; nm=t.nodes.new('ShaderNodeNormalMap'); t.links.new(tn.outputs[0],nm.inputs['Color']); t.links.new(nm.outputs[0],b.inputs['Normal'])
    if alpha is not None: b.inputs['Alpha'].default_value=alpha; m.surface_render_method='BLENDED'
    if emit: b.inputs['Emission Color'].default_value=(*emit[:3],1); b.inputs['Emission Strength'].default_value=emit[3]; bild and t.links.new(ti.outputs[0],b.inputs['Emission Color'])
    return m
CACHE={}
def wandeln(m,col):
    """prozedurales Blender-Material -> einfaches PBR-Material mit Texturen. Rueckgabe (Material, Kachelgroesse oder None)"""
    k=m.name+('_'+hexf(col) if m.name in FARBIG else '')
    if k in CACHE: return CACHE[k]
    a=art(m); b=bsdf(m); nm='M_'+re.sub(r'[^A-Za-z0-9_]','_',k); T=None
    if a=='fertig': r=m
    elif a=='glas': r=neu(nm,(.05,.07,.07) if m.name!='folie' else (.5,.5,.5),.05,0,alpha=.35)
    elif a=='uv':
        im=[n for n in nodes(m) if n.type=='TEX_IMAGE' and n.image]; al=b.inputs['Alpha'].is_linked; up=set(); st=[b.inputs['Normal']]
        while st:
            s=st.pop()
            for l in s.links: up.add(l.from_node); st+=list(l.from_node.inputs)
        co=next(n for n in im if n not in up); no=next((n for n in im if n in up),None); p=pixel(co.image); rgb=lin(p[:,:,:3]); tint=next((n for n in nodes(m) if n.type=='MIX'),None)
        if tint: rgb=rgb*np.array(next(s.default_value for s in tint.inputs if s.type=='RGBA' and not s.is_linked)[:3])
        r=neu(nm,rau=b.inputs['Roughness'].default_value,bild=speichern(rgb,nm,True,p[:,:,3] if al else None),normal=speichern(pixel(no.image)[:,:,:3],nm+'_N',False) if no else None,maske=al,emit=(1,1,1,.25) if m.name.startswith('sign_') and m.name[5:].isdigit() else None)
    else:
        T,N=KACHEL.get(m.name,(2.,256)); ov=.25; o=plane(m.name in('gasse','roof','pfuetze'),T,ov,col); o.data.materials.append(m); NN=int(N*(1+ov)); c=kachelbar(backen(m,o,NN,'Base Color'),N); ro=float(np.mean(backen(m,o,32,'Roughness'))); em=b.inputs['Emission Strength'].default_value if not b.inputs['Emission Strength'].is_linked else 0; glatt=float(c.std((0,1)).max())<.006; no=None
        if m.name in KACHEL: no=speichern(kachelbar(backen(m,o,NN,'Normal'),N),nm+'_N',False)
        mt=b.inputs['Metallic'].default_value; r=neu(nm,c.mean((0,1)),ro,mt,None if glatt or em else speichern(c,nm,True),no,emit=(*b.inputs['Emission Color'].default_value[:3],em) if em else None); bpy.data.objects.remove(o)
    CACHE[k]=(r,T); return CACHE[k]
def netz(me,col,name):
    me=me.copy(); me.name=name; n=len(me.polygons); mi=np.empty(n,'i'); me.polygons.foreach_get('material_index',mi); L=len(me.loops); uvl=me.uv_layers.get('UVMap') or (me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name='UVMap')); uv=np.empty(L*2,'f'); uvl.data.foreach_get('uv',uv); uv=uv.reshape(-1,2); no=np.empty(n*3,'f'); me.polygons.foreach_get('normal',no); no=no.reshape(-1,3); tot=np.empty(n,'i'); me.polygons.foreach_get('loop_total',tot); lp=np.repeat(np.arange(n),tot); vi=np.empty(L,'i'); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,'f'); me.vertices.foreach_get('co',co); P=co.reshape(-1,3)[vi]; T=np.zeros(max(1,len(me.materials)),'f')
    for i,m in enumerate(me.materials):
        if m is None or not(mi==i).any(): continue
        r,t=wandeln(m,col); me.materials[i]=r; T[i]=t or 0
    Tl=T[mi][lp]; N_=no[lp]; h=np.hypot(N_[:,0],N_[:,1]); wall=h>.7; hh=np.maximum(h,1e-6); u=np.where(wall,(-N_[:,1]*P[:,0]+N_[:,0]*P[:,1])/hh,P[:,0]); v=np.where(wall,P[:,2],P[:,1]); s=Tl>0; uv[s,0]=u[s]/Tl[s]; uv[s,1]=v[s]/Tl[s]; uvl.data.foreach_set('uv',uv.ravel())
    for l in [x for x in me.uv_layers if x.name!=uvl.name]: me.uv_layers.remove(l)
    for a in [x.name for x in me.color_attributes]: me.color_attributes.remove(me.color_attributes[a])
    return me
def ue(M):
    S=Matrix.Diagonal((1,-1,1,1)); l,q,s=(S@M@S).decompose(); return [round(v*100,2) for v in l]+[round(v,6) for v in(q.x,q.y,q.z,q.w)]+[round(v,4) for v in s]
def main():
    global SC
    bpy.ops.wm.open_mainfile(filepath=HU+'/../gasse/out/gasse.blend'); SC=bpy.context.scene; SC.render.engine='CYCLES'; SC.cycles.samples=1; SC.cycles.use_denoising=False; SC.render.bake.use_selected_to_active=False
    from types import SimpleNamespace as NS
    obs=[NS(name=o.name,data=o.data,color=tuple(o.color),matrix_world=o.matrix_world.copy()) for o in SC.objects if o.type=='MESH']; fertig={}; pl={}; new=[]
    for x in obs: x.data.use_fake_user=True
    bpy.data.batch_remove(list(SC.objects))  # leere Szene, sonst dauert jedes Backen eine Sekunde
    SC.world=None  # sonst laedt jedes Backen das Himmelsbild neu
    for o in obs:
        me=o.data; far=any(m and m.name in FARBIG for m in me.materials); base=re.sub(r'\.\d+$','',o.name) if '.' in o.name else o.name; key=(me.name,hexf(o.color) if far else '')
        if key not in fertig: nm='SM_'+re.sub(r'[^A-Za-z0-9_]','_',base)+('_'+key[1] if far and not me.name.startswith('haus_') else ''); fertig[key]=nm; new.append((nm,netz(me,o.color,nm)))
        pl.setdefault(fertig[key],[]).append(ue(o.matrix_world))
    print('Netze',len(new),'Materialien',len(CACHE),round(time.time()-t0),'s')
    G={'haeuser':[],'bauteile':[],'dinge':[],'leute':[],'fahrzeuge':[],'boden':[]}; tri={}
    for nm,me in new:
        g='haeuser' if nm.startswith('SM_haus_') else 'leute' if nm.startswith('SM_P_') else 'fahrzeuge' if nm.startswith(('SM_TUK','SM_CAR')) else 'dinge' if nm.startswith('SM_PH_') else 'boden' if nm in('SM_gassenboden','SM_pfuetzen','SM_kabel_wimpel','SM_kleinmuell','SM_umgebung') else 'bauteile'; o=bpy.data.objects.new(nm,me); SC.collection.objects.link(o); G[g].append(o); tri[nm]=sum(len(p.vertices)-2 for p in me.polygons)
    for g,l in G.items():
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in l]
        bpy.ops.export_scene.gltf(filepath=f'{OUT}/{g}.glb',export_format='GLB',use_selection=True,export_yup=True,export_apply=False,export_animations=False,export_image_format='AUTO',export_tangents=False,export_materials='EXPORT'); print(g,len(l),os.path.getsize(f'{OUT}/{g}.glb')>>20,'MB',round(time.time()-t0),'s',flush=True)
    mass={o.name:[round(v,3) for v in(*[min(c[i] for c in o.bound_box) for i in range(3)],*[max(c[i] for c in o.bound_box) for i in range(3)])] for l in G.values() for o in l}
    import shutil; shutil.copy(HU+'/../gasse/out/orte.json',OUT+'/orte.json')
    json.dump({'hinweis':'Position in cm, Quaternion x y z w, Skalierung; Unreal-Achsen','gruppen':{g:[o.name for o in l] for g,l in G.items()},'masse_m':mass,'dreiecke':tri,'orte':pl},open(OUT+'/aufstellung.json','w'),separators=(',',':'))
    print('Dreiecke',sum(tri.values()),'platziert',sum(tri[k]*len(v) for k,v in pl.items()),round(time.time()-t0),'s')
if __name__=='__main__': main()
