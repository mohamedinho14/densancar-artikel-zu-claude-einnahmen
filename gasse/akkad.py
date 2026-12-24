"""Abbas-El-Akkad-Strasse: zwei echte Haeuser, nach freien Fotos ausgemessen und nachgebaut. python akkad.py -> out/akkad.blend
Vorlage: Abbas Mahmoud El-Akad Street 03 und 04, Marsupium, Wikimedia Commons, CC BY 4.0. Allgemeine Namen wie im Original, Marken, Logos und Privatpersonen nicht uebernommen."""
import sys,os,math,random,json,time
HG=os.path.dirname(os.path.abspath(__file__)); HC=HG+'/../corniche'; sys.path[:0]=[HG,HC]
import bpy
from mathutils import Matrix,Vector
from PIL import Image,ImageDraw
import echt,mats,gmats,schrift,props
from mats import N,h
from mb import MB
from echt import scan,mal,mittel,schmutz,kante,ab
# s = Meter entlang der Fassade von links (im Foto), Szene-x = -s; Strasse liegt bei +y
def B(b,s0,s1,y0,y1,z0,z1,m): b.box(-s1,y0,z0,-s0,y1,z1,m)
def kacheln(n,w,hh,c1,c2,fu,ro,b=.03):
    s=N(n); g=s.geo(); q=s.n('ShaderNodeSeparateXYZ',{0:g}); v=s.n('ShaderNodeCombineXYZ',{0:s.math('ADD',q.outputs[0],q.outputs[1]),1:q.outputs[2]}).outputs[0]
    br=s.n('ShaderNodeTexBrick',{'Vector':v,'Color1':h(c1),'Color2':h(c2),'Mortar':h(fu),'Scale':1.,'Mortar Size':.0025,'Mortar Smooth':.2,'Bias':0.,'Brick Width':w,'Row Height':hh},offset=0.,squash=1.)
    c=s.mix(s.math('MULTIPLY',s.noise(s.map(g,(1,1,1)),9,5,.7),.5),br.outputs[0],s.mix(1,br.outputs[0],(.72,.7,.6,1),'MULTIPLY')); f=br.outputs[1]; c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,1.7,8,.72),.55,.75),.5),c,h('#8a8268')); c=schmutz(s,c,g,.7,.16)
    r=s.math('ADD',ro,s.math('MULTIPLY',s.noise(g,3,6),.3)); s.pbr(c,r,s.n('ShaderNodeBump',{'Height':s.math('ADD',s.math('MULTIPLY',f,-1.),s.math('MULTIPLY',s.noise(g,5,3),.6)),'Strength':.8,'Distance':.004}).outputs[0])
def creme():
    s=N('creme'); g=s.geo(); d,hd,ro=scan(s,'yellow_plaster',2.6); a=1/mittel('yellow_plaster'); c=s.mix(1,h('#d9d3bd'),mal(s,s.mix(.88,d,s.bw(d)),a),'MULTIPLY')
    n=s.math('ADD',s.noise(g,.8,9,.68),s.math('MULTIPLY',s.math('SUBTRACT',hd,.5),.15)); m=s.ramp(n,.56,.6); c=s.mix(s.math('MULTIPLY',m,.75),c,h('#c3b3a6')); m2=s.ramp(s.noise(g,1.3,10,.7),.625,.64); c=s.mix(m2,c,h('#8d8474')); f=s.noise(s.map(g,(4,4,.25)),1.,6,.6); c=s.mix(s.math('MULTIPLY',s.ramp(f,.56,.8),.4),c,h('#8a7d64'))
    ao=s.n('ShaderNodeAmbientOcclusion',{'Distance':.3},samples=3).outputs[1]; c=s.mix(s.math('MULTIPLY',ab(s,ao,.8,.25),.5),c,h('#5d5342')); hh=s.math('SUBTRACT',s.math('ADD',s.math('MULTIPLY',hd,.4),s.math('MULTIPLY',s.noise(g,1.1,3),1.)),s.math('ADD',s.math('MULTIPLY',m,.18),s.math('MULTIPLY',m2,.6))); s.pbr(c,s.math('ADD',.4,s.math('MULTIPLY',ro,.5)),s.n('ShaderNodeBump',{'Height':hh,'Strength':1.,'Distance':.016,'Normal':kante(s,.02)}).outputs[0])
