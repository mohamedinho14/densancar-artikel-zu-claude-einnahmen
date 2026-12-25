"""Begehbarer Bekleidungsladen hinter der Eckfront (x 0..-5.05, y 0..-4.2), alles frei erfunden: Regale, Tresen, Kabine, Tisch,
Rollladen aus einzelnen Lamellen, Gittertuer mit Drehpunkt. Laeuft nach schuhladen.bauen().
Beweglich: Lamellen in_lam_<i> (oeffnen), Tuer in_tuer (Drehung um z), Lampen in_licht_*, Leuchtstoff in_leuchte (Staerke)."""
import sys,os,math,random
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from basis import *
import schuhladen as sl
R=random.Random(5); BO,DE,TI,WR=.15,2.62,-4.2,-5.05   # Boden, Decke, Tiefe, rechte Wand
LAM,ANZ=.076,31                                       # Lamellenhoehe und Anzahl
def materialien():
    pbr('in_holz','oak_veneer_01',1.4,hell=.95,schmutz=.12,res='2k',nor=.4,rauh=.1); pbr('in_latten','oak_veneer_01',1.8,hell=.72,schmutz=.15,res='2k',nor=.4,rauh=.15,dreh=math.pi/2)
    pbr('in_boden','marble_tiles',1.2,hell=1.05,schmutz=.22,res='2k'); farbe('in_wand','#e6e1d6',.7,0,.08); farbe('in_decke','#eeece6',.8,0,.05)
    farbe('in_schwarz','#17181a',.42,.6,.12); farbe('in_weiss','#eceae4',.25,0,.06); farbe('in_lamelle','#8f969b',.42,.55,.45); farbe('in_lam_rand','#4a4f53',.5,.6,.5)
    farbe('in_bildschirm','#0a0c10',.08,0,.03); farbe('in_vorhang','#6d2f36',.9,0,.12); farbe('in_tuete','#d8c39a',.75,0,.1)
    s=N('in_spiegel'); s.p(Base_Color=(.92,.94,.94,1),Metallic=1.,Roughness=.015)
    s=N('in_leuchte'); s.p(Base_Color=(1,1,1,1),Emission_Color=(1.,.93,.83,1),Emission_Strength=9.); s=N('in_schein'); s.p(Base_Color=(1,1,1,1),Emission_Color=(1.,.80,.55,1),Emission_Strength=6.)
    s=N('in_kasse'); s.p(Base_Color=(.02,.05,.08,1),Roughness=.1,Emission_Color=(.35,.65,.9,1),Emission_Strength=1.1)
def rundkasten(b,cx,cy,cz,w,d,hh,mat,r=.012):
    """Kasten mit rundem Bug vorn (gefalteter Stoff)"""
    n=6; p=[(cy-d/2,cz),(cy+d/2-hh/2,cz)]+[(cy+d/2-hh/2+hh/2*math.sin(math.pi*i/n),cz+hh/2-hh/2*math.cos(math.pi*i/n)) for i in range(1,n)]+[(cy+d/2-hh/2,cz+hh),(cy-d/2,cz+hh)]; b.prism(p,cx-w/2,cx+w/2,mat,True)
def gefaltet(v):
    b=MB(); w,d=.25+.02*v,.31; z=0
    for i in range(3): q=.0085+.0015*((i+v)%2); rundkasten(b,.004*((i*7+v)%3-1),.003*((i*5+v)%3-1),z,w-.004*i,d-.006*((i+v)%3),q,'sl_stoff'); z+=q+.0004
    me=b.mesh(f'in_faltung{v}',.0015); return me,z
def stapel(FA,x,y,z,n,dreh,farben):
    c=R.choice(farben)
    for i in range(n):
        me,hh=R.choice(FA)
        if R.random()<.35: c=R.choice(farben)
        sl.ding('in_stapel',me,(x+R.uniform(-.006,.006),y+R.uniform(-.006,.006),z),(0,0,dreh+R.uniform(-.03,.03)),1,h(c)); z+=hh+.001
    return z
