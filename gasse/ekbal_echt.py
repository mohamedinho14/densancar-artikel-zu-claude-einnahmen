"""Ekbal-Strasse, Abschnitt Schule - Kirche: jedes Haus einzeln, von Hand nachmodelliert nach dem, was in oeffentlichen Videos der Strasse zu sehen ist.
Es werden keine Bilder uebernommen, nur Aufbau, Farben und Reihenfolge. Schluessel = Nummer in umrisse_ekbal.json.
Stile: 0-2 wie bauen.ek_fassade, 3 Rippenhaus mit verglasten Erkern, 4 Lochstein, 5 Naturstein mit Balustraden, 6 tiefe Loggien mit Klinkerrahmen.
laden: vom Landesinneren zum Meer: (Schild, Achsen, Frontfarbe, Ladenart, zwei Geschosse hoch oder Name des oberen Ladens)"""
import math,random
from mathutils import Matrix,Vector
B0=461. # Meter der Achse am Anfang der gebauten Strecke; Achse = B0 - s
HOEHE={73:4.2} # Nr. 26: eingeschossig, Satellitenhoehe zu ungenau
HAUS={
 370:dict(stil=0,col='#b9ae9e',laden=[('CANDY',2,'ek_weiss','SHOP_glass',1),('TAHONA',2,'ek_grau','SHOP_glass','ELSOGHAIRA')],seiten={3:[('صيدلية الخرازي',1,'ek_weiss','SHOP_glass',0),('ABU AUFA',1,'ek_schwarz','SHOP_glass',0)]}),
 # Ecke Abu Qir, Nr. 1 - 10
 482:dict(stil=2,col='#c6beb0',seiten={2:[('ETISALCO',4,'ek_weiss','SHOP_glass',0)],3:[('ETISALCO',3,'ek_weiss','SHOP_glass',0),('TUER',1)]}),
 481:dict(stil=1,col='#bdb5a6',laden=[('ليالي الشامي',2,'ek_braun','SHOP_burger',0),('TUER',1),('PIZZA HAT',3,'ek_rot','SHOP_burger',0)]),
 485:dict(stil=0,col='#cdc5b6',laden=[('LE VOILA',2,'ek_weiss','SHOP_glass',0),('TUER',1)]),
 487:dict(stil=2,col='#c1b8a8',laden=[('QUEEN LORANE',3,'ek_schwarz','SHOP_glass',0),('TUER',1)]),
 # Abschnitt Nr. 11 - 20 Richtung Abu Qir, Laeden nach Hausnummern
 476:dict(stil=0,col='#b5ad9e',laden=[('LAMISA BEAUTY',2,'ek_weiss','SHOP_glass',0),('TUER',1)],seiten={8:[('SHAMAL CLINICS',2,'ek_weiss','SHOP_glass',0),('TUER',1)]}),
 448:dict(stil=2,col='#c3bbac',laden=[('KANAWATI MOBILE',1,'ek_weiss','SHOP_glass',0),('CHIKI SHOES',1,'ek_weiss','SHOP_glass',0),('TUER',1),('صيدلية الخليلي',2,'ek_weiss','SHOP_glass',0)]),
 101:dict(stil=1,col='#aca394',laden=[('كوافير نارديا',1,'ek_schwarz','SHOP_glass',0),('TUER',1)]),
 343:dict(stil=2,col='#cbc4b6',laden=[('بنك المحروسة',3,'ek_weiss','SHOP_glass',0)]),
 336:dict(stil=1,col='#b7b0a2',laden=[('CARETTA BEAUTY',1,'ek_weiss','SHOP_glass',0),('الغرباني',1,'ek_bronze','SHOP_glass','LIVE SPORT GYM')]),
 83:dict(stil=0,col='#c0b8a9',laden=[('ماركت الحميدي',2,'ek_weiss','SHOP_glass',0)]),
 484:dict(stil=0,col='#c4bcad',laden=[('CENTURY HOME',2,'ek_weiss','SHOP_glass',0)]),
 73:dict(stil=5,col='#e4e0d6',laden=[('البنك الوطني المصري',3,'ek_weiss','SHOP_glass',0)]),
 0:dict(stil=1,col='#bab2a3',laden=[('BABEL FOTA',1,'ek_weiss','SHOP_glass',0)]),
 325:dict(stil=0,col='#bfb7a8',laden=[('ماركت النوبي',1,'ek_weiss','SHOP_glass',0),('TUER',1)]),
 238:dict(stil=1,col='#b3aa9b',laden=[('MERMAIDA',1,'ek_weiss','SHOP_glass',0),('VODACALL',2,'ek_rot','SHOP_glass','FAIRVIEW GUEST HOUSE')],seiten={3:[('SNUBBY GIFTS',1,'ek_weiss','SHOP_glass',0),('TUER',1)]}),
 320:dict(stil=0,col='#aba395',laden=[('WAFA TIJARI BANK',2,'ek_weiss','SHOP_glass','MOTIVA GYM'),('MANDARIN',1,'ek_schwarz','SHOP_glass',0)],seiten={2:[('الحسيناوي للملابس',1,'ek_schwarz','SHOP_glass',0),('TUER',1)]}),
 126:dict(stil=0,col='#94806b',laden=[("MACDAOUD'S",2,'ek_rot','SHOP_burger','DENTAL CLINIC'),('DIVINA BOUTIQUE',1,'ek_schwarz','SHOP_glass','BARBARA BEAUTY CENTER')],seiten={2:[('صيدليات المنى',1,'ek_weiss','SHOP_glass',0)]}),
 178:dict(stil=1,col='#a39c91',laden=[('ZOLA CAFE',2,'ek_bronze','SHOP_cafe','MAO CHEE'),('THE PET SHOP',1,'ek_weiss','SHOP_glass',0),('TUER',1),('BALI SHOES',1,'ek_schwarz','SHOP_glass',0),('SPUNZA',1,'ek_weiss','SHOP_burger',0),('حلواني',2,'ek_bronze','SHOP_glass','كافيه عزوزة')],seiten={8:[('I3 STORES',2,'ek_weiss','SHOP_glass',0),('TUER',1)]}),
 346:dict(stil=6,col='#cfc9bb',laden=[('PIXEL SHOES',1,'ek_weiss','SHOP_glass',0),('ليموزين مطار برج العرب',1,'ek_weiss','SHOP_glass',0),('TUER',1),('JOLLY & ROLLY',1,'ek_weiss','SHOP_glass',0),('DEJA VIE',1,'ek_weiss','SHOP_glass',0),('بنك الإسكندراني',1,'ek_weiss','SHOP_glass',0),('BAZOOMBA',2,'ek_schwarz','SHOP_burger',0)]),
 261:dict(stil=8,col='#d9bd7a',alle=1),39:dict(stil=8,col='#d6b972',alle=1),
 472:dict(stil=4,col='#d3ccbf'),
 151:dict(stil=3,col='#c9c0ad',alle=1,laden=[('',4,'ek_blau','SHOP_roll',0),('RED LINE CAFE',2,'ek_blau','SHOP_roll',0)]),
 452:dict(stil=5,col='#d8cfbb',alle=1,laden=[('IVANCCI',2,'ek_schwarz','SHOP_glass',0),('IVANCCI',2,'ek_schwarz','SHOP_glass',0)]),
 140:dict(stil=7,col='#cdc3b0',ecke=3.,laden=[('محمصة الرافعي',2,'ek_braun','SHOP_glass',0),('AMMAR TOYS',2,'ek_weiss','SHOP_glass',0),('TUER',1)]),
 94:dict(stil=2,col='#c6bfb1',laden=[('SPORTIMO',1,'ek_schwarz','SHOP_glass',0),('CAPRICCIO',1,'ek_weiss','SHOP_glass',0)],seiten={2:[('SHAMUA',1,'ek_weiss','SHOP_glass',0)]}),
 411:dict(stil=1,col='#bcb4a6',laden=[('سراي ماركت',2,'ek_weiss','SHOP_glass',0),('TUER',1),('أتيليه الإبداع',1,'ek_schwarz','SHOP_glass',0)],seiten={0:[('DELUCA LOUNGE',1,'ek_braun','SHOP_cafe',0)],5:[('MASTERWOOD FURNITURE',2,'ek_schwarz','SHOP_glass',0),('بتاع الشوكولاتة',1,'ek_braun','SHOP_glass',0),('NOCHA CAFE',2,'ek_braun','SHOP_cafe',0)]}),
 # Abschnitt Tram - Meer, Laeden vom Landesinneren zum Meer
 213:dict(stil=9,col='#d9d4ca',laden=[('مخبوزات قصر رابين',1,'ek_bronze','SHOP_glass',0),('الخواجة ينّاكي',1,'ek_blau','SHOP_glass',0),('CUENCA COFFEE',1,'ek_braun','SHOP_cafe',0),('LA POMME',2,'ek_gruen','SHOP_glass',1),('BABA DONER',2,'ek_rot','SHOP_burger',0),('STELLA CAFE',2,'ek_schwarz','SHOP_cafe',0),('SAIL & SEA',1,'ek_blau','SHOP_glass',0),('FLAKKY',1,'ek_braun','SHOP_burger',0),('ALLURA',1,'ek_weiss','SHOP_glass',0),('SOCCETTA',1,'ek_weiss','SHOP_glass',0)],seiten={4:[('TUER',1)]}),
 190:dict(stil=0,col='#c9bfaf',laden=[('SEL ET SUCRE',1,'ek_weiss','SHOP_glass',1),('FAMILIA CAFE',1,'ek_braun','SHOP_cafe',0),('CARABOU COFFEE',1,'ek_braun','SHOP_cafe',0),('GLOBUS ENERGY',1,'ek_grau','SHOP_glass',0)]),
 209:dict(stil=1,col='#b9b0a0',laden=[('ROTTI REPUBLIC',1,'ek_schwarz','SHOP_burger','PREMIERE GYM'),('مصاعد مجموعة طارق',1,'ek_grau','SHOP_roll',0),('MISTER BREAD',2,'ek_braun','SHOP_cafe',0)]),
 120:dict(stil=7,col='#d8cfbc',ecke=2.5,alle=1,laden=[('GUZELLA',2,'ek_weiss','SHOP_glass',0),('TUER',1),('EASY ENGLISH ACADEMY',2,'ek_grau','SHOP_glass',0)]),
 459:dict(stil=0,col='#c4bdb0',laden=[('JILL',2,'ek_schwarz','SHOP_glass',0),('TUER',1)],seiten={5:[('HANSA BANK',2,'ek_weiss','SHOP_glass',0),('TUER',1)]}),
 3:dict(stil=5,col='#cdc4b2',laden=[('SEDRA TRADE',1,'ek_grau','SHOP_roll',0),('صيدليات د. أسامة الطيب',2,'ek_weiss','SHOP_glass',0)],seiten={2:[('TUER',1)]}),
}
def farben():
    from mats import simple,h
    for n,c,ro in(('weiss','#dcdad4',.5),('grau','#6e6a65',.45),('schwarz','#141414',.35),('bronze','#4d3b2b',.4),('blau','#86a9c6',.6),('rot','#b01218',.4),('gruen','#5d8f2e',.45),('braun','#5c4433',.8),('beton','#a8a294',.9)): simple('ek_'+n,h(c),ro,noise=.14)
    import bpy # Bordsteine sind dort kaum noch gestrichen: verblasstes Gelb und Grau (Videobilder)
    for n,c in(('kerb_a','#a59457'),('kerb_b','#66635c')): o=bpy.data.materials.get(n); (bpy.data.materials.remove(o) if o else None); simple(n,h(c),.8,noise=.5,sc=3)
    for i,c in enumerate(('#7d8a96','#3b3f49','#a89f92','#8c3a3a','#5b7f86','#c9b7ac','#b0707a','#2c4a6b')): simple(f'tuch{i}',h(c),.95,noise=.3)
    import echt; from mats import N # Schulmauer unten: helle Spaltsteine statt roter Ziegel
    o=bpy.data.materials.get('ziegel2'); (bpy.data.materials.remove(o) if o else None); s=N('ziegel2'); g=s.geo(); d,hd,ro=echt.scan(s,'red_brick_03',2.1); c=s.mix(s.ramp(s.bw(d),.05,.45),h('#7d7365'),h('#cdbfa6')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,.7,8,.65),.45,.7),.35),c,h('#8f8370')); c=echt.schmutz(s,c,g,.9)
    s.pbr(c,.88,s.n('ShaderNodeBump',{'Height':hd,'Strength':1.,'Distance':.02,'Normal':echt.kante(s,.014)}).outputs[0])
    simple('feige',h('#a9a83a'),.5,noise=.5); simple('halt_blau',h('#1f4d9c'),.4); simple('halt_rot',h('#b8201f'),.4); simple('alu_weiss',h('#d6d4cc'),.4,.2,noise=.12); simple('burger',h('#d08a35'),.6); simple('karton_rot',h('#a8231d'),.7,noise=.5)
