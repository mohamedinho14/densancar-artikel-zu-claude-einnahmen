"""Uebrige Strasse als Hintergrund: nimmt gasse/out/ekbal.blend, dreht sie auf die Achsen des Nahstuecks und raeumt dort Platz. -> nah/out/umgebung.blend"""
from basis import *
import numpy as np,bmesh
from shapely.geometry import LineString,Point
A=json.load(open(HG+'/../gasse/achse_ekbal.json')); AX=LineString([(x-2385,-2535-z) for x,z in A['sued']+A['mitte']+A['meer']]); Q0=AX.project(Point(A['mitte'][0][0]-2385,-2535-A['mitte'][0][1]))
bpy.ops.wm.open_mainfile(filepath=HG+'/../gasse/out/ekbal.blend'); s=bpy.context.scene
p,a,b=(AX.interpolate(Q0+q) for q in(41,55,20)); d=Vector((b.x-a.x,b.y-a.y,0)).normalized(); n=Vector((-d.y,d.x,0)); M=Matrix((d,n,(0,0,1))).to_4x4()@Matrix.Translation((-p.x,-p.y,0)); M=Matrix.Translation((-5.6,6.4,-.15))@M # z=0: Gehweg
weg=[]; TON=[h(c) for c in('#a3917a','#9a8268','#b09c80','#8f7f6c')]; GROSS={'bahn','gassenboden','gehweg','kabel_wimpel','kleinmuell','mauern','mauern.001','meer','strand','umgebung'}
for o in list(s.objects):
    if o.type=='LIGHT': weg.append(o); continue
    if o.parent: continue
    o.matrix_world=M@o.matrix_world; q=o.matrix_world.translation
    if o.name in('gassenboden','gehweg'): o.location.z-=.05 # neue Fahrbahn liegt darueber; alte Spurstriche verschwinden, auf den Fotos sind dort keine
    if o.name in GROSS or o.name.startswith('haus_'): continue
    x,y,z=q; front=-5<y<2.6 and z<11.6 and(-18.6<x<.9 or 7<x<29.5); strasse=-31<x<31 and -1<y<4.9 and z<9; seite=-.5<x<11 and -9<y<1 and z<9
    if front or strasse or seite: weg.append(o)
kinder=[c for o in weg for c in o.children_recursive]; [bpy.data.objects.remove(o) for o in {*weg,*kinder}]
def schneiden(name,test):
    o=s.objects.get(name)
    if not o: return
    bm=bmesh.new(); bm.from_mesh(o.data); W=o.matrix_world; f=[q for q in bm.faces if test(W@q.calc_center_median())]; bmesh.ops.delete(bm,geom=f,context='FACES'); print(name,len(f)); bm.to_mesh(o.data); bm.free()
for k in('haus_6448','haus_6476'): schneiden(k,lambda c:c.z<11 and c.y>-4.5)
for k in('mauern','mauern.001','kleinmuell'): schneiden(k,lambda c:-19<c.x<31 and -6<c.y<4.9 and c.z<9)
for i,o in enumerate(s.objects): # Ostseite seewaerts: auf Foto 4 braun-beige Hochhaeuser statt weisser
    if o.name.startswith('haus_') and o.type=='MESH':
        c=o.matrix_world@(sum((Vector(q) for q in o.bound_box),Vector())/8)
        if -190<c.x<-24 and 8<c.y<45: o.color=TON[i%4]
o=s.objects['gehweg']; bpy.context.view_layer.update(); m=o.matrix_world.copy(); i_=m.inverted() # alter Gehweg darf neben dem schmaleren neuen nicht herausschauen
for v in o.data.vertices:
    w=m@v.co
    if -19.5<w.x<32 and .2<w.y<4.9 and w.z<.2: w.z-=.3; v.co=i_@w
s.render.use_compositing=False; s.use_nodes=False if hasattr(s,'use_nodes') else None
print(len(s.objects)); bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=HG+'/out/umgebung.blend',compress=False)
