"""Stellt die Gasse nur aus den exportierten Dateien auf (wie spaeter Unreal) und rechnet ein Bild: python pruefen.py kamera Breite Hoehe Proben"""
import bpy,json,os,sys,math,time
from mathutils import Matrix,Quaternion,Vector
HU=os.path.dirname(os.path.abspath(__file__)); D=HU+'/daten'; t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; A=json.load(open(D+'/aufstellung.json')); O=json.load(open(D+'/orte.json')); bad=0
for g in A['gruppen']: bpy.ops.import_scene.gltf(filepath=f'{D}/{g}.glb')
ME={o.name:o.data for o in sc.objects if o.type=='MESH'}; fehlt=set(A['orte'])-set(ME); print('Netze',len(ME),'fehlen',sorted(fehlt)[:5]); assert not fehlt
for n,m in A['masse_m'].items():
    c=[v.co for v in ME[n].vertices]; ist=[min(v[i] for v in c) for i in range(3)]+[max(v[i] for v in c) for i in range(3)]; bad+=max(abs(a-b) for a,b in zip(ist,m))>.01
print('Masse falsch:',bad); ohne=[m.name for me in ME.values() for m in me.materials if m is None]; print('ohne Material',len(ohne),'Materialien',len(bpy.data.materials),'Bilder',len(bpy.data.images))
for o in list(sc.objects): bpy.data.objects.remove(o)
S=Matrix.Diagonal((1,-1,1,1)); k=0
for n,l in A['orte'].items():
    for v in l: M=Matrix.LocRotScale(Vector(v[:3])/100,Quaternion((v[6],v[3],v[4],v[5])),Vector(v[7:10])); o=bpy.data.objects.new(n,ME[n]); o.matrix_world=S@M@S; sc.collection.objects.link(o); k+=1
hp=O['start']; print('Kopien',k,'Haltepunkte',len(O['halte']),round(time.time()-t0),'s')
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=[n for n in w.node_tree.nodes if n.type=='BACKGROUND'][0]; b.inputs[0].default_value=(.62,.78,1,1); b.inputs[1].default_value=1.3; so=bpy.data.lights.new('s','SUN'); so.energy=7; so.color=(1,.88,.72); so.angle=.01; o=bpy.data.objects.new('s',so); sc.collection.objects.link(o); a,e=math.radians(268),math.radians(50); o.rotation_euler=Vector((-math.cos(a)*math.cos(e),-math.sin(a)*math.cos(e),-math.sin(e))).to_track_quat('-Z','Y').to_euler()
p,t,f=json.load(open(HU+'/../gasse/out/kameras.json'))[sys.argv[1]]; c=bpy.data.cameras.new('c'); c.lens=f; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o
W,H,N=map(int,sys.argv[2:5]); sc.render.engine='CYCLES'; sc.cycles.samples=N; sc.cycles.use_denoising=True; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.9; sc.render.filepath=D+'/pruefbild.png'; bpy.ops.render.render(write_still=True); print('Bild',round(time.time()-t0),'s')