def teile(mk,FH):
    def erker(b):
        w,d,F=2.7,.85,.4; X=w/2; v=[(-X,0),(-X,d-F),(-X+F,d),(X-F,d),(X,d-F),(X,0)]; n=6
        for z0,z1,m,e in((0,1.0,'plaster',0),(2.62,FH,'plaster',0),(.93,1.03,'trim',.05),(2.58,2.68,'trim',.05)):
            p=[(x*(1+e/X),y+e if y else 0) for x,y in v]; b.add([(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p],[(i+1,i,n+i,n+i+1) for i in range(n-1)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],m)
        for i in range(5):
            (x0,y0),(x1,y1)=v[i],v[i+1]; k=4 if i==2 else 1; b.quad((x1,y1-.05,1.),(x0,y0-.05,1.),(x0,y0-.05,2.6),(x1,y1-.05,2.6),'glass_dirty')
            for j in range(k+1): t=j/k; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; b.box(x-.03,y-.08,1.,x+.03,y+.01,2.6,'alu_weiss')
            for z in(1.,2.05,2.55): b.add([(x0,y0-.07,z),(x1,y1-.07,z),(x1,y1,z),(x0,y0,z),(x0,y0-.07,z+.05),(x1,y1-.07,z+.05),(x1,y1,z+.05),(x0,y0,z+.05)],[(0,1,2,3),(7,6,5,4),(3,2,6,7),(1,0,4,5)],'alu_weiss')
        b.quad((X,-.02,1.),(-X,-.02,1.),(-X,-.02,2.6),(X,-.02,2.6),'room'); b.add([(x0+.1*j,d-.2-.03*(j%2),z) for x0 in(-X+.45,) for j in range(9) for z in(1.,2.55)],[(2*j,2*j+2,2*j+3,2*j+1) for j in range(8)],'curtain',True)
    mk('EK_ERKER_W',erker)
    def rippe(b,offen):
        x=-1.65
        while x<1.6:
            c=x+.055
            if offen and abs(c)<.72: b.box(x,0,0,x+.11,.055,.93,'plaster'); b.box(x,0,2.42,x+.11,.055,FH,'plaster')
            elif not offen==2 or abs(c)>1.4: b.box(x,0,0,x+.11,.055,FH,'plaster')
            x+=.236
        if offen==1: b.box(-.78,0,.86,.78,.16,.95,'trim'); b.box(-.78,0,2.4,.78,.12,2.5,'trim')
    mk('EK_RIPPE',lambda b:rippe(b,1)); mk('EK_RIPPE_R',lambda b:rippe(b,2))
    def loch(b):
        n=6; c=.38; X=n*c/2; z0=.3; b.quad((X,-.12,z0),(-X,-.12,z0),(-X,-.12,z0+n*c),(X,-.12,z0+n*c),'room')
        for i in range(n+1): b.box(-X+i*c-.025,-.1,z0,-X+i*c+.025,.03,z0+n*c,'ek_weiss'); b.box(-X,-.1,z0+i*c-.025,X,.03,z0+i*c+.025,'ek_weiss')
        for i in range(n):
            for j in range(n):
                x,z=-X+(i+.5)*c,z0+(j+.5)*c; q=[(x+c*.42*u,z+c*.42*v) for u,v in((0,-1),(1,0),(0,1),(-1,0))]; q2=[(x+c*.27*u,z+c*.27*v) for u,v in((0,-1),(1,0),(0,1),(-1,0))]
                b.add([(a,.02,e) for a,e in q]+[(a,.02,e) for a,e in q2]+[(a,-.1,e) for a,e in q2],[(k,(k+1)%4,4+(k+1)%4,4+k)[::-1] for k in range(4)]+[(4+k,4+(k+1)%4,8+(k+1)%4,8+k)[::-1] for k in range(4)],'ek_weiss')
        for a in((-X-.12,z0-.12,X+.12,z0),(-X-.12,z0+n*c,X+.12,z0+n*c+.12)): b.box(a[0],0,a[1],a[2],.1,a[3],'trim')
        for sx in(-X-.12,X): b.box(sx,0,z0,sx+.12,.1,z0+n*c,'trim')
    mk('EK_LOCH',loch)
    def balu(b):
        X,d=1.6,.95; b.box(-X,0,-.2,X,d,0,'trim'); b.box(-X-.05,0,-.05,X+.05,d+.06,.04,'trim'); b.box(-X,d-.16,.84,X,d+.04,.97,'trim'); b.box(-X,d-.14,.04,X,d+.02,.12,'trim')
        p=[(.045,.12),(.05,.2),(.075,.34),(.06,.46),(.035,.6),(.045,.74),(.05,.84)]
        for sx in(-X,X-.2): b.box(sx,d-.18,0,sx+.2,d+.05,1.02,'trim')
        for i in range(11): b.lathe(p,'trim',8,(-X+.34+i*(2*X-.68)/10,d-.06,0))
        for sx in(-X+.06,X-.06):
            b.box(sx-.06,0,.84,sx+.06,d,.97,'trim'); [b.lathe(p,'trim',8,(sx,.15+j*.2,0)) for j in range(4)]
    mk('EK_BALU',balu)
    def loggia(b):
        X,Z,D=1.5,2.72,1.25
        for q in(((X,0,0),(X,-D,0),(X,-D,Z),(X,0,Z)),((-X,-D,0),(-X,0,0),(-X,0,Z),(-X,-D,Z)),((X,0,Z),(X,-D,Z),(-X,-D,Z),(-X,0,Z)),((-X,0,0),(-X,-D,0),(X,-D,0),(X,0,0)),((X,-D,0),(-X,-D,0),(-X,-D,Z),(X,-D,Z))): b.quad(*q,'plaster')
        b.quad((1.,-D+.02,.02),(-1.,-D+.02,.02),(-1.,-D+.02,2.25),(1.,-D+.02,2.25),'room'); [b.box(x-.04,-D+.02,.02,x+.04,-D+.09,2.25,'alu_weiss') for x in(-1.,0,1.)]; b.box(-1.,-D+.02,2.2,1.,-D+.09,2.28,'alu_weiss')
        for z in(.12,.5,.9): b.tube([(X,-.05,z),(-X,-.05,z)],.018,'alu',6)
        for i in range(9): b.tube([(-X+i*2*X/8,-.05,0),(-X+i*2*X/8,-.05,.9)],.012,'alu',5)
        for x in(-1.65,X): b.box(x,0,0,x+.15,.12,FH,'ek_braun')
        b.box(-1.65,0,Z,1.65,.14,FH,'ek_braun')
    mk('EK_LOGGIA',loggia)
    def halt(b):
        b.tube([(0,0,0),(0,0,2.75)],.03,'alu',8); n=28; R=.33; z=2.45
        for y,k in((.04,1),(.035,-1)):
            for r0,r1,m in((0,R*.8,'halt_blau'),(R*.8,R,'halt_rot')): b.add([(r*math.cos(a),y+(.002 if r0 else 0),z+r*math.sin(a)) for a in[i/n*math.tau for i in range(n)] for r in(max(r0,.001),r1)],[(2*i,2*i+1,(2*i+3)%(2*n),(2*i+2)%(2*n))[::k] for i in range(n)],m)
        for a in(math.pi/4,-math.pi/4):
            c,s=math.cos(a),math.sin(a); L=R*.82; w=.035; b.quad((-L*c+w*s,.045,z-L*s-w*c),(-L*c-w*s,.045,z-L*s+w*c),(L*c-w*s,.045,z+L*s+w*c),(L*c+w*s,.045,z+L*s-w*c),'halt_rot')
    mk('EK_HALT',halt)
    def tafel(b): # Werbetafel auf Stange
        b.tube([(0,0,0),(0,0,2.7)],.06,'alu',8); b.box(-1.5,-.05,2.6,1.5,.05,4.1,'alu')
    mk('EK_TAFEL',tafel)
    def tor(b): # Schultor: zwei Betonpfeiler, breiter Betonsturz mit Klinkerfeld, Gittertor
        for x in(-4.3,3.5): b.box(x,-.4,0,x+.8,.4,4.4,'ek_beton')
        b.box(-5.,-.7,4.1,5.,.7,5.2,'ek_beton'); b.box(-4.6,.7,4.35,4.6,.78,5.0,'ek_braun'); b.box(-1.9,-.3,5.1,1.9,.85,6.1,'ek_braun')
        for i in range(44): x=-3.45+i*.16; b.box(x-.02,-.03,.1,x+.02,.03,2.3+1.1*(1-abs(x)/3.5),'iron')
        for z in(.15,1.2,2.2): b.box(-3.5,-.05,z,3.5,.05,z+.08,'iron')
    mk('EK_TOR',tor)
    def flagge(b): # aegyptische Flagge am Mast, leicht im Wind
        import signs
        b.lathe([(.045,0),(.04,3.5),(.03,7.),(0,7.03)],'alu',10); b.lathe([(0,7.),(.06,7.06),(0,7.12)],'mark_hell',8); n=12; w=2.1; H=1.4; y=lambda x:.13*math.sin(x*4.2)*min(1,x*1.6)
        for m,z0,z1 in(('fl_rot',2,3),('fl_weiss',1,2),('fl_schwarz',0,1)):
            for i in range(n): x0,x1=.05+w*i/n,.05+w*(i+1)/n; za,zb=5.45+H*z0/3,5.45+H*z1/3; fall=lambda x:-.10*x; q=[(x0,y(x0),za+fall(x0)),(x1,y(x1),za+fall(x1)),(x1,y(x1),zb+fall(x1)),(x0,y(x0),zb+fall(x0))]; b.quad(*q,m); b.quad(*q[::-1],m)
        c=.05+w/2; k=.2; za,zb=5.45+H/3+.02,5.45+2*H/3-.02; nr=signs.IDX('FLAGGE ADLER')
        for sg in(1,-1): e=[(c+sg*k,y(c+sg*k)+sg*.012,za-.10*c),(c-sg*k,y(c-sg*k)+sg*.012,za-.10*c),(c-sg*k,y(c-sg*k)+sg*.012,zb-.10*c),(c+sg*k,y(c+sg*k)+sg*.012,zb-.10*c)]; b.quad(*e,f'sign_{nr:02}')
    from mats import simple,h
    [simple(n_,h(c_),.85,noise=.08) for n_,c_ in(('fl_rot','#ce1126'),('fl_weiss','#f2f0ea'),('fl_schwarz','#141414'))]
    mk('WAND_FLAGGE',flagge)
    def feigen(b):
        r=random.Random(4); b.box(-1.,-.5,.62,1.,.5,.7,'wood_brown'); [b.tube([(x,y,0),(x,y,.65)],.03,'wood_brown',6) for x in(-.9,.9) for y in(-.42,.42)]
        for i in range(10): b.box(-1.+i*.2,.5,.5,-.8+i*.2,.52,.92,('karton_rot','green_iron')[i%2]); b.box(-1.+i*.2,-.52,.5,-.8+i*.2,-.5,.92,('karton_rot','green_iron')[i%2])
        for i in range(170):
            x,y=r.uniform(-.9,.9),r.uniform(-.42,.42); z=.78+.34*max(0,1-(x/.95)**2)*(1-(y/.5)**2)*r.uniform(.5,1); b.lathe([(0,-.062),(.03,-.045),(.042,0),(.03,.045),(0,.058)],'feige',7,(x,y,z))
    mk('EK_FEIGEN',feigen)
    def muetzen(b): # Handkarren, ueber und ueber mit Kappen in Reihen behaengt
        r=random.Random(9); O=b.M; b.box(-.62,-.85,.5,.62,.85,.58,'wood_brown'); b.box(-.5,-.7,.58,.5,.7,1.9,'tuch1')
        for sx in(-.7,.7): b.M=O@Matrix.Translation((sx,-.1,.34))@Matrix.Rotation(math.pi/2,4,'Y'); b.lathe([(.29,-.025),(.34,-.03),(.34,.03),(.29,.025),(.29,-.025)],'tyre',20); b.lathe([(0,-.03),(.05,-.03),(.05,.03),(0,.03)],'iron',8); [b.box(-.29,-.01,-.01,.29,.01,.01,'iron') if k==0 else b.box(-.01,-.29,-.01,.01,.29,.01,'iron') for k in(0,1)]
        b.M=O; [b.tube([(x,.85,.55),(x,1.35,.85)],.02,'wood_brown',6) for x in(-.4,.4)]
        z=.66; reihe=0
        while z<2.05:
            q=1. if z<1.5 else math.sqrt(max(.05,1-((z-1.5)/.62)**2)); X,Y=.66*q,.86*q; U=2*(2*X+2*Y); n=max(6,int(U/.17))
            for i in range(n):
                t=(i+.5*(reihe%2)+r.uniform(-.12,.12))/n*4; k=int(t)%4; u=t%1; x,y,a={0:(X,-Y+2*Y*u,0),1:(X-2*X*u,Y,math.pi/2),2:(-X,Y-2*Y*u,math.pi),3:(-X+2*X*u,-Y,-math.pi/2)}[k]; e=.1 # Ecken etwas runden
                x-=math.copysign(max(0,abs(x)-X+e)*max(0,abs(y)-Y+e)*5,x); m='tuch%d'%((reihe*3+i//3+r.choice((0,0,0,1)))%8)
                b.M=O@Matrix.Translation((x,y,z+r.uniform(-.015,.015)))@Matrix.Rotation(a+r.uniform(-.25,.25),4,'Z')@Matrix.Rotation(.5+r.uniform(-.2,.25),4,'Y')
                b.lathe([(.086,0),(.088,.035),(.08,.07),(.05,.088),(0,.092)],m,9); b.add([(.04,-.07,.004),(.1,-.066,.0),(.155,-.035,-.018),(.165,0,-.022),(.155,.035,-.018),(.1,.066,.0),(.04,.07,.004)],[(0,1,2,3,4,5,6)],m)
            z+=.125; reihe+=1
        b.M=O
    mk('EK_MUETZEN',muetzen)
def palm(b,seed):
    r=random.Random(seed); ht=r.uniform(6.5,9); n=22; pts=[(.25*math.sin(i/n*1.6)*r.uniform(.9,1.1),0,ht*i/n) for i in range(n+1)]; rad=[(.2-.06*i/n)+(.03 if i%2 else 0)+(.12*(1-i/2) if i<2 else 0) for i in range(n+1)]; b.tube(pts,rad,'trunk',12); top=Vector(pts[-1])
    for k in range(46):
        a=k*2.399; el=1.25-1.9*(k/46)**.9+r.uniform(-.1,.1); L=r.uniform(2.4,3.1); dead=k>41; mt='leaf_dead' if dead else 'leaf'; P=[]; p=top+Vector((0,0,.1)); e=el; S=14
        for i in range(S+1): P.append(p.copy()); p=p+Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e)))*L/S; e-=.115+(.04 if dead else 0)
        b.tube(P,[.022*(1-i/S*.8) for i in range(S+1)],'leaf_dead' if dead else 'leaf',4); side=Vector((-math.sin(a),math.cos(a),0))
        for i in range(3*S-5):
            t=(i+4)/3/S*S; j=min(S-1,int(t)); q=P[j].lerp(P[j+1],t-j); d=(P[j+1]-P[j]).normalized(); up=side.cross(d); ll=.55*math.sin(math.pi*min(1,.12+t/S*.85))**.7
            for sd in(-1,1): tip=q+(side*sd*.75+d*.6+up*.28).normalized()*ll+Vector((0,0,-.1*ll)); w=d*.04; b.add([q-w,q+w,tip],[(0,1,2)],mt)
