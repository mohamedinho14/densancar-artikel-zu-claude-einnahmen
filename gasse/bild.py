"""python bild.py name1,name2 Breite Hoehe Proben [ort]"""
import bpy,sys,json,os,time,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(1,os.path.dirname(os.path.abspath(__file__))+'/../corniche'); import echt
from mathutils import Vector
HG=os.path.dirname(os.path.abspath(__file__)); ORT=sys.argv[5] if len(sys.argv)>5 else 'gasse'; ZU='' if ORT=='gasse' else ORT+'_'; bpy.ops.wm.open_mainfile(filepath=f'{HG}/out/{ORT}.blend'); s=bpy.context.scene; W,H,sp=map(int,sys.argv[2:5]); s.render.resolution_x=W; s.render.resolution_y=H; s.cycles.samples=sp; s.render.compositor_device='CPU'; C=json.load(open(HG+('/out/kameras.json' if ORT=='gasse' else f'/out/kameras_{ORT}.json')))
FOK={'foto04':9.8,'foto03':9.5,'spieler':6.,'tuktuk':4.6,'oben':22.,'gasse':9.}; BL={'foto04':8.,'foto03':8.,'oben':4.}
def sonne():
    # Tuktuk samt Karim an die sonnige Ecke stellen (nur fuer dieses Bild)
    from mathutils import Matrix
    h=next(o for o in bpy.data.objects if o.name.startswith('TUKTUK.')); k=next(o for o in bpy.data.objects if 'karim_fahrer' in o.name); A=h.matrix_world.copy(); B=A@Matrix.Translation((-5.9,-2.1,0))@Matrix.Rotation(2.35,4,'Z'); r=B@A.inverted(); k.matrix_world=r@k.matrix_world; h.matrix_world=B
    for o in bpy.data.objects:
        if o.name.startswith('P_') and 'karim' not in o.name and (o.matrix_world.translation-B.translation).length<3.2: o.hide_render=True
    for n,p,z,f in(('sonne1',(4.2,2.5,1.35),(.1,0,.9),40),('sonne2',(4.4,-1.7,1.1),(.1,0,.9),42)): C[n]=(tuple(B@Vector(p)),tuple(B@Vector(z)),f)
if 'sonne' in sys.argv[1]: sonne()
for n in sys.argv[1].split(','):
    p,t,f=C[n]; c=bpy.data.cameras.new(n); c.lens=f; c.clip_end=3000; c.clip_start=.05; o=bpy.data.objects.new(n,c); s.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.camera=o; [setattr(q,'hide_render',(q.matrix_world.translation.xy-Vector(p).xy).length<4.) for q in bpy.data.objects if ORT=='ekbal' and q.name.startswith(('P_','HAAR_')) and 'karim' not in q.name]; c.dof.use_dof=True; c.dof.focus_distance=FOK.get(n,math.dist(p,t)); c.dof.aperture_fstop=BL.get(n,2.8); s.render.filepath=f'{HG}/out/{ZU}{n}.png'; q=time.time(); bpy.ops.render.render(write_still=True); echt.film(s.render.filepath); print(n,round(time.time()-q),'s',flush=True)
