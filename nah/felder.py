"""Fassadenfelder (3,1 m breit, 3,0 m hoch) und Ladenfelder (4,2 m hoch) fuer die ganze Strasse. x entlang der Wand, +y nach aussen.
Jedes Feld ist ein Netz; Farbvarianten teilen die Form und tauschen nur die Putzfarben."""
from basis import *
import random
from hochhaus import fenster,klima,waesche,feld as hfeld,mats as hmats,B,G
R=random.Random(5); GF=4.2
PAL={'sand':('#c9b48e','#d6cfbd','#b8a280'),'grau':('#aaa494','#c4beb0','#98917f'),'ocker':('#c39a58','#dbc79c','#a9854b'),'rosa':('#b99280','#d3bfae','#a37d6b'),'weiss':('#cdc6b6','#ded9cd','#b9b1a0'),'braun':('#8f745a','#bca98f','#7d644c'),'gelb':('#cfb469','#e0d3a8','#b79c55')}
WAREN=('#b5382c','#d9a53a','#2d6a9e','#3f7d4a','#e4ded0','#7a4a8a','#d06a2c','#2a2d33','#c9c2ae','#8fb6c9')
def mats():
    hmats()
    for n,(a,b,c) in PAL.items():
        for k,q,m in(('putz',a,3.4),('weiss',b,3.),('putz2',c,3.4)): pbr(f'we_{n}_{k}','plastered_wall_04',m,ton=q,schmutz=.68,streifen=.38,res='2k')
        pbr(f'we_{n}_eg','plastered_wall_04',3.,ton=c,schmutz=.75,streifen=.45,fuss=.6,res='2k')
    pbr('we_marmor','marble_01',1.2,schmutz=.45,streifen=.2,fuss=.45,res='2k',nor=.3); pbr('we_beton','concrete_wall_008',2.2,ton='#a49d90',schmutz=.75,streifen=.5,fuss=.5,res='2k'); pbr('we_rollo','painted_metal_shutter',2.,ton='#8f959a',hell=.95,schmutz=.7,streifen=.6,fuss=.6,nor=.4,res='2k',Metallic=.25); pbr('we_boden','dirty_tiles',1.6,schmutz=.5,res='2k')
    farbe('we_eisen','#2b2a29',.5,.6,schmutz=.6); farbe('we_rahmen','#a9aba9',.4,.7,schmutz=.45); farbe('we_dunkel','#23211f',.5,schmutz=.5); farbe('we_blende','#8d8a83',.45,schmutz=.5); farbe('we_innen','#8c8676',.8,schmutz=.3); farbe('we_holz','#5a3c28',.5,schmutz=.5); farbe('we_gruen','#2f5a45',.55,schmutz=.5); farbe('we_messing','#8a6a35',.35,.8,schmutz=.5); glas('we_glas',.28)
    for i,c in enumerate(WAREN): farbe(f'we_v{i}',c,.55,schmutz=.12)
    s=N('we_licht'); s.p(Base_Color=h('#fff4dc'),Emission_Color=h('#ffe9c4'),Emission_Strength=5.)
    for i,(p,q) in enumerate((('#a5402f','#d8cfb8'),('#2f5d86','#d9d4c4'),('#3d6b4a','#cfc7ae'))): # Markisenstoff mit Streifen
        s=N(f'we_stoff{i}'); x=s.n('ShaderNodeSeparateXYZ',{'Vector':s.n('ShaderNodeTexCoord').outputs['Object']}).outputs[0]; w=s.ma('GREATER_THAN',s.ma('FRACT',s.ma('MULTIPLY',x,2.6)),.5); c=s.mix(w,h(p),h(q)); c=s.mix(.6,c,s.ramp(s.noise(2.,8,.7),(.3,.4),(.65,1.)),'MULTIPLY'); s.p(Base_Color=c,Roughness=.85)
def wand(b,a,x,z,w,h_,m,H=G,oben=.16):
    for u0,v0,u1,v1 in((-a,0,x-w/2,H-oben),(x+w/2,0,a,H-oben),(x-w/2,0,x+w/2,z),(x-w/2,z+h_,x+w/2,H-oben)):
        if u1-u0>.01 and v1-v0>.01: b.box(u0,-.35,v0,u1,0,v1,m)