def lamp(b):
    b.lathe([(.24,0),(.24,.12),(.17,.2),(.15,.7),(.19,.75),(.19,.82),(.1,.95),(.075,1.2),(.06,6.8),(.09,6.85),(.09,6.95),(.05,7.05),(.05,8.2),(.0,8.4)],'lamp_metal',14)
    for sd in(-1,1): b.tube([(0,0,7.2)]+[(sd*1.7*math.sin(a),0,7.2+1.0*(1-math.cos(a))*1.0) for a in(.3,.6,.9,1.2,1.5)]+[(sd*2.1,0,8.1)],.035,'lamp_metal',7); b.box(sd*2.3-.38,-.13,8.02,sd*2.3+.38,.13,8.14,'lamp_metal'); b.box(sd*2.3-.3,-.1,8.0,sd*2.3+.3,.1,8.02,'lamp')
def lamp2(b):
    b.lathe([(.26,0),(.26,.1),(.2,.2),(.17,.65),(.2,.72),(.12,.85),(.09,1.1),(.07,1.3),(.055,3.4),(.08,3.45),(.08,3.52),(.045,3.6),(.045,4.0),(.07,4.05),(0,4.2)],'green_iron',14)
    for sd in(-1,1): b.tube([(0,0,3.5),(sd*.2,0,3.42),(sd*.42,0,3.48),(sd*.52,0,3.62),(sd*.52,0,3.72)],.025,'green_iron',6); b.lathe([(.07,3.72),(.12,3.78),(.17,4.12)],'glass_dirty',6,(sd*.52,0,0)); b.lathe([(.2,4.12),(.17,4.2),(.06,4.34),(.02,4.36),(.02,4.42),(0,4.44)],'green_iron',6,(sd*.52,0,0)); b.lathe([(.0,3.8),(.05,3.84),(.055,3.95),(0,4.02)],'lamp',8,(sd*.52,0,0))
