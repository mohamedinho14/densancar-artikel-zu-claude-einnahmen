"""Alltag an den Haeusern: Waesche aus echten Kleidungsstuecken, Klimageraet, Ladeneinrichtung"""
import math,random
def farben(simple,h):
    for n,c,r in(('wk_weiss','#c9c4b8',.9),('wk_creme','#bfb294',.9),('wk_hell','#a9bccb',.9),('wk_navy','#232c44',.9),('wk_jeans','#40566f',.92),('wk_grau','#7d7c7a',.92),('wk_schwarz','#232222',.92),('wk_wein','#6d2530',.9),('wk_oliv','#5d6043',.9),('wk_rosa','#c08f8c',.9),('wk_braun','#6a4e3a',.92),('wk_tuerkis','#3f7f80',.9),('wk_senf','#b08a3e',.9),
        ('wr_rot','#9c2b25',.5),('wr_gelb','#c79a35',.5),('wr_blau','#2f5585',.5),('wr_gruen','#3f6f48',.5),('wr_weiss','#d9d5ca',.5),('wr_braun','#6b4a30',.55),('wr_schwarz','#2a2828',.45),('wr_orange','#b8622b',.5),('wr_pappe','#9d7a52',.9),('gebaeck','#a9672c',.75),('gebaeck2','#d0a05c',.8),('blech_hell','#a8a9a6',.35),('fenster_ac','#d6d3c8',.6),('ac_dunkel','#1b1c1d',.7),('ac_gitter','#8e8d86',.6)): simple(n,h(c),r)
BUNT=('wk_weiss','wk_weiss','wk_creme','wk_hell','wk_navy','wk_jeans','wk_grau','wk_schwarz','wk_wein','wk_oliv','wk_rosa','wk_tuerkis','wk_senf','wk_braun'); HOSE=('wk_jeans','wk_jeans','wk_navy','wk_schwarz','wk_grau','wk_braun')
def stueck(b,r,x,y,z,art):
    """Ein Kleidungsstueck, haengt an der Leine (x links, z Leine). Gibt die Breite zurueck. Streifen = Reihen (z, links, rechts)"""
    if art=='hemd': B=r.uniform(.5,.6); H=r.uniform(.62,.74); a=.15; T=[[(0,a-.03,B-a+.03),(-.2,a,B-a),(-H*.6,a+.005,B-a-.005),(-H,a-.012,B-a+.012)],[(-.01,a-.05,a),(-.13,.03,a),(-.27,-.01,a-.045)],[(-.01,B-a,B-a+.05),(-.13,B-a,B-.03),(-.27,B-a+.045,B+.01)]]; m=r.choice(BUNT)
    elif art=='hose': B=r.uniform(.38,.44); H=r.uniform(.92,1.04); q=B/2; T=[[(0,.02,B-.02),(-.26,0,B)],[(-.26,0,q-.004),(-.6,.01,q-.02),(-H,.03,q-.03)],[(-.26,q+.004,B),(-.6,q+.02,B-.01),(-H,q+.03,B-.03)]]; m=r.choice(HOSE)
    elif art=='galabeya': B=r.uniform(.72,.8); H=r.uniform(1.12,1.25); a=.17; T=[[(0,a-.02,B-a+.02),(-.25,a,B-a),(-H*.6,a-.03,B-a+.03),(-H,a-.07,B-a+.07)],[(-.01,a-.05,a),(-.2,.04,a),(-.58,-.02,a-.07)],[(-.01,B-a,B-a+.05),(-.2,B-a,B-.04),(-.58,B-a+.07,B+.02)]]; m=r.choice(('wk_weiss','wk_creme','wk_hell','wk_grau'))
    elif art=='laken': B=r.uniform(.8,1.15); H=r.uniform(.8,1.1); T=[[(0,0,B),(-H*.5,.01,B-.01),(-H,0,B-.02)]]; m=r.choice(('wk_weiss','wk_creme','wk_hell','wk_rosa'))
    elif art=='tuch': B=r.uniform(.34,.5); H=r.uniform(.5,.75); T=[[(0,0,B),(-H*.5,0,B),(-H,.01,B-.01)]]; m=r.choice(('wk_wein','wk_tuerkis','wk_senf','wk_weiss','wk_oliv','wk_rosa','wk_navy'))
    else: B=.2; H=.24; T=[[(0,.02,.09),(-.17,.02,.09),(-.23,.0,.08)],[(0,.12,.19),(-.17,.12,.19),(-.23,.1,.18)]]; m=r.choice(('wk_weiss','wk_schwarz','wk_grau'))
    p,s=r.uniform(0,9),r.uniform(.02,.045); f=lambda u,w:s*math.sin(u*19+p)*(-w/H)**.6+.05*(-w)*math.sin(p)+.008*math.sin(u*47+p*2)
    for t in T:
        n=max(2,min(6,round((t[0][2]-t[0][1])/.13))); v=[]
        for w,l,q in t:
            for i in range(n+1): u=l+(q-l)*i/n; v.append((x+u,y+f(u,w),z+w))
        k=n+1; b.add(v,[(j*k+i,(j+1)*k+i,(j+1)*k+i+1,j*k+i+1)[::-1] for j in range(len(t)-1) for i in range(n)],m,True)
    return B
