import sys,os,math,time
HG=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HG,HG+'/../corniche']
import bpy; from mathutils import Vector
import mats,gmats,tuktuk as T
def finish(b,name):
    me=b.mesh(name); T.labeluv(me); me.set_sharp_from_angle(angle=.75); return me
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); mats.build(); gmats.build(); sc=bpy.context.scene; me=finish(T.tuktuk(),'TUKTUK'); print('Flaechen',len(me.polygons))
    for i,(x,c) in enumerate(((0,'#1d5fa8'),)): o=bpy.data.objects.new('t',me); o.color=mats.h(c); o.location=(x,0,0); sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(bpy.data.materials['asphalt'])
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; t=wd.node_tree; en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(HG+'/../corniche/tex/ph/kloppenheim_06_puresky_4k.hdr'); bg=[x for x in t.nodes if x.type=='BACKGROUND'][0]; t.links.new(en.outputs[0],bg.inputs[0])
    su=bpy.data.lights.new('s','SUN'); su.energy=3.5; su.angle=.01; so=bpy.data.objects.new('s',su); so.rotation_euler=(.75,.2,.9); sc.collection.objects.link(so)
    sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.render.resolution_x=900; sc.render.resolution_y=600; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    for n,p,z,f in(('vorn',(3.6,-2.6,1.35),(0,0,.78),42),('seite',(.2,-4.6,1.2),(0,0,.82),42)):
        c=bpy.data.cameras.new(n); c.lens=f; o=bpy.data.objects.new(n,c); sc.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(z)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.camera=o; sc.render.filepath=f'{HG}/out/tuk_{n}.png'; bpy.ops.render.render(write_still=True)
