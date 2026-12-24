"""Hohes braunes Wohnhaus am Ende der Strasse (hinter der Abu-Qir-Strasse), nach Foto 7"""
from basis import *
import random
R=random.Random(4)
def bauen():
    pbr('fe_wand','plastered_wall_04',6.,ton='#a37d68',schmutz=.55,streifen=.5,res='2k'); pbr('fe_hell','plastered_wall_04',6.,ton='#c3a28c',schmutz=.5,streifen=.5,res='2k'); farbe('fe_fenster','#20262b',.15,schmutz=.2); farbe('fe_laden','#5b4334',.6); farbe('fe_ac','#c9c8c2',.5)
    b=MB(); X=163; y0,y1=-13,27; H=62; b.box(X,y0,-1,X+18,y1,H,'fe_wand')
    n=10; w=(y1-y0)/n
    for i in range(n):
        ya=y0+i*w
        if i%3==1: b.box(X-.05,ya+.9,2,X+.02,ya+w-.9,H-2,'fe_fenster'); continue # tiefe Lichtschaechte
        for g in range(19):
            z=4.6+g*3.0; o=(g+i)%2
            if i%3==0: b.box(X-1.3,ya+.3,z-.15,X,ya+w-.2,z+.95,'fe_hell'); b.box(X-.04,ya+.7,z+.95,X+.02,ya+w-.6,z+2.3,'fe_fenster')
            else:
                b.box(X-.04,ya+.9,z+.8,X+.02,ya+w-1.,z+2.2,'fe_fenster' if R.random()<.5 else 'fe_laden'); b.box(X-.12,ya+.8,z+.7,X,ya+w-.9,z+.8,'fe_hell')
                if R.random()<.35: b.box(X-.4,ya+w-.85,z+.9,X,ya+w-.1,z+1.45,'fe_ac')
    b.box(X-.4,y0-.3,H,X+18.3,y1+.3,H+1,'fe_hell'); [b.box(X+4+k*5,y0+6+k*9,H,X+8+k*5,y0+10+k*9,H+4,'fe_wand') for k in range(3)]
    stell(b,'fe_turm',0)