def leine(b,seed,w,y,z):
    r=random.Random(seed*977+5)
    for q in range(3): b.tube([(-w/2,y+q*.13,z+.02),(0,y+q*.13,z-.02),(w/2,y+q*.13,z+.02)],.004,'pvc',4)
    for sx in(-w/2,w/2): b.tube([(sx,y-.1,z+.02),(sx,y+.35,z+.02)],.012,'iron',5)
    arten=[('hemd','hemd','hose','tuch','socken','hemd'),('laken','tuch','laken','hemd'),('galabeya','hemd','hose','socken','tuch'),('hose','hose','hemd','hemd','socken','tuch')][seed%4]
    for q in(0,2) if seed%2 else (0,1,2):
        x=-w/2+.06+r.uniform(0,.5)
        while x<w/2-.5:
            a=r.choice(arten)
            if a in('laken','galabeya') and x>w/2-1.15: a='hemd'
            x+=stueck(b,r,x,y+q*.13,z-.005,a)+r.uniform(.02,.16)
            if r.random()<(.12 if q==0 else .45): x+=r.uniform(.3,1.1)
def klima(b):
    """Aussengeraet: Gehaeuse, Luefter hinter Ringgitter, Haltewinkel, Schlauch mit Tropfwasser"""
    X,Y0,Y1,H=.4,.10,.38,.55; k=.018
    b.prism([(Y0,0),(Y1-k,0),(Y1,k),(Y1,H-k),(Y1-k,H),(Y0,H)],-X,X,'fenster_ac'); y=Y1+.002; cx,cz,R=-.1,.275,.225
    ring=lambda r0,r1,yy,m,n=20:b.add([(cx+q*math.cos(i/n*math.tau),yy,cz+q*math.sin(i/n*math.tau)) for q in(r0,r1) for i in range(n)],[(i,(i+1)%n,n+(i+1)%n,n+i)[::-1] for i in range(n)],m)
    b.add([(cx+R*math.cos(i/20*math.tau),y,cz+R*math.sin(i/20*math.tau)) for i in range(20)][::-1],[tuple(range(20))],'ac_dunkel')
    for i in range(4): ring(.055+i*.047,.063+i*.047,y+.012,'ac_gitter',16)
    ring(R-.006,R+.012,y+.008,'fenster_ac'); b.add([(cx+.05*math.cos(i/10*math.tau),y+.014,cz+.05*math.sin(i/10*math.tau)) for i in range(10)][::-1],[tuple(range(10))],'ac_gitter')
    for i in range(4): a=i/4*math.tau+.4; c,s=math.cos(a),math.sin(a); b.quad(*[(cx+u*c-v*s,y+.004,cz+u*s+v*c) for u,v in((.05,-.03),(.2,-.055),(.2,.045),(.05,.03))][::-1],'ac_gitter')
    for i in range(8): z=.08+i*.05; b.quad((.36,y,z),(.18,y,z),(.18,y,z+.018),(.36,y,z+.018),'ac_dunkel')
    for sx in(-.3,.3): b.box(sx-.018,0,-.04,sx+.018,.4,0,'iron'); b.box(sx-.018,0,-.32,sx+.018,.03,0,'iron'); b.quad((sx+.01,.03,-.3),(sx+.01,.38,-.03),(sx+.01,.34,-.03),(sx+.01,.03,-.26),'iron'); b.quad((sx+.01,.03,-.26),(sx+.01,.34,-.03),(sx+.01,.38,-.03),(sx+.01,.03,-.3),'iron')
    b.tube([(.4,.2,.1),(.46,.18,.08),(.47,.05,.02),(.45,.025,-.35),(.44,.025,-1.3)],.014,'pvc',5)
