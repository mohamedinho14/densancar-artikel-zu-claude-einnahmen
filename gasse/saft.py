"""Saftladen an der Ecke zum Meer, wie man ihn in Alexandria kennt: Kacheltheke, Zuckerrohrpresse, Obststiegen, Obstnetze, Saftbehaelter, gestreifte Markise"""
import math,random
def farben(simple,h):
    for n,c,r in(('sf_stahl','#a9adaf',.35),('sf_dunkel','#2c2d2e',.5),('sf_mango','#d98a1c',.3),('sf_erdbeer','#a82534',.3),('sf_karkade','#4d101c',.3),('sf_limo','#aab04f',.3),('sf_rohr','#7d8547',.6),('sf_rohr2','#5e4036',.6),('sf_guave','#b7bd62',.55),('sf_granat','#8e2430',.5),('sf_banane','#d9b43a',.55),('sf_ananas','#a8752c',.7),('sf_blatt','#4c6b2c',.7),('sf_kgruen','#1f7a4a',.35),('sf_kweiss','#d8d5ca',.35),('sf_kgelb','#d2a63a',.35),('sf_mrot','#b3352c',.8),('sf_glas','#b9c6c4',.2),('sf_netz','#c24a2a',.6)): simple(n,h(c),r,noise=.2)
def kugel(b,x,y,z,r,m,sz=1.,n=8):
    b.lathe([(0,-r*sz),(r*.64,-r*.77*sz),(r*.98,-r*.2*sz),(r*.94,r*.34*sz),(r*.5,r*.87*sz),(0,r*.97*sz)],m,n,(x,y,z))
