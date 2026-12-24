import sys,math,os; sys.path.insert(0,'.')
import bpy,mats,cars2
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); mats.build(); sc=bpy.context.scene
COL={'taxi':'#111112','sedan':'#8d9196','hatch':'#7a1c1c','micro':'#e4e2da'}
for i,k in enumerate(('taxi','sedan','hatch','micro')):
    me=cars2.car(k).mesh(k,0); me.set_sharp_from_angle(angle=.6); o=bpy.data.objects.new(k,me); o.color=mats.h(COL[k]); o.location=((i%2)*1.5-i*.3,-i*2.6,0); o.rotation_euler[2]=math.radians(-35 if i!=2 else 145); sc.collection.objects.link(o)
bpy.ops.mesh.primitive_plane_add(size=80); bpy.context.object.data.materials.append(bpy.data.materials['asphalt'])
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; t=wd.node_tree; e=t.nodes.new('ShaderNodeTexEnvironment'); e.image=bpy.data.images.load(os.path.abspath('tex/ph/kloppenheim_06_puresky_4k.hdr')); t.links.new(e.outputs[0],[x for x in t.nodes if x.type=='BACKGROUND'][0].inputs[0])
su=bpy.data.lights.new('s','SUN'); su.energy=4; su.color=(1,.85,.65); o=bpy.data.objects.new('s',su); o.rotation_euler=(.9,.2,.7); sc.collection.objects.link(o)
c=bpy.data.cameras.new('c'); c.lens=38; o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); o.location=(8.5,-6.5,2.1); o.rotation_euler=(Vector((0,-3.7,.6))-o.location).to_track_quat('-Z','Y').to_euler(); sc.camera=o
sc.render.engine='CYCLES'; sc.cycles.samples=20; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.render.resolution_x=1300; sc.render.resolution_y=640; sc.render.filepath='/tmp/claude-0/s/100447233741/scratchpad/ue/car.png'; bpy.ops.render.render(write_still=True)
