"""python bild.py name1,name2 Breite Hoehe Proben"""
import bpy,sys,json,os,time
from mathutils import Vector
HG=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=HG+'/out/gasse.blend'); s=bpy.context.scene; W,H,sp=map(int,sys.argv[2:5]); s.render.resolution_x=W; s.render.resolution_y=H; s.cycles.samples=sp; C=json.load(open(HG+'/out/kameras.json'))
for n in sys.argv[1].split(','):
    p,t,f=C[n]; c=bpy.data.cameras.new(n); c.lens=f; c.clip_end=3000; c.clip_start=.05; o=bpy.data.objects.new(n,c); s.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.camera=o; s.render.filepath=f'{HG}/out/{n}.png'; q=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-q),'s',flush=True)