def hotelwand(n,grau,rest,ziegel=1.):
    """drei Schichten wie im Foto: helle Farbreste, grauer Grundputz, stellenweise blosse Ziegel"""
    s=N(n); g=s.geo(); q=s.n('ShaderNodeSeparateXYZ',{0:g}); d,hd,ro=scan(s,'damaged_plaster',2.3); b,hb,rb=scan(s,'red_brick_03',1.0)
    gr=mal(s,s.mix(.85,d,s.bw(d)),tuple(x/mittel('damaged_plaster') for x in h(grau)[:3])); re=s.mix(s.ramp(s.noise(g,1.9,5),.4,.6),h(rest),h('#bda398')); re=s.mix(.5,re,mal(s,s.bw(d),tuple(x/mittel('damaged_plaster') for x in h(rest)[:3])))
    nn=s.math('ADD',s.noise(g,.95,12,.74),s.math('MULTIPLY',s.math('SUBTRACT',hd,.5),.2)); m=s.ramp(nn,.565,.58); c=s.mix(m,gr,re)
    zi=s.math('SUBTRACT',s.noise(g,1.1,9,.68),s.math('MULTIPLY',s.math('ABSOLUTE',s.math('SUBTRACT',s.math('MULTIPLY',q.outputs[0],-1.),8.25)),.2)); zi=s.math('SUBTRACT',zi,s.math('MULTIPLY',s.math('ABSOLUTE',s.math('SUBTRACT',q.outputs[2],5.6)),.075)); mz=s.math('MULTIPLY',s.ramp(zi,.38,.4),ziegel); c=s.mix(mz,c,mal(s,s.mix(.55,b,s.bw(b)),.2/mittel('red_brick_03')))
    f=s.noise(s.map(g,(7,7,.22)),1.,7,.66); c=s.mix(s.math('MULTIPLY',s.ramp(f,.55,.7),.45),c,h('#3f372e')); f=s.noise(s.map(g,(11,11,.3)),1.,5,.6); c=s.mix(s.math('MULTIPLY',s.ramp(f,.64,.72),.6),c,h('#d9cfbd')); ao=s.n('ShaderNodeAmbientOcclusion',{'Distance':.3},samples=3).outputs[1]; c=s.mix(s.math('MULTIPLY',ab(s,ao,.8,.25),.5),c,h('#2e271f'))
    hh=s.math('ADD',s.math('ADD',s.math('MULTIPLY',hd,.4),s.math('MULTIPLY',m,.55)),s.math('MULTIPLY',mz,s.math('SUBTRACT',s.math('MULTIPLY',hb,.7),1.3))); s.pbr(c,.88,s.n('ShaderNodeBump',{'Height':hh,'Strength':1.,'Distance':.014,'Normal':kante(s,.015)}).outputs[0])
def lack(n,c,ro=.45,me=0.,st=.35,sc=5):
    s=N(n); g=s.geo(); k=s.mix(s.math('MULTIPLY',s.ramp(s.noise(s.map(g,(1,1,.3)),sc,8,.7),.4,.75),.6),h(c),tuple(x*.5 for x in h(c)[:3])+(1,)); k=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,17,8,.75),.62,.7),.45),k,h('#a39a86')); up=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; k=s.mix(s.math('MULTIPLY',s.ramp(up,.2,.9),st),k,h('#9c8d76')); s.pbr(k,ro,s.n('ShaderNodeBump',{'Height':s.noise(g,40,4),'Strength':.25,'Distance':.002,'Normal':kante(s,.004)}).outputs[0],me)
def bildalpha(n,ro=.4):
    s=N(n); im=bpy.data.images.load(f'{HG}/tex/{n}.png',check_existing=True); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=im); p=s.pbr(t.outputs[0],ro); s.t.links.new(t.outputs[1],p.inputs['Alpha'])
def schriften():
    for n,t,f,c,W,H_ in(('ak_firma','شركة الشرق الأوسط للكهرباء والميكانيكا','ArefRuqaa-Bold.ttf','#7d2024',2700,500),('ak_hotel','فندق الشرق','Amiri-Bold.ttf','#c4343c',1700,640)):
        im=Image.new('RGBA',(W,H_),c+'00'); schrift.txt(ImageDraw.Draw(im),(20,15,W-20,H_-15),t,f,c,560,3 if n=='ak_firma' else 9,c); im=im.crop(im.getchannel('A').getbbox()); im.save(f'{HG}/tex/{n}.png'); bildalpha(n)
def buchstaben(b,s0,s1,z0,z1,y,n,tief=.05,k=9):
    for i in range(k): yy=y+tief*(i+1)/k; b.quad((-s0,yy,z0),(-s1,yy,z0),(-s1,yy,z1),(-s0,yy,z1),n)