def baluster(b,x0,x1,y,z,hh=.95,ab=.2,m='hh_weiss'):
    b.box(x0,y-.09,z,x1,y+.09,z+.08,m); b.box(x0,y-.1,z+hh-.09,x1,y+.1,z+hh,m); n=max(1,int((x1-x0)/ab))
    for i in range(n): b.lathe([(.05,0),(.05,.05),(.03,.09),(.062,.26),(.055,.34),(.028,.56),(.045,.66),(.05,.78)],m,8,at=(x0+(i+.5)*(x1-x0)/n,y,z+.08))
def laeden(b,x,z,w,h_,y,auf,m):
    for s in(-1,1):
        O=b.M; b.M=O@Matrix.Translation((x+s*w/2,y,0))@Matrix.Rotation(s*(R.uniform(2.6,3.) if auf else 0),4,'Z')@Matrix.Scale(-s,4,(1,0,0)); q=w/2-.01
        for u0,v0,u1,v1 in((0,0,.06,h_),(q-.06,0,q,h_),(0,0,q,.07),(0,h_-.07,q,h_),(0,h_*.5-.04,q,h_*.5+.04)): b.box(u0,-.02,z+v0,u1,.02,z+v1,m)
        for k in range(int((h_-.14)/.06)): b.cbox(q/2,0,z+.1+k*.06,q-.12,.01,.05,m,rx=.6)
        b.M=O
def bogen(b,x,z0,w,h_,y0,y1,m,H=G,a=B/2,n=14):
    """Wand mit Rundbogenoeffnung"""
    r=w/2; zk=z0+h_-r; b.box(-a,y0,0,x-r,y1,H-.16,m); b.box(x+r,y0,0,a,y1,H-.16,m); z0>.02 and b.box(x-r,y0,0,x+r,y1,z0,m)
    P=[(x+r*math.cos(t),zk+r*math.sin(t)) for t in(math.pi*i/n for i in range(n+1))]
    for (xa,za),(xb,zb) in zip(P,P[1:]): b.add([(xa,y0,za),(xb,y0,zb),(xb,y0,H-.16),(xa,y0,H-.16),(xa,y1,za),(xb,y1,zb),(xb,y1,H-.16),(xa,y1,H-.16)],[(0,1,2,3),(7,6,5,4),(0,4,5,1)],m)
    Q=[(x+(r+.13)*math.cos(t),zk+(r+.13)*math.sin(t)) for t in(math.pi*i/n for i in range(n+1))] # Zierbogen
    for i in range(n): (xa,za),(xb,zb),(xc,zc),(xd,zd)=P[i],P[i+1],Q[i+1],Q[i]; b.add([(xa,y1+.05,za),(xb,y1+.05,zb),(xc,y1+.05,zc),(xd,y1+.05,zd),(xa,y1,za),(xb,y1,zb),(xc,y1,zc),(xd,y1,zd)],[(0,3,2,1),(3,7,6,2),(0,1,5,4)],'hh_weiss')
    b.cbox(x,y1+.05,zk+r+.07,.2,.12,.3,'hh_weiss')