def burger(b,SH,shop):
    """Schnellrestaurant: heller Raum, Theke, leuchtende Menuetafeln"""
    w,h=SH; X=w/2; y=-.3; D=-4.6
    for x in(-X,-.55,.55,X-.06): b.box(x,y-.04,0,x+.06,y+.04,h,'alu_dark')
    b.box(-X,y-.04,2.65,X,y+.04,2.72,'alu_dark'); b.quad((-X,y,0),(-.55,y,0),(-.55,y,h),(-X,y,h),'glass'); b.quad((.55,y,0),(X,y,0),(X,y,h),(.55,y,h),'glass')
    X+=.1; b.quad((X,D,0),(-X,D,0),(-X,D,h),(X,D,h),'ek_grau'); b.quad((-X,y,.01),(-X,D,.01),(X,D,.01),(X,y,.01),'shop_floor'); b.quad((-X,D,h),(-X,y,h),(X,y,h),(X,D,h),'ek_weiss'); b.quad((-X,D,0),(-X,y,0),(-X,y,h),(-X,D,h),'ek_weiss'); b.quad((X,y,0),(X,D,0),(X,D,h),(X,y,h),'ek_weiss')
    b.box(-X+.1,D+1.,0,X-.1,D+1.6,1.05,'ek_rot'); b.box(-X+.05,D+.95,1.05,X-.05,D+1.65,1.1,'ek_weiss')
    for i in range(4): x=-X+.25+i*.72; b.box(x,D+.05,2.05,x+.66,D+.1,2.75,'lamp'); b.box(x+.1,D+.1,2.15,x+.38,D+.12,2.4,'burger'); b.box(x+.42,D+.1,2.2,x+.6,D+.12,2.6,'ek_rot')
    for x in(-.9,0,.9): b.box(x-.3,D+1.6,h-.1,x+.3,y-.6,h-.06,'lamp')
    for x in(-1.,1.): b.box(x-.3,-1.9,.7,x+.3,-1.3,.74,'ek_weiss'); b.tube([(x,-1.6,0),(x,-1.6,.7)],.04,'alu',7)
