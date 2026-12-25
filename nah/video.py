"""Gang durch das Nahstueck aus Augenhoehe, Bild fuer Bild; laeuft nach Abbruch weiter.
python video.py ordner Breite Hoehe Proben Kerne [Schritt]  -> out/<ordner>/0001.png ...   (24 Bilder/s, 10 s)"""
from basis import *
FPS=24; N=240
def weich(t): return t*t*(3-2*t)
def misch(p,t):
    """Stuetzpunkte [(t,(x,y,z))] weich verbinden (Catmull-Rom)"""
    i=max(k for k in range(len(p)-1) if p[k][0]<=t+1e-9); a,b=p[i],p[i+1]; u=(t-a[0])/(b[0]-a[0]); q=[Vector(p[max(0,min(len(p)-1,k))][1]) for k in(i-1,i,i+1,i+2)]
    return .5*((2*q[1])+(q[2]-q[0])*u+(2*q[0]-5*q[1]+4*q[2]-q[3])*u*u+(-q[0]+3*q[1]-3*q[2]+q[3])*u**3)
WEG=[(0,(21.5,5.0,1.66)),(2.5,(17.2,5.2,1.66)),(5,(11.6,5.4,1.66)),(7.5,(5.2,5.3,1.66)),(10,(-1.2,5.6,1.66))]
BLICK=[(0,(14.5,.6,2.5)),(2.,(10.,.4,2.3)),(4.,(4.,.5,2.4)),(6.,(-3.,.3,2.5)),(8.,(-6.,.1,2.4)),(10,(-6.9,0,2.3))]
def linear(o):
    if not o.animation_data or not o.animation_data.action: return
    ac=o.animation_data.action; kv=getattr(ac,'fcurves',None) or [fc for cb in ac.layers[0].strips[0].channelbags for fc in cb.fcurves]
    for fc in kv:
        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
def main():
    o_,b,hh,p,k=sys.argv[1],*map(int,sys.argv[2:6]); schritt=int(sys.argv[6]) if len(sys.argv)>6 else 1; Z=f'{HG}/out/{o_}'; os.makedirs(Z,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/nah.blend'); s=bpy.context.scene; cam=kamera(WEG[0][1],BLICK[0][1],21.5); s.render.use_persistent_data=True; s.render.use_motion_blur=False # Unschaerfe braucht doppelt Speicher; kommt beim Zusammensetzen dazu
    for f in range(0,N+2): # Kamera mit leichtem Gang-Wippen als Schluesselbilder
        t=min(f/FPS,9.999); v=misch(WEG,t); g=t*1.75*2*math.pi; v+=Vector((0,.012*math.sin(g/2),.016*math.sin(g))); z=misch(BLICK,t); q=(z-v).to_track_quat('-Z','Y')@Matrix.Rotation(.004*math.sin(g/2),3,'Z').to_quaternion(); cam.location=v; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=q; cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f)
    ta=s.objects.get('au_taxi_1')
    if ta: # Taxi faehrt von hinten vorbei; Raeder drehen mit, wenn es eigene Objekte sind
        for f,x in((0,41.),(N,41.-8.2*N/FPS)): ta.location.x=x; ta.keyframe_insert('location',frame=f)
        for r in ta.children:
            if '_rad' in r.name:
                r.rotation_mode='XYZ'; sg=-1 if abs(r.rotation_euler.z)<1 else 1
                for f in(0,N): r.rotation_euler.y=sg*8.2*f/FPS/.2885; r.keyframe_insert('rotation_euler',frame=f)
        for x_ in(ta,*ta.children): linear(x_)
    s.cycles.use_animated_seed=True; s.frame_start=0; s.frame_end=N-1; s.frame_step=schritt
    weg=[]
    for o in s.objects: # alles hinter dem Startpunkt sieht die Kamera nie: spart Speicher und Ladezeit
        if o.type in('MESH','CURVE') and not o.name.startswith('au_taxi_1') and min((o.matrix_world@Vector(q)).x for q in o.bound_box)>48: weg.append(o)
    bpy.data.batch_remove(weg); s.render.use_simplify=True; s.render.simplify_subdivision=6; s.render.use_overwrite=False; s.render.use_placeholder=False
    q=[time.time()]
    def fertig(*_): print(s.frame_current,round(time.time()-q[0],1),flush=True); q[0]=time.time(); rss=int(open('/proc/self/statm').read().split()[1])*4096/1e9; (rss>6.5 and s.frame_current+schritt<N) and (print('neu',round(rss,1),flush=True),os._exit(3)) # Speicher waechst je Bild: neu starten und weitermachen
    bpy.app.handlers.render_write.append(fertig)
    bild(f'{Z}/',b,hh,p,k,.1,True,True)
import time
if __name__=='__main__': main()
