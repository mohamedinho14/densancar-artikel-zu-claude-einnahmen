"""Grosse Wohnbloecke hinter der Moschee nach den Fotos 3 und 8: Loggien, verglaste Balkone, Klimageraete, Waesche, Dachaufbauten.
Aus wenigen Feldern (3,1 x 3,0 m) zusammengesetzt, die als verknuepfte Netze wiederholt werden."""
from basis import *
import random
R=random.Random(77); B,G=3.1,3.0; FARBEN=('#c23b32','#e8e4da','#2f5f94','#d9a13a','#efefef','#5a7f4a','#8a4a6a','#cfd8e0','#1f2a44')
def mats():
    pbr('hh_putz','plastered_wall_04',3.4,ton='#c9b48e',schmutz=.7,streifen=.4,res='2k'); pbr('hh_putz2','plastered_wall_04',3.4,ton='#b8a280',schmutz=.75,streifen=.45,res='2k'); pbr('hh_weiss','plastered_wall_04',3.,ton='#d6cfbd',schmutz=.6,streifen=.35,res='2k'); pbr('hh_innen','plastered_wall_04',3.,ton='#8f7f68',schmutz=.6,res='2k')
    farbe('hh_dunkel','#17181a',.3,schmutz=.3); farbe('hh_alu','#b9bbb8',.4,.6,schmutz=.5); farbe('hh_holz','#6a4a32',.6,schmutz=.5); farbe('hh_gruen','#3e5a48',.6,schmutz=.5); farbe('hh_ac','#d2d0c8',.45,schmutz=.6); farbe('hh_eisen','#3a3532',.6,.5,schmutz=.6); farbe('hh_vorhang','#b9ab90',.85,schmutz=.2); [farbe(f'hh_w{i}',c,.85,schmutz=.15) for i,c in enumerate(FARBEN)]; glas('hh_glas',.35)
def fenster(b,x,y,z,w,h_,art):
    """Fenster in einer Oeffnung: Rahmen, dunkler Raum, Vorhang oder Laeden"""
    b.box(x-w/2,y-.32,z,x+w/2,y-.30,z+h_,'hh_dunkel'); t=.05
    for a,c,d,e in((-w/2,0,-w/2+t,h_),(w/2-t,0,w/2,h_),(-w/2,0,w/2,t),(-w/2,h_-t,w/2,h_),(-t/2,0,t/2,h_)): b.box(x+a,y-.14,z+c,x+d,y-.09,z+e,'hh_alu' if art!='holz' else 'hh_holz')
    if art=='holz': [b.box(x-w/2+t,y-.11,z+t+k*.07,x+w/2-t,y-.085,z+t+k*.07+.045,'hh_holz') for k in range(int((h_-2*t)/.07))]
    else:
        b.quad((x-w/2,y-.12,z),(x+w/2,y-.12,z),(x+w/2,y-.12,z+h_),(x-w/2,y-.12,z+h_),'hh_glas')
        if R.random()<.7: q=R.choice((-1,1)); b.box(*sorted((x,x+q*w/2))[:1],y-.27,z,sorted((x,x+q*w/2))[1],y-.25,z+h_,'hh_vorhang')
def klima(b,x,y,z):
    b.box(x-.40,y+.10,z,x+.40,y+.42,z+.56,'hh_ac'); b.lathe([(0,.0),(.21,.0),(.21,.012),(0,.012)],'hh_dunkel',16) if 0 else b.box(x-.32,y+.42,z+.06,x+.14,y+.425,z+.50,'hh_dunkel'); [b.box(x-.32,y+.425,z+.08+k*.06,x+.14,y+.435,z+.10+k*.06,'hh_ac') for k in range(7)]; [b.box(x+s*.3-.02,y,z-.06,x+s*.3+.02,y+.42,z,'hh_eisen') for s in(-1,1)]; b.tube([(x+.38,y+.2,z+.1),(x+.52,y+.06,z-.1),(x+.52,y+.05,z-1.2)],.016,'hh_ac',5)
def waesche(b,y,z):
    for k in range(3): b.tube([(-1.35,y+.12*k,z),(0,y+.12*k,z-.05),(1.35,y+.12*k,z)],.006,'hh_eisen',4)
    x=-1.3
    while x<1.1: w=R.uniform(.25,.65); l=R.uniform(.35,.95); q=y+.12*R.randrange(3); m=f'hh_w{R.randrange(len(FARBEN))}'; b.add([(x,q,z-.03),(x+w/2,q+.02,z-.045),(x+w,q,z-.03),(x+w,q+.03,z-l),(x+w/2,q-.02,z-l*1.02),(x,q+.03,z-l)],[(0,1,4,5),(1,2,3,4)],m); x+=w+R.uniform(.03,.25)
