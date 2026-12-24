"""python portraet.py name Breite Hoehe Proben [drehung] : Nahaufnahme einer Figur vor heller Gassenwand"""
import sys,os,math; HG=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HG,HG+'/../corniche']
import bpy,mats,gmats,echt,leute; from mathutils import Vector
n,W,H,sp=sys.argv[1],*map(int,sys.argv[2:5]); dr=float(sys.argv[5]) if len(sys.argv)>5 else .45; ab=float(sys.argv[6]) if len(sys.argv)>6 else 1.25
bpy.ops.wm.read_factory_settings(use_empty=True); mats.build(); gmats.build(); echt.materialien(); sc=bpy.context.scene; me=leute.mensch(n,**leute.LEUTE[n]); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1
if n in leute.HAARE: sc.collection.objects.link(bpy.data.objects.new('H',leute.HAARE[n]))
e=Vector(leute.AUGE.get(n,(0,0,1.6))); print('Augen',e[:],len(me.polygons))
bpy.ops.mesh.primitive_plane_add(size=9,location=(-1.9,0,2),rotation=(0,math.pi/2,0)); bpy.context.object.data.materials.append(bpy.data.materials['plaster']); bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(bpy.data.materials['gasse'])
wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; t=wd.node_tree; en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(HG+'/../corniche/tex/ph/kloppenheim_06_puresky_4k.hdr'); bg=[x for x in t.nodes if x.type=='BACKGROUND'][0]; bg.inputs[1].default_value=.75; t.links.new(en.outputs[0],bg.inputs[0])
su=bpy.data.lights.new('s','SUN'); su.energy=3.6; su.color=(1,.93,.82); su.angle=.012; so=bpy.data.objects.new('s',su); so.rotation_euler=(.95,0,2.75); sc.collection.objects.link(so)
c=bpy.data.cameras.new('c'); c.lens=70; k=bpy.data.objects.new('c',c); sc.collection.objects.link(k); z=e+Vector((0,0,-.03 if ab<1.6 else -.28)); k.location=z+Vector((ab*math.cos(dr),ab*math.sin(dr),.04)); k.rotation_euler=(z-k.location).to_track_quat('-Z','Y').to_euler(); c.dof.use_dof=True; c.dof.focus_distance=(k.location-e).length-.07; c.dof.aperture_fstop=4.; sc.camera=k
sc.render.engine='CYCLES'; sc.cycles.samples=sp; sc.cycles.use_denoising=True; sc.render.resolution_x=W; sc.render.resolution_y=H; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=-.45; sc.render.filepath=f'{HG}/out/portraet_{n}.png'; bpy.ops.render.render(write_still=True)
