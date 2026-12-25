"""Laden oeffnet um neun: Rollladen hoch, Licht an, Tuer auf, hineingehen, Verkaeufer gruesst. Laeuft nach Abbruch weiter.
python ladenfilm.py ordner Breite Hoehe Proben Kerne [Schritt [einzelne Bilder 0,60,..]]   braucht out/neutral.blend (siehe szene.py)"""
from basis import *
import time, innen, schuhladen as sl
from video import misch, weich, linear, FPS
N=288
WEG=[(0,(1.0,5.3,1.64)),(3.,(.2,4.5,1.64)),(5.3,(-1.7,2.6,1.64)),(6.8,(-2.72,.85,1.66)),(8.,(-2.74,-.55,1.77)),(9.4,(-2.62,-1.30,1.77)),(12.,(-2.80,-1.72,1.77))]
BLICK=[(0,(-2.5,0,1.95)),(3.,(-2.6,0,1.75)),(5.3,(-2.85,-1.2,1.6)),(6.8,(-2.95,-3.5,1.55)),(8.,(-3.5,-3.6,1.55)),(9.2,(-4.75,-2.7,1.45)),(10.4,(-3.70,-3.7,1.62)),(12.,(-3.74,-3.7,1.62))]
def zw(t,a,b): return weich(max(0,min(1,(t-a)/(b-a))))
def stand(t):
    """-> Hub des Rollladens, Tuerwinkel, Licht 0..1, Gruss 0..1, Belichtung"""
    hub=2.36*zw(t,.9,4.2); tuer=-1.50*zw(t,4.6,6.2); an=0. if t<2.3 else .5 if t<2.42 else .05 if t<2.55 else .8 if t<2.67 else .3 if t<2.75 else 1.
    g=zw(t,9.7,10.6); g*=1-.10*(.5-.5*math.cos((t-10.6)*math.tau*1.3)) if t>10.6 else 1; return hub,tuer,an,g,.1+.25*zw(t,5.4,8.2)
def main():
    a=sys.argv; o_,b,hh,p,k=a[1],*map(int,a[2:6]); schritt=int(a[6]) if len(a)>6 else 1; einzeln=[int(x) for x in a[7].split(',')] if len(a)>7 else None; Z=f'{HG}/out/{o_}'; os.makedirs(Z,exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/neutral.blend'); s=bpy.context.scene; weg=[]
    for o in s.objects:
        if o.type not in('MESH','CURVE'): continue
        e=[o.matrix_world@Vector(q) for q in o.bound_box]; x0,x1=min(v.x for v in e),max(v.x for v in e); y0,y1=min(v.y for v in e),max(v.y for v in e)
        if o.name.startswith('au_') and x1>-5.6 and x0<2.6 and y1>1. and y0<6.5: weg.append(o); print('Auto weg',o.name,round(x0,1),round(x1,1)) # Platz vor dem Laden
        elif x0>40: weg.append(o)
    bpy.data.batch_remove(weg); cam=kamera(WEG[0][1],BLICK[0][1],21.); r=s.render; r.use_persistent_data=True; r.use_motion_blur=False
    leu=bpy.data.materials['in_leuchte'].node_tree.nodes; em=next(n for n in leu if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']; L=[(o.data,o.data.energy) for o in s.objects if o.name.startswith('in_licht')]
    for f in range(N+1):
        t=min(f/FPS,N/FPS-.001); v=misch(WEG,t); g=t*1.75*math.tau; tempo=1 if t<9 else max(0,1-(t-9)/1.); v+=Vector((0,.010*math.sin(g/2),.014*math.sin(g)))*tempo; z=misch(BLICK,t); cam.rotation_mode='QUATERNION'; cam.location=v; cam.rotation_quaternion=(z-v).to_track_quat('-Z','Y'); cam.keyframe_insert('location',frame=f); cam.keyframe_insert('rotation_quaternion',frame=f)
        hub,tu,an,gr,ev=stand(t); innen.auf(hub,tu); innen.gruss(gr); bpy.data.objects['in_tuer'].keyframe_insert('rotation_euler',frame=f)
        for n in innen.lamellen(0): bpy.data.objects[n].keyframe_insert('location',index=2,frame=f)
        for kb in bpy.data.objects['in_mann'].data.shape_keys.key_blocks[1:]: kb.keyframe_insert('value',frame=f)
        em.default_value=9.*an; em.keyframe_insert('default_value',frame=f)
        for l,w in L: l.energy=w*an; l.keyframe_insert('energy',frame=f)
        s.view_settings.exposure=ev; s.keyframe_insert('view_settings.exposure',frame=f)
    s.cycles.use_animated_seed=True; r.use_simplify=True; r.simplify_subdivision=1; r.use_overwrite=False; r.use_placeholder=False; q=[time.time()]
    if einzeln:
        for f in einzeln: s.frame_set(f); bild(f'{Z}/t{f:04d}.png',b,hh,p,k,stand(f/FPS)[4],True); print(f,round(time.time()-q[0],1),flush=True); q[0]=time.time()
        return
    s.frame_start=0; s.frame_end=N-1; s.frame_step=schritt
    def fertig(*_): print(s.frame_current,round(time.time()-q[0],1),flush=True); q[0]=time.time(); rss=int(open('/proc/self/statm').read().split()[1])*4096/1e9; (rss>12 and s.frame_current+schritt<N) and (print('neu',round(rss,1),flush=True),os._exit(3))
    bpy.app.handlers.render_write.append(fertig); bild(f'{Z}/',b,hh,p,k,.1,True,True)
if __name__=='__main__': main()