WAREN=('wr_rot','wr_gelb','wr_blau','wr_gruen','wr_weiss','wr_weiss','wr_braun','wr_schwarz','wr_orange','wr_pappe')
def regal(b,r,x0,x1,y0,y1,zs,vorn=1):
    """Regal quer zur Blickrichtung mit Reihen gleicher Ware. y1 ist die Vorderkante"""
    b.box(x0,y0,zs[0]-.03,x1,y0+.02,zs[-1]+.42,'wood_brown')
    for z in zs:
        b.box(x0,y0,z-.025,x1,y1,z,'wood_brown'); x=x0+.03
        while x<x1-.12:
            ww=r.uniform(.055,.13); hh=r.uniform(.12,.3); m=r.choice(WAREN); m2=r.choice(WAREN); n=r.randint(3,7)
            for i in range(n):
                if x+ww>x1-.02: break
                if r.random()<.93: q=y1-.04-r.uniform(0,.03); b.box(x,q-.09,z,x+ww,q,z+hh,m); b.quad((x+ww*.92,q+.002,z+hh*.35),(x+ww*.08,q+.002,z+hh*.35),(x+ww*.08,q+.002,z+hh*.72),(x+ww*.92,q+.002,z+hh*.72),m2)
                x+=ww+.012
            x+=.03
def einrichtung(b,kind,X,y):
    r=random.Random(3 if kind=='glass' else 5)
    if kind=='glass':
        regal(b,r,-X-.25,X+.25,y-3.15,y-2.85,(.35,.8,1.25,1.7,2.15)); regal(b,r,-X+.1,-.62,y-.75,y-.45,(.5,.9,1.3)); regal(b,r,.62,X-.1,y-1.0,y-.7,(.5,.9,1.3,1.7))
        b.box(.35,y-2.2,0,X,y-1.6,1.0,'wood_brown'); b.box(.3,y-2.25,1.0,X,y-1.55,1.04,'stone'); b.box(.55,y-2.1,1.04,.85,y-1.85,1.3,'wr_schwarz')
    else: # Backwaren hinter Glas, Tische
        b.box(-X+.1,y-1.15,0,-.62,y-.5,.85,'wood_dark'); b.box(.62,y-1.15,0,X-.1,y-.5,.85,'wood_dark')
        for a,c in((-X+.1,-.62),(.62,X-.1)):
            for z in(.86,1.16):
                b.box(a,y-1.1,z,c,y-.55,z+.015,'blech_hell'); x=a+.05
                while x<c-.09:
                    m=r.choice(('gebaeck','gebaeck2','gebaeck','wr_braun','wk_creme'))
                    for q in range(4): b.lathe([(.042,0),(.045,.03),(.02,.055),(0,.058)],m,6,(x+.045,y-.62-q*.12,z+.015))
                    x+=.105
        regal(b,r,-X-.25,X+.25,y-3.15,y-2.85,(1.1,1.55,2.0)); b.box(-X,y-2.4,0,X*.4,y-1.8,1.05,'wood_dark'); b.box(-X,y-2.45,1.05,X*.42,y-1.75,1.09,'stone')