HELL=['#e9e4d8','#cfd6db','#1c1d22','#2d3a56','#7b2f35','#b98a4a','#56644a','#8fa6b8','#d7b3a6','#3a3634']
JEANS=['#2b3a55','#3d5273','#5b7497','#1b2230','#8a9bb0']
def ware():
    FA=[gefaltet(v) for v in range(3)]; k=[]
    for vv in range(5): # Kleidung am Buegel: Schulterlinie, Falten, unterschiedliche Laenge
        b=MB(); n=30; v=[]; L=(.62,.70,.98,.66,.86)[vv]; M=11
        for ii in range(M):
            q=ii/(M-1); s=min(1,(q*L)/.055); w=(.035+.185*s**.7)*(1+(.35 if vv in(2,4) else .06)*q); f=.010+.020*q
            for j in range(n): a=math.tau*j/n; ca,sa=math.cos(a),math.sin(a); v.append((w*math.copysign(abs(ca)**.8,ca),(.022+.016*q)*sa+f*math.sin(ca*9+vv*1.7)*(.4+.6*q),-.02-q*L-.018*(1-s)+.010*q*math.sin(ca*6+vv)))
        b.add(v,[(p*n+j,p*n+(j+1)%n,(p+1)*n+(j+1)%n,(p+1)*n+j) for p in range(M-1) for j in range(n)],'sl_stoff',True)
        if vv in(0,1,3): # Aermel
            for s in(-1,1): b.tube([(s*.17,0,-.05),(s*.225,.004,-.16),(s*.245,.01,-.32),(s*.24,.012,-.30-.22*(vv!=0))],[.055,.058,.050,.044],'sl_stoff',10)
        b.tube([(-.19,0,-.045),(-.05,0,-.012),(0,0,-.005),(.05,0,-.012),(.19,0,-.045)],.006,'in_schwarz',6); b.tube([(0,0,-.005),(0,0,.03),(.012,0,.045),(.022,0,.034)],.0022,'sl_chrom',5); k.append(b.mesh(f'in_kleid{vv}',0))
    return FA,k
def stange(k,a,e,z,farben,quer,dicht=(.035,.06),art=None):
    """Kleider dicht an einer Stange von a nach e (Punkte x,y)"""
    l=math.dist(a,e); t=.04; c=R.choice(farben); me=R.choice(art or k)
    while t<l-.03:
        if R.random()<.3: c=R.choice(farben); me=R.choice(art or k)
        u=t/l; sl.ding('in_kleid',me,(a[0]+(e[0]-a[0])*u,a[1]+(e[1]-a[1])*u,z),(R.uniform(-.02,.02),0,quer+R.uniform(-.12,.12)),1,h(c)); t+=R.uniform(*dicht)
def raum():
    # Altes Innenleben und die feste Tuer (Glas und Gitter) entfernen
    for o in [o for o in bpy.data.objects if o.name.split('.')[0] in('sl_bekl_raum','sl_kleid','sl_licht_bekl','sl_licht_bekl_vorn')]: bpy.data.objects.remove(o)
    g=bpy.data.objects['sl_bekl_glas']; import bmesh; bm=bmesh.new(); bm.from_mesh(g.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if abs(f.calc_center_median().y+.10)<.005],context='FACES'); bm.to_mesh(g.data); bm.free()
    b=MB(); b.quad((WR,TI,BO),(0,TI,BO),(0,TI,DE),(WR,TI,DE),'in_wand'); b.quad((WR,0,BO),(WR,TI,BO),(WR,TI,DE),(WR,0,DE),'in_wand'); b.quad((WR,0,BO),(0,0,BO),(0,TI,BO),(WR,TI,BO),'in_boden'); b.quad((WR,TI,DE),(0,TI,DE),(0,0,DE),(WR,0,DE),'in_decke')
    b.box(WR,TI,BO,WR+.012,-.05,BO+.09,'in_weiss'); b.box(WR,-.12,2.38,0,-.03,DE,'in_decke')
    # Lichtbaender in der Decke
    for x in(-1.0,-2.55,-4.1):
        for s in(-1,1): b.box(x+s*.07-.008,-3.85,DE-.012,x+s*.07+.008,-.45,DE+.01,'in_schwarz')
        b.box(x-.062,-3.85,DE-.006,x+.062,-.45,DE,'in_leuchte')
    # Rueckwand: senkrechte Latten vor dunklem Grund
    b.box(WR+.02,TI,BO,-1.95,TI+.02,DE-.12,'sl_innen'); x=WR+.05
    while x<-1.98: b.box(x,TI+.02,BO+.02,x+.038,TI+.05,DE-.14,'in_latten'); x+=.056
    b.box(WR+.02,TI,DE-.14,-1.95,TI+.09,DE-.10,'in_schwarz'); b.box(WR+.05,TI+.03,DE-.150,-2.0,TI+.05,DE-.142,'in_schein')
    stell(b,'in_raum',.002)
    for i,x in enumerate((-1.0,-2.55,-4.1)): l=sl.lampe(f'in_licht_{i}',(x,-2.1,DE-.03),.14,3.3,46.); l.data.color=(1.,.93,.84)
    sl.wort(sl.NAME_A,'in_name',bpy.data.materials['in_weiss'],.26,(-3.55,TI+.07,2.16),.04,'pop',.003,sperr=.12); sl.wort(sl.NAME_A,'in_name_schein',bpy.data.materials['in_schein'],.268,(-3.55,TI+.055,2.16),.006,'pop',.0005,sperr=.115)