def laden(b,s0,s1,z0,z1,m,auf=(0,0),gl=None,rahmen=None):
    """zwei Holzfluegel mit schraegen Lamellen wie im Foto: oben hohes, unten kurzes Feld, je zwei senkrechte Staebe; auf = Oeffnungswinkel links/rechts"""
    rahmen=rahmen or m; w=(s1-s0)/2; O=b.M; B(b,s0-.09,s0,-.05,.05,z0,z1+.09,rahmen); B(b,s1,s1+.09,-.05,.05,z0,z1+.09,rahmen); B(b,s0,s1,-.05,.05,z1,z1+.09,rahmen)
    for i,(a,e) in enumerate(((s0,s0+w-.004),(s0+w+.004,s1))):
        wi=auf[i]
        if wi is None: continue
        hi=-s0 if i==0 else -s1; b.M=O@Matrix.Translation((hi,.03,0))@Matrix.Rotation(-wi if i==0 else wi,4,'Z')@Matrix.Translation((-hi,-.03,0)); zm=z0+(z1-z0)*.29
        for p,q in((a,a+.07),(e-.07,e)): B(b,p,q,0,.045,z0,z1,m)
        for p,q in((z0,z0+.1),(zm-.05,zm+.05),(z1-.09,z1)): B(b,a+.07,e-.07,0,.045,p,q,m)
        for p,q in((z0+.1,zm-.05),(zm+.05,z1-.09)):
            k=int((q-p)/.042)
            for j in range(k): z=p+(j+.5)*(q-p)/k; b.cbox(-(a+e)/2,.022,z,e-a-.14,.045,.007,m,rx=-.75)
        for f in(1/3,2/3): x=a+.07+(e-a-.14)*f; B(b,x-.009,x+.009,.04,.055,z0+.1,z1-.09,m)
    b.M=O
    B(b,s0,s1,-.16,-.15,z0,z1,'dunkel')
    if gl: 
        B(b,s0,s1,-.115,-.105,z0,z1,gl)
        for x in(s0+.03,(s0+s1)/2,s1-.03): B(b,x-.035,x+.035,-.12,-.06,z0,z1,'weisslack')
        for q in(.03,.25,.5,.75,.97): z=z0+(z1-z0)*q; B(b,s0,s1,-.115,-.07,z-.022,z+.022,'weisslack')
def rollo(b,s0,s1,z1,m,y=-.1):
    k=int(z1/.095); pr=[]
    for j in range(k): z=j*z1/k; dz=z1/k; pr+=[(y,z),(y+.022,z+dz*.25),(y+.026,z+dz*.55),(y+.006,z+dz*.92)]
    pr+=[(y,z1),(y-.02,z1),(y-.02,0)]; b.prism(pr,-s1,-s0,m)
    B(b,s0,s0+.05,y-.02,.0,0,z1,'eisen'); B(b,s1-.05,s1,y-.02,.0,0,z1,'eisen'); B(b,s0,s1,y,y+.045,0,.07,'eisen')
def konsole(b,s,z,w=.26,t=.78,hh=.62):
    pr=[(0,z-hh),(.1,z-hh),(.13,z-hh*.7),(.26,z-hh*.42),(.5,z-hh*.3),(t,z-hh*.24),(t,z),(0,z)]; b.prism(pr,-s-w/2,-s+w/2,'creme',False); [b.prism([(p+.012,q-.012) for p,q in pr[:-1]]+[(0,z-.02)],-s-w/2+w*f-.018,-s-w/2+w*f+.018,'creme') for f in(.22,.5,.78)]
def wand(b,s0,s1,z0,z1,m,lo,t=.22):
    """Wand mit rechteckigen Loechern lo=[(s0,s1,z0,z1)], Laibung t tief"""
    xs=sorted({s0,s1,*[q for l in lo for q in l[:2]]}); zs=sorted({z0,z1,*[q for l in lo for q in l[2:]]})
    for a,e in zip(xs,xs[1:]):
        for p,q in zip(zs,zs[1:]):
            if any(l[0]<=a+1e-6 and e<=l[1]+1e-6 and l[2]<=p+1e-6 and q<=l[3]+1e-6 for l in lo): continue
            b.quad((-a,0,p),(-e,0,p),(-e,0,q),(-a,0,q),m)
    for a,e,p,q in lo: b.quad((-a,0,p),(-a,-t,p),(-a,-t,q),(-a,0,q),m); b.quad((-e,-t,p),(-e,0,p),(-e,0,q),(-e,-t,q),m); b.quad((-a,-t,q),(-e,-t,q),(-e,0,q),(-a,0,q),m); b.quad((-a,0,p),(-e,0,p),(-e,-t,p),(-a,-t,p),m)
