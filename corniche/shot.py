import bpy,sys,math,time
from mathutils import Vector
CAM={'trianon':((52,-24,2.2),(78,-66,7),24),'cecil':((-138,-51,1.8),(-110,-78,10.5),22),'spieler':((-96,-51.6,1.9),(-80,-43,1.2),26),'auto':((-104,-56.5,1.5),(-94,-49,1.1),30),'laden':((-98,-52,1.7),(-108,-76,4.5),22),'strasse':((-79,-31.6,3.4),(-150,-55,7),24),'promenade':((-95,-19,1.75),(-20,-2,5),24),'luft':((-20,75,42),(-90,-70,8),28),'fassade':((-96,-47,1.8),(-110,-90,13),24),'platz':((30,14,9),(-60,-60,4),26)}
bpy.ops.wm.open_mainfile(filepath='out/corniche.blend'); s=bpy.context.scene; W,Hh,sp=int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); s.render.resolution_x=W; s.render.resolution_y=Hh; s.cycles.samples=sp
for n in sys.argv[1].split(','):
    p,t,f=CAM[n]; c=bpy.data.cameras.new(n); c.lens=f; c.clip_end=9000; o=bpy.data.objects.new(n,c); s.collection.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.camera=o; s.render.filepath=f'//../out/{n}.png' if 0 else bpy.path.abspath(f'//{n}.png'); q=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-q),'s')