def regalwand(FA,k):
    b=MB(); t=.40; ys=(-.75,-1.75,-2.75); xa,xv=WR+.012,WR+t
    for y in ys:
        for x in(xa+.012,xv-.012): b.box(x-.011,y-.011,BO,x+.011,y+.011,2.32,'in_schwarz')
        for z in(BO+.02,1.16,2.30): b.box(xa,y-.010,z-.010,xv,y+.010,z+.010,'in_schwarz')
    for ya,yb in zip(ys,ys[1:]): 
        for x in(xa+.012,xv-.012): b.box(x-.009,yb,2.291,x+.009,ya,2.309,'in_schwarz')
    H1=(BO+.10,BO+.50,BO+.92,1.50,1.92) # Fach 1: nur Bretter
    for z in H1: b.box(xa,ys[1]+.012,z-.026,xv,ys[0]-.012,z,'in_holz'); b.box(xv-.004,ys[1]+.012,z-.034,xv,ys[0]-.012,z-.026,'in_schwarz')
    for z in(BO+.10,1.92): b.box(xa,ys[2]+.012,z-.026,xv,ys[1]-.012,z,'in_holz')
    b.tube([(xa+.21,ys[1]-.01,1.74),(xa+.21,ys[2]+.01,1.74)],.012,'sl_chrom',12); b.box(xa+.02,ys[2],2.302,xa+.05,ys[0],2.312,'in_schein')
    stell(b,'in_regal',.002)
    for z in H1:
        for y in(-.92,-1.25,-1.58): stapel(FA,WR+.215,y,z,R.randint(5,9),-math.pi/2,JEANS if z<BO+.7 else HELL)
    for y in(-1.95,-2.28,-2.58): stapel(FA,WR+.215,y,1.92,R.randint(4,7),-math.pi/2,HELL)
    stange(k,(WR+.222,ys[1]-.05),(WR+.222,ys[2]+.05),1.70,HELL,0.,art=k[:2]+k[3:4]); T=sl.taschen() # Buegel quer zur Stange
    for y,a,c in((-1.98,'henkel','#6b1f22'),(-2.28,'klappe','#17181c'),(-2.56,'henkel','#b98a4a')): sl.ding('in_tasche',T[a],(WR+.20,y,BO+.10),(0,0,-math.pi/2),1.,h(c))
def staender(k):
    """Stange an der Glasseite und Rundstaender am Schaufenster"""
    b=MB(); x=-.62
    for y in(-.75,-2.45): b.tube([(x,y,BO+.02),(x,y,1.62)],.013,'in_schwarz',10); b.box(x-.22,y-.015,BO,x+.22,y+.015,BO+.022,'in_schwarz')
    b.tube([(x,-.70,1.62),(x,-2.50,1.62)],.013,'in_schwarz',10); b.box(x-.10,-2.43,BO+.16,x+.10,-.77,BO+.18,'in_holz')
    xa,xe=-3.62,-4.72; y=-.42 # Stange im Schaufenster rechts der Tuer
    for q in(xa,xe): b.tube([(q,y,BO+.02),(q,y,1.60)],.012,'in_schwarz',10); b.box(q-.012,y-.17,BO,q+.012,y+.17,BO+.02,'in_schwarz')
    b.tube([(xa,y,1.60),(xe,y,1.60)],.012,'in_schwarz',10); stell(b,'in_staender',.0015)
    stange(k,(x,-.78),(x,-2.42),1.575,HELL,0.,(.04,.085)); stange(k,(xa-.03,y),(xe+.03,y),1.555,['#7b2f35','#d7b3a6','#e9e4d8','#1c1d22','#b98a4a'],math.pi/2,(.05,.10),k[2:3]+k[4:5]+k[:1])