def feld(nr):
    b=MB(); a=B/2; b.box(-a,-.3,G-.16,a,.03,G,'hh_weiss') # Deckenstreifen
    if nr in(0,1,2,3,8,9): # Loggia, offen
        t=1.25; b.box(-a,-t-.2,0,a,-t,G-.16,'hh_innen'); b.box(-a,-t,-.02,a,.06,.10,'hh_weiss'); [b.box(*sorted((s*a,s*(a-.12)))[:1],-t,.1,sorted((s*a,s*(a-.12)))[1],.02,G-.16,'hh_putz') for s in(-1,1)]; b.box(-a,-t,G-.2,a,0,G-.16,'hh_innen'); vor=.55 if nr in(2,3,9) else .0
        if vor: b.box(-a+.05,0,-.04,a-.05,vor+.06,.1,'hh_weiss'); [b.box(*sorted((s*(a-.05),s*(a-.15)))[:1],0,.1,sorted((s*(a-.05),s*(a-.15)))[1],vor,1.0,'hh_weiss') for s in(-1,1)]
        if nr in(1,9): [b.box(-a+.14+i*.12,vor-.02,.1,-a+.155+i*.12,vor,.98,'hh_eisen') for i in range(24)]; b.box(-a+.1,vor-.03,.96,a-.1,vor+.015,1.02,'hh_eisen')
        else: b.box(-a+.05,vor-.1,.1,a-.05,vor,1.02,'hh_weiss'); b.box(-a+.02,vor-.13,1.02,a-.02,vor+.03,1.08,'hh_weiss')
        O=b.M; b.M=O@Matrix.Translation((0,-t,0)); fenster(b,-.55,.2,.12,1.2,2.1,'alu' if nr%2 else 'holz'); fenster(b,.85,.2,1.0,.9,1.2,'alu'); b.M=O
        if nr in(0,2,9): waesche(b,vor+.08,1.0 if vor else 2.3)
        if nr in(3,8): klima(b,.9,-t+.05,1.9)
        if nr==8: b.box(-1.3,-.7,.1,-.5,-.25,.8,'hh_holz'); b.box(.2,-.8,.1,.7,-.3,1.5,'hh_ac')
    elif nr in(4,5): # verglaster Balkon
        v=.5 if nr==5 else .02; b.box(-a+.03,-.3,-.04,a-.03,v+.03,.1,'hh_weiss'); b.box(-a+.05,-.25,.1,a-.05,v,.95,'hh_weiss' if nr==5 else 'hh_putz2'); b.box(-a+.05,-.3,2.35,a-.05,v,G-.16,'hh_weiss'); b.box(-a+.1,-.32,.9,a-.1,-.3,2.4,'hh_dunkel')
        n=5; [b.box(-a+.05+i*(B-.1)/n-.025,v-.06,.95,-a+.05+i*(B-.1)/n+.025,v-.01,2.35,'hh_alu') for i in range(n+1)]; b.box(-a+.05,v-.06,.95,a-.05,v-.01,1.0,'hh_alu'); b.box(-a+.05,v-.06,2.3,a-.05,v-.01,2.35,'hh_alu'); b.quad((-a+.05,v-.035,.95),(a-.05,v-.035,.95),(a-.05,v-.035,2.35),(-a+.05,v-.035,2.35),'hh_glas')
        for i in range(n):
            if R.random()<.55: b.box(-a+.08+i*(B-.1)/n,v-.13,.97,-a+.02+(i+1)*(B-.1)/n,v-.11,2.33,'hh_vorhang')
    else: # Wand mit Fenster
        w,h_,z=(1.35,1.3,.95) if nr==6 else (.8,1.0,1.2); x=-.3 if nr==6 else .5
        for u0,v0,u1,v1 in((-a,0,x-w/2,G-.16),(x+w/2,0,a,G-.16),(x-w/2,0,x+w/2,z),(x-w/2,z+h_,x+w/2,G-.16)): b.box(u0,-.35,v0,u1,0,v1,'hh_putz')
        fenster(b,x,.02,z,w,h_,'alu' if nr==6 else 'holz'); b.box(x-w/2-.08,0,z-.07,x+w/2+.08,.1,z,'hh_weiss'); klima(b,x+(1.15 if nr==6 else -1.2),0,.75)
        if nr==7: b.tube([(-1.4,.07,0),(-1.4,.07,G)],.05,'hh_ac',8)
    return b.mesh(f'hh_feld{nr}',0)
