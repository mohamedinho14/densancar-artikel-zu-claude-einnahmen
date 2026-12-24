"""python sonnenplatz.py ort praefix : sucht Fahrzeuge, die in der Sonne stehen, und schreibt passende Kameras in die Kameraliste"""
import bpy,sys,json,os,math
from mathutils import Vector
HG=os.path.dirname(os.path.abspath(__file__)); ORT,PR=sys.argv[1:3]; bpy.ops.wm.open_mainfile(filepath=f'{HG}/out/{ORT}.blend'); sc=bpy.context.scene; dg=bpy.context.evaluated_depsgraph_get()
d=next(o for o in bpy.data.objects if o.type=='LIGHT' and o.data.type=='SUN').matrix_world.to_3x3()@Vector((0,0,1)); L=[]
frei=lambda p,q:not sc.ray_cast(dg,p,(q-p).normalized(),distance=(q-p).length)[0]
C=json.load(open(HG+('/out/kameras.json' if ORT=='gasse' else f'/out/kameras_{ORT}.json'))); st=Vector(C['spieler'][0]); K=[]
for o in bpy.data.objects:
    if not o.name.startswith(PR) or (o.matrix_world.translation-st).length>70: continue
    M=o.matrix_world; ld=M.to_3x3().inverted()@d
    for sd in(1,-1):
        for vx in(1,-1):
            n=sum(not sc.ray_cast(dg,M@Vector(q),d,distance=120)[0] for q in((2.2*vx,0,.6),(1.6*vx,sd*.95,.7),(0,sd*.95,.7),(-1.2*vx,sd*.95,.7),(0,0,1.75))); K.append((n*(1+.6*max(0,ld.x*vx)+.6*max(0,ld.y*sd))+(1 if vx>0 else 0),n,o.name,M,sd,vx))
K.sort(key=lambda a:-a[0])
for w,n,nm,M,sd,vx in K[:16]:
    for p,f in (((4.6*vx,sd*2.7,1.35),36),((5.4*vx,sd*1.7,1.15),40),((3.4*vx,sd*3.3,1.5),30)):
        P=M@Vector(p); sicht=sum(frei(P,M@Vector(q)) for q in((2.25*vx,0,.6),(1.9*vx,sd*.98,.5),(-1.7*vx,sd*.98,.6),(0,sd*.4,1.8)))
        if sicht>=3: L.append((w+sicht,n,sicht,nm,tuple(P),tuple(M@Vector((.15*vx,0,.68))),f))
L.sort(reverse=True); seen=[]
for w,n,s,nm,p,t,f in L:
    if nm in seen: continue
    seen.append(nm); C[f'platz{len(seen)}']=(p,t,f); print('PLATZ',len(seen),nm,round(w,1),n,s,[round(x,1) for x in p]); 
    if len(seen)==4: break
json.dump(C,open(HG+('/out/kameras.json' if ORT=='gasse' else f'/out/kameras_{ORT}.json'),'w'))