def tisch(FA):
    b=MB(); x0,x1,y0,y1,z=-1.98,-1.12,-2.75,-1.75,BO+.78; b.box(x0,y0,z-.035,x1,y1,z,'in_holz'); b.box(x0+.05,y0+.05,BO+.26,x1-.05,y1-.05,BO+.285,'in_holz')
    for x in(x0+.03,x1-.03):
        for y in(y0+.03,y1-.03): b.box(x-.016,y-.016,BO,x+.016,y+.016,z-.035,'in_schwarz')
    b.cbox(-1.55,-1.80,z+.075,.15,.004,.11,'in_weiss',rx=-.18); b.cbox(-1.55,-1.82,z+.004,.16,.05,.008,'in_schwarz'); stell(b,'in_tisch',.003)
    for x in(-1.80,-1.32):
        for y in(-1.98,-2.33,-2.60)[:3]: stapel(FA,x,y+.0,z,R.randint(3,7),0,JEANS+HELL[:3])
    for x in(-1.78,-1.36): stapel(FA,x,-2.2,BO+.285,R.randint(5,8),0,JEANS)
    sl.wort('250','in_preis',bpy.data.materials['sl_tinte'],.045,(-1.52,-1.795,z+.075),.001,'pop',.0001); sl.wort('جنيه','in_preis2',bpy.data.materials['sl_tinte'],.035,(-1.59,-1.795,z+.070),.001,'changa',.0001)
def tresen():
    x0,x1,y0,y1=-4.62,-2.95,-3.35,-2.88; z=BO+1.02; b=MB(); b.box(x0,y0,z-.04,x1,y1+.03,z,'in_weiss'); b.box(x0+.03,y0+.04,BO+.08,x1-.03,y1-.03,z-.04,'sl_innen'); b.box(x0+.05,y0+.06,BO,x1-.05,y1-.05,BO+.08,'in_schwarz'); x=x0+.035
    while x<x1-.05: b.box(x,y1-.03,BO+.085,x+.036,y1-.004,z-.045,'in_latten'); x+=.052
    y=y0+.05
    while y<y1-.04: b.box(x1-.03,y,BO+.085,x1-.006,y+.036,z-.045,'in_latten'); y+=.052
    b.box(x0+.04,y1-.012,z-.050,x1-.02,y1+.02,z-.042,'in_schein')
    # Kasse mit schraegem Bildschirm (Rueckseite zum Kunden), Kartengeraet, Tueten, Stifthalter
    b.box(-4.36,-3.28,z,-4.10,-3.06,z+.02,'in_schwarz'); b.box(-4.25,-3.19,z+.02,-4.21,-3.15,z+.15,'in_schwarz'); b.cbox(-4.23,-3.15,z+.24,.36,.022,.25,'in_schwarz',rx=.22); b.cbox(-4.23,-3.163,z+.243,.33,.004,.22,'in_kasse',rx=.22)
    b.cbox(-3.62,-3.02,z+.035,.085,.17,.05,'in_schwarz',rx=.22,rz=.2); b.cbox(-3.622,-3.045,z+.066,.066,.06,.004,'in_kasse',rx=.22,rz=.2)
    for i in range(3): b.cbox(-3.16+.02*i,-3.17,z+.14+.004*i,.22,.012,.28,'in_tuete',rx=.05*(i-1),rz=.1*(i-1)); b.tube([(-3.21+.02*i,-3.17,z+.28),(-3.20+.02*i,-3.17,z+.35),(-3.12+.02*i,-3.17,z+.35),(-3.11+.02*i,-3.17,z+.28)],.003,'in_schwarz',5)
    b.lathe([(.035,0),(.037,.10),(.033,.10),(.031,.01),(.0001,.01)],'in_schwarz',20,(-3.42,-3.2,z)); [b.tube([(-3.42+.01*i,-3.2,z+.02),(-3.42+.022*i,-3.2+.012*i,z+.16)],.0035,m,6) for i,m in((-1,'sl_navy'),(0,'sl_rosa'),(1,'sl_tinte'))]
    stell(b,'in_tresen',.003)