def feld(nr):
    if nr<10: return hfeld(nr)
    b=MB(); a=B/2; b.box(-a,-.3,G-.16,a,.04,G,'hh_weiss')
    if nr==10: # Loggia mit Rundbogen und Balustrade (alte Villen)
        bogen(b,0,0,2.3,2.62,-.35,0,'hh_putz'); b.box(-a,-1.6,-.02,a,-.35,.06,'hh_weiss'); b.box(-a,-1.75,0,a,-1.6,G-.16,'hh_innen'); b.box(-a,-1.6,G-.2,a,-.3,G-.16,'hh_weiss'); baluster(b,-1.15,1.15,-.12,.0)
        [b.box(*((s*a-.06),-1.6,0,(s*a+.06),-.3,G-.16),'hh_putz') for s in(-1,1)]; O=b.M; b.M=O@Matrix.Translation((0,-1.6,0)); fenster(b,0,.2,.08,1.3,2.3,'holz'); b.M=O
        for s in(-1,1): b.box(s*1.38-.13,0,0,s*1.38+.13,.07,1.55,'hh_weiss'); b.box(s*1.38-.17,0,1.45,s*1.38+.17,.11,1.6,'hh_weiss')
    elif nr in(11,12): # franzoesisches Fenster mit Laeden, kleiner Eisenbalkon
        wand(b,a,0,.1,1.15,2.45,'hh_putz'); fenster(b,0,.02,.1,1.15,2.45,'alu'); laeden(b,0,.1,1.15,2.45,.03,nr==11,'we_gruen' if nr==11 else 'we_holz'); b.box(-.72,0,2.6,.72,.13,2.7,'hh_weiss')
        b.box(-1.05,0,-.1,1.05,.62,.04,'hh_weiss'); [b.box(s*.8-.07,0,-.38,s*.8+.07,.4,-.1,'hh_weiss') for s in(-1,1)]; [b.box(-1.+i*.105,.57,.04,-.985+i*.105,.585,.95,'we_eisen') for i in range(20)]; b.box(-1.03,.555,.94,1.03,.6,.98,'we_eisen'); [b.box(s*1.02-.01,0,.94,s*1.02+.01,.6,.98,'we_eisen') for s in(-1,1)]; [b.box(s*1.02-.008,.1+k*.11,.04,s*1.02+.008,.115+k*.11,.95,'we_eisen') for s in(-1,1) for k in range(4)]
    elif nr==13: # Erker mit drei Fenstern
        b.box(-a,-.35,0,a,0,G-.16,'hh_putz'); P=[(-1.35,0),(-.8,.75),(.8,.75),(1.35,0)]
        for z0,z1,m in((-.05,.95,'hh_weiss'),(2.3,G-.05,'hh_weiss')): b.add([(x,y,z0) for x,y in P]+[(x,y,z1) for x,y in P],[(1,0,4,5),(2,1,5,6),(3,2,6,7),(4,7,6,5),(0,1,2,3)],m)
        b.add([(x*.97,y*.96,.95) for x,y in P]+[(x*.97,y*.96,2.3) for x,y in P],[(1,0,4,5),(2,1,5,6),(3,2,6,7)],'hh_glas'); b.box(-1.2,-.02,.95,1.2,.02,2.3,'hh_dunkel'); b.box(-1.,.3,.97,-.35,.33,2.28,'hh_vorhang'); [b.tube([(x*.98,y*.98,.95),(x*.98,y*.98,2.3)],.035,'hh_alu',6) for x,y in(*P,(0,.75),(-.4,.75),(.4,.75))]
    elif nr in(14,15): # runder Balkon
        t=1.25; b.box(-a,-t-.2,0,a,-t,G-.16,'hh_innen'); b.box(-a,-t,-.02,a,.04,.10,'hh_weiss'); [b.box(*((s*(a-.06)-.06),-t,.1,(s*(a-.06)+.06),.02,G-.16),'hh_putz') for s in(-1,1)]; b.box(-a,-t,G-.2,a,0,G-.16,'hh_innen'); n=16; r=.95; P=[(-1.5*math.cos(math.pi*i/n),r*math.sin(math.pi*i/n)) for i in range(n+1)]
        b.add([(x,y,-.06) for x,y in P]+[(x,y,.1) for x,y in P],[tuple(range(n,-1,-1))[::-1][::-1],tuple(range(2*n+1,n,-1)),*[(i+1,i,n+1+i,n+2+i) for i in range(n)]],'hh_weiss')
        for i in range(n): (x0,y0),(x1,y1)=P[i],P[i+1]; f=.93; b.add([(x0,y0,.1),(x1,y1,.1),(x1,y1,.98),(x0,y0,.98),(x0*f,y0*f,.1),(x1*f,y1*f,.1),(x1*f,y1*f,.98),(x0*f,y0*f,.98)],[(1,0,3,2),(4,5,6,7),(3,7,6,2)],'hh_weiss')
        O=b.M; b.M=O@Matrix.Translation((0,-t,0)); fenster(b,-.5,.2,.12,1.3,2.1,'alu'); fenster(b,.95,.2,1.0,.8,1.2,'alu'); b.M=O
        if nr==15: waesche(b,.95,1.15)
    elif nr==16: b.box(-a,-.35,0,a,0,G-.16,'hh_putz'); b.tube([(.9,.07,0),(.9,.07,G)],.05,'hh_ac',8) # Brandwand
    elif nr==17: # zwei schmale Fenster
        wand(b,a,-.7,1.,.75,1.3,'hh_putz'); b.box(.0,-.36,.9,1.5,-.355,2.4,'hh_dunkel'); fenster(b,-.7,.02,1.,.75,1.3,'alu'); b.box(-1.15,0,.92,-.25,.1,1.,'hh_weiss'); fenster(b,.75,.33,1.,.75,1.3,'alu'); b.box(.3,0,.92,1.2,.1,1.,'hh_weiss')
    return b.mesh(f'we_feld{nr}',0)
