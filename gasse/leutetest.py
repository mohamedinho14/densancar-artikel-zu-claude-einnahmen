import sys,os,time
HG=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HG,HG+'/../corniche']
import bpy; from mathutils import Vector
import mats,leute as L
names=sys.argv[1].split(',') if len(sys.argv)>1 else list(L.LEUTE); t=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True); mats.build(); sc=bpy.context.scene
for i,n in enumerate(names):
    try: me=L.mensch(n,**L.LEUTE[n])
    except Exception as e: import traceback; print('FEHLER',n); traceback.print_exc(limit=2); continue
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); o.location=(0,-(i-(len(names)-1)/2)*.95,.5 if L.LEUTE[n].get('haltung') =='fahrer' else 0); o.rotation_euler[2]=.35
print(round(time.time()-t),'s')
bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(bpy.data.materials['asphalt'])
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; bg=[x for x in wd.node_tree.nodes if x.type=='BACKGROUND'][0]; bg.inputs[0].default_value=(.75,.85,1,1); bg.inputs[1].default_value=.8
su=bpy.data.lights.new('s','SUN'); su.energy=3.5; su.angle=.02; so=bpy.data.objects.new('s',su); so.rotation_euler=(.75,.35,.7); sc.collection.objects.link(so)
sc.render.engine='CYCLES'; sc.cycles.samples=12; sc.cycles.use_denoising=True; sc.render.resolution_x=1300; sc.render.resolution_y=int(1300*2.05/(len(names)*.95+.3)) if len(names)<9 else 420; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
c=bpy.data.cameras.new('c'); c.lens=50; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); k=len(names)*.95+.3; o.location=(k*50/36+.4,0,1.25); o.rotation_euler=(Vector((0,0,.92))-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=HG+'/out/leute_%s.png'%names[0]; bpy.ops.render.render(write_still=True)