def kabine():
    """Umkleide in der hinteren Ecke, daneben grosser Spiegel"""
    b=MB(); b.box(-1.95,TI,BO,-1.87,-3.05,DE,'in_wand'); b.box(-1.22,TI+.0,BO,-1.16,-3.05,DE,'in_wand'); b.tube([(-1.16,-3.08,2.22),(-.04,-3.08,2.22)],.014,'in_schwarz',10)
    b.box(-1.83,TI+.02,BO+.12,-1.26,TI+.05,2.22,'in_schwarz'); b.box(-1.80,TI+.05,BO+.15,-1.29,TI+.054,2.19,'in_spiegel')
    n=150; m=14; v=[]
    for j in range(m+1):
        q=j/m
        for i in range(n+1): u=i/n; v.append((-1.12+1.02*u*(.80+.0*q),-3.08+(.032+.018*q)*math.sin(u*math.tau*11+.5*math.sin(q*3+u*5)),2.20-q*1.97))
    b.add(v,[(j*(n+1)+i,(j+1)*(n+1)+i,(j+1)*(n+1)+i+1,j*(n+1)+i+1) for j in range(m) for i in range(n)],'in_vorhang',True)
    for i in range(12): b.M=Matrix.Translation((-1.10+.8*i/11*1.0,-3.08,2.21))@Matrix.Rotation(math.pi/2,4,'Y'); b.lathe([(.020,-.003),(.024,0),(.020,.003)],'sl_chrom',14); b.M=Matrix.Identity(4)
    stell(b,'in_kabine',.002); l=sl.lampe('in_licht_kabine',(-.6,-3.6,DE-.03),.5,.5,9.); l.data.color=(1.,.93,.84)
def rollladen():
    """Lamellen einzeln, damit sie hinter die Blende laufen; Schienen, Endstab mit Schloss"""
    x0,x1=WR+.02,-.03; b=MB(); n=8; p=[(.004*math.sin(math.pi*i/n)**.7*2.2,LAM*i/n) for i in range(n+1)]; p=p+[(-.002,LAM),(-.002,0)]
    b.prism([(y,z) for y,z in p],x0,x1,'in_lamelle',True); b.box(x0,-.003,-.004,x1,.003,.003,'in_lam_rand'); me=b.mesh('in_lamelle',0)
    b=MB(); b.box(x0,-.012,-.07,x1,.013,0,'in_lam_rand'); [b.box(x-.07,.013,-.05,x+.07,.024,-.02,'sl_chrom') for x in(-1.4,-3.7)]; end=b.mesh('in_endstab',.002)
    for i in range(ANZ): sl.ding(f'in_lam_{i:02d}',me,(0,.085,.085+LAM*i))
    sl.ding('in_lam_end',end,(0,.085,.085))
    b=MB()
    for x in(x0-.012,x1): b.box(x,.055,.0,x+.014,.110,2.42,'in_lam_rand')
    stell(b,'in_schiene',.002)
def lamellen(hub):
    """Hoehe je Teil bei Hub in m; oben hinter der Blende bleibt der Stapel stehen"""
    r={f'in_lam_{i:02d}':min(.085+LAM*i+hub,2.50+.0015*i) for i in range(ANZ)}; r['in_lam_end']=min(.085+hub,2.46); return r
def tuer():
    """Gitter und Glas an einen Drehpunkt haengen: Anschlag rechts (x=-3.33), geht nach innen auf"""
    e=bpy.data.objects.new('in_tuer',None); e.location=(-3.335,-.05,0); bpy.context.scene.collection.objects.link(e); bpy.context.view_layer.update(); o=bpy.data.objects['sl_bekl_gitter']; g=MB(); g.quad((-2.27,.018,.19),(-3.31,.018,.19),(-3.31,.018,2.35),(-2.27,.018,2.35),'sl_glas'); q=stell(g,'in_tuer_glas',0)
    b=MB(); b.tube([(-2.36,.06,1.02),(-2.36,.085,1.04),(-2.36,.085,1.50),(-2.36,.06,1.52)],.011,'sl_chrom',10); r=stell(b,'in_tuer_griff',0)
    for x in(o,q,r): x.parent=e; x.matrix_parent_inverse=e.matrix_world.inverted()