def fassade(P_,loch,b,r,seed,stil,k,nb,f,fl,x0,xc,z0,z1,m,BW,WM,DM,WF,WH):
    """Ein Feld der von Hand nachgebauten Haeuser"""
    zu=lambda:b.quad((x0+BW,0,z0),(x0,0,z0),(x0,0,z1),(x0+BW,0,z1),m); fen=lambda n:(loch(x0,x0+BW,z0,z1,(xc-WF/2,xc+WF/2,z0+1.,z0+1.+WH),m),P_(n,xc,z0+1.))
    if stil==3:
        if k%2==0: zu(); P_('EK_ERKER_W',xc,z0); P_('EK_RIPPE_R',xc,z0); r.random()<.3 and P_('AC',xc+1.55,z0+.3)
        else: fen('HW_alu'); P_('EK_RIPPE',xc,z0); r.random()<.55 and P_('AC',xc+r.choice((-1.,1.)),z0+.25)
    elif stil==4:
        if k%2: zu(); P_('EK_LOCH',xc,z0)
        else: fen('HW_alu'); r.random()<.4 and P_('AC',xc+1.,z0+.25)
    elif stil==5:
        if (k+(nb%2==0))%3!=2: loch(x0,x0+BW,z0,z1,(xc-DM[0]/2,xc+DM[0]/2,z0+.05,z0+.05+DM[1]),m); P_('DM_a',xc,z0+.05); P_('EK_BALU',xc,z0+.02); r.random()<.2 and P_('WASH',xc,z0+.05)
        else: fen('HW_alu'); b.box(xc-.75,0,z0+.88,xc+.75,.12,z0+.97,'trim'); b.box(xc-.75,0,z0+2.42,xc+.75,.14,z0+2.55,'trim')
        for x in(x0,x0+BW): b.box(x-.12,0,z0,x+.12,.12,z1,'trim')
    elif stil==6:
        X=1.5; loch(x0,x0+BW,z0,z1,(xc-X,xc+X,z0,z0+2.72),m); P_('EK_LOGGIA',xc,z0); r.random()<.3 and P_('WASH',xc,z0+.05,-.9)
    elif stil==8: # Schulgebaeude: breite Fensterreihen, Betonbaender
        loch(x0,x0+BW,z0,z1,(xc-WM[0]/2,xc+WM[0]/2,z0+.95,z0+.95+WM[1]),m); P_(('WM_a','WM_b')[k%2],xc,z0+.95); b.box(x0,0,z0+.75,x0+BW,.12,z0+.9,'trim'); b.box(x0-.14,0,z0,x0+.14,.16,z1,'trim')
    elif stil==9: # Wellenhaus: Fenstertueren hinter durchlaufenden, geschwungenen Betonbalkonen
        loch(x0,x0+BW,z0,z1,(xc-DM[0]/2,xc+DM[0]/2,z0+.05,z0+.05+DM[1]),m); P_('DM_a',xc,z0+.05); P_('EK_WELLE',xc,z0+.02); r.random()<.18 and P_('WASH',xc,z0+.05); r.random()<.35 and P_('AC',xc+1.35,z0+1.5)
    else: # 7: glattes Eckhaus der 50er mit umlaufenden Fensterbaendern
        fen('HW_alu' if r.random()<.7 else 'HW_zu_brown'); b.box(x0,0,z0+.8,x0+BW,.07,z0+.9,'trim'); b.box(x0,0,z0+2.5,x0+BW,.1,z0+2.58,'trim'); r.random()<.5 and P_('AC',xc+r.choice((-1.,1.)),z0+.15)