def block(name,x0,x1,y0,y1,H,F,seiten,saat):
    """Quader mit Feldern auf den angegebenen Seiten: 'x' zeigt nach +x, 'y' zur Strasse (-y)"""
    r=random.Random(saat); b=MB(); b.box(x0,y0,-.2,x1,y1,H,'hh_innen') if 0 else None; g=int(H/G); H=g*G; i_=1.6; b.box(x0,y0+i_,-.2,x1-i_,y1,H,'hh_putz'); b.box(x0-.05,y0-.12,H,x1+.12,y1+.05,H+.18,'hh_weiss')
    for q in((x0,y0-.05,x1+.05,y0+.13),(x1-.13,y0,x1+.05,y1),(x0,y1-.15,x1,y1),(x0,y0,x0+.15,y1)): b.box(q[0],q[1],H+.18,q[2],q[3],H+1.1,'hh_putz2')
    for _ in range(int((x1-x0)*(y1-y0)/60)+2): # Dachaufbauten, Wassertanks, Schuesseln, Antennen
        x,y=r.uniform(x0+2.5,x1-2.5),r.uniform(y0+2.5,y1-2.5); k=r.random()
        if k<.3: b.box(x-1.8,y-1.5,H,x+1.8,y+1.5,H+2.7,'hh_putz2'); b.box(x-2,y-1.7,H+2.7,x+2,y+1.7,H+2.85,'hh_weiss')
        elif k<.6: b.lathe([(.62,.5),(.65,1.7),(.3,1.95),(0,2.)],'hh_ac',14,at=(x,y,H)); [b.box(x+u*.4-.04,y+v*.4-.04,H,x+u*.4+.04,y+v*.4+.04,H+.5,'hh_eisen') for u in(-1,1) for v in(-1,1)]
        else: O=b.M; b.M=Matrix.Translation((x,y0+.6 if k<.8 else y,H+1.5))@Matrix.Rotation(r.uniform(-.5,.5),4,'Z')@Matrix.Rotation(-.9,4,'X'); b.lathe([(0,0),(.3,.05),(.55,.17),(.6,.22)],'hh_ac',18); b.M=O; b.tube([(x,y0+.6 if k<.8 else y,H),(x,y0+.6 if k<.8 else y,H+1.5)],.03,'hh_eisen',6)
    stell(b,name,0)
    for s in seiten:
        L=(y1-y0) if s=='x' else (x1-x0); n=max(1,round(L/B)); k=L/n; M0=Matrix.Translation((x1,y1,0))@Matrix.Rotation(-math.pi/2,4,'Z') if s=='x' else Matrix.Translation((x1,y0,0))@Matrix.Rotation(math.pi,4,'Z'); spalte=[r.choice(((0,1,1,2,3,3,4,5,8,8,9),(2,3,3,5,9,5,3),(6,6,6,7),(0,1,4,8,4,1,8))) for _ in range(n)]
        for i in range(n):
            for e in range(g): o=bpy.data.objects.new(f'{name}_f',F[r.choice(spalte[i])]); bpy.context.scene.collection.objects.link(o); o.matrix_world=M0@Matrix.Translation(((i+.5)*k,0,e*G))@Matrix.Diagonal((k/B,1,1,1))
def bauen():
    mats(); F=[feld(i) for i in range(10)]
    for n in('haus_6431','haus_6426'):
        o=bpy.data.objects.get(n); o and bpy.data.objects.remove(o)
    for o in list(bpy.context.scene.objects): # lose Fenster und Geraete dieser Haeuser
        if o.name.split('.')[0] in('EK_FEN','AC','WASH_1','WASH_2','WASH_3','DISH','TANK') and not o.parent:
            x,y,z=o.matrix_world.translation
            if -43.5<x<-20.5 and 25.<y<51: bpy.data.objects.remove(o)
    block('hh_a',-43,-20.6,26.2,42,27,F,'xy',1); block('hh_b',-60,-34,46,60,36,F,'xy',2); block('hh_c',-93,-57,49,82,48,F,'xy',3); block('hh_d',-19,2,62,78,30,F,'xy',4); block('hh_e',10,30,86,102,39,F,'xy',5); block('hh_f',38,60,74,92,33,F,'xy',6)
if __name__=='__main__':
    leer(); licht(staerke=5.2,himmel=2.); bauen(); K=json.load(open(HG+'/kameras.json'))
    for n in sys.argv[1].split(','): v=K[n]; kamera(v['von'],v['nach'],v['brenn'],v['roll']); bild(f'{HG}/out/hh_{n}.png',*map(int,sys.argv[2:6]),.2)