def banane(b,r,x,y,z):
    for i in range(9):
        a=i*.7+r.uniform(-.2,.2); d=.05+.012*(i%3); dz=-.05*(i//3); b.tube([(x+math.cos(a)*.02,y+math.sin(a)*.02,z+dz),(x+math.cos(a)*d*1.3,y+math.sin(a)*d*1.3,z-.07+dz),(x+math.cos(a)*d*1.5,y+math.sin(a)*d*1.5,z-.15+dz),(x+math.cos(a)*d*1.1,y+math.sin(a)*d*1.1,z-.2+dz)],.017,'sf_banane',5)
def netz(b,r,x,y,z,m,n=13):
    """Obst im Netz, unten dicker"""
    b.tube([(x,y,z+.3),(x,y,z)],.006,'sf_netz',4)
    for i in range(n): k=i/n; w=.03+.075*math.sin(min(1,k*1.25)*math.pi*.62); a=i*2.4; kugel(b,x+math.cos(a)*w,y+math.sin(a)*w,z-.03-k*.42,.046+r.uniform(-.004,.004),m,n=7)
def bude(b):
    r=random.Random(4)
    # Raum: Rueckwand, Seiten, Dach mit Blende
    b.box(-2.6,-1.6,0,2.6,-1.45,2.9,'plaster'); [b.box(x-.08,-1.6,0,x+.08,1.5,2.9,'plaster') for x in(-2.55,2.55)]; b.box(-2.9,-1.7,2.85,2.9,2.4,3.0,'dach_gruen'); b.box(-2.45,-1.45,0,2.45,1.1,.03,'sf_kweiss')
    for sx in(-1,1): # aussen gekachelt bis Brusthoehe
        x=sx*2.635
        for j in range(4):
            for i in range(10): y0=-1.6+i*.31; v=[(x,y0,.02+j*.3),(x,y0+.3,.02+j*.3),(x,y0+.3,.31+j*.3),(x,y0,.31+j*.3)]; b.quad(*(v if sx>0 else v[::-1]),'sf_kgelb' if j==3 else 'sf_kgruen' if (i+j)%2 else 'sf_kweiss')
        b.box(min(x,x-sx*.01),1.47,0,max(x,x-sx*.01),1.52,2.85,'sf_stahl')
    # Theke mit Kacheln im Schachmuster
    b.box(-2.5,1.1,0,2.5,1.6,1.03,'sf_kweiss'); b.box(-2.55,1.04,1.03,2.55,1.70,1.08,'sf_stahl'); b.box(-2.5,1.6,0,2.5,1.63,.09,'sf_dunkel')
    for j in range(5):
        for i in range(27): x0=-2.5+i*.1852; z0=.1+j*.185; b.quad((x0+.178,1.603,z0),(x0,1.603,z0),(x0,1.603,z0+.178),(x0+.178,1.603,z0+.178),'sf_kgelb' if j==4 else 'sf_kgruen' if (i+j)%2 else 'sf_kweiss')
    # Rueckwand: Kacheln, Regal mit Glaesern und Dosen, Preistafeln
    for j in range(6):
        for i in range(16): x0=-2.46+i*.308; z0=.95+j*.2; b.quad((x0+.3,-1.444,z0),(x0,-1.444,z0),(x0,-1.444,z0+.193),(x0+.3,-1.444,z0+.193),'sf_kweiss' if (j+i)%7 else 'sf_kgelb')
    b.box(-2.46,-1.44,0,1.2,-.98,.92,'sf_stahl')
    for z in(1.42,1.80):
        b.box(-2.4,-1.44,z,1.1,-1.2,z+.025,'wood_brown'); x=-2.3
        while x<1.0:
            m=r.choice(('sf_glas','sf_glas','sf_mango','sf_erdbeer','wr_blau','wr_gelb','wr_rot','sf_limo')); q=.036 if m=='sf_glas' else .045; hh=.13 if m=='sf_glas' else r.uniform(.14,.24); b.lathe([(0,0),(q*.8,0),(q,hh*.9),(q*.8,hh),(0,hh)],m,8,(x,-1.32,z+.025)); x+=q*2+.012
    for i,m in enumerate(('wr_rot','sf_kgelb','sf_kgruen')):
        x0=-2.3+i*1.12; b.box(x0,-1.44,2.2,x0+1.02,-1.41,2.72,m)
        for k in range(4): b.box(x0+.45,-1.41,2.62-k*.11,x0+.95-r.uniform(0,.2),-1.405,2.655-k*.11,'sf_kweiss'); b.box(x0+.06,-1.41,2.62-k*.11,x0+.2,-1.405,2.655-k*.11,'sf_kweiss')
    # Kuehlschrank mit Flaschen
    b.box(1.42,-1.42,0,2.3,-.72,2.0,'wr_rot'); b.box(1.5,-.72,.28,2.22,-.70,1.72,'sf_dunkel')
    for j in range(5):
        b.box(1.5,-.71,.34+j*.28,2.22,-.69,.35+j*.28,'sf_stahl')
        for i in range(8): b.lathe([(0,0),(.034,0),(.036,.13),(.014,.18),(.014,.21),(0,.21)],('wr_schwarz','sf_mango','wr_rot','sf_limo','sf_erdbeer')[(j+i//3)%5],7,(1.55+i*.088,-.69,.35+j*.28))
    b.box(1.5,-.70,1.76,2.22,-.69,1.94,'sf_kweiss')
    # Zuckerrohrpresse
    b.box(-2.38,.62,1.08,-1.72,1.22,1.30,'sf_stahl'); b.box(-2.32,.66,1.30,-1.78,1.16,1.92,'wr_gruen'); b.box(-2.36,.62,1.92,-1.74,1.20,1.97,'sf_stahl')
    for y,z in((1.19,1.48),(1.19,1.64),(1.24,1.56)): b.tube([(-2.24,y,z),(-1.86,y,z)],.062,'sf_stahl',12)
    b.lathe([(0,0),(.2,0),(.2,.03),(0,.03)],'sf_dunkel',16,(-2.05,.9,1.99)); b.box(-2.2,1.2,1.30,-1.9,1.42,1.33,'sf_stahl')
    for i in range(4): b.tube([(-2.16+i*.06,1.12,1.56+.02*(i%2)),(-2.12+i*.07,1.72,1.72+.05*i)],.016,'sf_rohr' if i%2 else 'sf_rohr2',6)
    # Zuckerrohr lehnt an der Seite
    for i in range(26): y=.35+.045*i+r.uniform(-.02,.02); b.tube([(-3.0+r.uniform(-.09,.05),y,.0),(-2.84,y+r.uniform(-.05,.05),1.25),(-2.70,y+r.uniform(-.12,.12),r.uniform(2.1,2.6))],.017,('sf_rohr','sf_rohr2','sf_rohr')[i%3],5)
    # Saftbehaelter, Mixer, Glaeser
    for i,m in enumerate(('sf_mango','sf_erdbeer','sf_karkade','sf_limo')):
        x=-1.35+i*.36; b.box(x-.13,1.20,1.08,x+.13,1.46,1.2,'sf_stahl'); b.lathe([(0,0),(.115,0),(.118,.36),(0,.36)],m,14,(x,1.33,1.2)); b.lathe([(.119,.0),(.121,.42),(.125,.43),(0,.47)],'sf_stahl',14,(x,1.33,1.18+.0)) if False else b.lathe([(0,.36),(.124,.36),(.124,.40),(.03,.43),(.03,.46),(0,.46)],'sf_dunkel',14,(x,1.33,1.2)); b.tube([(x,1.45,1.24),(x,1.51,1.24),(x,1.51,1.2)],.011,'sf_dunkel',5)
    for i in range(3): x=.25+i*.27; b.lathe([(0,0),(.08,0),(.07,.12),(0,.12)],'sf_dunkel',10,(x,1.27,1.08)); b.lathe([(0,.12),(.05,.12),(.075,.36),(0,.36)],('sf_guave','sf_mango','sf_erdbeer')[i],10,(x,1.27,1.08)); b.lathe([(0,.36),(.078,.36),(.07,.39),(0,.40)],'sf_dunkel',10,(x,1.27,1.08))
    for i in range(27): x=1.12+.085*(i%9); y=1.22+.09*(i//9); b.lathe([(0,0),(.026,0),(.036,.13),(0,.13)],('sf_glas','sf_mango','sf_erdbeer','sf_glas','sf_limo')[(i*7)%5],8,(x,y,1.08))
    # Obststiegen auf schraegem Gestell vor der Theke
    for x in(-1.6,-.2,.75,2.1): b.box(x-.03,1.72,0,x+.03,1.78,.84,'wood_brown'); b.box(x-.03,2.28,0,x+.03,2.34,.42,'wood_brown')
    ST=[(-1.62,'obst_o',.047,1.),(-.88,'sf_mango',.05,1.35),(-.14,'sf_guave',.043,1.1),(.60,'sf_granat',.054,.95),(1.34,'obst_r',.045,1.)]
    for x0,m,q,sz in ST:
        x1=x0+.70; v=lambda x,t,u:(x,1.74+t*.6,.84-t*.40+u)
        for a,e in(((x0,0),(x1,0)),((x0,1),(x1,1)),((x0,0),(x0,1)),((x1,0),(x1,1))): b.quad(v(*a,0),v(*e,0),v(*e,.13),v(*a,.13),'wood_brown'); b.quad(v(*a,.13),v(*e,.13),v(*e,0),v(*a,0),'wood_brown')
        b.quad(v(x0,1,.02),v(x1,1,.02),v(x1,0,.02),v(x0,0,.02),'wood_brown')
        nx=int(.66/(q*2)); ny=int(.68/(q*2))
        for j in range(ny):
            for i in range(nx):
                if r.random()<.05: continue
                t=(j+.5)/ny; kugel(b,x0+.02+(i+.5+.5*(j%2)*.6)*.66/nx,v(0,t,0)[1],v(0,t,0)[2]+.09+r.uniform(0,.03),q*r.uniform(.92,1.04),m if m!='obst_r' or r.random()<.7 else 'sf_guave',sz,7)
        for _ in range(9): t=r.uniform(.2,.8); kugel(b,r.uniform(x0+.15,x1-.15),v(0,t,0)[1],v(0,t,0)[2]+.17,q,m,sz,7)
        b.box(x0+.25,1.735,.99,x0+.47,1.745,1.13,'sf_kweiss'); b.tube([(x0+.36,1.74,.84),(x0+.36,1.74,1.0)],.006,'iron',4)
    # Haengendes Obst, unregelmaessig
    x=-2.35
    for i in range(12):
        a=i%5; z=2.62-r.uniform(0,.12); y=2.05+r.uniform(-.1,.12)
        if a in(0,3): netz(b,r,x,y,z,'obst_o' if a==0 else 'sf_guave',13)
        elif a==1: banane(b,r,x,y,z); b.tube([(x,y,2.86),(x,y,z)],.005,'sf_netz',4)
        elif a==2: kugel(b,x,y,z-.14,.075,'sf_ananas',1.45,9); [b.tube([(x,y,z-.04),(x+math.cos(k*1.05)*.05,y+math.sin(k*1.05)*.05,z+.06),(x+math.cos(k*1.05)*.10,y+math.sin(k*1.05)*.10,z+.09)],.010,'sf_blatt',4) for k in range(6)]; b.tube([(x,y,2.86),(x,y,z)],.005,'sf_netz',4)
        else: netz(b,r,x,y,z,'sf_granat',9)
        x+=.41+r.uniform(-.05,.05)
    # Markise: Streifen mit Bogenrand
    n=22
    for i in range(n):
        x0=-2.9+i*5.8/n; x1=x0+5.8/n; m='sf_mrot' if i%2 else 'sf_kweiss'; A=(x0,2.4,2.98); B=(x1,2.4,2.98); C_=(x1,3.15,2.62); D=(x0,3.15,2.62); b.quad(A,D,C_,B,m); b.quad(B,(C_[0],C_[1],C_[2]-.006),(D[0],D[1],D[2]-.006),A,m)
        k=5; o=[(x0+(x1-x0)*j/k,3.15,2.62) for j in range(k+1)]; u=[(x0+(x1-x0)*j/k,3.16,2.62-.10-.05*math.sin(math.pi*j/k)) for j in range(k+1)]
        for j in range(k): b.quad(o[j],o[j+1],u[j+1],u[j],m); b.quad(u[j],u[j+1],o[j+1],o[j],m)
    for x in(-2.85,2.85): b.tube([(x,2.4,2.5),(x,3.14,2.6)],.014,'iron',5)
    # Kisten, Muelleimer, Hocker
    for x,y,z,m in((2.72,.6,0,'wr_rot'),(2.72,.6,.27,'wr_rot'),(2.72,.15,0,'wr_blau'),(2.72,.15,.27,'wr_gelb')):
        b.box(x-.02,y-.2,z,x+.36,y+.2,z+.02,m); [b.box(x-.02+dx0,y-.2+dy0,z,x-.02+dx1,y-.2+dy1,z+.25,m) for dx0,dy0,dx1,dy1 in((0,0,.38,.02),(0,.38,.38,.40),(0,0,.02,.4),(.36,0,.38,.4))]
    b.lathe([(0,0),(.17,0),(.21,.6),(.22,.62),(.19,.62),(.17,.45),(0,.45)],'wr_blau',14,(-2.25,2.35,0))
    for x,y,m in((-.6,3.0,'wr_rot'),(.35,3.25,'wr_blau')): b.lathe([(0,.40),(.15,.40),(.16,.42),(.15,.445),(0,.445)],m,14,(x,y,0)); [b.tube([(x+math.cos(q)*.13,y+math.sin(q)*.13,.40),(x+math.cos(q)*.18,y+math.sin(q)*.18,0)],.016,m,5) for q in(.8,2.37,3.94,5.5)]