def mauerart(l,p,sd,weg):
    from shapely.geometry import Point
    s=B0-l.project(Point(p[len(p)//2]))
    if s>500: return 'pfeiler' if sd<0 else 'stein'
    return ('stein' if s>322 else 'schule') if sd>0 and 214<s<342 else 'kirche' if sd<0 and 376<s<406 else 0
def mauer(b,p,art):
    from mathutils import Vector
    H={'schule':2.75,'stein':2.7,'kirche':1.5,'pfeiler':2.9}[art]
    for i in range(0,len(p)-1,6):
        q=p[i:i+7]; a,c=Vector(q[0]),Vector(q[-1]); d=c-a; L=d.length
        if L<.2: continue
        b.M=Matrix.Translation((a.x,a.y,.13))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z')
        if art=='schule': b.box(0,-.12,0,L,.12,H,'concrete'); b.box(0,-.17,H,L,.17,H+.1,'concrete')
        elif art=='pfeiler': b.box(0,-.12,0,L,.12,H,'plaster'); b.box(0,-.18,H,L,.18,H+.1,'trim'); b.box(0,-.16,0,L,.16,.5,'trim'); b.box(-.27,-.27,0,.27,.27,3.25,'plaster'); b.box(-.34,-.34,3.25,.34,.34,3.42,'trim'); b.box(.55,-.14,.8,L-.55,.14,H-.35,'plaster')
        elif art=='stein': b.box(0,-.12,0,L,.12,H,'plaster'); b.box(0,-.17,H,L,.17,H+.1,'trim'); b.box(0,-.17,0,L,.17,1.62,'ziegel2'); b.box(0,-.20,1.62,L,.20,1.70,'trim'); [b.box(x-.03,-.135,1.7,x+.03,.135,H,'trim') for x in(.03,L/2)]
        else:
            b.box(0,-.12,0,L,.12,H,'plaster'); b.box(0,-.17,H,L,.17,H+.08,'trim'); b.box(-.22,-.22,0,.22,.22,2.7,'plaster'); b.box(-.28,-.28,2.7,.28,.28,2.85,'trim')
            for x in range(int((L-.5)/.13)): b.tube([(.3+x*.13,0,H+.05),(.3+x*.13,0,2.6)],.009,'iron',4)
            b.box(.2,-.015,2.4,L-.2,.015,2.44,'iron')
    b.M=Matrix.Identity(4)
def kulisse(C,HA,lines,an,free,hz,FAHR,GEHW,h,signs,FEST):
    """Feste Dinge aus den Videos: Schultor, Tafeln, Halteverbot, Kaktusfeigen, Kappenkarren, Palmen, grosse Ficusbaeume am Kirchgarten; fahrender Verkehr"""
    import os
    r=random.Random(31); R=FAHR/2+GEHW; W=(1,1,1,1)
    # Die Achse laeuft vom Meer weg, Fahrtrichtung ist also a+pi; Osten = off>0; s = Meter der Achse achse_ekbal.json
    def setz(m,s,off,da=0,z=.15,col=W,k=1.): x,y,a=an(B0-s,off); C.inst.append((m,Matrix.Translation((x,y,z))@Matrix.Rotation(a+da,4,'Z')@Matrix.Scale(k,4),col))
    def schild(name,s,off,da,z,kx,kz,vor): # vor = Abstand der Schildplatte nach vorn
        FEST.add(signs.IDX(name)); x,y,a=an(B0-s,off); C.inst.append((f'SIGN_{signs.IDX(name):02}',Matrix.Translation((x,y,z))@Matrix.Rotation(a+da,4,'Z')@Matrix.Translation((0,vor,0))@Matrix.Diagonal((kx,1,kz,1)),W))
    setz('WAND_FLAGGE',259.4,R+2.3,math.pi); setz('EK_TOR',263,R+2.2,math.pi); schild('مدرسة الإقبال القومية',263,R+2.2,math.pi,5.35,1.12,1.0,.8)
    setz('EK_HALT',322,FAHR/2+.35,-math.pi/2); setz('EK_HALT',246,FAHR/2+.35,-math.pi/2)
    setz('EK_FEIGEN',283,FAHR/2+.72); setz('P_mann2',283.3,FAHR/2+1.5,-math.pi/2)
    setz('EK_MUETZEN',352,FAHR/2-1.1,.05,.0); setz('P_mann1',354.4,FAHR/2-1.2,math.pi,.0)
    for s,o in((240,R+4),(251,R+5.5),(276,R+4.5),(305,R+5)): setz(f'EK_PALME_{r.randrange(2)}',s,o,r.uniform(0,6),0,W,r.uniform(.9,1.15))
    for s in(379,386,394,402): setz(f'BAUM_{r.randrange(3)}',s,-R-3.2-r.random()*2,r.uniform(0,6),0,W,r.uniform(2.,2.5))
    setz('BAUM_1',330,FAHR/2+.9,1.,.15,W,1.45); setz('BAUM_2',216,FAHR/2+.9,2.,.15,W,1.5); setz('BAUM_0',222,R+2.2,2.,.15,W,1.9)
    if os.environ.get('VERKEHR','1')=='1': # nur fuer Standbilder; im Spiel faehrt der Verkehr selbst
        F=['#d8d8d4','#1b1c1e','#a9abac','#701814','#6d7073']
        for s,o,m in((321,.9,'CAR_RTAXI'),(374,1.0,'CAR_MIKRO'),(343,-1.3,'CAR_RUND2'),(361,.9,'CAR_RTAXI'),(383,-.4,'CAR_MIKRO'),(398,1.9,'CAR_LIMO'),(259,.9,'CAR_TAXI'),(272,1.6,'CAR_MIKRO'),(331,.6,'CAR_MIKRO'),(244,-1.,'CAR_RUND2'),(420,.4,'CAR_RUND')): setz(m,s,o,math.pi+r.uniform(-.04,.04),0,h(F[0] if m=='CAR_MIKRO' else r.choice(F)))