def seil(b,P,sag,r,m='kabel',n=16):
    for p,q in zip(P,P[1:]): p,q=Vector(p),Vector(q); b.tube([p.lerp(q,i/n)-Vector((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)],r,m,5)
def haus_a(b):
    E=7.85; r=random.Random(4)
    # Erdgeschoss: Kacheln, zwei Rolllaeden, Firmenschild, Schaukasten
    lo=[(1.4,2.95,0,2.46),(5.0,6.97,0,2.46)]; wand(b,0,E,.86,4.1,'kachel_hell',[(a,e,.86,q) for a,e,p,q in lo],.12); wand(b,0,E,0,.86,'kachel_dunkel',[(a,e,0,.86) for a,e,p,q in lo],.12); b.quad((0,-6,0),(0,0,0),(0,0,4.35),(0,-6,4.35),'kachel_hell'); B(b,-.02,1.0,0,.05,0,4.1,'kachel_hell')
    for a,e,p,q in lo: rollo(b,a,e,q,'rollo_petrol')
    B(b,1.36,7.04,.0,.1,2.46,3.6,'schildrand'); B(b,1.44,6.96,.1,.105,2.54,3.52,'schildputz'); buchstaben(b,1.62,6.78,2.63,3.42,.105,'ak_firma',.045)
    B(b,3.13,4.68,0,.16,.87,1.73,'alu_alt'); [B(b,3.2+i*.155,3.2+i*.155+.14,.16,.17,.93,1.67,'alu_blech') for i in range(9)]; B(b,3.1,4.71,0,.19,1.7,1.75,'alu_alt')
    B(b,-.12,E,0,.12,4.05,4.18,'simsgrau'); B(b,0,E,-.05,.02,4.18,4.55,'dreck')
    # drei Geschosse mit durchgehenden Balkonen
    z=4.55; H_=4.05
    for f in range(3):
        fe=[(1.72,3.24),(5.24,6.76)]; zb=z+f*H_; lo=[(a,e,zb+.15,zb+3.42) for a,e in fe]; wand(b,0,E,zb,zb+H_,'creme',lo); b.quad((0,-6,zb),(0,0,zb),(0,0,zb+H_),(0,-6,zb+H_),'creme'); B(b,.0,.55,0,.06,zb,zb+H_-.6,'creme'); B(b,.0,E,0,.07,zb+H_-.62,zb+H_-.5,'creme')
        for i,(a,e) in enumerate(fe):
            if f==0: laden(b,a+.09,e-.09,zb+.15,zb+3.33,'tuerkis',(.05,.03) if i else (.04,.06))
            elif f==1: laden(b,a+.09,e-.09,zb+.15,zb+3.33,'weissalt',(1.95,2.0) if not i else(2.3,None),'glas_alt','gruenlack'); i and laden(b,(a+e)/2,e-.09+.0,zb+.15,zb+3.33,'gruenlack',(.02,.02))
            else: laden(b,a+.09,e-.09,zb+.15,zb+3.33,'gruenlack',(2.5,2.4),'glas_alt')
        # Balkon
        a,e=.68,7.28; t=.92; B(b,a,e,0,t,zb-.02,zb+.14,'creme'); B(b,a,e,t-.13,t,zb+.14,zb+1.03,'creme'); B(b,a,a+.13,0,t-.13,zb+.14,zb+1.03,'creme'); B(b,e-.13,e,0,t-.13,zb+.14,zb+1.03,'creme'); B(b,a-.03,e+.03,t-.16,t+.04,zb+1.03,zb+1.09,'creme'); B(b,3.82,3.98,0,.75,zb+1.,zb+1.72,'creme')
        for s in(1.0,3.05,4.75,7.0):
            if f: konsole(b,s,zb-.02)
            else: B(b,s-.22,s+.22,0,.62,4.02,4.42,'dreck'); B(b,s-.28,s+.28,0,.8,4.42,4.53,'dreck')
        for s in(1.9,4.7) if f else (): b.tube([(-s,t+.02,zb+1.),(-s,t+.12,zb+1.05),(-s,t+.12,zb+1.35)],.012,'eisen',6)
    zt=z+3*H_; B(b,-.1,E,-.2,.18,zt,zt+.22,'creme'); B(b,0,E,-.25,0,zt+.22,zt+1.,'creme'); b.quad((0,-6,zt),(0,0,zt),(-E,0,zt),(-E,-6,zt),'simsgrau')
    b.lathe([(0,3.98),(.05,3.96),(.12,3.9),(.03,3.86),(0,3.85)],'weisslack',14,(-4.15,.35,0)); b.tube([(-7.72,.05,0),(-7.72,.05,2.05)],.035,'rohrblau',10)
def haus_b(b):
    a,E=7.85,11.35; z=4.45; H_=3.7
    # Erdgeschoss: gerippte dunkle Verkleidung, Eingang, Schild mit Metallbuchstaben
    wand(b,a+.02,E+.35,0,3.0,'braunblech',[(8.62,10.38,0,2.9)],.75); k=34
    for i in range(k):
        s=a+.05+i*(E+.33-a-.05)/k
        if not 8.55<s<10.4: B(b,s,s+.055,0,.022,0,2.95,'braunblech')
    for s0,s1,y in((8.62,8.72,-.72),(10.28,10.38,-.72),(9.47,9.53,-.72)): B(b,s0,s1,y,y+.07,0,2.35,'tuerbraun')
    B(b,8.62,10.38,-.72,-.64,2.3,2.42,'tuerbraun'); B(b,8.62,10.38,-.72,-.64,2.8,2.9,'tuerbraun'); B(b,8.95,10.05,-.7,-.62,2.47,2.75,'tuerbraun'); B(b,8.72,9.47,-.7,-.69,1.25,2.3,'glas_alt'); B(b,8.72,9.47,-.7,-.69,.62,1.18,'glas_alt'); B(b,8.72,9.47,-.71,-.65,0,.62,'tuerbraun'); B(b,8.72,9.47,-.71,-.65,1.18,1.25,'tuerbraun')
    O=b.M; b.M=O@Matrix.Translation((-10.28,-.7,0))@Matrix.Rotation(-.45,4,'Z')@Matrix.Translation((10.28,.7,0)); [B(b,*q,'tuerbraun') for q in((9.53,9.6,-.72,-.67,0,2.3),(10.21,10.28,-.72,-.67,0,2.3),(9.6,10.21,-.72,-.67,0,.62),(9.6,10.21,-.72,-.67,1.18,1.25),(9.6,10.21,-.72,-.67,2.22,2.3))]; B(b,9.6,10.21,-.7,-.69,.62,2.22,'glas_alt'); b.M=O
    B(b,8.6,10.4,-3,-2.9,0,2.9,'dunkel'); B(b,8.55,8.6,-3,-.7,0,2.9,'dunkel'); B(b,10.4,10.45,-3,-.7,0,2.9,'dunkel'); B(b,8.6,10.4,-3,-.7,2.88,2.92,'dunkel'); B(b,8.62,10.38,-2.9,0,-.02,.02,'simsgrau')
    B(b,a+.03,E+.3,0,.17,2.98,4.2,'schildbraun'); B(b,a+.0,E+.33,0,.19,2.94,2.99,'eisen'); buchstaben(b,8.4,10.95,3.17,3.98,.17,'ak_hotel',.07)
    for f in range(3):
        zb=z+f*H_; fe=(8.72,9.98); lo=[(fe[0],fe[1],zb+.95,zb+3.17)]; wand(b,a,E,zb-.22 if not f else zb,zb+H_,'hotel',lo); m='graulack'
        if f==0: laden(b,fe[0]+.09,fe[1]-.09,zb+.95,zb+3.08,m,(.12,.1))
        elif f==1: laden(b,fe[0]+.09,fe[1]-.09,zb+.95,zb+3.08,'weissalt',(2.6,None),'pappe','weisslack')
        else: laden(b,fe[0]+.09,fe[1]-.09,zb+.95,zb+3.08,m,(None,1.9),'pappe',m)
        B(b,fe[0]-.12,fe[1]+.12,-.02,.12,zb+.87,zb+.95,'hotelsims'); [B(b,*q,0,.035,zb+.95,zb+3.27,'hotelsims') for q in((fe[0]-.14,fe[0]),(fe[1],fe[1]+.14))]; B(b,fe[0]-.14,fe[1]+.14,0,.04,zb+3.17,zb+3.29,'hotelsims')
        for q,(t,d0,d1) in enumerate(((.07,.0,.07),(.13,.07,.14),(.18,.14,.2),(.1,.2,.26))): B(b,a,E+.02,0,t,zb+H_-.26+d0-.0,zb+H_-.26+d1,'hotelsims')
    zt=z+3*H_; B(b,a,E,-.25,0,zt,zt+.5,'hotel'); b.quad((-E,0,0),(-E,-6,0),(-E,-6,zt),(-E,0,zt),'hotel')
    # Fallrohr mit Holzstamm darunter
    b.tube([(-7.98,.14,13.5),(-7.94,.14,8.4),(-7.96,.14,5.2),(-8.08,.15,1.85)],.062,'rohr',12); [b.lathe([(.075,zz-.06),(.08,zz-.05),(.08,zz+.05),(.075,zz+.06)],'rohr',12,(x,.145,0)) for zz,x in((4.3,-7.99),(7.4,-7.945),(8.25,-7.94),(2.6,-8.05))]; b.tube([(-7.45,.05,4.38),(-7.98,.12,4.36)],.045,'rohr',10); b.tube([(-8.0,.1,4.52),(-8.35,.1,4.5)],.07,'eisen',10)
    k=22; q_=random.Random(2); v=[]; n_=12
    for i in range(k+1):
        t=i/k; cx,cy,cz=-8.44+.37*t**.8+.02*math.sin(t*9),.62-.42*t**.7,-.02+2.*t; v+=[(cx+(.105-.02*t)*(1+.16*math.sin(3*j+t*5)+q_.uniform(-.09,.09))*math.cos(j*math.tau/n_),cy+(.105-.02*t)*(1+q_.uniform(-.1,.1))*math.sin(j*math.tau/n_),cz) for j in range(n_)]
    b.add(v,[(i*n_+j,i*n_+(j+1)%n_,(i+1)*n_+(j+1)%n_,(i+1)*n_+j) for i in range(k) for j in range(n_)]+[tuple(k*n_+j for j in range(n_))],'stamm',True)
def nachbarn(b):
    # rechts: blau-weisser Laden, darueber weisse Wand mit Glaserker
    B(b,11.7,12.45,0,.12,0,.98,'blau'); B(b,11.7,12.45,0,.12,.98,1.72,'grauweiss'); B(b,11.7,12.45,0,.12,1.72,2.8,'blau'); B(b,11.55,15.5,0,.75,2.8,3.95,'grauweiss'); B(b,11.5,15.5,0,.8,3.95,4.3,'blau'); rollo(b,12.5,15.2,2.8,'rollo_beige',-.05); wand(b,11.35,16,4.2,15.,'weisswand',[(13.2,14.2,5.4,7.4),(13.2,14.2,8.9,10.8)]); [laden(b,13.29,14.11,z,z+1.9,'graulack',(.05,.05)) for z in(5.4,8.9)]
    for z in(8.2,11.6): B(b,12.6,16,0,1.25,z-.0,z+.16,'weisswand'); B(b,12.6,16,1.13,1.25,z+.16,z+.75,'weisswand'); B(b,12.6,12.72,0,1.25,z+.16,z+.75,'weisswand')
    B(b,12.65,16,.05,1.2,12.4,13.9,'glas_alt'); [B(b,12.6+i*.8,12.66+i*.8,1.17,1.24,12.35,13.9,'eisen') for i in range(5)]; B(b,12.55,16,0,1.3,13.9,14.3,'weisswand'); B(b,11.9,12.75,.05,.45,4.32,4.95,'folie_grau')
    b.tube([(-11.5,.05,5.6),(-11.5,.3,5.7),(-11.95,.9,6.35)],.025,'rohr',7); b.cbox(-12.0,1.02,6.42,.2,.42,.07,'rohr',rx=.35); b.tube([(-11.25,.05,5.0),(-11.3,.12,4.5),(-11.55,.15,4.2),(-11.42,.12,3.5)],.028,'grauweiss',7)
    # links: Seitengasse, dunkles Haus dahinter
    O=b.M; b.M=O@Matrix.Translation((.75,-3.2,0))@Matrix.Rotation(.5,4,'Z'); wand(b,-9,0,0,15,'hotel2',[(-1.6,-.7,z,z+1.7) for z in(4.6,7.9,11.2)]+[(-4.,-3.1,z,z+1.7) for z in(4.6,7.9,11.2)]); [laden(b,s+.09,s+.81,z,z+1.61,'braunlack',(.06,.05)) for z in(4.6,7.9,11.2) for s in(-1.6,-4.)]; B(b,-9,0,0,.7,3.3,3.45,'dreck'); b.M=O
def strasse(b,r):
    B(b,-14,24,-7,2.35,-.12,0,'gehweg'); B(b,-14,24,2.35,2.62,-.17,.015,'bordstein'); b.quad((14,2.6,-.15),(-24,2.6,-.15),(-24,30,-.15),(14,30,-.15),'strasse')
    for _ in range(420):
        s,y=r.uniform(-3,15),2.7+abs(r.gauss(0,1.6)); g=r.uniform(.006,.03); a=r.uniform(0,6.3); z=-.147; k=5; b.add([(-s+g*math.cos(a+j*1.26)*r.uniform(.7,1.2),y+g*math.sin(a+j*1.26),z) for j in range(k)]+[(-s,y,z+g*r.uniform(.2,.7))],[(j,(j+1)%k,k) for j in range(k)],r.choice(('simsgrau','simsgrau','dreck','stamm','weisslack')))
    # kaputter Schrank am Strassenrand, Tuete mit Karton
    O=b.M; b.M=O@Matrix.Translation((-10.6,3.7,-.15))@Matrix.Rotation(.06,4,'Z'); [b.box(*q,'sperrholz') for q in((-1.2,-.3,0,1.2,-.27,.5),(-1.2,.25,0,-.9,.28,.42),(1.17,-.3,0,1.2,.28,.5),(-1.2,-.3,0,-1.17,.28,.46),(-1.15,-.3,.02,1.15,.28,.05),(-.1,.24,.05,1.18,.27,.3),(-.02,-.28,.05,.0,.26,.46))]; b.cbox(.1,-.02,.52,2.5,.14,.035,'stamm',rz=.05,ry=.02); b.cbox(-.2,.12,.55,2.1,.1,.03,'sperrholz',rz=-.07); b.cbox(.2,-.2,.5,2.3,.18,.02,'sperrholz',rz=.02); b.M=O
def main():
    t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mats.build(); gmats.build(); echt.materialien(); schriften(); sc=bpy.context.scene; r=random.Random(9)
    kacheln('kachel_hell',.15,.2,'#8d907b','#6f7561','#55544a',.2); kacheln('kachel_dunkel',.112,.2,'#0c2b20','#1a4333','#6f725f',.1); creme(); hotelwand('hotel','#625c56','#c4b9ab'); hotelwand('hotel2','#4a443e','#5d554c',0.); hotelwand('hotelsims','#5e554b','#8a7d6d',0.); hotelwand('weisswand','#b9b4a9','#d3cfc6',0.); hotelwand('simsgrau','#77705f','#8b8471',0.); hotelwand('dreck','#2f2a25','#4a4239',0.)
    for n,c,ro,me in(('tuerkis','#2a938f',.55,0),('gruenlack','#2f9a63',.5,0),('weissalt','#c9c8c4',.6,0),('weisslack','#d5d3cc',.5,0),('graulack','#5f5851',.8,0),('braunlack','#3d2f25',.7,0),('rollo_petrol','#1c4240',.5,.15),('rollo_beige','#b9ab8a',.5,.2),('eisen','#2b2a29',.6,.5),('schildrand','#3b434b',.6,0),('alu_alt','#a7a9a8',.4,.8),('alu_blech','#b5b7b6',.38,.85),('braunblech','#2c211c',.42,.2),('tuerbraun','#3a2c22',.4,.3),('rohrblau','#1f69b5',.4,0),('rohr','#7f8386',.55,.2),('blau','#141f58',.45,0),('grauweiss','#a9adb4',.5,0),('folie_grau','#8f9499',.45,.1),('sperrholz','#4d3524',.75,0),('stamm','#75675a',.95,0)): lack(n,c,ro,me)
    s=N('schildputz'); g=s.geo(); s.pbr(s.mix(s.noise(g,30,5),h('#a08468'),h('#836a52')),.9,s.n('ShaderNodeBump',{'Height':s.noise(g,45,6,.7),'Strength':1.,'Distance':.012}).outputs[0])
    s=N('schildbraun'); g=s.geo(); q=s.n('ShaderNodeMapping',{'Vector':g,'Rotation':(0,.785,0)}).outputs[0]; w=s.n('ShaderNodeTexChecker',{'Vector':q,'Scale':16.,'Color1':h('#3b2a26'),'Color2':h('#5b4139')}).outputs[0]; s.pbr(schmutz(s,w,g,.6),.55,s.bump(s.bw(w),.5,.004))
    s=N('dunkel'); s.pbr(h('#0c0b0a'),.9); s=N('pappe'); g=s.geo(); s.pbr(s.mix(s.ramp(s.noise(g,1.7,2),.45,.55),h('#c2ad84'),h('#a87748')),.9); mats.glass('glas_alt',.06,.25,1.,.05)
    s=N('gehweg'); g=s.geo(); br=s.n('ShaderNodeTexBrick',{'Vector':g,'Color1':h('#a29a8b'),'Color2':h('#857d70'),'Mortar':h('#4d463c'),'Scale':1.,'Mortar Size':.006,'Mortar Smooth':.3,'Brick Width':.2,'Row Height':.2},offset=.5); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,1.1,9,.72),.45,.7),.55),br.outputs[0],h('#77694f')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,2.7,5),.64,.72),.5),c,h('#3d352b')); s.pbr(c,.85,s.n('ShaderNodeBump',{'Height':s.math('SUBTRACT',s.noise(g,6,6),s.math('MULTIPLY',br.outputs[1],1.4)),'Strength':1.,'Distance':.006}).outputs[0])
    echt.stein('bordstein',('rough_concrete','dirty_concrete'),1.6,.3,.01)
    s=N('strasse'); g=s.geo(); a,ha,ra=scan(s,'road_damaged',2.9); c=mal(s,s.mix(.6,a,s.bw(a)),.16/mittel('road_damaged')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,.7,10,.74),.45,.7),.5),c,h('#6f6656')); s.pbr(c,.9,s.n('ShaderNodeBump',{'Height':ha,'Strength':1.,'Distance':.02}).outputs[0])
    b=MB(); haus_a(b); haus_b(b); nachbarn(b); strasse(b,r)
    # Kabelbuendel quer ueber die Fassaden
    for i in range(7): o=.03*i; seil(b,[(3.4,2.2+o,6.6+o*3),(-.2,1.05,7.35+r.uniform(0,.25)),(-7.1,1.0+o,7.75+r.uniform(0,.12)),(-10.7,.35+o,7.7-o),(-15.5,1.6,7.0+o*5)],r.uniform(.06,.42),r.uniform(.006,.012))
    for i in range(3): seil(b,[(1.2,1.1,8.35+.05*i),(-7.1,1.05,8.6+.04*i),(-11.7,1.,7.95),(-17,2.5,7.6+.2*i)],.08+.05*i,.008)
    for i in range(16): a=i*.8; b.tube([(-10.6+.14*math.cos(a+j)*r.uniform(.6,1.3),.22+.05*math.sin(j*2+a),7.5+.12*math.sin(a+j)*r.uniform(.5,1.3)) for j in range(6)],.007,'kabel',4)
    seil(b,[(-3.3,.05,7.),(-3.9,.7,6.),(-6.0,.1,3.9)],.25,.004); seil(b,[(-.05,.1,4.0),(-2.8,.2,4.05),(-7.7,.12,4.0)],.12,.009)
    me=b.mesh('akkad',0); uv=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap')
    for mi,m in enumerate(me.materials):
        if not m.name.startswith('ak_'): continue
        L=[i for p in me.polygons if p.material_index==mi for i in p.loop_indices]; co=[me.vertices[me.loops[i].vertex_index].co for i in L]; x0,x1,z0,z1=min(c.x for c in co),max(c.x for c in co),min(c.z for c in co),max(c.z for c in co)
        for i,c in zip(L,co): uv.data[i].uv=((x1-c.x)/(x1-x0),(c.z-z0)/(z1-z0))
    o=bpy.data.objects.new('akkad',me); sc.collection.objects.link(o); o.color=(1,1,1,1)
    for n,s_,y,ro,sk in(('trashbag',11.72,.55,.4,.75),('cardboard_box_01',11.75,.6,.2,.8)):
        me=props.join(f'{HG}/models/{n}/{n}.gltf',0); c=[(max(v.co[i] for v in me.vertices)+min(v.co[i] for v in me.vertices))/2 for i in(0,1)]; me.transform(Matrix.Translation((-c[0],-c[1],0))); o=bpy.data.objects.new(n,me); o.location=(-s_,y,.32 if n=='trashbag' else 0); o.rotation_euler[2]=ro; o.scale=(sk,)*3; sc.collection.objects.link(o)
    # bedeckter Himmel wie im Foto
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; t=wd.node_tree; en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(HC+'/tex/ph/kloppenheim_06_puresky_4k.hdr'); bg=[x for x in t.nodes if x.type=='BACKGROUND'][0]; hs=t.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.15; t.links.new(en.outputs[0],hs.inputs['Color']); t.links.new(hs.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.75
    su=bpy.data.lights.new('sonne','SUN'); su.energy=1.6; su.color=(1,.98,.95); su.angle=math.radians(35); so=bpy.data.objects.new('sonne',su); sc.collection.objects.link(so); so.rotation_euler=Vector((.35,-.75,-1.)).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.use_denoising=True; c.max_bounces=6; c.transparent_max_bounces=24; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - High Contrast'; sc.view_settings.exposure=-.12; echt.kamera(sc,.05)
    json.dump({'foto04':((-6.6,9.9,1.5),(-6.45,0,3.75),25.),'foto03':((-5.4,8.3,1.55),(-7.55,0,5.9),24.)},open(HG+'/out/kameras_akkad.json','w')); os.makedirs(HG+'/out',exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=HG+'/out/akkad.blend',compress=True); print('fertig',round(time.time()-t0),'s')
if __name__=='__main__': main()