def waren(b,x0,x1,y,z,h_,dichte=.9):
    x=x0
    while x<x1-.06:
        w=R.uniform(.07,.24); w=min(w,x1-x); k=R.uniform(.35,1.)*h_
        if R.random()<dichte: b.box(x,y,z,x+w-.012,y+R.uniform(.12,.28),z+k,f'we_v{R.randrange(len(WAREN))}')
        x+=w
def laden(nr):
    """Erdgeschossfelder, Hoehe GF"""
    b=MB(); a=B/2; ME='we_marmor' if nr%2==0 else 'we_beton'
    b.box(-a,-.4,3.86,a,.10,GF,'hh_weiss')
    for s in(-1,1): b.box(s*(a-.1)-.1,-.4,0,s*(a-.1)+.1,.03,3.86,ME); b.box(s*(a-.1)-.11,-.4,0,s*(a-.1)+.11,.045,.22,'we_beton')
    if nr in(0,1,2,3,8): # Laden mit Glasfront und Einrichtung
        b.box(-a+.2,-.3,2.72,a-.2,.02,3.86,'we_blende'); T=3.4; x0,x1=-a+.2,a-.2; b.box(x0,-T-.1,0,x1,-T,2.9,'we_innen'); b.box(x0-.1,-T,0,x0,-.3,2.9,'we_innen'); b.box(x1,-T,0,x1+.1,-.3,2.9,'we_innen'); b.quad((x0,-T,.1),(x1,-T,.1),(x1,0.02,.1),(x0,.02,.1),'we_boden'); b.box(x0,-T,2.72,x1,-.3,2.8,'hh_weiss'); b.box(x0,-.4,0,x1,.03,.1,'we_beton')
        for y in(-.95,-2.1): b.box(-.9,y-.09,2.67,.9,y+.09,2.715,'we_licht')
        for z in(.35,.8,1.25,1.7,2.1): b.box(x0,-T,z-.03,x1,-T+.36,z,'we_innen'); waren(b,x0+.05,x1-.05,-T+.04,z,.34); [(b.box(s*(x1-.18)-.18,-T+.5,z-.03,s*(x1-.18)+.18,-1.,z,'we_innen'),[b.box(s*(x1-.16)-.14,-T+.55+k*.22,z,s*(x1-.16)+.14,-T+.72+k*.22,z+R.uniform(.14,.34),f'we_v{R.randrange(len(WAREN))}') for k in range(9)]) for s in(-1,1)]
        b.box(-.65,-2.1,.1,.75,-1.6,1.05,'we_holz'); b.box(-.7,-2.15,1.05,.8,-1.55,1.1,'we_marmor'); b.box(.2,-1.95,1.1,.5,-1.75,1.38,'we_dunkel')
        m='we_rahmen' if nr!=2 else 'we_messing'; xs=[x0,x0+.95,x1-.02] if nr in(0,2) else [x0,-.45,.5,x1-.02]
        for i,x in enumerate(xs): b.box(x-.03 if i else x,-.29,.1,x+.03,-.22,2.72,m)
        for z in(.1,2.2,2.66): b.box(x0,-.29,z,x1,-.22,z+.06,m)
        k=0 if nr in(0,2) else 1 # Tuerfeld offen
        for i,(u,v) in enumerate(zip(xs,xs[1:])):
            if i==k: b.quad((u,-.25,2.22),(v,-.25,2.22),(v,-.25,2.7),(u,-.25,2.7),'we_glas'); O=b.M; b.M=O@Matrix.Translation((u,-.25,0))@Matrix.Rotation(-1.2,4,'Z'); b.quad((0,0,.12),(v-u,0,.12),(v-u,0,2.18),(0,0,2.18),'we_glas'); [b.box(*q,m) for q in((0,-.02,.12,.05,.02,2.18),(v-u-.05,-.02,.12,v-u,.02,2.18),(0,-.02,.12,v-u,.02,.22),(0,-.02,2.1,v-u,.02,2.18))]; b.M=O
            else: b.quad((u,-.25,.12),(v,-.25,.12),(v,-.25,2.7),(u,-.25,2.7),'we_glas'); waren(b,u+.1,v-.1,-.75,.1,.6,.7)
        if nr==3: # Kisten und Staender vor der Tuer
            for i in range(3): b.box(.55+i*.02,.08+i*.0,.0+i*.28,1.2,.5,.26+i*.28,f'we_v{(i*3)%10}')
            b.tube([(-1.1,.3,0),(-1.1,.3,1.5)],.02,'we_rahmen',6); [b.box(-1.3,.2,.3+i*.3,-.9,.42,.48+i*.3,f'we_v{(i*2+1)%10}') for i in range(4)]
        if nr==8: # Markise
            b.add([(-a,.05,2.9),(a,.05,2.9),(a,1.35,2.35),(-a,1.35,2.35),(a,1.35,2.12),(-a,1.35,2.12)],[(0,1,2,3),(3,2,4,5)],'we_stoff0'); [b.tube([(s*(a-.05),.05,2.3),(s*(a-.05),1.33,2.36)],.014,'we_eisen',6) for s in(-1,1)]; b.tube([(-a,1.35,2.36),(a,1.35,2.36)],.018,'we_eisen',6)
        else: [b.tube([(s*.9,.05,3.92),(s*.9,.45,4.02),(s*.9,.62,3.9)],.014,'we_eisen',6) for s in(-1,1)]; [b.cbox(s*.9,.66,3.85,.24,.12,.14,'we_rahmen',rx=.6) for s in(-1,1)]
    elif nr in(4,5): # Rollladen, zu
        from rechts import rollo
        b.box(-a+.2,-.3,2.78,a-.2,.02,3.86,'we_blende'); b.box(-a+.2,-.4,0,a-.2,.03,.05,'we_beton'); rollo(b,-a+.24,a-.24,.05,2.78,-.14,'we_rollo',nr)
    elif nr==6: # Hauseingang: Stufen, Eisentuer mit Glas, Marmor
        b.box(-a+.2,-.35,2.75,a-.2,.02,3.86,'we_marmor'); [b.box(s*1.02-.33,-.35,0,s*1.02+.33,.0,2.75,'we_marmor') for s in(-1,1)]; b.box(-.9,-.6,0,.9,.32,.15,'we_marmor'); b.box(-.8,-.8,.15,.8,.05,.3,'we_marmor'); b.box(-.7,-1.2,.3,.7,-1.15,2.75,'hh_dunkel'); b.quad((-.69,-.3,.3),(.69,-.3,.3),(.69,-.3,2.7),(-.69,-.3,2.7),'we_glas')
        for x in(-.69,-.03,.63): b.box(x,-.3,.3,x+.06,-.24,2.75,'we_eisen')
        for i in range(10): x=-.62+i*.135; b.tube([(x,-.25,.35),(x,-.25,2.1),(x+.05,-.25,2.25),(x,-.25,2.4),(x,-.25,2.7)],.008,'we_eisen',5)
        for z in(.5,1.2,2.1): b.box(-.69,-.28,z,.69,-.235,z+.04,'we_eisen')
        b.box(-.4,.0,3.05,.4,.05,3.35,'we_messing')
    elif nr==7: # Garagentor
        b.box(-a+.2,-.35,2.95,a-.2,.0,3.86,'we_beton'); b.box(-a+.2,-.25,0,a-.2,-.2,2.95,'we_dunkel'); [b.box(-a+.22+i*.265,-.2,.03,-a+.24+i*.265,-.17,2.93,'we_eisen') for i in range(11)]; [b.box(-a+.2,-.2,z,a-.2,-.165,z+.06,'we_eisen') for z in(.05,1.4,2.85)]; b.box(-.02,-.2,0,.02,-.15,2.95,'we_eisen')
    elif nr==9: # Wand mit vergittertem Fenster
        O=b.M; wand(b,a-.2,0,1.3,1.4,1.3,'hh_putz',H=4.02); fenster(b,0,.02,1.3,1.4,1.3,'alu'); [b.box(-.68+i*.125,.02,1.3,-.668+i*.125,.034,2.6,'we_eisen') for i in range(12)]; [b.box(-.7,.02,z,.7,.036,z+.02,'we_eisen') for z in(1.32,1.95,2.56)]; b.box(-.85,0,1.2,.85,.12,1.3,'hh_weiss'); klima(b,-.5,0,2.95)
    return b.mesh(f'we_laden{nr}',0)
