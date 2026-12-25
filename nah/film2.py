"""Zweiter Film: erster Strassenabschnitt mit BEIDEN Seiten. Blick wie aus einem langsam fahrenden Auto Richtung Meer, schwenkt zur Ostseite und zurueck.
python film2.py ordner Breite Hoehe Proben Kerne [Schritt [Bilder a,b,.. als Probe]]   -> out/<ordner>/0000.png ..., 12 s"""
from basis import *
import time
from video import misch,linear,FPS
BL=os.environ.get('NAH_BLEND','nah2.blend'); DAUER=12; N=DAUER*FPS
WEG=[(0,(37.,6.6,1.75)),(3,(27.,6.5,1.75)),(6,(15.5,6.0,1.75)),(9,(4.,5.6,1.75)),(12,(-6.5,5.4,1.75))]
BLICK=[(0,(20.,6.6,2.9)),(2.2,(14.,8.4,2.9)),(4.4,(8.5,12.,2.7)),(6.6,(-1.5,12.8,3.0)),(8.6,(-11.,12.6,4.1)),(10.4,(-19.,11.6,4.9)),(12,(-24.,9.6,5.2))]
FAHRT={'tx_1':(9.,-7.4),'tx_2':(-13.,-5.2),'au_taxi_1':(60.,-5.6)} # Startort x und Tempo m/s
def main():
    a=sys.argv; o_,b,hh,p,k=a[1],*map(int,a[2:6]); schritt=int(a[6]) if len(a)>6 else 1; Z=f'{HG}/out/{o_}'; os.makedirs(Z,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/'+BL); s=bpy.context.scene; r=s.render; cam=kamera(WEG[0][1],BLICK[0][1],22.); cam.data.clip_end=3000; r.use_persistent_data=True; r.use_motion_blur=False; r.use_overwrite=False; r.use_placeholder=False; cam.rotation_mode='QUATERNION'; alt=None
    for f in range(N+1):
        t=min(f/FPS,DAUER-1e-3); v=misch(WEG,t); v.z+=.006*math.sin(t*5.1)+.004*math.sin(t*8.3); z=misch(BLICK,t); q=(z-v).to_track_quat('-Z','Y')
        if alt and q.dot(alt)<0: q.negate()
        alt=q; cam.location=v; cam.rotation_quaternion=q; cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f)
    for n,(x,ve) in FAHRT.items():
        e=s.objects.get(n)
        if not e: print('fehlt',n); continue
        for f in(0,N): e.location.x=x+ve*f/FPS; e.keyframe_insert('location',frame=f)
        for w in e.children:
            if '_rad' in w.name or 'felge' in w.name:
                w.rotation_mode='XYZ'; sg=-1 if abs(w.rotation_euler.z)<1 else 1
                for f in(0,N): w.rotation_euler.y=sg*-ve*f/FPS/.292; w.keyframe_insert('rotation_euler',frame=f)
        for w in(e,*e.children): linear(w)
    s.cycles.use_animated_seed=True; q=[time.time()]
    if len(a)>7:
        for f in map(int,a[7].split(',')): s.frame_set(f); bild(f'{Z}/p{f:04d}.png',b,hh,p,k,.1,True); print(f,round(time.time()-q[0],1),flush=True); q[0]=time.time()
        return
    s.frame_start=0; s.frame_end=N-1; s.frame_step=schritt
    def fertig(*_): print(s.frame_current,round(time.time()-q[0],1),flush=True); q[0]=time.time(); rss=int(open('/proc/self/statm').read().split()[1])*4096/1e9; (rss>12.5 and s.frame_current+schritt<N) and (print('neu',round(rss,1),flush=True),os._exit(3))
    bpy.app.handlers.render_write.append(fertig); bild(f'{Z}/',b,hh,p,k,.1,True,True)
if __name__=='__main__': main()
