"""Seitenwand an der Seitenstrasse (Ebene x=0, y -1 bis -16) mit Balkonkaesten, Fenstern und gruener Reklametafel, nach Foto 10"""
from basis import *
import random, rechts
R=random.Random(9)
def bauen():
    pbr('se_beton','concrete_wall_008',2.4,ton='#a8967c',schmutz=.75,streifen=.7); pbr('se_braun','plastered_wall_04',2.4,ton='#8a5a3a',schmutz=.6,streifen=.5); pbr('se_wand','plastered_wall_04',2.8,ton='#a39682',schmutz=.7,streifen=.7); farbe('se_gruen','#7db52c',.4,schmutz=.45); farbe('se_schrift','#ece9e0',.45,schmutz=.3); farbe('se_blech','#c4cac9',.4,.3,schmutz=.6)
    b=MB(); D=Matrix.Translation((.03,0,0))@Matrix.Rotation(-math.pi/2,4,'Z'); b.M=D # lokal: x laeuft in die Seitenstrasse, y nach aussen
    for g,z in enumerate((4.9,8.1,11.2,14.3)):
        L=[(x,z+.55,1.2,1.75) for x in(2.2,5.4,8.6,11.8)]; rechts.wand(b,.9,16,z,z+3.12,L,'se_wand',-.05); b.box(.9,0,z-.12,16,.12,z+.05,'se_braun')
        for i,l in enumerate(L):
            O=b.M; rechts.fenster(b,l[0],l[1],l[2],l[3],R.random()<.6); b.M=O; k=(i+g)%2; d=1.15 if k else .75; w=2.3 if k else 1.9; x=l[0]; b.box(x-w/2,0,z-.12,x+w/2,d,z+.02,'se_braun'); b.box(x-w/2,d-.12,z+.02,x+w/2,d,z+.98,'se_beton'); [b.box(min(a,c),0,z+.02,max(a,c),d-.12,z+.98,'se_beton') for a,c in((x-w/2,x-w/2+.12),(x+w/2-.12,x+w/2))]; b.box(x-w/2-.05,d-.02,z+.86,x+w/2+.05,d+.06,z+1.05,'se_beton')
    rechts.wand(b,4.4,16,0,4.8,[(6.2,.0,1.6,2.5),(9.6,1.,1.5,1.5),(12.6,1.,1.5,1.5)],'se_wand',-.05); [rechts.fenster(b,x,z,w,q,1) for x,z,w,q in((6.2,.02,1.6,2.45),(9.6,1.,1.5,1.5),(12.6,1.,1.5,1.5))]
    b.box(1.2,1.2,7.35,3.9,1.3,8.75,'se_gruen'); b.box(1.15,1.16,7.3,3.95,1.2,8.8,'se_blech'); b.box(.95,.1,5.2,1.0,1.1,7.0,'se_blech'); b.box(1.5,.75,5.15,2.7,1.18,5.75,'se_gruen')
    for k in range(9): z=5.+k*.9; b.tube([(1+.6*i,.10+.1*R.random(),z-.18*abs(math.sin(i*.9+k))) for i in range(9)],.008,'re_kabel',5)
    stell(b,'se_haus',.004)
    try:
        import schuhladen; schuhladen.wort('للسياحة','se_text',bpy.data.materials['se_schrift'],.55,(0,0,0),.03,'changa',.003)
        bpy.context.view_layer.update()
        for o in [o for o in bpy.data.objects if o.name.startswith('se_text')]: o.matrix_world=D@Matrix.Translation((2.55,1.3,8.05))@o.matrix_world
    except Exception as e: print('Text',e)
if __name__=='__main__':
    leer(); licht(himmel=2.); rechts.mats(); bauen(); kamera((14,6,2),(0,-4,6),24); bild(HG+'/out/se.png',560,560,10,2)