def mauer(nr):
    """Gartenmauer 3,1 m: verputzt, Kappe, darueber Eisengitter; 2 = Tor"""
    b=MB(); a=B/2
    if nr<2:
        b.box(-a,-.11,-.1,a,.11,1.15 if nr==0 else 2.2,'hh_putz2'); z=1.15 if nr==0 else 2.2; b.box(-a,-.15,z,a,.15,z+.09,'hh_weiss'); b.box(-a-.0,-.17,-.1,-a+.42,.17,2.35 if nr==0 else 2.5,'hh_putz2'); b.box(-a-.03,-.2,2.35 if nr==0 else 2.5,-a+.45,.2,2.45 if nr==0 else 2.6,'hh_weiss')
        if nr==0: [b.box(-a+.5+i*.125,-.009,z+.09,-a+.518+i*.125,.009,2.2+.05*(i%2),'we_eisen') for i in range(21)]; [b.box(-a+.4,-.014,q,a,.014,q+.035,'we_eisen') for q in(1.35,2.05)]
    else:
        [b.box(s*(a-.21)-.21,-.21,-.1,s*(a-.21)+.21,.21,2.6,'hh_putz2') for s in(-1,1)]; [b.box(s*(a-.21)-.25,-.25,2.6,s*(a-.21)+.25,.25,2.72,'hh_weiss') for s in(-1,1)]; [b.box(-1.1+i*.11,-.01,.08,-1.082+i*.11,.01,2.1+.25*math.sin(math.pi*i/20),'we_eisen') for i in range(21)]; [b.box(-1.12,-.016,q,1.12,.016,q+.04,'we_eisen') for q in(.1,.9,1.95)]; b.box(-1.12,-.004,.1,1.12,.004,.9,'we_eisen')
    return b.mesh(f'we_mauer{nr}',0)