SCHRITTE=6 # Zwischenhaltungen des Grusses als Formschluessel
def person():
    """Verkaeufer hinter dem Tresen; hebt zum Gruss die rechte Hand (Formschluessel gruss_1..n)"""
    import numpy as np
    sys.path.insert(0,HG+'/../gasse'); import leute as L
    a=dict(L.LEUTE['mann5']); a.update(kleid=('namuhekam_male_polo_shirt','toigo_wool_pants','shoes04'),tint={'namuhekam_male_polo_shirt':(.10,.16,.30,1),'short04':L.DU},weight=.15); n=lambda v:np.array(v,float)/np.linalg.norm(v); A=[((-.2,-1,.05),(-.05,-1,.30)),((-.50,-.80,.42),(-.22,.93,.42))]; ms=[]
    for i in range(SCHRITTE+1):
        q=i/SCHRITTE; u=n(n(A[0][0])*(1-q)+n(A[1][0])*q); w=q*2.45+.29; l=n((-.05-.17*q,-math.cos(w),.95*math.sin(w)+.08)); L.POSE['gruss']={**L.ST,**L.arm('L',(.2,-1,.03),(.05,-1,.25)),**L.arm('R',tuple(u),tuple(l))}; a['haltung']='gruss'; ms.append(L.mensch(f'in_mann_{i}',**a)); ha=L.HAARE.get(f'in_mann_{i}')
    o=bpy.data.objects.new('in_mann',ms[0]); bpy.context.scene.collection.objects.link(o); o.shape_key_add(name='Basis',from_mix=False)
    for i,m in enumerate(ms[1:],1):
        assert len(m.vertices)==len(ms[0].vertices); c=np.empty(len(m.vertices)*3,'f'); m.vertices.foreach_get('co',c); k=o.shape_key_add(name=f'gruss_{i}',from_mix=False); k.data.foreach_set('co',c)
    if ha: q=bpy.data.objects.new('in_mann_haar',ha); bpy.context.scene.collection.objects.link(q); q.parent=o
    m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; o.location=(-3.78,-3.74,BO); o.rotation_euler=(0,0,math.radians(72)); return o
def gruss(q):
    """q 0..1: zwischen den Haltungen weich ueberblenden"""
    K=bpy.data.objects['in_mann'].data.shape_keys.key_blocks; x=q*SCHRITTE
    for i in range(1,SCHRITTE+1): K[f'gruss_{i}'].value=max(0,1-abs(x-i))
def bauen(mit_person=True):
    R.seed(5); materialien(); FA,k=ware(); raum(); regalwand(FA,k); staender(k); tisch(FA); tresen(); kabine(); rollladen(); tuer()
    if mit_person: person()
def auf(hub,winkel):
    for n,z in lamellen(hub).items(): bpy.data.objects[n].location.z=z
    bpy.data.objects['in_tuer'].rotation_euler.z=winkel
if __name__=='__main__': # python innen.py ansicht Breite Hoehe Proben [Hub] : nur dieser Laden, als Pruefbild
    q=sys.argv[1]; b_,h_,p_=map(int,sys.argv[2:5]); hub=float(sys.argv[5]) if len(sys.argv)>5 else 2.4
    leer(); sl.R.seed(16); sl.materialien(); sl.bekleidung(); sl.zwischengeschoss(); bauen(); auf(hub,-1.45 if hub>2.3 else 0)
    pbr('sl_test_strasse','worn_asphalt',4.,res='1k'); t=MB(); t.box(-30,-30,-.4,30,30,-.1,'sl_test_strasse'); stell(t,'t',0); licht(staerke=5.2,himmel=2.)
    gruss(float(os.environ.get('GRUSS','0')))
    K={'mann':((-2.75,-1.25,1.72),(-3.55,-3.6,1.45),23,.55),'aussen':((-1.0,5.4,1.62),(-2.7,0,1.55),24,.1),'tuer':((-2.75,1.5,1.62),(-2.95,-3,1.35),22,.6),'innen':((-2.8,-.5,1.62),(-3.6,-3.6,1.40),20,1.0),'rechts':((-2.5,-.7,1.6),(-5.,-2.1,1.25),20,1.0),'links':((-3.3,-1.0,1.6),(-.6,-2.9,1.2),20,1.0),'zurueck':((-2.4,-2.75,1.6),(-3.,0,1.4),20,.8)}
    v=K[q]; kamera(*v[:3]); bild(f'{HG}/out/in_{q}.png',b_,h_,p_,3,v[3])
