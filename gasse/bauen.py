"""Gasse in Gheit El-Enab: echte Strassen und Grundrisse aus der Karte, Fassaden nachempfunden. python bauen.py -> out/gasse.blend"""
import sys,os,math,random,json,time
HG=os.path.dirname(os.path.abspath(__file__)); HC=HG+'/../corniche'; sys.path[:0]=[HG,HC]
import bpy,shapely
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from mathutils import Matrix,Vector
import signs,ekbal_echt as EE,meer,echt,mats,modules,gmats,schrift,tuktuk2 as tuktuk,autos,autorund,mikrobus,cars2,leute,props,leben as leben_
from modules import reveal,room,casement,shutter
from mb import MB
from city import City,tri,sweep
# Ort: Ursprung, Karte, Hauptstrasse (Kartenmeter), Lage des Tuktuks darauf, Anteil verputzter Haeuser
ORTE={'gasse':((-4222,5262),'karte.json',[-4274,5148,-4263,5165,-4243.8,5212.7,-4227,5250.7,-4210.5,5291.5,-4193.5,5333],74.,.6),
 'sultan':((-4705,4511),'karte_sultan.json',None,96.,.92),
 'ekbal':((2385,-2535),'karte_ekbal.json','شارع الاقبال',150.,1.)}
ORT=sys.argv[1] if len(sys.argv)>1 and sys.argv[1] in ORTE else 'gasse'; (OX,OZ),KARTE,WEG,START,PUTZ=ORTE[ORT]; D=json.load(open(HG+'/'+KARTE)); EK=ORT=='ekbal'; P=lambda r:[(r[i]-OX,OZ-r[i+1]) for i in range(0,len(r),2)]
WF,WH=1.1,1.35; TF,TH=1.05,2.25; GF=4.35; FH=3.0; BW=3.3; HD=(1.35,2.75); FAHR=9.; GEHW=1.9
def lager(name,fn):
    # fertige Fahrzeuge zwischenspeichern, gueltig solange sich die Quelltexte nicht aendern
    import hashlib,pickle; k=hashlib.sha1(b''.join(open(f'{HG}/{f}.py','rb').read() for f in(('mikrobus','autos') if 'MIKRO' in name else ('autos','autorund','tuktuk2','tuktuk')))+name.encode()).hexdigest()[:12]; p=f'{HG}/out/lager/{name}_{k}.pkl'; os.makedirs(HG+'/out/lager',exist_ok=True)
    if os.path.exists(p): b=MB(); b.v,b.f,b.m,b.sm,b.mats=pickle.load(open(p,'rb')); return b
    b=fn(); pickle.dump((b.v,b.f,b.m,b.sm,b.mats),open(p,'wb')); return b