def farben(me,pal):
    """gleiche Form, andere Putzfarben"""
    q=me.copy(); q.name=f'{me.name}_{pal}'
    for i,m in enumerate(q.materials):
        for a,k in(('hh_putz','putz'),('hh_putz2','putz2'),('hh_weiss','weiss')):
            if m.name==a: q.materials[i]=bpy.data.materials[f'we_{pal}_{k}']
    return q
if __name__=='__main__': # Musterwand
    leer(); licht(staerke=5.2,himmel=2.); mats(); K=list(PAL)
    for i in range(10): o=bpy.data.objects.new('l',farben(laden(i),K[i%7])); bpy.context.scene.collection.objects.link(o); o.location=(i*B,0,0)
    for i in range(18):
        me=feld(i)
        for g in range(1,3):
            if (i//10)==g-1 or True: o=bpy.data.objects.new('f',farben(me,K[(i+g)%7])); bpy.context.scene.collection.objects.link(o); o.location=((i%10)*B,0,GF+G*(i//10)+(0)); break
    for i in range(3): o=bpy.data.objects.new('m',farben(mauer(i),'weiss')); bpy.context.scene.collection.objects.link(o); o.location=((i+8.2)*B,1.6 if i else 1.6,0)
    b=MB(); b.box(-30,-6,-.3,60,14,0,'we_beton'); stell(b,'b'); a=sys.argv
    for n,v,z,f in(('l',(5,8.5,2.),(6.2,0,3.4),20),('r',(20.5,8.5,2.),(21.5,0,3.4),20)):
        if n in a[1]: kamera(v,z,f); bild(f'{HG}/out/fe_{n}.png',*map(int,a[2:6]),.2)
