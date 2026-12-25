"""Fahrt durch die ganze Strasse von der Abu-Qir-Seite bis ans Meer (etwa 760 m), laeuft nach Abbruch weiter.
python fahrt.py ordner Breite Hoehe Proben Kerne [Schritt [Orte x1,x2,.. fuer Probebilder]]   Bild 0..N-1 bei 24/s"""
from basis import *
import time
from shapely.geometry import LineString,Point
from video import weich,FPS
BL=os.environ.get('NAH_BLEND','nah.blend'); DAUER=40; N=DAUER*FPS
A=json.load(open(HG+'/../gasse/achse_ekbal.json')); AX=LineString([(x-2385,-2535-z) for x,z in A['sued']+A['mitte']+A['meer']]); Q0=AX.project(Point(A['mitte'][0][0]-2385,-2535-A['mitte'][0][1]))
p_,a_,b_=(AX.interpolate(Q0+q) for q in(41,55,20)); D_=Vector((b_.x-a_.x,b_.y-a_.y)).normalized(); N_=Vector((-D_.y,D_.x))
def ort(s):
    """Laenge auf der Achse -> Szenenpunkt x,y; hinter dem Ende geradeaus weiter"""
    q=AX.interpolate(min(s,AX.length)); v=Vector((q.x-p_.x,q.y-p_.y)); return Vector((v@D_-5.6-max(0,s-AX.length),v@N_+6.4))
S0,S1=112.,865.
def weg(t): # sanft anfahren und bremsen
    u=t/DAUER; e=.07; v=1/(1-e); return S0+(S1-S0)*(v*u*u/(2*e) if u<e else v*(u-e/2) if u<1-e else 1-v*(1-u)**2/(2*e))
def blick(s,hoehe=2.1): # Augen rechts der Mitte auf der Fahrbahn; Ziel weiter vorn, gemittelt
    m=lambda s,w:sum((ort(s+d) for d in range(-w,w+1,3)),Vector((0,0)))/len(range(-w,w+1,3)); a=m(s,12); z=m(s+34,15); return Vector((a.x,a.y+.7,hoehe)),Vector((z.x,z.y-.2,hoehe+1.0))
def main():
    a=sys.argv; o_,b,hh,p,k=a[1],*map(int,a[2:6]); schritt=int(a[6]) if len(a)>6 else 1; Z=f'{HG}/out/{o_}'; os.makedirs(Z,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/'+BL); s=bpy.context.scene; r=s.render; cam=kamera((0,0,2),(-10,0,2),20.); cam.data.clip_end=3000; r.use_persistent_data=True; r.use_motion_blur=False; r.use_simplify=True; r.simplify_subdivision=6; r.use_overwrite=False; r.use_placeholder=False; q=[time.time()]
    if len(a)>7:
        for x in a[7].split(','): v,z=blick(float(x)); cam.location=v; cam.rotation_euler=(z-v).to_track_quat('-Z','Y').to_euler(); bild(f'{Z}/s{int(float(x)):03d}.png',b,hh,p,k,.1,True); print(x,tuple(round(c,1) for c in v),round(time.time()-q[0],1),flush=True); q[0]=time.time()
        return
    cam.rotation_mode='QUATERNION'
    for f in range(N+1): v,z=blick(weg(f/FPS)); cam.location=v; cam.rotation_quaternion=(z-v).to_track_quat('-Z','Y'); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f)
    s.cycles.use_animated_seed=True; s.frame_start=0; s.frame_end=N-1; s.frame_step=schritt
    def fertig(*_): print(s.frame_current,round(time.time()-q[0],1),flush=True); q[0]=time.time(); rss=int(open('/proc/self/statm').read().split()[1])*4096/1e9; (rss>12 and s.frame_current+schritt<N) and (print('neu',round(rss,1),flush=True),os._exit(3))
    bpy.app.handlers.render_write.append(fertig); bild(f'{Z}/',b,hh,p,k,.1,True,True)
if __name__=='__main__': main()