def bauteile():
    modules.EINR=leben_.einrichtung if EK else None; M=modules.build(); R=random.Random(8)
    def mk(n,f,bv=.0): b=MB(); f(b); M[n]=(b,bv)
    from modules import balcony
    for c in('green','brown','blue'):
        mt='shut_'+c
        def off(b): reveal(b,WF,WH,0,d=.22); casement(b,WF,WH,0,y=-.15,mat=mt); room(b,WF,WH,0,d=.22,cur=1); [shutter(b,*((sd*WF/2,sd*WF/2+.54) if sd>0 else(-WF/2-.54,-WF/2)),.01,WH-.01,.05,mt,ang=sd*.12,hinge=sd*WF/2) for sd in(-1,1)]; b.box(-WF/2-.1,0,-.07,WF/2+.1,.1,0,'concrete')
        def zu(b): reveal(b,WF,WH,0,d=.22); shutter(b,-WF/2+.01,-.004,.01,WH-.01,-.06,mt); shutter(b,.004,WF/2-.01,.01,WH-.01,-.06,mt); b.quad((-WF/2,-.2,0),(WF/2,-.2,0),(WF/2,-.2,WH),(-WF/2,-.2,WH),'room'); b.box(-WF/2-.1,0,-.07,WF/2+.1,.1,0,'concrete')
        def tu(b): reveal(b,TF,TH,0,d=.22); casement(b,TF,TH,0,y=-.15,mat=mt,solid=.8,bars=(.55,.78)); room(b,TF,TH,0,d=.22,cur=1)
        def tz(b): reveal(b,TF,TH,0,d=.22); shutter(b,-TF/2+.01,-.004,.01,TH-.01,-.06,mt); shutter(b,.004,TF/2-.01,.01,TH-.01,-.06,mt); b.quad((-TF/2,-.2,0),(TF/2,-.2,0),(TF/2,-.2,TH),(-TF/2,-.2,TH),'room')
        mk('HW_auf_'+c,off); mk('HW_zu_'+c,zu); mk('HT_auf_'+c,tu); mk('HT_zu_'+c,tz)
    def al(b):
        reveal(b,WF,WH,0,d=.2); X=WF/2; f=.04; y=-.12
        for q in((-X,0,-X+f,WH),(X-f,0,X,WH),(-X+f,WH-f,X-f,WH),(-X+f,0,X-f,f),(-.02,f,.02,WH-f)): b.box(q[0],y-.03,q[1],q[2],y+.03,q[3],'alu')
        b.quad((-X+f,y,f),(X-f,y,f),(X-f,y,WH-f),(-X+f,y,WH-f),'glass'); room(b,WF,WH,0,d=.2,cur=2); b.box(-X-.08,0,-.06,X+.08,.08,0,'concrete')
    mk('HW_alu',al)
    def git(b):
        al(b); X=WF/2+.04
        for k in range(8): x=-X+2*X*k/7; b.tube([(x,.09,-.03),(x,.09,WH+.03)],.008,'iron',5)
        for z in(-.0,.45,.9,WH): b.tube([(-X,.09,z),(X,.09,z)],.009,'iron',5); [b.tube([(s*X,0,z),(s*X,.09,z)],.009,'iron',5) for s in(-1,1)]
    mk('HW_gitter',git)
    def bal(b,k):
        w,d=2.75,.95; X=w/2; b.box(-X,0,-.15,X,d,0,'concrete')
        if k in('ziegel','putz'): m='ziegel' if k=='ziegel' else 'plaster'; b.box(-X,d-.1,0,X,d,.88,m); b.box(-X,0,0,-X+.1,d-.1,.88,m); b.box(X-.1,0,0,X,d-.1,.88,m); b.box(-X-.02,d-.13,.88,X+.02,d+.03,.95,'concrete')
        if k=='eisen':
            for z in(.1,.5,.95): b.tube([(-X+.02,.0,z),(-X+.02,d-.03,z),(X-.02,d-.03,z),(X-.02,0,z)],.013,'iron',5)
            for i in range(20): x=-X+.02+(w-.04)*i/19; b.tube([(x,d-.03,0),(x,d-.03,.95)],.008,'iron',5)
            for i in range(5): z=.1+.4*(i%2); x=-X+.35+i*.5; b.tube([(x+.1*math.cos(a),d-.03,.72+.1*math.sin(a)) for a in[j/10*math.tau for j in range(11)]],.007,'iron',4)
        if k=='blech':
            b.box(-X,d-.04,0,X,d,1.02,'blech'); b.box(-X,0,0,-X+.03,d,1.02,'blech'); b.box(X-.03,0,0,X,d,1.02,'blech'); [b.box(x-.03,d-.08,0,x+.03,d-.03,2.5,'wood_brown') for x in(-X+.05,X-.05)]; b.cbox(0,.52,2.55,w+.2,1.25,.03,'blech',rx=-.12)
    for k in('ziegel','putz','eisen','blech'): mk('HB_'+k,lambda b,k=k: bal(b,k))
    def wash(b,seed):
        r=random.Random(seed); w=2.7
        for q in range(3): b.tube([(-w/2,1.0+q*.13,.82),(0,1.0+q*.13,.78),(w/2,1.0+q*.13,.82)],.004,'pvc',4)
        for sx in(-w/2,w/2): b.tube([(sx,.9,.82),(sx,1.35,.82)],.012,'iron',5)
        x=-w/2+.08
        while x<w/2-.35:
            ww=r.uniform(.25,.7); hh=r.uniform(.45,1.0); y=1.0+.13*r.randrange(3); n=7; v=[]
            for i in range(n+1): xx=x+ww*i/n; v+=[(xx,y+.01,.8),(xx,y+.035*math.sin(i*1.7+x*3),.8-hh*.5),(xx,y+.06*math.sin(i*1.3+x*5),.8-hh+.02*math.sin(i*2))]
            b.add(v,[f for i in range(n) for f in((3*i+1,3*i+4,3*i+3,3*i),(3*i+2,3*i+5,3*i+4,3*i+1))],r.choice(('cloth0','cloth1','cloth2','cloth3','wimpel4','wimpel5','curtain','cloth1')),True); x+=ww+r.uniform(.04,.2)
    for i in range(3): mk(f'WAESCHE_{i}',lambda b,i=i: leben_.leine(b,i+4,2.7,1.0,.8) if EK else wash(b,i))
    if EK: [mk('WASH'+('_%d'%i if i else ''),lambda b,i=i: leben_.leine(b,i,3.0,1.45,.93)) for i in range(4)]; mk('AC_W',leben_.klima); [M.update({q:(M[q][0],0)}) for q in('SHOP_glass','SHOP_cafe')]
    def tuer(b,m):
        w,h=HD; X=w/2; reveal(b,w,h,0,'stone',.3); y=-.2; b.box(-X,y-.03,.15,X,y+.02,h,m); b.box(-X,-.3,0,X,.25,.15,'stone')
        for s in(-1,1): 
            for z0,z1 in((.35,1.05),(1.2,2.2)): b.box(s*X/2-.24,y+.02,z0,s*X/2+.24,y+.035,z1,m); 
            for i in range(6): x=s*X/2-.2+i*.08; b.tube([(x,y+.05,1.25),(x,y+.05,2.15)],.007,'wood_brown',5)
        b.box(-.015,y+.02,.15,.015,y+.04,h,'iron'); b.lathe([(.0,-.03),(.03,0),(0,.03)],'chrome',10,(.08,y+.07,1.15))
    for c in('gruen','blau','braun'): mk('HAUSTUER_'+c,lambda b,c=c: tuer(b,'tuer_'+c))
    for i in range(len(schrift.NAMEN)): mk(f'NAME_{i:02}',lambda b,i=i:(b.box(-.41,0,0,.41,.018,.31,'sign_side',skip='f'),b.quad((.4,.02,.005),(-.4,.02,.005),(-.4,.02,.305),(.4,.02,.305),f'name_{i:02}')))
    for i in range(len(schrift.WAND)): mk(f'WAND_{i}',lambda b,i=i:b.quad((1.,.012,0),(-1.,.012,0),(-1.,.012,.5),(1.,.012,.5),f'wand_{i}'))
    def mast(b):
        b.lathe([(.16,0),(.16,.3),(.1,.35),(.085,3),(.065,8.2),(0,8.25)],'iron',12); b.tube([(0,0,7.6),(.6,0,7.95),(1.5,0,8.05)],.028,'iron',6); b.box(1.35,-.12,7.97,1.95,.12,8.09,'lamp_metal'); b.box(1.4,-.09,7.95,1.9,.09,7.975,'lamp'); b.box(-.45,-.05,7.1,.45,.05,7.2,'wood_brown'); [b.lathe([(.03,7.2),(.045,7.24),(.03,7.32),(0,7.33)],'pvc',8,(x,0,0)) for x in(-.4,-.15,.15,.4)]; b.box(-.18,.09,1.5,.18,.32,2.1,'alu_dark')
    mk('MAST',mast)
    def stand(b):
        # Falafel-Wagen von Umm Karim
        b.box(-.95,-.42,.32,.95,.42,.86,'edelstahl'); b.box(-1.0,-.46,.86,1.0,.46,.9,'edelstahl'); [b.box(x-.02,y-.02,0,x+.02,y+.02,.32,'iron') for x in(-.8,.8) for y in(-.35,.35)]
        O=b.M; b.M=O@Matrix.Translation((-.5,0,.9)); b.lathe([(.1,.02),(.26,.05),(.33,.14),(.35,.15),(.33,.13),(.25,.07),(.0,.045)],'iron',26); b.lathe([(.3,.105),(0,.106)],'oel',22); r=random.Random(1); [b.lathe([(0,-.022),(.022,-.01),(.027,0),(.022,.012),(0,.022)],'falafel',8,(q*math.cos(a),q*math.sin(a),.115)) for q,a in[(r.uniform(.03,.25),r.uniform(0,6.3)) for _ in range(17)]]; b.M=O
        b.box(.05,-.38,.9,.93,.4,.92,'edelstahl'); [b.box(x-.01,y-.01,.92,x+.01,y+.01,1.35,'alu') for x in(.06,.92) for y in(-.37,.39)]; b.box(.04,-.39,1.35,.94,.41,1.37,'alu'); b.quad((.05,.4,.92),(.93,.4,.92),(.93,.4,1.35),(.05,.4,1.35),'vitrine')
        for q in range(70): x,y=r.uniform(.12,.45),r.uniform(-.28,.3); b.lathe([(0,-.022),(.022,-.01),(.027,0),(.022,.012),(0,.022)],'falafel',7,(x,y,.945+.035*(q%3)))
        for q in range(16): b.lathe([(0,0),(.085,.004),(.092,.012),(.08,.022),(0,.026)],'brot',14,(.7+.012*math.sin(q*5),-.12+.26*(q%2),.925+.026*(q//2)))
        b.lathe([(.12,.92),(.15,1.0),(.145,1.0),(.11,.93)],'cloth2',14,(.02,.2,0)); b.lathe([(.0,.95),(.13,.96)],'leaf',12,(.02,.2,0))
        b.tube([(-.95,-.4,.3),(-.95,-.4,2.35)],.02,'alu',7); n=8; ce=Vector((-.2,-.1,2.85))
        b.tube([(-.95,-.4,2.35),(-.2,-.1,2.6),(-.2,-.1,2.85)],.018,'alu',6)
        b.tube([(-.2,-.1,2.6),(-.15,.0,2.15)],.004,'kabel',4); b.lathe([(0,2.0),(.024,2.02),(.03,2.05),(.014,2.1),(.012,2.15)],'birne',12,(-.15,0,0))
        for i in range(n):
            a,c=i/n*math.tau,(i+1)/n*math.tau; p=[ce+Vector((1.5*math.cos(t),1.5*math.sin(t),-.42)) for t in(a,c)]; m=f'schirm{i%2}'; q=[tuple(p[0]),tuple(p[1])]; k1,k2=[ce+(v-ce)*.55+Vector((0,0,.06)) for v in p]; b.add([tuple(ce),tuple(k1),tuple(k2),*q],[(0,1,2),(1,3,4,2)],m); b.add([*q,tuple(p[1]-Vector((0,0,.16))),tuple(p[0]-Vector((0,0,.16)))],[(0,3,2,1)],m)
    mk('FALAFEL',stand)
    def teetisch(b):
        b.lathe([(.3,.66),(.3,.69),(.0,.695)],'edelstahl',20); b.lathe([(.03,0),(.025,.66)],'iron',8); b.lathe([(.2,0),(.19,.03),(.03,.05)],'iron',14)
        for x,y in((.1,.12),(-.12,-.05),(.05,-.17)): b.lathe([(.024,.695),(.022,.75),(.03,.79)],'glas_tee',10,(x,y,0)); b.lathe([(.05,.694),(.055,.7)],'pvc',12,(x,y,0))
    mk('TEETISCH',teetisch)
    if EK:
        alexteile(mk); EE.teile(mk,FH); mk('SHOP_burger',lambda b:EE.burger(b,modules.SH,None)); [mk(f'EK_PALME_{i}',lambda b,i=i:EE.palm(b,i)) for i in range(2)]; meer.teile(mk); mk('EK_FEN',lambda b:(b.box(-.62,.0,-.06,.62,.1,0,'trim'),b.box(-.55,.005,0,.55,.02,1.25,'glas_bronze'),*[b.box(x-.03,0,0,x+.03,.05,1.25,'alu') for x in(-.55,0,.55)],b.box(-.55,0,1.2,.55,.05,1.27,'alu'),b.box(-.55,0,0,.55,.05,.06,'alu')))
    return M
def alexteile(mk):
    """Typische Teile an Alexandriner Wohnhaeusern (nach freien Fotos aus der Stadt, nicht von einem bestimmten Haus): Erker mit getoentem Glas, Balkonmarkisen, Konsolen, Rollladenkaesten"""
    def erker(b,bogen):
        w,d,h=2.5,.8,FH; X=w/2; F=.42
        v=[(-X,0),(-X,d-F),(-X+F,d),(X-F,d),(X,d-F),(X,0)]
        for z0,z1,m,e in((0,.95,'plaster',0),(2.45,h,'plaster',0),(.88,.97,'trim',.04),(2.42,2.5,'trim',.04)):
            p=[(x*(1+e/X),y+e if y else 0) for x,y in v]; n=len(p); b.add([(x,y,z0) for x,y in p]+[(x,y,z1) for x,y in p],[(i+1,i,n+i,n+i+1) for i in range(n-1)]+[tuple(range(n)),tuple(range(2*n-1,n-1,-1))],m)
        for i in range(5):
            (x0,y0),(x1,y1)=v[i],v[i+1]; k=3 if i==2 else 1; b.quad((x1,y1-.05,.95),(x0,y0-.05,.95),(x0,y0-.05,2.45),(x1,y1-.05,2.45),'glas_bronze')
            for j in range(k+1): t=j/k; x,y=x0+(x1-x0)*t,y0+(y1-y0)*t; b.box(x-.035,y-.08,.95,x+.035,y,2.45,'alu_bronze')
        b.box(-X+.05,.02,1.95,X-.05,d-.1,1.99,'alu_bronze')
        if bogen: b.add([(q*math.cos(a)*X*.72,d+.012,1.2+q*math.sin(a)*1.6) for a in[j/14*math.pi for j in range(15)] for q in(1.,.9)],[(2*j,2*j+2,2*j+3,2*j+1) for j in range(14)],'trim')
    mk('EK_ERKER_0',lambda b:erker(b,0)); mk('EK_ERKER_1',lambda b:erker(b,1))
    def markise(b,m,roll):
        X=1.55; a=(.1,2.72); c=(1.72,1.95) if not roll else (1.42,1.3); n=16
        for i in range(n):
            x0,x1=-X+2*X*i/n,-X+2*X*(i+1)/n; mt=m if i%2 else 'mark_hell'; k=6; v=[]
            for j in range(k+1): t=j/k; y=a[0]+(c[0]-a[0])*t; z=a[1]+(c[1]-a[1])*t-.09*math.sin(math.pi*t); v+=[(x0,y,z),(x1,y,z)]
            b.add(v,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(k)],mt,True); b.quad((x1,c[0],c[1]),(x0,c[0],c[1]),(x0,c[0],c[1]-.2+.03*(i%2)),(x1,c[0],c[1]-.2+.03*(i%2)),mt)
        for sx in(-X+.02,X-.02): b.tube([(sx,1.3,1.0),(sx,c[0],c[1])],.012,'iron',5)
        b.tube([(-X,c[0],c[1]),(X,c[0],c[1])],.014,'iron',5)
    for i,m in enumerate(('mark_gruen','mark_blau','mark_rost')): mk(f'EK_MARK_{i}',lambda b,m=m,i=i:markise(b,m,i==1))
    def konsole(b): b.prism([(0,0),(.1,0),(.18,.12),(.2,.24),(.42,.32),(.62,.36),(.62,.46),(0,.46)],-.1,.1,'trim')
    mk('EK_KONS',konsole)
    def reklame(b,m):
        b.box(.12,-.07,0,1.0,.07,1.5,'sign_side'); b.box(0,-.02,.25,.12,.02,.3,'iron'); b.box(0,-.02,1.2,.12,.02,1.25,'iron')
        for y,k in((.075,1),(-.075,-1)): b.quad(*[(.15,y,.05),(.97,y,.05),(.97,y,1.45),(.15,y,1.45)][::-k],m); [b.quad(*[(.27,y*1.05,z),(.85,y*1.05,z),(.85,y*1.05,z+.12),(.27,y*1.05,z+.12)][::-k],'sign_side') for z in(.3,.55,1.0)]
    for i,m in enumerate(('rek_rot','rek_blau','rek_gelb','rek_gruen')): mk(f'EK_REK_{i}',lambda b,m=m:reklame(b,m))
def ek_fassade(c,b,F,P_,loch,r,seed,stil,k,nb,f,fl,x0,xc,z0,z1,m,sc,haupt):
    """Ein Fassadenfeld. stil 0: Betonhaus der 60er/70er mit Balkonbaendern, 1: Neubau mit Erkern, 2: aelteres Haus mit Laeden und Eisenbalkonen"""
    t=r.random(); wm_,dm_=modules.WM,modules.DM; breit=lambda n,d,z:(loch(x0,x0+BW,z0,z1,(xc-d[0]/2,xc+d[0]/2,z0+z,z0+z+d[1]),m),P_(n,xc,z0+z)); rs=random.Random(seed*31+k); sym=min(k,nb-1-k)
    def leben(d): # Bewohner: Markisen, Waesche, Klimageraete
        q=r.random()
        if q<.17: P_(f'EK_MARK_{seed%3 if r.random()<.6 else r.randrange(3)}',xc,z0)
        elif q<.36: P_(('WASH','WASH_1','WASH_2','WASH_3')[(seed*7+k*3+f*5)%4],xc,z0+.05)
        if r.random()<.45: P_('AC',xc+r.choice((-1.15,1.15)),z0+2.15) if r.random()<.5 else P_('AC',xc+r.choice((-1.05,1.05)),z0+.02,0)
    if stil==0:
        if (sym+seed)%3!=2 or nb<3: breit(('DM_a','DM_b')[t<.3],dm_,.05); P_('BM_box' if t>.72 else 'BM_wall' if (seed//3)%3 else 'BM_rail',xc,z0+.02); t<=.72 and leben(1)
        else: breit(('WM_a','WM_b','WM_c','WM_d')[int(t*4)],wm_,.95); r.random()<.6 and P_('AC',xc+r.choice((-1.1,1.1)),z0+.3)
    elif stil==1:
        if sym%2==(seed%2) or nb==1: Qw=b.quad((x0+BW,0,z0),(x0,0,z0),(x0,0,z1),(x0+BW,0,z1),m); P_(f'EK_ERKER_{int(f==fl-1)}',xc,z0); r.random()<.3 and P_('AC',xc+r.choice((-1.5,1.5)),z0+.1)
        else: breit('DM_a',dm_,.05); P_('BM_wall' if seed%4 else 'BM_rail',xc,z0+.02); leben(1)
    else:
        if (k+seed)%2 or nb==1: loch(x0,x0+BW,z0,z1,(xc-TF/2,xc+TF/2,z0+.05,z0+.05+TH),m); P_(('HT_auf_' if t<.6 else 'HT_zu_')+sc,xc,z0+.05); P_('HB_eisen' if seed%3 else 'HB_putz',xc,z0+.02); [P_('EK_KONS',xc+q,z0-.6) for q in(-1.05,1.05)] if f else None; r.random()<.3 and P_(f'WAESCHE_{r.randrange(3)}',xc,z0+.1)
        else: loch(x0,x0+BW,z0,z1,(xc-WF/2,xc+WF/2,z0+1.,z0+1.+WH),m); P_(('HW_auf_' if t<.5 else 'HW_zu_')+sc,xc,z0+1.); r.random()<.5 and P_('AC',xc+r.choice((-1.,1.)),z0+.25)
SI=[0]; FEST=set()
def ek_farben():
    from mats import simple,h,glass; leben_.farben(simple,h)
    simple('alu_bronze',h('#4a3526'),.4,.5); simple('mark_hell',h('#d9cfb8'),.9); simple('spur',h('#b9b6aa'),.85,noise=.6,sc=9); simple('mark_gruen',h('#3f6b4e'),.9); simple('mark_blau',h('#3d5f80'),.9); simple('mark_rost',h('#a2542f'),.9)
    simple('glas_bronze',h('#2c2a29'),.08,.0,noise=.05)
    for n,c in(('rot','#b3201c'),('blau','#1d4f9a'),('gelb','#e0a81c'),('gruen','#1c7a48')): simple('rek_'+n,h(c),.45,noise=.12)
def schild():
    SI[0]+=1
    if EK: import signs; E9=[signs.E0+i for i in range(len(signs.EKBAL))]+[1,4,9,14]; return E9[SI[0]*7%len(E9)]
    return [i for i in range(15) if i not in(3,6,11,12)][SI[0]*4%11]
FP_FREI=lambda m,o:True
def haus(c,poly,fl,seed,road,names,detail=True):
    r=random.Random(seed); pg=shapely.geometry.polygon.orient(Polygon(poly).simplify(.35)); poly=list(pg.exterior.coords)[:-1]; n=len(poly); top=GF+fl*FH; b=MB(); col=mats.h(r.choice(('#d8c39a','#c98f6a','#b9c4b4','#d9cdb8','#9fb4c4','#d4a24e','#c7b7a2','#cfae9a','#b7a486'))); zg=r.choice(('ziegel','ziegel','ziegel2')); verputzt=r.random()<PUTZ; bis=fl if r.random()<.55 else r.randint(1,max(1,fl-1)); sc=r.choice(('green','brown','blue')); tc=r.choice(('gruen','blau','braun')); hb=r.choice(('ziegel','putz','eisen','eisen','blech')); sg=r.randrange(15)
    if EK: col=mats.h(r.choice(('#d9cbb0','#e0d8c8','#cfc3ae','#d6c39c','#c9c6bd','#dcd2bd','#c7b08c','#d8b99a','#bfc2bf','#e2dccf'))); hb=r.choice(('putz','eisen','eisen','putz','putz')); bis=fl; sc=r.choice(('brown','brown','green')); fla=pg.area; stil=(2 if fl<=5 else r.choice((0,0,1,2)) if fl<=8 else r.choice((0,1,1))); col=mats.h(r.choice((('#a8a49c','#98938a','#bcb7ab','#a69e91','#8f8d88','#b3aa98','#a0a3a2','#8e867b'),('#d8d4ca','#cdc4b3','#bdb3a4','#e0ddd6','#c6b9ab','#b3a898','#cacdca','#c4bbaf'),('#c4b99f','#b3a690','#cdc3ae','#a39783','#bfb7a9','#b8aca0','#a9aea4'))[stil]))
    sp=EE.HAUS.get(seed-6000) if EK else None
    hl=next((g_ for nm_,g_ in names if nm_==WEG),None)
    if sp:
        stil=sp['stil']; col=mats.h(sp['col'])
        if sp.get('ecke'): # runde Hausecke zur Strasse: Ecken abschraegen
            pp=[]
            for i in range(n):
                a_,b_,c_=(Vector(poly[(i+j)%n]) for j in(-1,0,1)); u_,v_=a_-b_,c_-b_; t_=sp['ecke']
                if hl.distance(Point(b_))<13 and min(u_.length,v_.length)>2.4*t_ and u_.angle(v_)<2.2: pp+=[tuple(b_+u_.normalized()*t_),tuple(b_+(u_.normalized()+v_.normalized())*t_*.36),tuple(b_+v_.normalized()*t_)]
                else: pp.append(tuple(b_))
            poly=pp; pg=Polygon(poly); n=len(poly)
        hauptkante=max(range(n),key=lambda i:math.dist(poly[i],poly[(i+1)%n]) if hl.distance(Point((poly[i][0]+poly[(i+1)%n][0])/2,(poly[i][1]+poly[(i+1)%n][1])/2))<FAHR/2+GEHW+3.7 and abs((Vector(poly[(i+1)%n])-Vector(poly[i])).normalized().dot((lambda u,v:Vector((v.x-u.x,v.y-u.y)).normalized())(*(hl.interpolate(hl.project(Point(poly[i]))+q) for q in(-1,1)))))>.8 else 0)
    for i in range(n):
        p,q=Vector(poly[i]),Vector(poly[(i+1)%n]); d=q-p; W=d.length
        if W<.4: continue
        d.normalize(); out=Vector((d.y,-d.x)); X=-d; F=Matrix(((X.x,out.x,0,q.x),(X.y,out.y,0,q.y),(0,0,1,0),(0,0,0,1))); b.M=F; mid=(p+q)/2; dr=road.distance(Point(mid+out*.6)); front=dr<3.2 and W>2.6
        wm=lambda f:'plaster_fuge' if sp and stil==5 else 'plaster' if EK or front and verputzt and f<bis else zg
        Q=lambda a,e,z0,z1,m:b.quad((e,0,z0),(a,0,z0),(a,0,z1),(e,0,z1),m) if e-a>1e-3 and z1-z0>1e-3 else None
        def loch(x0,x1,z0,z1,o,m): a,e,z2,z3=o; Q(x0,a,z0,z1,m); Q(e,x1,z0,z1,m); Q(a,e,z0,z2,m); Q(a,e,z3,z1,m)
        P_=lambda m,x,z,dy=0,ro=0:c.inst.append((m,F@Matrix.Translation((x,dy,z))@Matrix.Rotation(ro,4,'Z'),col))
        nb=int((W-.5)/BW) if front else 0; mg=(W-nb*BW)/2; haupt=EK and dr<1.6 and any(nm_==WEG and g_.distance(Point(mid+out*5.3))<2.2 for nm_,g_ in names)
        plan={}; hl=next((g_ for nm_,g_ in names if nm_==WEG),None)
        lad_=sp and nb and front and (sp.get('seiten',{}).get(i) or (i==hauptkante or sp.get('alle') and W>6) and sp.get('laden'))
        if lad_: # Laeden in echter Reihenfolge, vom Landesinneren zum Meer
            vor=hl.project(Point(q))<hl.project(Point(p)); kk=0
            for name_,nn_,mat_,art_,hoch_ in [(*e_,'plaster','',0) if len(e_)==2 else e_ for e_ in lad_]:
                nn_=min(nn_,nb-kk); K_=[(j if vor else nb-1-j) for j in range(kk,kk+nn_)]; kk+=nn_
                for j in K_: plan[j]=(name_,mat_,art_,hoch_)
                if name_ not in('','TUER') and K_: # Schild ueber alle Achsen des Ladens
                    xc=mg+(sum(K_)/len(K_)+.5)*BW; sx=len(K_)*BW/3.24; sz=min(1.75,1.05+.28*len(K_)); nr=signs.IDX(name_); FEST.add(nr); mt_=lambda z,y,sx,sz:c.inst.append((f'SIGN_{nr:02}',F@Matrix.Translation((xc,y,z))@Matrix.Diagonal((sx,1,sz,1)),col)); mt_(GF+.75,.1,sx*.98,2.1) if hoch_==1 else mt_(3.42,.02,sx*.98,sz)
                    if isinstance(hoch_,str): nr=signs.IDX(hoch_); FEST.add(nr); mt_(GF+.75,.1,sx*.98,2.1)
        for f in range(-1,fl):
            z0,z1=(0,GF) if f<0 else(GF+f*FH,GF+(f+1)*FH); m=wm(max(f,0)); roh=m==zg
            if not nb: 
                Q(0,W,z0,z1,m)
                if roh and detail: k=max(1,round(W/3.6)); [b.box(W*j/k-.15 if 0<j<k else(0 if j==0 else W-.3),0,z0,W*j/k+.15 if 0<j<k else(.3 if j==0 else W),.02,z1,'concrete') for j in range(k+1)] if W>1.2 else None; b.box(0,0,z1-.28,W,.025,z1,'concrete')
                if EK and f>=0 and W>3.4 and FP_FREI(mid,out): # Seiten- und Hofwaende: kleine Fenster, Klimageraete, Fallrohre
                    rs=random.Random(seed*131+i); teil=rs.uniform(2.75,3.3); nk=max(1,int((W-.7)/teil)); rand_=(W-nk*teil)/2; TYP=[rs.choice('FFFFKKB.') for _ in range(nk)]; r2=random.Random(seed*977+i*31+f)
                    if TYP.count('.')==nk: TYP[0]='F'
                    b.box(0,0,z1-.2,W,.018,z1-.02,'trim' if (seed+i)%3 else 'concrete')
                    for k,t_ in enumerate(TYP): # je Achse gleich bis nach oben: Fenster, Kueche mit Waescheleine, Bad
                        xc=rand_+teil*(k+.5)
                        if t_=='F': P_('EK_FEN',xc,z0+1.); r2.random()<.40 and P_('AC',xc+.95,z0+.42)
                        elif t_=='K': P_('EK_FEN',xc-.3,z0+1.); r2.random()<.22 and P_(f'WASH_{r2.randrange(1,4)}',xc-.1,z0-.08,-1.28); r2.random()<.3 and P_('AC',xc+.75,z0+.42)
                        elif t_=='B': b.box(xc-.28,-.02,z0+1.65,xc+.28,.012,z0+2.2,'trim'); b.box(xc-.22,0,z0+1.70,xc+.22,.02,z0+2.15,'sf_dunkel'); [b.box(xc-.22,.02,z0+1.74+q*.1,xc+.22,.035,z0+1.79+q*.1,'sf_stahl') for q in range(4)]
                    if f==0: # Fallrohre mit Abzweigen in jedes Stockwerk
                        for k in range(1,nk,2) if nk>2 else (0,):
                            x=rand_+teil*k+(.0 if nk>2 else .12); pm=rs.choice(('pvc','iron','pvc','concrete')); b.tube([(x,.09,.05),(x,.09,top+.5)],.055,pm,6)
                            for g_ in range(fl): zz=GF+g_*FH+rs.uniform(.35,.5); b.tube([(x+rs.choice((-1,1))*.9,.06,zz+.16),(x,.09,zz)],.032,pm,5)
                        for _ in range(int(W/6)): x=rs.uniform(.4,W-.4); b.tube([(x,.02,top),(x+rs.uniform(-.15,.15),.03,(GF+top)/2),(x+rs.uniform(-.1,.1),.02,GF)],.007,'kabel',3)
                continue
            Q(0,mg,z0,z1,m); Q(W-mg,W,z0,z1,m)
            if roh: [b.box(max(0,min(W-.3,mg+k*BW-.15)),0,z0,max(0,min(W-.3,mg+k*BW-.15))+.3,.02,z1,'concrete') for k in range(nb+1)]
            if roh or f>=0: b.box(0,0,z1-.26,W,.03,z1,'concrete')
            for k in range(nb):
                x0=mg+k*BW; xc=x0+BW/2; t=r.random()
                if f<0:
                    dk=nb//2 if nb>1 else 0
                    if k in plan:
                        nm_,mm_,ar_,_h=plan[k]
                        if nm_=='TUER': w,h=HD; loch(x0,x0+BW,z0,z1,(xc-w/2,xc+w/2,0,h),m); P_('HAUSTUER_'+tc,xc,0)
                        else: w,h=modules.SH; loch(x0,x0+BW,z0,z1,(xc-w/2,xc+w/2,0,h),mm_); P_(ar_,xc,0)
                    elif sp and stil==4: Q(x0,x0+BW,z0,z1,m)
                    elif sp and stil==8: EE.fassade(P_,loch,b,r,seed,stil,k,nb,f,fl,x0,xc,z0,z1,m,BW,modules.WM,modules.DM,WF,WH) # Schulen haben keine Laeden
                    elif k==dk and (nb>1 or r.random()<.5): w,h=HD; loch(x0,x0+BW,z0,z1,(xc-w/2,xc+w/2,0,h),m); P_('HAUSTUER_'+tc,xc,0)
                    elif t<(.93 if haupt else .5 if EK else .62): w,h=modules.SH; loch(x0,x0+BW,z0,z1,(xc-w/2,xc+w/2,0,h),m); P_('SHOP_roll' if t<(.14 if EK else .32) else 'SHOP_glass' if t<(.62 if EK else .46) else 'SHOP_cafe',xc,0); haupt and r.random()<.42 and P_(f'EK_REK_{r.randrange(4)}',x0+.1,GF+r.uniform(-.1,1.2),0,math.pi/2); P_('SIGN_%02d'%schild(),xc,3.58) if t>.12 else None; P_('AWN_%d'%r.randrange(2),xc,3.5) if t>.5 else None
                    else: loch(x0,x0+BW,z0,z1,(xc-WF/2,xc+WF/2,1.45,1.45+WH),m); P_('HW_gitter',xc,1.45); P_(f'WAND_{r.randrange(4)}',xc,.8) if r.random()<(0 if EK else .45) else None
                elif EK and f==0 and k in plan and plan[k][3]: Q(x0,x0+BW,z0,z1,plan[k][1])
                elif EK and stil>2: EE.fassade(P_,loch,b,r,seed,stil,k,nb,f,fl,x0,xc,z0,z1,m,BW,modules.WM,modules.DM,WF,WH)
                elif EK: ek_fassade(c,b,F,P_,loch,r,seed,stil,k,nb,f,fl,x0,xc,z0,z1,m,sc,haupt)
                else:
                    balk=(k%2==(seed%2)) if nb>1 else True
                    if balk: loch(x0,x0+BW,z0,z1,(xc-TF/2,xc+TF/2,z0+.05,z0+.05+TH),m); P_(('HT_auf_' if t<.55 else 'HT_zu_')+sc,xc,z0+.05); P_('HB_'+(hb if EK or r.random()<.75 else r.choice(('ziegel','eisen','blech'))),xc,z0+.02); P_(f'WAESCHE_{r.randrange(3)}',xc,z0+.1) if r.random()<(.16 if EK else .5) else None
                    else: loch(x0,x0+BW,z0,z1,(xc-WF/2,xc+WF/2,z0+1.,z0+1.+WH),m); P_('HW_alu' if t<(.55 if EK else .25) else('HW_auf_' if t<.6 else 'HW_zu_')+sc,xc,z0+1.); P_('AC',xc+r.choice((-.9,.9)),z0+.25) if r.random()<(.5 if EK else .22) else None
        if front:
            for x in(.25,W-.35): 
                if r.random()<.6: b.tube([(x,.08,.1),(x,.08,top)],.05,'pvc' if r.random()<.6 else 'iron',7)
            for k in range(r.randint(1,3)): z=r.uniform(3.9,4.3)+k*.05; b.tube([(W*j/8,.05+.01*k,z-.12*math.sin(math.pi*(j%4)/4)) for j in range(9)],.009,'kabel',4)
            best=None
            for nm,g in names:
                if g.distance(Point(mid+out*3.5))<4.2:
                    v=g.interpolate(g.project(Point(mid))+.5); u=g.interpolate(g.project(Point(mid))); dd=Vector((v.x-u.x,v.y-u.y)); 
                    if dd.length>.1 and abs(dd.normalized().dot(d))>.85: best=nm; break
            if best in schrift.NAMEN and (r.random()<.7): P_('NAME_%02d'%schrift.NAMEN.index(best),W-.75 if r.random()<.5 else .75,3.95 if W<6 else 2.95)
        # Dachrand: Saeulen mit herausstehendem Eisen (typisch fuer weiteren Ausbau)
        b.box(0,-.12,top,W,0,top+r.choice((.25,.9)),'plaster' if EK else zg)
        if EK and front: # Gesims, Sockel aus Stein, Rohre, haengende Kabel
            b.box(-.05,0,top-.12,W+.05,.28 if stil else .12,top+.06,'trim'); b.box(-.02,0,GF-.2,W+.02,.1,GF+.04,'trim')
            if stil==1: [b.box(max(0,mg+j*BW-.09),0,GF,min(W,mg+j*BW+.09),.07,top,'trim') for j in range(0,nb+1,2)]
            for j in range(int(W/5)): x=r.uniform(.3,W-.3); b.tube([(x,.03,r.uniform(3,5)),(x+.1,.03,(GF+top)/2),(x,.03,top-r.uniform(0,3))],.008,'kabel',4)
        if r.random()<(.12 if EK else .6) and detail:
            k=max(1,round(W/3.6))
            for j in range(k+1): x=min(W-.3,max(0,W*j/k-.15)); b.box(x,-.3,top,x+.3,0,top+.75,'concrete'); [b.tube([(x+a,-.3+e,top+.7),(x+a+.01,-.3+e,top+1.45)],.008,'rost',4) for a in(.05,.25) for e in(.05,.25)]
    b.M=Matrix.Identity(4); tri(b,pg,top+.02,'roof'); inn=pg.buffer(-1.6)
    if not inn.is_empty:
        cc=inn.representative_point(); b.box(cc.x-1.3,cc.y-1.3,top,cc.x+1.3,cc.y+1.3,top+2.4,zg); x0,y0,x1,y1=pg.bounds
        for _ in range(5):
            x,y=r.uniform(x0,x1),r.uniform(y0,y1)
            if inn.contains(Point(x,y)): c.put(r.choice(('DISH','DISH','TANK')),x,y,top,r.uniform(-.3,.3)+math.pi*.8,col)
    me=b.mesh(f'haus_{seed}',0); c.big.append((me,col)); return pg,top
def weg(E,name,V):
    """Hauptstrasse aus allen Stuecken mit diesem Namen, von Norden nach Sueden"""
    from shapely.ops import linemerge
    m=linemerge([l for _,_,l,n in E if n==name]).intersection(V); m=max(getattr(m,'geoms',[m]),key=lambda g:g.length); return m if m.coords[0][1]>m.coords[-1][1] else LineString(m.coords[::-1])
def ekmat():
    from mats import N,h; from PIL import Image,ImageDraw
    f=HG+'/tex/laub.png'
    if not os.path.exists(f):
        r=random.Random(5); im=Image.new('RGBA',(1024,1024),(40,70,24,0)); d=ImageDraw.Draw(im)
        for i in range(150):
            x,y=512+r.gauss(0,185),512+r.gauss(0,185); a=r.uniform(0,6.28); L=r.uniform(70,125); w=L*.22; g=r.uniform(.55,1.15); p=[]
            for k in range(17): t=k/8 if k<=8 else (16-k)/8; q=math.sin(math.pi*min(1,t*1.02)**.8)*w*(1 if k<=8 else -1); p.append((x+math.cos(a)*t*L-math.sin(a)*q,y+math.sin(a)*t*L+math.cos(a)*q))
            d.polygon(p,fill=(int(52*g),int(92*g),int(30*g),255)); d.line([p[0],p[8]],fill=(int(95*g),int(125*g),int(60*g),255),width=3)
        im.save(f)
    s=N('laub'); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=bpy.data.images.load(f,check_existing=True)); p=s.pbr(s.mix(.3,t.outputs[0],h('#46562f')),.45); s.t.links.new(t.outputs[1],p.inputs['Alpha']); mats.simple('kalk',h('#cfcabb'),.8,noise=.4,sc=6); mats.simple('rinde',h('#5d4f3f'),.9,noise=.6,sc=20)
    # Gehweg: glatter grauer Zementestrich mit groben Fugen, wie in den Videobildern der Strasse
    s=N('gehweg'); g=s.geo(); c=s.tex('dirty_concrete','diff',2.4); c=s.mix(1,c,(1.12,1.09,1.02,1),'MULTIPLY'); c=s.mix(.35,c,h('#a19c91')); st=s.ramp(s.noise(g,.8,9,.75),.42,.72); c=s.mix(s.math('MULTIPLY',st,.35),c,h('#8f8571')); fl=s.ramp(s.noise(g,1.1,6,.65),.62,.72); c=s.mix(s.math('MULTIPLY',fl,.4),c,h('#48423a')); s.pbr(c,s.math('ADD',.7,s.math('MULTIPLY',st,.2)))
def strasse(C,E,V,FP,noise,bett=None):
    """Asphalt, Bordstein (schwarz-weiss gestrichen) und Gehweg; gibt die Bodenhoehe zurueck"""
    fahr=unary_union([l.buffer(w/2 if c<=4 else w/2-.5 if c<8 else w/2+.4) for c,w,l,_ in E]).buffer(-1.2).buffer(1.2).buffer(2.2).buffer(-2.2).intersection(V); geh=V.difference(fahr); geh=geh.difference(bett) if bett else geh; BP=shapely.prepared.prep(bett.buffer(.12)) if bett else None; PR=shapely.prepared.prep(fahr); h=lambda x,y:.02*noise.noise((x*.2,y*.2,1.))+.008*noise.noise((x*1.1,y*1.1,4.)); hz=lambda x,y:h(x,y) if PR.contains(Point(x,y)) else .15
    x0,y0,x1,y1=V.bounds; st=1.; g=MB(); ix={}; vs=[]; fs=[]; nah=shapely.prepared.prep(fahr.buffer(1.5))
    def vi(i,j):
        if (i,j) not in ix: x,y=x0+i*st,y0+j*st; ix[i,j]=len(vs); vs.append((x,y,h(x,y)))
        return ix[i,j]
    for i in range(int((x1-x0)/st)):
        for j in range(int((y1-y0)/st)):
            if nah.contains(Point(x0+(i+.5)*st,y0+(j+.5)*st)): fs.append((vi(i,j),vi(i+1,j),vi(i+1,j+1),vi(i,j+1)))
    g.add(vs,fs,'asphalt',True); C.big.append((g.mesh('gassenboden',0),(1,1,1,1))); b=MB(); in_=geh.buffer(-.16); VI=shapely.prepared.prep(V.buffer(-.3))
    for z in getattr(in_,'geoms',[in_]):
        if z.geom_type=='Polygon' and z.area>.5: tri(b,z.simplify(.03),.15,'gehweg')
    for z in getattr(fahr,'geoms',[fahr]):
        for ring in (z.exterior,*z.interiors):
            L=ring.length; n=max(3,int(L/.45)); p=[ring.interpolate(L*i/n) for i in range(n+1)]; sg=1
            for i in range(n):
                a,c=Vector((p[i].x,p[i].y)),Vector((p[i+1].x,p[i+1].y)); d=c-a
                if d.length<.05 or not VI.contains(Point(a)) or (BP and BP.contains(Point((a+c)/2))): continue
                d.normalize(); o=Vector((d.y,-d.x)); m_=a+(c-a)/2+o*.1
                if PR.contains(Point(m_)): o=-o
                q=[a,c,c+o*.17,a+o*.17]; k=.158; b.add([(v.x,v.y,-.05) for v in q[:2]]+[(q[0].x+o.x*.02,q[0].y+o.y*.02,k),(q[1].x+o.x*.02,q[1].y+o.y*.02,k)]+[(v.x,v.y,k) for v in q[2:]],[(0,1,3,2),(2,3,4,5)] if o.dot(Vector((d.y,-d.x)))<0 else [(1,0,2,3),(3,2,5,4)],('kerb_b' if EK and EE.Q(p[i])<EE.VICT[1]+4 else 'kerb_a') if i//2%2 else 'kerb_b')
    if EK: # zwei gestrichelte weisse Spurlinien, abgefahren (Videobilder)
        r=random.Random(5); l=E[-1][2]; s0=7.
        while s0<l.length-6:
            for o_ in(-1.5,1.5):
                if r.random()<.14: continue
                P2=[l.interpolate(s0+t+(1.2 if o_>0 else 0)) for t in(0,.6,1.2,1.8,2.4)]; Q2=[]
                for i_,p_ in enumerate(P2): a_,b_=P2[max(0,i_-1)],P2[min(4,i_+1)]; d_=Vector((b_.x-a_.x,b_.y-a_.y)).normalized(); n_=Vector((-d_.y,d_.x)); Q2.append([(p_.x+n_.x*e,p_.y+n_.y*e) for e in(o_-.06,o_+.06)])
                if not all(PR.contains(Point(q)) and VI.contains(Point(q)) for z in Q2 for q in z): continue
                for i_ in range(4): (a1,a2),(b1,b2)=Q2[i_],Q2[i_+1]; b.quad(*[(x_,y_,h(x_,y_)+.014) for x_,y_ in(a1,b1,b2,a2)],'spur')
            s0+=6.
    C.big.append((b.mesh('gehweg',0),(1,1,1,1))); return hz
def baum(seed):
    """Strassenbaum (Ficus): Stamm mit weissem Kalkanstrich unten, geschnittene runde Krone aus Blattbueschel-Karten"""
    r=random.Random(seed); b=MB(); hh=2.5+r.random()*.5; b.lathe([(.16,0),(.13,.3),(.12,1.1)],'kalk',10); b.lathe([(.12,1.1),(.105,1.9),(.1,hh)],'rinde',10); k=[]
    for i in range(6): a=i*1.05+r.random(); e=Vector((math.cos(a)*(.7+r.random()*.5),math.sin(a)*(.7+r.random()*.5),hh+.7+r.random()*.8)); b.tube([(0,0,hh-.25),tuple(e*.5+Vector((0,0,hh*.52))),tuple(e)],.04,'rinde',5)
    ku=[Vector((math.cos(i*1.05+.3)*r.uniform(.75,1.35),math.sin(i*1.05+.3)*r.uniform(.75,1.35),hh+r.uniform(.5,1.7))) for i in range(6)]+[Vector((r.uniform(-.3,.3),r.uniform(-.3,.3),hh+r.uniform(1.6,2.2)))]; kr=[r.uniform(.65,1.05) for _ in ku]
    for i in range(520):
        u=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized(); q=r.uniform(.72,1.) if i%4 else r.uniform(.3,.75); j_=i%7; p=ku[j_]+Vector((u.x,u.y,u.z*.72))*kr[j_]*q; n_=(u+Vector((r.gauss(0,.45),r.gauss(0,.45),r.gauss(0,.45)+.35))).normalized(); t=n_.cross(Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1)))).normalized(); s_=n_.cross(t); w=r.uniform(.2,.33)
        n0=len(b.v); b.add([tuple(p-t*w-s_*w),tuple(p+t*w-s_*w),tuple(p+t*w+s_*w),tuple(p-t*w+s_*w)],[(0,1,2,3)],'laub')
    return b
def ekbal_strasse(C,HA,lines,an,free,hz,COL,COLA,h):
    """Geparkte Autos dicht an beiden Bordsteinen, Baeume und Laternen auf dem Gehweg"""
    r=random.Random(77); FA=['#d8d8d4','#d8d8d4','#a9abac','#a9abac','#17181a','#17181a','#26282b','#6d7073','#4a4d50','#1d2f49','#5c1a1a','#8d8778']
    for li,l,sd in [(0,lines[0],-1),(0,lines[0],1)]+[(i,q,r.choice((-1,1))) for i,q in enumerate(lines) if i]: # Einbahnstrasse Richtung Meer: Parkreihe links in Fahrtrichtung; rechts nur an der Schulmauer ein paar
        s=5+r.random()*2
        while s<l.length-5:
            off=sd*(FAHR/2-.98 if li==0 else 1.62); x,y,a=an(s,off,l); kf=r.choice(('CAR_RUND','CAR_RUND2','CAR_LIMO','CAR_RUND','CAR_RUND2','CAR_RUND','CAR_RUND2','CAR_RUND','CAR_LIMO','CAR_MIKRO','CAR_RUND2','CAR_RUND')); fr=min((q.distance(Point(x,y)) for k,q in enumerate(lines) if q is not l),default=99)
            if li==0 and sd>0 and not 236<EE.B0-s<300: s+=2; continue
            if fr>5.6 and r.random()<((1. if sd<0 else .5) if li==0 else .6) and free.contains(Point(x,y).buffer(.9)) and abs(s-START)>(3.6 if li==0 and sd>0 else -1): C.put(kf,x,y,hz(x,y)*.6,a+(math.pi if li==0 or r.random()<.5 else 0)+r.uniform(-.035,.035),h(r.choice(FA if kf!='CAR_MIKRO' else FA[:2]))); s+=.35*(kf=='CAR_MIKRO')
            s+=r.uniform(4.75,5.3)
    l=lines[0]
    for s,sd in [(q,(-1)**i) for i,q in enumerate(range(6,int(l.length)-4,26))]: # Laternen
        x,y,a=an(s,sd*(FAHR/2+.42),l)
        if free.contains(Point(x,y)) and min((q.distance(Point(x,y)) for q in lines[1:]),default=99)>4: C.put('MAST',x,y,0,a-math.pi/2+(math.pi if sd<0 else 0))
    for sd in(-1,1): # wenige Strassenbaeume, unregelmaessig
        s=12+r.random()*10
        while s<l.length-6:
            x,y,a=an(s,sd*(FAHR/2+.55),l)
            if free.contains(Point(x,y)) and not (sd>0 and EE.B0-s<EE.VICT[1]) and min((q.distance(Point(x,y)) for q in lines[1:]),default=99)>5 and min(abs(s-q) for q in range(6,int(l.length),26))>3: C.put(f'BAUM_{r.randrange(3)}',x,y,0,r.uniform(0,6.3),(1,1,1,1),r.uniform(1.2,1.6))
            s+=r.uniform(12,25)
def gaerten(C,lines,V,FP,road,an,r):
    """Wo an der Strasse kein Haus steht, stehen in Loran Gartenmauern mit Eisengitter; dahinter Baeume. Die Luecken selbst stammen aus den echten Umrissen."""
    b=MB(); n=0; ges=0
    for li,l in enumerate(lines):
        w=FAHR/2+GEHW if li==0 else 3.9
        for sd in(-1,1):
            lauf=[]; s=.5
            while s<l.length-.4:
                x,y,a=an(s,sd*(w+.12),l); x2,y2,_=an(s,sd*(w+2.6),l); ok=V.contains(Point(x,y)) and FP.distance(Point(x,y))>.25 and not FP.intersects(LineString([(x,y),(x2,y2)])) and min((q.distance(Point(x,y)) for q in lines if q is not l),default=99)>4.3 and road.distance(Point(x,y))>.04 and not (MEER and li==0 and sd>0 and s<27)
                if ok: lauf.append((x,y))
                if EK and li==0 and ok and len(lauf)>3: # Mauerart wechselt innerhalb eines Laufs: dort trennen
                    q=lambda z: EE.mauerart(l,[z],sd,WEG)
                    if q(lauf[-1])!=q(lauf[-2]): mauer(b,lauf,r,q(lauf[0])); n+=1; lauf=lauf[-1:]
                if (not ok or s+.5>=l.length-.4) and lauf:
                    if len(lauf)>4: mauer(b,lauf,r,EE.mauerart(l,lauf,sd,WEG) if li==0 else 0); n+=1; ges+=len(lauf)*.5
                    lauf=[]
                s+=.5
    C.big.append((b.mesh('mauern',0),(.86,.8,.68,1))); hof=V.difference(road.buffer(1.7)).difference(FP.buffer(1.9)); hof=hof.difference(Point(an(16,FAHR/2+GEHW+2.6,lines[0])[:2]).buffer(8)) if MEER else hof; m=0
    for g in getattr(hof,'geoms',[hof]):
        if g.area<9: continue
        x0,y0,x1,y1=g.bounds; T=[]
        for _ in range(int(g.area/9)):
            p=(r.uniform(x0,x1),r.uniform(y0,y1))
            if EK and MEER and EE.sportplatz(p,lines[0]): continue
            if g.contains(Point(p)) and all(math.dist(p,q)>4.4 for q in T): T.append(p); C.put(f'BAUM_{r.randrange(3)}',*p,0,r.uniform(0,6.3),(1,1,1,1),r.uniform(1.,1.75)); m+=1
    if MEER: EE.viktoria(C,lambda s,o:an(EE.B0-s,o,lines[0]),MAUERN,FAHR/2+GEHW)
    json.dump(MAUERN,open(HG+'/out/mauern_ekbal.json','w'))
    print('Gartenmauern',n,'Laenge',round(ges),'m, Baeume in Hoefen',m)
MAUERN=[]
def mauer(b,p,r,art=0):
    if art=='frei': return
    MAUERN.append([[round(x,2),round(y,2)] for x,y in p[::2]+p[-1:]])
    if art: return EE.mauer(b,p,art)
    k=0; H=r.choice((1.1,1.5,2.3)); tor=len(p)//2 if len(p)>14 else -9
    for i in range(0,len(p)-1,6):
        q=p[i:i+7]; a,c=Vector(q[0]),Vector(q[-1]); d=c-a; L=d.length
        if L<.2: continue
        b.M=Matrix.Translation((a.x,a.y,.13))@Matrix.Rotation(math.atan2(d.y,d.x),4,'Z'); b.box(-.18,-.18,0,.18,.18,2.55,'plaster'); b.box(-.23,-.23,2.55,.23,.23,2.66,'concrete')
        if i<=tor<i+6:
            for x in range(int(L/.12)): b.tube([(.2+x*.12,0,.1),(.2+x*.12,0,2.2)],.009,'iron',4)
            for z in(.15,1.1,2.1): b.box(.18,-.02,z,L-.18,.02,z+.05,'iron')
            continue
        b.box(.18,-.1,0,L-.18,.1,H,'plaster'); b.box(.16,-.13,H,L-.16,.13,H+.07,'concrete')
        if H<2:
            for x in range(int((L-.4)/.13)): b.tube([(.25+x*.13,0,H+.05),(.25+x*.13,0,2.4)],.008,'iron',4)
            for z in(H+.2,2.25): b.box(.18,-.015,z,L-.18,.015,z+.03,'iron')
    a=p[-1]; b.M=Matrix.Translation((*a,.13)); b.box(-.18,-.18,0,.18,.18,2.55,'plaster'); b.box(-.23,-.23,2.55,.23,.23,2.66,'concrete'); b.M=Matrix.Identity(4)
MEER=EK and os.environ.get('MEER','1')=='1'; SUED=float(os.environ.get('SUED','420'))
def main():
    global START
    t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mats.build(); gmats.build(); echt.HEIL=3.*EK; echt.materialien(); (ekmat(),ek_farben(),EE.farben(),meer.materialien()) if EK else None; tuktuk.materialien(); autos.materialien(); autorund.materialien(); mikrobus.materialien(); sc=bpy.context.scene; C=City(); r=C.r; V=box(-85,-105,85,125)
    E=[(e['c'],e['w'],LineString(P(e['p'])),e['n'][0]) for e in D['e'] if len(e['p'])>3]
    if EK: # Strassenlinien in die freien Gassen zwischen den echten Haeusern ruecken (achse_ekbal.py); 10,6 m von Wand zu Wand
        from shapely.affinity import translate
        A_=json.load(open(HG+'/achse_ekbal.json')); vx,vz=A_['neben']; E_=E; AX=LineString([(x-OX,OZ-z) for x,z in (A_.get('sued',[]) if MEER else [])+A_['mitte']+(A_.get('meer',[]) if MEER else [])]); Q0=AX.project(Point(A_['mitte'][0][0]-OX,OZ-A_['mitte'][0][1])); E=[(c,w if c==2 else min(w,6),translate(l,vx,-vz),n) for c,w,l,n in E if n!=WEG and c<8 and c!=1]
        if MEER:
            HV=weg([(4,FAHR,AX,WEG)],WEG,box(-600,-105,600,600)); ME=meer.Meer(D,P,HV,A_['neben']); from shapely.ops import substring; HV=weg([(4,FAHR,AX,WEG)],WEG,box(-600,-SUED,600,600)); V=unary_union([V,ME.V,substring(AX,0,AX.project(Point(0,0))).buffer(38,cap_style=2),unary_union([l for c,w,l,_ in E if c==2]).intersection(Point(AX.coords[0]).buffer(62)).buffer(17,cap_style=2)]).buffer(2).buffer(-2); # nach Sueden Richtung Abu Qir verlaengert
            V=max(getattr(V,'geoms',[V]),key=lambda g:g.area); E+=[(1,13.,g,'طريق الجيش') for g in ME.fahr]; EE.B0=AX.project(Point(HV.coords[0]))-Q0; START=START+EE.B0-461; print('B0',round(EE.B0,1),'Start',round(START,1))
        E+=[(4,FAHR,AX,WEG)]
    hw=lambda c,w:((w/2+(.9 if c<8 else 0) if c>4 else w/2+2.2 if w!=FAHR else FAHR/2+GEHW) if EK else w/2 if c>4 else w/2+.8); road=unary_union([l.buffer(hw(c,w)) for c,w,l,_ in E]); names=[(n,l) for c,w,l,n in E if n]
    platz=road.buffer(.05 if EK else .9,join_style=2)
    # Haeuser aus der Karte, dann Luecken zwischen den Strassen fuellen
    fp=[]; tops=[]; n=0
    # echte Umrisse und Hoehen: Google Open Buildings v3 + 2.5D Temporal (CC BY 4.0)
    UM=[(Polygon(P(u['p'])).buffer(0),EE.HOEHE.get(k_,u['h']) if EK else u['h']) for k_,u in enumerate(json.load(open(f'{HG}/umrisse_{ORT}.json')))]; UT=shapely.STRtree([u for u,_ in UM]); etagen=lambda h:max(1,min(20 if EK else 12,round(h*(1.22 if EK and h>17 else 1)/3.1))) # Hoehen aus Satellitendaten fallen bei Hochhaeusern zu niedrig aus; die Videos zeigen 9 bis 15 Geschosse
    if EK and MEER: EE._AX[:]=[AX,Q0]; UM=[(EE.versetzt(k_,u,AX),h) for k_,(u,h) in enumerate(UM)]; UT=shapely.STRtree([u for u,_ in UM])
    def hoehe(pg):
        T=[(UM[i][0].intersection(pg).area,UM[i][1]) for i in UT.query(pg)]; T=[t for t in T if t[0]>.2*pg.area]
        return etagen(max(T)[1]) if T and max(T)[1]>2 else None
    for i,h in enumerate(D['b']):
        if EK and (lambda q:sum(UM[j][0].intersection(q).area for j in UT.query(q))>.12*q.area)(Polygon(P(h['p'])).buffer(0)): continue
        pg=Polygon(P(h['p'])).buffer(0).difference(road.buffer(.35)).buffer(-.1).buffer(.1,join_style=2); pg=max(getattr(pg,'geoms',[pg]),key=lambda g:g.area) if not pg.is_empty else pg
        if pg.is_empty or pg.area<14 or not V.intersects(pg): continue
        fp.append(pg); fl=hoehe(pg) or (max(2,min(8,h['f'])) if pg.area>25 else 1); tops.append(haus(C,list(pg.exterior.coords)[:-1],fl,i,road,names)); n+=1
    g_=0
    for i,(u,h) in enumerate(UM):
        if not V.intersects(u) or h<2: continue
        q=u.difference(road.buffer(.05 if EK else .35)).difference(unary_union([fp[k] for k in range(len(fp)) if fp[k].distance(u)<.3]).buffer(.06,join_style=2)).buffer(-.5,join_style=2).buffer(.5,join_style=2).simplify(.25)
        for z in getattr(q,'geoms',[q]):
            if z.geom_type!='Polygon' or z.area<16: continue
            z=Polygon(z.exterior)
            if z.minimum_clearance<.3 or any(z.intersection(fp[k]).area>1 for k in range(len(fp))): continue
            g_+=1; fp.append(z); tops.append(haus(C,list(z.exterior.coords)[:-1],etagen(h),6000+i,road,names))
    gap=V.difference(platz).difference(unary_union(fp).buffer(.12,join_style=2)).buffer(-1.6).buffer(1.6,join_style=2); m=0
    for g in getattr(gap,'geoms',[gap]) if not EK else ():
        if g.area<(75 if EK else 30): continue
        co=list(g.minimum_rotated_rectangle.exterior.coords); a,b_,d_=Vector(co[0]),Vector(co[1]),Vector(co[3]); u,v=b_-a,d_-a; ku,kv=max(1,round(u.length/11.5)),max(1,round(v.length/12.5))
        for i in range(ku):
            for j in range(kv):
                ce=[a+u*(i+x)/ku+v*(j+y)/kv for x,y in((0,0),(1,0),(1,1),(0,1))]; q=g.intersection(Polygon([tuple(p) for p in ce]))
                for z in getattr(q,'geoms',[q]):
                    if z.geom_type!='Polygon' or z.area<28: continue
                    z=Polygon(z.exterior).simplify(.6)
                    if z.geom_type!='Polygon' or z.area<(60 if EK else 28) or z.minimum_clearance<.5: continue
                    m+=1; fp.append(z); tops.append(haus(C,list(z.exterior.coords)[:-1],r.randint(5,9) if EK else r.randint(3,6),3000+m,road,names))
    print('Haeuser Karte',n,'Open Buildings',g_,'Flaeche',round(sum(p.area for p in fp[:n+g_])),'erfunden',m,'Flaeche',round(sum(p.area for p in fp[n+g_:])),round(time.time()-t0),'s'); FP=unary_union(fp)
    # Boden mit Unebenheit, Pfuetzen darunter
    from mathutils import noise
    g=MB(); st=.45; x0,y0,x1,y1=V.bounds; nx,ny=int((x1-x0)/st),int((y1-y0)/st); prep=shapely.prepared.prep(V.difference(FP.buffer(-.6))); uneben=lambda x,y:.055*noise.noise((x*.23,y*.23,1.))+.035*noise.noise((x*.9,y*.9,4.))+.012*noise.noise((x*3.1,y*3.1,9.))+.022; hz=uneben
    ok={(i,j) for i in range(nx) for j in range(ny) if prep.intersects(Point(x0+(i+.5)*st,y0+(j+.5)*st))}; ix={}; vs=[]
    def vi(i,j):
        if (i,j) not in ix: x,y=x0+i*st,y0+j*st; ix[i,j]=len(vs); vs.append((x,y,hz(x,y)))
        return ix[i,j]
    if EK: hz=strasse(C,E,V,FP,noise,ME.bett if MEER else None)
    else: fs=[(vi(i,j),vi(i+1,j),vi(i+1,j+1),vi(i,j+1)) for i,j in ok]; g.add(vs,fs,'gasse',True); C.big.append((g.mesh('gassenboden',0),(1,1,1,1)))
    w=MB(); w.quad((x0,y0,-.044),(x1,y0,-.044),(x1,y1,-.044),(x0,y1,-.044),'pfuetze'); EK or C.big.append((w.mesh('pfuetzen',0),(1,1,1,1)))
    # Hauptgasse
    HA=weg(E,WEG or 'شارع فرنسا',V) if WEG is None or isinstance(WEG,str) else LineString(P(WEG)); rest=[l for c,w,l,_ in E]; free=V.difference(FP.buffer(.35))
    M=bauteile(); [M.__setitem__(f'BAUM_{i}',(baum(i),0)) for i in range(3)] if EK else None; M['TUKTUK']=(lager('TUKTUK',lambda:tuktuk.tuktuk()),0); M['TUKTUK2']=(lager('TUKTUK2',lambda:tuktuk.tuktuk(0)),0); M['CAR_TAXI']=(lager('CAR_TAXI',lambda:autos.limousine(1)),0); M['CAR_LIMO']=(lager('CAR_LIMO',lambda:autos.limousine(0)),0); M['CAR_RUND']=(lager('CAR_RUND',lambda:autorund.rund_limousine(0,1)),0); M['CAR_RUND2']=(lager('CAR_RUND2',lambda:autorund.rund_limousine(0,5,0,(0,1,1,1))),0); M['CAR_RTAXI']=(lager('CAR_RTAXI',lambda:autorund.rund_limousine(1,3)),0); M['CAR_MIKRO']=(lager('CAR_MIKRO',lambda:mikrobus.mikrobus(2,1,1)),0) if EK else M['CAR_LIMO']; M['CAR_HATCH']=(cars2.car('hatch'),0)
    if MEER: tb=MB(); meer.tram(tb); M['CAR_TRAM']=(tb,0)
    def an(s,off,l=HA): p=l.interpolate(s); q=l.interpolate(s+.4); d=Vector((q.x-p.x,q.y-p.y)).normalized(); nn=Vector((-d.y,d.x)); return p.x+nn.x*off,p.y+nn.y*off,math.atan2(d.y,d.x)
    # Kabel, Wimpel, Lichterketten quer ueber die Gassen
    k=MB(); cnt=0
    def wand(x,y,dx,dy,z):
        ray=LineString([(x,y),(x+dx*9,y+dy*9)]).intersection(FP); 
        if ray.is_empty: return None
        t=min(math.dist((x,y),c_) for q in getattr(ray,'geoms',[ray]) for c_ in q.coords); return Vector((x+dx*t,y+dy*t,z))
    def seil(a,b,sag,rad,mt,n_=12): pts=[a.lerp(b,i/n_)-Vector((0,0,sag*4*(i/n_)*(1-i/n_))) for i in range(n_+1)]; k.tube(pts,rad,mt,4); return pts
    lines=[HA]+[l for c,w,l,_ in E if c>4 and V.intersects(l) and l.distance(HA)<70 and HA.distance(l.interpolate(.5,True))>4]
    if os.environ.get('NUR_WEGE'):
        zus=[l for c,w,l,n in E if c in(1,2,4) and l is not HA and not l.equals(AX) and V.intersects(l)] if MEER else []; zus=[q for l in zus for q in getattr(l.intersection(V),'geoms',[l.intersection(V)]) if q.geom_type=='LineString' and q.length>12]; SEED=json.load(open(HG+'/out/meer.json')) if MEER else {}
        json.dump({**SEED,'quer':[[list(map(float,c_)) for c_ in l.coords] for l in zus],'rand':[list(c_) for c_ in V.exterior.coords],'B0':EE.B0,'wege':[[list(map(float,c_)) for c_ in l.coords] for l in lines],'haus':[[list(map(float,c_)) for c_ in p.exterior.coords] for p in fp],'frei':list(V.bounds),'S0':START},open(os.environ['NUR_WEGE'],'w')); print('Wege',len(lines)); sys.exit()
    for li,l in enumerate(lines):
        s=1.5
        while s<l.length-1:
            x,y,a=an(s,0,l); nn=Vector((-math.sin(a),math.cos(a))); sk=r.uniform(-.35,.35); dd=Vector((nn.x*math.cos(sk)-nn.y*math.sin(sk),nn.x*math.sin(sk)+nn.y*math.cos(sk))); t=r.random(); z=r.uniform(4.6,8.5); A,B=wand(x,y,dd.x,dd.y,z),wand(x,y,-dd.x,-dd.y,z+r.uniform(-.8,.8)); s+=r.uniform(1.6,3.4) if li==0 else r.uniform(4,8)
            if not(A and B): continue
            cnt+=1
            if EK and t>.25: continue
            if EK: t=1.
            if li==0 and t<.42:
                pts=seil(A,B,.35,.004,'kabel',26); u=(B-A).normalized()
                for i,p in enumerate(pts[:-1]): e=pts[i+1]; md=(p+e)/2; k.add([tuple(p),tuple(e),(md.x+.02,md.y,md.z-.3)],[(0,1,2)],f'wimpel{i%6}')
            elif li==0 and t<.6:
                pts=seil(A,B,.4,.005,'kabel',18); [k.lathe([(0,-.075),(.022,-.055),(.026,-.03),(.012,-.0)],'birne',8,tuple(p)) for p in pts[1:-1]]
            else: [seil(A+Vector((0,0,.06*q)),B+Vector((0,0,.05*q)),r.uniform(.2,.6),r.choice((.007,.011,.014)),'kabel') for q in range(r.randint(1,3))]
    for l in lines:  # Kabel laengs
        for off,z in((2.7,6.4),(-2.6,7.0),(2.4,7.3)):
            s=0; prev=None
            while s<l.length: x,y,_=an(min(s,l.length-.5),off,l); p=Vector((x,y,z+r.uniform(-.2,.2))); prev and seil(prev,p,r.uniform(.25,.55),.011,'kabel',8); prev=p; s+=18
    C.big.append((k.mesh('kabel_wimpel',0),(1,1,1,1)))
    s=9 if not EK else HA.length+1
    while s<HA.length: x,y,a=an(s,0); nx_,ny_=-math.sin(a),math.cos(a); W_=wand(x,y,nx_,ny_,0); o_=min((math.dist((x,y),W_[:2]) if W_ else 4.2)-.55,4.5); x,y=x+nx_*o_,y+ny_*o_; o_>1.6 and free.contains(Point(x,y)) and C.put('MAST',x,y,0,a-math.pi/2); s+=31
    # Fahrzeuge
    COL=[mats.h(c) for c in('#111213','#b3221b','#d99a12','#14532d','#111213','#5b1a5e')]; COLA=[mats.h(c) for c in('#bdbab0','#a89c7c','#701814','#64808f','#1d3a5c','#33463a','#96989a')]; bes=[]
    def stell(mod,s,off,da,col=(1,1,1,1),l=HA,rad=1.5):
        x,y,a=an(s,off,l)
        if not free.contains(Point(x,y)) or any(math.dist((x,y),q[:2])<rad+q[2] for q in bes if not(l is HA and q[2]==.6)): return False
        bes.append((x,y,rad)); C.put(mod,x,y,hz(x,y)*.6,a+da,col); return True
    print('Laenge Hauptgasse',HA.length); HERO=mats.h('#144a94'); S0=START
    bes+=[(*an(q/2,0)[:2],.6) for q in range(int(HA.length*2))]
    x,y,a=an(S0,FAHR/2-.85 if EK else .55); bes.append((x,y,1.6)); C.put('TUKTUK',x,y,.0,a+math.pi+.06,HERO); hero=(x,y,a+math.pi+.06); FM=Matrix.Translation((x,y,0))@Matrix.Rotation(a+math.pi+.06,4,'Z')@Matrix.Translation((.07,0,.70)); C.inst.append(('P_karim_fahrer',FM,(1,1,1,1)))
    x,y,a=an(S0-9.5,0); w1=wand(x,y,math.sin(a),-math.cos(a),0); w2=wand(x,y,-math.sin(a),math.cos(a),0); dw=min(math.dist(w1[:2],(x,y)) if w1 else 7.,FAHR/2+GEHW) if EK else math.dist(w1[:2],(x,y)); dv=math.dist(w2[:2],(x,y)) if w2 else 7.; print('Wandabstand',dw,dv)
    xs_,ys_,as_=an(S0-9.5,-dw+1.55); bes.append((xs_,ys_,1.5)); C.put('FALAFEL',xs_,ys_,.0,as_); C.put('P_mama' if ORT=='gasse' else 'P_verkaeufer',*an(S0-9.75,-dw+.72)[:2],.0,as_+math.pi/2+.1)
    if EK: ekbal_strasse(C,HA,lines,an,free.difference(ME.bett.buffer(4.6)).difference(unary_union(ME.fahr).buffer(12.5)) if MEER else free,hz,COL,COLA,mats.h); gaerten(C,lines,V.difference(ME.bett.buffer(6)) if MEER else V,FP,road,an,random.Random(5)); SEEDAT=meer.bauen(C,ME,HA,an,V.difference(FP),free,hz,FAHR,GEHW,mats.h,signs,FEST) if MEER else {}; EE.kulisse(C,HA,lines,an,free,hz,FAHR,GEHW,mats.h,signs,FEST)
    for s,off,da in(() if EK else ((S0+15,-1.6,.05),(S0-22,1.75,math.pi-.04),(S0-31,-1.7,.08),(S0+27,1.7,math.pi),(S0-44,1.6,math.pi+.1),(S0+40,-1.5,0))): stell('TUKTUK2',s,off,da,r.choice(COL)) and da and C.inst.append(('P_fahrer2',C.inst[-1][1]@Matrix.Translation((.07,0,.70)),(1,1,1,1)))
    if not EK: stell('CAR_TAXI',S0-14.5,1.85,math.pi+.02,mats.h('#111112'),rad=2.)
    if not EK: stell('PH_covered_car',S0-24.5,-1.75,.03,rad=2.1); stell('PH_covered_car',S0+33,1.7,math.pi,rad=2.1)
    if not EK: stell('CAR_RUND',S0-19.5,-1.75,.02,COLA[0],rad=2.1); stell('CAR_RTAXI',S0+9.5,1.75,math.pi-.03,COLA[1],rad=2.1); stell('CAR_RUND2',S0+21,-1.75,.03,COLA[2],rad=2.1)
    for l in lines[1:] if not EK else []:
        s=6
        while s<l.length-5: kf_=r.choice(('TUKTUK2','CAR_RUND','CAR_RUND2','CAR_RTAXI','CAR_LIMO','CAR_TAXI')); stell(kf_,s,r.choice((-1.7,1.7)),r.choice((0,math.pi)),r.choice(COL if kf_[0]=='T' else COLA),l,2.2); s+=r.uniform(14,26)
    # Ahwa: Tisch, Stuehle, Maenner
    for s,off in((S0-5.2,5.5 if EK else 2.45),(S0-18.5,-5.5 if EK else -2.35)):
        x,y,a=an(s,off); C.put('TEETISCH',x,y,0,0); bes.append((x,y,1.2)); inw=a-math.pi/2 if off>0 else a+math.pi/2
        for j,(da,who) in enumerate(((1.25,'P_mann3'),(-1.3,'P_mann5'))): ax=inw+da; px,py=x+.85*math.cos(ax),y+.85*math.sin(ax); C.put('PH_plastic_monobloc_chair_01',px,py,0,ax+math.pi+math.pi/2); C.put(who,px+.02*math.cos(ax),py+.02*math.sin(ax),0,ax+math.pi)
    # Fussgaenger
    for s,off,da,who in((S0-13,-.6,math.pi,'frau1'),(S0-12.6,-.2,0,'junge'),(S0-16.5,.3,0,'mann1'),(S0-25,-.4,math.pi,'mann1'),(S0-12.0,-1.7,.9,'mann4'),(S0-8.15,-dw+2.2,-math.pi/2-.4,'mann2'),(S0-20,1.0,math.pi,'frau2'),(S0-27,.8,0,'frau1'),(S0+7,-1.6,0,'mann1'),(S0+12,1.9,math.pi,'frau2'),(S0-34,.2,0,'mann4'),(S0-30,1.1,0,'junge'),(S0-1.9,-2.2,.8,'bolya'),(S0+4,2.1,math.pi,'frau1'),(S0+20,.2,0,'mann1'),(S0-40,.9,0,'frau1'),(S0-42,-.7,math.pi,'mann4'),(S0-37,-1.9,1.4,'mann2'),(S0-48,.5,0,'mann1'),(S0-52,-.4,math.pi,'frau2'),(S0-33,2.2,-1.5,'bolya'),(S0+31,-.6,math.pi,'junge'),(S0+35,.7,0,'mann4')): x,y,a=an(s,off); C.put('P_'+who,x,y,hz(x,y)*.5,a+da,(1,1,1,1),1 if who not in('frau1','frau2') else .95)
    # Kleinteile an den Hauswaenden
    PHS=['small_lpg_tank','old_tyre','cement_bag','cardboard_box_01','trashbag','plastic_crate_02','wooden_crate_01','barrel_03','potted_plant_04','wicker_basket_01','wooden_stool_01','plastic_jerrycan','hand_truck','plastic_crate_01','plastic_crate_03','propane_tank','rusted_wheel_rim_01','plastic_bottle_gallon','compost_bags','painted_wooden_chair_01','oil_tin','gallinera_chair','wooden_table_02','painted_wooden_bench','gallinera_table','cardboard_box_01','trashbag','plastic_crate_01','wooden_crate_01','can_rusted','plastic_crate_03']
    for l in lines:
        for sd in(-1,1):
            s=1.
            while s<l.length-1:
                x,y,a=an(s,0,l); W_=wand(x,y,-math.sin(a)*sd,math.cos(a)*sd,0); s+=r.uniform(.8,2.8) if l is HA else r.uniform(3,8)
                if not W_: continue
                q=Vector((x,y,0))-W_
                if q.length<2: continue
                q=W_+q.normalized()*r.uniform(.32,.6)
                if any(math.dist(q[:2],e[:2])<e[2]+.3 for e in bes): continue
                for z in range(r.choice((1,1,2,3))): C.put('PH_'+r.choice(PHS),q.x+r.uniform(-.45,.45),q.y+r.uniform(-.45,.45)*.3,0,r.uniform(0,6.3))
    # Muell, Steinchen, Papier, Blaetter, Zigaretten auf dem Boden, Kanaldeckel, Flicken
    lit=MB(); MT=['pvc','cloth1','cloth1','wimpel4','leaf','leaf_dead','leaf_dead','falafel','brot','concrete','concrete','kabel','wimpel0','cloth2']; quer=[l for l in lines]
    for l in quer:
        for _ in range(int(l.length*(34 if l is HA else 9))):
            s=r.uniform(0,l.length-.5); off=r.choice((-1,1))*3.9*r.random()**.45; x,y,a=an(s,off,l); t=r.random()
            if not free.contains(Point(x,y)): continue
            z=hz(x,y)+.006; g_=r.uniform(.008,.034); w_=r.uniform(0,6.28); ca,sa=math.cos(w_),math.sin(w_)
            if t<.5: # Stein
                k_=5; vv=[(x+g_*.6*math.cos(j*math.tau/k_+w_)*r.uniform(.7,1.2),y+g_*.6*math.sin(j*math.tau/k_+w_)*r.uniform(.7,1.2),z-.004) for j in range(k_)]+[(x,y,z+g_*.55)]; lit.add(vv,[(j,(j+1)%k_,k_) for j in range(k_)],r.choice(('concrete','concrete','ziegel','falafel')))
            else: # Papier, Folie
                p=[(-1,-.7),(0,-.75),(1,-.6),(1,.6),(0,.7),(-1,.7)]; vv=[(x+g_*(u*ca-v*sa),y+g_*(u*sa+v*ca),z+.004+r.uniform(0,.35)*g_) for u,v in p]; lit.add(vv,[(0,1,4,5),(1,2,3,4)],r.choice(MT))
    for q in range(6,int(HA.length),17):
        x,y,a=an(q,.4 if q%2 else -.9)
        if not free.contains(Point(x,y)): continue
        C.put('PH_water_manhole_cover',x,y,hz(x,y)-.034,q)
    C.big.append((lit.mesh('kleinmuell',0),(1,1,1,1)))
    if EK: # alles, was am Boden steht, auf den Gehweg heben
        for i,(m_,M_,c_) in enumerate(C.inst):
            if m_.startswith(('PH_','P_','FALAFEL','TEETISCH','MAST','BAUM')) and 'fahrer' not in m_ and M_.translation.z<.12: M_=M_.copy(); M_.translation.z=hz(M_.translation.x,M_.translation.y); C.inst[i]=(m_,M_,c_)
    # Ferne Umgebung
    f=MB(); fv=[]; CO=['#c6bfb1','#b9b2a5','#d0cabe','#b0a99c','#c2bbaf','#a7a196','#cac2b0','#b8b5ad','#b5a899','#d5d1c8'] if EK else ['#b98d6b','#a87a5c','#c7b7a2','#b7a486','#cdb48c']; far=[]
    for h in D['b']:
        pg=Polygon(P(h['p'])).buffer(0)
        if pg.geom_type=='Polygon' and pg.area>20 and not V.intersects(pg): far.append((shapely.geometry.polygon.orient(pg.simplify(.4)),max(2,h['f'])))
    osm=[(q,f_) for q,f_ in far if all(UM[j][0].intersection(q).area<.1*q.area for j in UT.query(q)) and (not MEER or q.distance(ME.see)>8)] if EK else []
    if EK: far=osm+[(shapely.geometry.polygon.orient(q.simplify(.4)),etagen(h_)+1) for q,h_ in UM if q.geom_type=='Polygon' and q.area>20 and h_>2 and not V.intersects(q)]
    FE=json.load(open(HG+'/ferne_ekbal.json')) if MEER else None
    if FE: # ganze Kueste und die Haeuser dahinter: echte Umrisse, gemessene Hoehen
        TF_=shapely.STRtree([q for q,_ in far]); FQ=[q for q,_ in far]
        for h_,*c_ in FE['haeuser']:
            q=Polygon(list(zip(c_[::2],c_[1::2]))).buffer(0)
            if q.geom_type!='Polygon' or V.intersects(q) or any(UM[j][0].intersection(q).area>.08*q.area for j in UT.query(q)) or any(FQ[j].intersection(q).area>.08*q.area for j in TF_.query(q)): continue
            far.append((shapely.geometry.polygon.orient(q),etagen(h_)+1))
        print('Ferne',len(far),'Haeuser')
    BB=box(-228,-178,172,222); g2=BB.difference(V).difference(platz).difference(unary_union([p for p,_ in far]).buffer(.4)).buffer(-2).buffer(2)
    for gx in range(-228,172,14) if not EK else ():
        for gy in range(-178,222,14):
            q=g2.intersection(box(gx,gy,gx+13.6,gy+13.6))
            for z in getattr(q,'geoms',[q]):
                if z.geom_type=='Polygon' and z.area>45: far.append((shapely.geometry.polygon.orient(Polygon(z.exterior)),r.randint(3,6)))
    for pg,fl in far:
        co=list(pg.exterior.coords)[:-1]; nn=len(co); z=fl*3.05+1.2; f.add([(x,y,0) for x,y in co]+[(x,y,z) for x,y in co],[(i,(i+1)%nn,nn+(i+1)%nn,nn+i) for i in range(nn)]+[tuple(range(nn,2*nn))],'farwall'); he_=r.uniform(.60,.86); cf=tuple(min(1,max(0,v*he_*r.uniform(.97,1.03))) for v in mats.h(r.choice(CO))[:3])+(1,); fv+=[cf]*(2*nn)
        if MEER and fl>3: # Treppenhaus, Bruestung und Wassertanks machen die Dachlinie
            k1=len(f.v); inn=pg.buffer(-2.2); bx=lambda x,y,z_,w,t,h_,c:f.box(x-w/2,y-t/2,z_,x+w/2,y+t/2,z_+h_,c)
            if not inn.is_empty:
                cc=inn.representative_point(); bx(cc.x,cc.y,z,3.4,3.,2.6,'farwall')
                for _ in range(2): X0,Y0,X1,Y1=inn.bounds; x_,y_=r.uniform(X0,X1),r.uniform(Y0,Y1); inn.contains(Point(x_,y_)) and bx(x_,y_,z,1.4,1.4,1.7,'farwall')
            fv+=[cf]*(len(f.v)-k1)
    k0=len(f.v); 
    if MEER: # fester Boden rundum nur auf der Landseite
        uf=[tuple(q) for q in FE['ufer']]; land=Polygon([(-1500,-1100),*uf,(1100,1500),(1300,-1100)]).buffer(0).difference(V.buffer(-.4)); [tri(f,z_,-.05,'gasse') for z_ in getattr(land,'geoms',[land])]
    else: f.quad((-600,-600,-.08),(600,-600,-.08),(600,600,-.08),(-600,600,-.08),'gasse')
    meer.ferne(f,FE,V,tri,ME,fv) if FE else None; fv+=[(.5,.5,.5,1)]*(len(f.v)-len(fv)); me=f.mesh('umgebung',0); at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',[x for c in fv[:len(me.vertices)] for x in c]); C.big.append((me,(1,1,1,1)))
    if EK: # Schilder echter Orte an das naechste Ladenschild derselben Strassenseite
        SI_=[i for i,t in enumerate(C.inst) if t[0].startswith('SIGN_') and int(t[0][5:]) not in FEST]; pos_=lambda i:C.inst[i][1].translation; paar=[]
        for j,e in enumerate(signs.EK_ECHT):
            X_,Y_=e[0]-2385,-2535-e[1]; q0=HA.project(Point(X_,Y_)); u0=HA.interpolate(q0); ost=signs.EK_OST.get(e[3],X_>u0.x)
            for i in SI_:
                t_=pos_(i); q1=HA.project(Point(t_.x,t_.y)); h0=HA.interpolate(q1); h1=HA.interpolate(min(HA.length,q1+.5)); h2=HA.interpolate(max(0,q1-.5)); li=(h1.x-h2.x)*(t_.y-h0.y)-(h1.y-h2.y)*(t_.x-h0.x)>0; ab_=math.hypot(t_.x-h0.x,t_.y-h0.y)
                if li==ost and ab_<17: paar.append((abs(q1-q0)+max(0,ab_-8)*1.2,j,i,round(q1-q0)))
        jj,ii={q_-signs.E1 for q_ in FEST}|{signs.IDX('الكنيسة الإنجيلية بالسراي')-signs.E1},set(); wo=[] # die Kirche ist kein Laden
        for d_,j,i,v_ in sorted(paar):
            if j in jj or i in ii or d_>24: continue
            jj.add(j); ii.add(i); C.inst[i]=(f'SIGN_{signs.E1+j:02}',*C.inst[i][1:]); wo.append((signs.EK_ECHT[j][3],v_))
        for j,e in enumerate(signs.EK_ECHT):
            if j not in jj: X_,Y_=e[0]-2385,-2535-e[1]; print('  frei:',e[3],'s',round(HA.project(Point(X_,Y_))),'ost',signs.EK_OST.get(e[3]),'naechste Schilder',sorted((round(abs(HA.project(Point(pos_(i).x,pos_(i).y))-HA.project(Point(X_,Y_)))) for i in SI_ if i not in ii))[:4])
        weg_=set(SI_)-ii; C.inst[:]=[t for i,t in enumerate(C.inst) if i not in weg_]; print('Schilder ohne echten Laden weggelassen',len(weg_)) # lieber kein Name als ein erfundener
        print('Echte Orte gesetzt',len(jj),'von',len(signs.EK_ECHT),wo,'ohne Platz',[e[3] for j,e in enumerate(signs.EK_ECHT) if j not in jj])
    print('Instanzen',len(C.inst),'Seile',cnt,round(time.time()-t0),'s')
    use={i[0] for i in C.inst}; ME={k_:b.mesh(k_,bv) for k_,(b,bv) in M.items() if k_ in use and k_!='AC'}
    for k_,me in ME.items():
        if k_.startswith(('CAR_','TUK')): me.set_sharp_from_angle(angle=.6); autos.labeluv(me); autorund.labeluv(me)
        if k_.startswith('TUK'): tuktuk.labeluv(me)
        if k_.startswith('BAUM_'):
            l=me.uv_layers['UVMap'].data
            for p in me.polygons:
                if me.materials[p.material_index].name=='laub': [setattr(l[i],'uv',q) for i,q in zip(p.loop_indices,((0,0),(1,0),(1,1),(0,1)))]
        if k_=='WAND_FLAGGE': # Adler auf beiden Seiten lesbar
            l=me.uv_layers['UVMap'].data
            for p in me.polygons:
                if me.materials[p.material_index].name.startswith('sign_'):
                    q=[me.vertices[me.loops[i].vertex_index].co for i in p.loop_indices]; x0,x1=min(c.x for c in q),max(c.x for c in q); z0,z1=min(c.z for c in q),max(c.z for c in q); hin=p.center.y>.13*math.sin(1.1*4.2)
                    for i,c_ in zip(p.loop_indices,q): u=(c_.x-x0)/(x1-x0); l[i].uv=(1-u if hin else u,(c_.z-z0)/(z1-z0))
        elif k_.startswith(('NAME_','WAND_')): 
            w_,h_,z_=(.4,.3,.005) if k_[0]=='N' else(1.,.5,0); l=me.uv_layers['UVMap'].data
            for p in me.polygons:
                if me.materials[p.material_index].name.startswith(('name_','wand_')):
                    for i in p.loop_indices: c_=me.vertices[me.loops[i].vertex_index].co; l[i].uv=((w_-c_.x)/(2*w_),(c_.z-z_)/h_)
    for u in use:
        if u.startswith('P_'): ME[u]=leute.mensch(u,**leute.LEUTE[u[2:]])
    base=props.H; pl=props.load(); ME.update({a_:b_ for a_,b_ in pl.items() if a_ in use})
    if EK: ME['AC']=M['AC_W'][0].mesh('AC',0)
    LG=HG+'/out/lager/kleinteile.blend' # importierte Kleinteile zwischenspeichern
    if os.path.exists(LG):
        with bpy.data.libraries.load(LG,link=False) as (vo,na): na.meshes=[q for q in vo.meshes if q in use and q not in ME]
        ME.update({m_.name.split('.')[0]:m_ for m_ in na.meshes if m_})
    neu=[q for q in use if q.startswith('PH_') and q not in ME]
    for q in use:
        if q.startswith('PH_') and q not in ME:
            nme=q[3:]; first=[None]
            def keep(o):
                pre=o.name if o.parent is None or o.parent.parent is None else o.parent.name
                if first[0] is None: first[0]=pre
                return pre==first[0] or nme in('small_lpg_tank','wooden_ladder','round_wooden_table_01','potted_plant_04')
            me=props.join(f'{HG}/models/{nme}/{nme}.gltf',0,keep=keep); c_=[(max(v.co[i] for v in me.vertices)+min(v.co[i] for v in me.vertices))/2 for i in(0,1)]; me.transform(Matrix.Translation((-c_[0],-c_[1],0))); ME[q]=me; print(q,props.size(me))
    if neu:
        for q in use:
            if q.startswith('PH_'): ME[q].name=q
        os.makedirs(HG+'/out/lager',exist_ok=True); bpy.data.libraries.write(LG,{ME[q] for q in use if q.startswith('PH_')},fake_user=True)
    print('Modelle fertig',round(time.time()-t0),'s'); assert use<=set(ME),use-set(ME)
    ci=bpy.data.collections.new('Bauteile'); sc.collection.children.link(ci); co=bpy.data.collections.new('Stadt'); sc.collection.children.link(co)
    for me,c in C.big: o=bpy.data.objects.new(me.name,me); o.color=c; co.objects.link(o)
    for i,(m_,mx,c) in enumerate(C.inst): o=bpy.data.objects.new(f'{m_}.{i}',ME[m_]); o.matrix_world=mx; o.color=c; ci.objects.link(o)
    for i,(m_,mx,c) in enumerate(C.inst): # echte Haare
        if m_ in leute.HAARE: o=bpy.data.objects.new(f'HAAR_{m_}.{i}',leute.HAARE[m_]); o.matrix_world=mx; ci.objects.link(o)
    # Licht: tiefe Nachmittagssonne
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; t=wd.node_tree; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); en=t.nodes.new('ShaderNodeTexEnvironment'); HU=.59497 if EK else .612; en.image=bpy.data.images.load(HC+('/tex/ph/himmel_mittag_2k.hdr' if EK else '/tex/ph/kloppenheim_06_puresky_4k.hdr')); en.interpolation='Cubic'; t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],en.inputs[0]); bg=[x for x in t.nodes if x.type=='BACKGROUND'][0]; t.links.new(en.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=3.1 if EK else 2.3
    if EK: # sichtbarer Himmel tiefer blau als das Himmelslicht, sonst brennt er in der Kamera aus
        b2=t.nodes.new('ShaderNodeBackground'); b2.name='sicht'; b2.inputs[1].default_value=1.35; hs=t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.35; t.links.new(en.outputs[0],hs.inputs['Color']); t.links.new(hs.outputs[0],b2.inputs[0]); lp=t.nodes.new('ShaderNodeLightPath'); mx=t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs['Is Camera Ray'],mx.inputs[0]); t.links.new(bg.outputs[0],mx.inputs[1]); t.links.new(b2.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],next(q for q in t.nodes if q.type=='OUTPUT_WORLD').inputs[0])
    AZ=math.radians(float(os.environ.get('AZ','268'))); EL=math.radians(float(os.environ.get('EL','50'))); mp.inputs['Rotation'].default_value=(0,0,-(AZ-math.radians(180-360*HU)))
    su=bpy.data.lights.new('sonne','SUN'); su.energy,su.color=(10.5,(1,.93,.82)) if EK else (7.5,(1,.86,.68)); su.angle=math.radians(.6); so=bpy.data.objects.new('sonne',su); sc.collection.objects.link(so); so.rotation_euler=Vector((-math.cos(AZ)*math.cos(EL),-math.sin(AZ)*math.cos(EL),-math.sin(EL))).to_track_quat('-Z','Y').to_euler()
    pl=bpy.data.lights.new('stand','POINT'); pl.energy=28; pl.color=(1,.8,.55); pl.shadow_soft_size=.05; po=bpy.data.objects.new('stand',pl); po.location=(xs_,ys_,2.0); sc.collection.objects.link(po)
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.max_bounces=6; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; sc.render.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.exposure=float(os.environ.get('BEL','.8')); sc.view_settings.look='AgX - Punchy' if os.environ.get('LOOK')=='p' else 'AgX - Medium High Contrast'; echt.kamera(sc)
    cam={}
    def kam(n,s,off,z,s2,off2,z2,f): x,y,_=an(s,off); u,v,_=an(s2,off2); cam[n]=((x,y,z),(u,v,z2),f)
    kam('gasse',S0+7.5,-.9,1.7,S0-20,.3,2.6,24); kam('umm_karim',S0-10.7,min(dv-.5,-dw+4.6),1.6,S0-9.75,-dw+1.1,1.3,33); kam('tuktuk',S0-5.2,-.5,1.35,S0+.4,.6,.95,32); hf=Matrix.Translation((hero[0],hero[1],0))@Matrix.Rotation(hero[2],4,'Z')
    for n_,p_,z_,f_ in(('tuktuk_nah',(3.1,1.9,1.45),(.25,0,.93),34),('tuktuk_nah2',(3.1,-1.9,1.45),(.25,0,.93),34),('karim',(2.1,.75,1.42),(.4,.05,1.22),42)): cam[n_]=(tuple(hf@Vector(p_)),tuple(hf@Vector(z_)),f_)
    kam('spieler',S0+5.2,1.2,2.1,S0-14,.3,1.2,26); kam('oben',S0+13,.9,11.5,S0-16,-.2,1.,24)
    # Orte fuer das Spiel, Unreal-Achsen (cm, y gespiegelt)
    HL=[]
    for l in lines:
        s=8.
        while s<l.length-8:
            x,y,_=an(s,0,l)
            if free.contains(Point(x,y)) and box(-78,-98,78,118).contains(Point(x,y)): HL.append([round(x*100),round(-y*100),round(hz(x,y)*100)])
            s+=12
    json.dump({'start':[round(hero[0]*100),round(-hero[1]*100),0,round(-math.degrees(hero[2]),1)],'mama':[round(xs_*100),round(-ys_*100),0],'halte':HL},open(HG+('/out/orte.json' if ORT=='gasse' else f'/out/orte_{ORT}.json'),'w')); print('Haltepunkte',len(HL))
    MEER and json.dump(SEEDAT,open(HG+'/out/meer.json','w'))
    json.dump(cam,open(HG+('/out/kameras.json' if ORT=='gasse' else f'/out/kameras_{ORT}.json'),'w')); bpy.ops.wm.save_as_mainfile(filepath=f'{HG}/out/{ORT}.blend',compress=True); print('fertig',round(time.time()-t0),'s')
if __name__=='__main__': main()
