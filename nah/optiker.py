"""Nahstueck, linker Teil: Ecke gegenueber der Seitenstrasse (x 8 .. 27.5): Optiker, Fotoladen, Lampenladen, Handyladen,
erster Stock mit Plakatfenstern, Banner, Klimageraeten, Markise, darueber Balkone. Achsen wie in basis.py.
Masse aus Fotos zurueckgerechnet (Kameras FOTO unten). Echte Schriftzuege liegen nur lokal in echt/ (nicht im Repo), sonst Ersatznamen.
Braucht uharfbuzz + Pillow mit raqm fuer arabische Schrift."""
import sys,os,math,json,random,io,tarfile,urllib.request
HG=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HG)
from basis import *
import numpy as np, bmesh
from mathutils.geometry import tessellate_polygon
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
# Kamera je Vergleichsfoto: Ort, gier, nick, roll, Brennweite in mm (Sensor 36)
FOTO={'10':((17.414,3.819,2.112),1.077,-.029,-.023,35.86),'11':((17.182,2.874,1.981),.075,.055,.052,24.97),'12':((19.046,3.369,1.983),-.582,.182,.128,20.32)}
def _json(n,d):
    if os.environ.get('OP_ERSATZ') or not os.path.exists(f'{HG}/echt/{n}'): return d # OP_ERSATZ=1: Ersatznamen erzwingen
    return {**d,**json.load(open(f'{HG}/echt/{n}'))}
T=_json('texte_optiker.json',dict(optik_ar='سفيرة',optik_ar_klein='للبصريات',optik_la='Safira',optik_unter='optics',optik_url='www.safira.example',foto_ar='بابيل',foto_ar2='بابيل فوتو',licht_la='LICHT',licht_ar='ليخت',
  mobil1='UP',mobil2='TODATE',mobil3=['PHONE','&','CO'],streifen1='MOBILE',streifen2='PHONES',zahl1='ادفع',zahl2='هنا',schule_la='UCMATH',schule_la2='Academy',schule_ar1='أكاديمية',schule_ar2='يوسي ماث',schild_oben='قاعة النور',schild_seite1='مكتب هندسي',schild_seite2='استشارات وديكور'))
F=_json('formen_optiker.json',{})
GEN=HG+'/tex/op_gen'; SCHR=HG+'/tex/op_schrift'
R=random.Random(7); V=.33 # Lampen- und Handyladen samt Obergeschoss dort: Zugabe in x
# ---------------------------------------------------------------- Schrift und Formen
def sf(name):
    """Schriftdatei als TTF, z.B. 'poppins-latin-700' (fontsource, OFL)"""
    z=f'{SCHR}/{name}.ttf'
    if not os.path.exists(z):
        from fontTools.ttLib import TTFont
        os.makedirs(SCHR,exist_ok=True); w=f'{SCHR}/{name}.woff'
        if not os.path.exists(w):
            p=name.rsplit('-',2)[0]; v=json.load(urllib.request.urlopen(f'https://registry.npmjs.org/@fontsource/{p}/latest'))['version']
            t=tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(f'https://registry.npmjs.org/@fontsource/{p}/-/{p}-{v}.tgz').read())); open(w,'wb').write(t.extractfile(f'package/files/{name}-normal.woff').read())
        f=TTFont(w); f.flavor=None; f.save(z)
    return z
def umriss(text,font,hoehe,sperr=0.):
    """Text -> Liste von Teilen [aussen,loch,...] je Glyphe, Mitte im Ursprung, hoehe = Gesamthoehe; arabisch richtig verbunden"""
    import uharfbuzz as hb
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    tt=TTFont(sf(font)); gs=tt.getGlyphSet(); o=tt.getGlyphOrder(); f=hb.Font(hb.Face(hb.Blob.from_file_path(sf(font)))); b=hb.Buffer(); b.add_str(text); b.guess_segment_properties(); hb.shape(f,b); X=0; teile=[]
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        pen=DecomposingRecordingPen(gs); gs[o[i.codepoint]].draw(pen); K=[];c=[]
        for op,a in pen.value:
            if op=='moveTo': c=[a[0]]
            elif op=='lineTo': c.append(a[0])
            elif op=='qCurveTo':
                q=list(a); s=c[-1]
                for j in range(len(q)-1):
                    m=q[j]; e=q[j+1] if j==len(q)-2 else((q[j][0]+q[j+1][0])/2,(q[j][1]+q[j+1][1])/2)
                    for t in(.2,.4,.6,.8,1.): c.append(tuple((1-t)**2*s[k]+2*t*(1-t)*m[k]+t*t*e[k] for k in(0,1)))
                    s=e
            elif op=='curveTo':
                s=c[-1]
                for t in(.125,.25,.375,.5,.625,.75,.875,1.): c.append(tuple((1-t)**3*s[k]+3*t*(1-t)**2*a[0][k]+3*t*t*(1-t)*a[1][k]+t**3*a[2][k] for k in(0,1)))
            elif op in('closePath','endPath') and len(c)>2: K.append([(x+X+p.x_offset,y+p.y_offset) for x,y in(c[:-1] if c[0]==c[-1] else c)])
        X+=p.x_advance+sperr*tt['head'].unitsPerEm; teile+=gruppen(K)
    return einpassen(teile,hoehe)
def drin(p,k):
    r=False
    for (x1,y1),(x2,y2) in zip(k,k[1:]+k[:1]):
        if (y1>p[1])!=(y2>p[1]) and p[0]<(x2-x1)*(p[1]-y1)/(y2-y1)+x1: r=not r
    return r
def gruppen(K):
    t=[sum(drin(k[0],q) for q in K if q is not k)%2 for k in K]; A=[[k] for k,l in zip(K,t) if not l]
    for k,l in zip(K,t):
        if l: next((a for a in A if drin(k[0],a[0])),A[0] if A else [k]).append(k)
    return A
def einpassen(teile,hoehe):
    P=[p for t in teile for k in t for p in k]; x0=min(p[0] for p in P);x1=max(p[0] for p in P);y0=min(p[1] for p in P);y1=max(p[1] for p in P); s=hoehe/(y1-y0)
    return [[[((x-(x0+x1)/2)*s,(y-(y0+y1)/2)*s) for x,y in k] for k in t] for t in teile]
def biege(teile,f): return [[[f(x,y) for x,y in k] for k in t] for t in teile]
def fett(teile,d):
    """Umrisse nach aussen versetzen"""
    r=[]
    for t in teile:
        n=[]
        for i,k in enumerate(t):
            g=sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(k,k[1:]+k[:1])); k=k if (g>0)==(i==0) else k[::-1]; q=[]
            for a,p,c in zip(k[-1:]+k[:-1],k,k[1:]+k[:1]):
                e=Vector((c[0]-a[0],c[1]-a[1])); e=e.normalized() if e.length>1e-9 else Vector((1,0)); q.append((p[0]+e.y*d,p[1]-e.x*d))
            n.append(q)
        r.append(n)
    return r
def breite(teile): P=[p[0] for t in teile for k in t for p in k]; return max(P)-min(P)
def lage(o,rechts,hoch):
    """Matrix fuer eine Schildebene: Ursprung, Leserichtung rechts, oben; Dicke wachst zum Betrachter"""
    r=Vector(rechts).normalized(); u=Vector(hoch).normalized(); n=r.cross(u); return Matrix(((r.x,u.x,n.x,o[0]),(r.y,u.y,n.y,o[1]),(r.z,u.z,n.z,o[2]),(0,0,0,1)))
def front(x,y,z,dreh=0.): return lage((x,y,z),(-math.cos(dreh),0,math.sin(dreh)),(math.sin(dreh),0,math.cos(dreh)))
def platten(name,teile,dicke,vorn,seite,M,fase=.0025,ab=0.):
    """ausgesaegte Buchstaben: Vorderseite und Kante mit eigenem Material"""
    v=[];f=[];mi=[]
    for t in teile:
        t=[[(p[0],p[1]) for p in k] for k in t]
        def fl(k): return sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(k,k[1:]+k[:1]))
        t=[k if (fl(k)>0)==(i==0) else k[::-1] for i,k in enumerate(t)]; o=len(v); al=[p for k in t for p in k]
        v+=[(x,y,ab+dicke) for x,y in al]+[(x,y,ab) for x,y in al]; n=len(al)
        for d in tessellate_polygon([[Vector((x,y,0)) for x,y in k] for k in t]):
            a,b,c=[al[i] for i in d]; q=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
            if abs(q)<1e-12: continue
            f.append([o+i for i in(d if q>0 else d[::-1])]); mi.append(0)
        j=0
        for k in t:
            for i in range(len(k)): a=j+i;b=j+(i+1)%len(k); f.append([o+a,o+n+a,o+n+b,o+b]); mi.append(1)
            j+=len(k)
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(bpy.data.materials[vorn]); me.materials.append(bpy.data.materials[seite]); me.polygons.foreach_set('material_index',mi); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=M
    if fase: b=o.modifiers.new('fase','BEVEL'); b.width=fase; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=.7; b.use_clamp_overlap=True
    return o
def spline(pkt,n=26):
    """Catmull-Rom durch (u,v,breite)"""
    P=[np.array(p,float) for p in pkt]; P=[2*P[0]-P[1]]+P+[2*P[-1]-P[-2]]; r=[]
    for a,b,c,d in zip(P,P[1:],P[2:],P[3:]):
        for t in np.linspace(0,1,n,endpoint=False): r.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    r.append(P[-2]); return r
# ---------------------------------------------------------------- Bilder (Drucke), selbst gezeichnet
def gen(name,f):
    p=f'{GEN}/{name}{"" if F else "_ersatz"}.png'
    if not os.path.exists(p) or os.environ.get('OP_NEU'): os.makedirs(GEN,exist_ok=True); f().save(p)
    return p
def rausch(b,h_,gr,seed,okt=4):
    """weiches Rauschen 0..1"""
    g=np.random.default_rng(seed); s=np.zeros((h_,b)); a=1.;su=0
    for o in range(okt):
        k=max(2,int(gr/2**o)); q=Image.fromarray((g.random((max(2,h_//k+2),max(2,b//k+2)))*255).astype('uint8')).resize((b,h_),Image.BICUBIC); s+=a*np.asarray(q)/255.; su+=a; a*=.5
    s/=su; return np.clip((s-.5)*1.8+.5,0,1)
def schreib(d,xy,text,font,gr,farbe,anker='mm',**k): d.text(xy,text,font=ImageFont.truetype(sf(font),int(gr)),fill=farbe,anchor=anker,**k)
def b_fotoschild():
    W,H,S=3730,1330,1000; n=rausch(W,H,500,1); im=np.zeros((H,W,3)); im[:]=(20,25,33); im+= (n[...,None]-.4)*np.array((16,19,22)); im+=(rausch(W,H,3,2,1)[...,None]-.5)*7
    im=Image.fromarray(np.clip(im,0,255).astype('uint8'))
    f=F.get('foto_schild')
    if not f:
        d=ImageDraw.Draw(im); schreib(d,(W*.55,H*.55),T['foto_ar'],'aref-ruqaa-arabic-700',700,(196,226,204)); return im
    ox=18.18-f['x']; oz=f['z']-2.895; mm=lambda u,v:((u+ox)*S,H-(v+oz)*S); ges=Image.new('L',(W,H),0)
    for st in f['striche']:
        p=spline(st,40); m=Image.new('L',(W,H),0); dm=ImageDraw.Draw(m); far=Image.new('RGB',(W,H)); df=ImageDraw.Draw(far); N_=len(p)
        for i,(u,v,w) in enumerate(p):
            x,y=mm(u,v); r=max(.8,w*S/2); t=i/(N_-1); q=.5+.5*math.cos(t*math.tau*1.0); c=[int(a*q+b*(1-q)) for a,b in zip((146,196,160),(222,236,226))]
            dm.ellipse((x-r,y-r,x+r,y+r),fill=255); df.ellipse((x-r-3,y-r-3,x+r+3,y+r+3),fill=tuple(c))
        # Glanzkante links oben, dunkler rechts unten, Schatten dort, wo ein Strich ueber den anderen laeuft
        sh=ImageChops.multiply(m.filter(ImageFilter.GaussianBlur(16)),ges).point(lambda a:int(a*.62)); im.paste((24,70,58),mask=sh)
        e=ImageChops.subtract(m,ImageChops.offset(m.filter(ImageFilter.GaussianBlur(9)),7,9)); e2=ImageChops.subtract(m,ImageChops.offset(m.filter(ImageFilter.GaussianBlur(9)),-7,-9)); far.paste((240,247,240),mask=e.point(lambda a:int(a*.45))); far.paste((92,150,116),mask=e2.point(lambda a:int(a*.4)))
        im.paste(far,mask=m); ges=ImageChops.lighter(ges,m)
    d=ImageDraw.Draw(im)
    for u,v,r in f['punkte']: x,y=mm(u,v); r*=S; d.ellipse((x-r,y-r,x+r,y+r),fill=(188,222,190)); d.ellipse((x-r*.8,y-r*.85,x+r*.55,y+r*.5),fill=(202,231,204))
    return im.filter(ImageFilter.GaussianBlur(.8))
def b_rollofarbe():
    S=1100; W,H=int(1.75*S),int(1.2*S); im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); f=F.get('foto_rollo')
    if not f: schreib(d,(W/2,H/2),T['foto_ar2'],'aref-ruqaa-arabic-700',560,235); return im
    for st in f['striche']:
        for u,v,w in spline(st,60): r=max(.8,w*S/2); x,y=u*S,H-v*S; d.ellipse((x-r,y-r,x+r,y+r),fill=235)
    for u,v,r in f['punkte']: x,y=u*S,H-v*S; r*=S; d.ellipse((x-r,y-r*1.05,x+r,y+r*1.05),fill=235)
    for u,v,r in f['rauten']: x,y=u*S,H-v*S; r*=S; d.polygon([(x-r,y-r*.15),(x+r*.1,y-r),(x+r,y+r*.1),(x-r*.1,y+r)],fill=235)
    im=im.filter(ImageFilter.GaussianBlur(2.2)); return Image.fromarray((np.asarray(im)*(.86+.2*rausch(W,H,60,5))).clip(0,255).astype('uint8'))
def b_plakat(i):
    def f():
        W,H=512,1100; n=rausch(W,H,230,40+i,5); q=rausch(W,H,120,80+i,4); w=np.array((226,238,246.)); b=np.array((48,132,196.)); t=np.clip((n-.50)*2.6,0,.85)[...,None]; im=w*(1-t)+b*t; t2=np.clip((q-.66)*5,0,1)[...,None]; im=im*(1-t2)+np.array(((20,60,120.),(190,60,110.),(24,74,130.),(40,110,150.))[i%4])*t2
        im=Image.fromarray(im.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im); g=random.Random(i)
        for k in range(9):
            y=90+k*52+g.randint(-6,6); l=g.randint(180,400); d.line([(W-50-l,y),(W-50,y+g.randint(-3,3))],fill=(40,70,120),width=g.choice((5,7,9)))
        schreib(d,(W/2,H*.62),g.choice(('العلم نور','رياضيات','ذكاء','تفوق')),'cairo-arabic-700',110,(30,60,130) if i%2 else(250,250,250)); d.ellipse((W*.2,H*.70,W*.8,H*.95),outline=(245,250,255),width=14); d.arc((W*.3,H*.74,W*.9,H*.99),150,320,fill=(30,90,150),width=18)
        return im.filter(ImageFilter.GaussianBlur(1.6))
    return f
def b_banner():
    W,H,S=2200,640,500; im=np.zeros((H,W,3)); im[:]=(228,234,243); im+=(rausch(W,H,400,11)[...,None]-.5)*10; im=Image.fromarray(im.clip(0,255).astype('uint8')); g=random.Random(3)
    # bunte Papierschnipsel in den oberen Ecken
    k=Image.new('RGB',(W,H),(228,234,243)); d=ImageDraw.Draw(k); m=Image.new('L',(W,H),0); dm=ImageDraw.Draw(m)
    for sx,ax in((40,1),(W-40,-1)):
        for i in range(330 if ax>0 else 150):
            a=abs(g.gauss(0,1)); x=sx+ax*(a*(105 if ax>0 else 36)); y=max(0,g.gauss(60 if ax>0 else 130,130)); r=g.uniform(4,15); c=g.choice(((90,70,110),(150,120,60),(70,110,110),(170,90,100),(60,70,140),(190,160,120),(110,150,90))); w=g.random()*3; p=[(x+r*math.cos(w+q),y+r*.7*math.sin(w+q)) for q in(0,1.7,3.1,4.6)]; d.polygon(p,fill=c); dm.polygon(p,fill=200)
    im.paste(k.filter(ImageFilter.GaussianBlur(2)),mask=m.filter(ImageFilter.GaussianBlur(1.5)))
    # Gruppe von Koepfen und Schultern, unscharf gedruckt
    q=im.copy(); d=ImageDraw.Draw(q)
    for x,y,r,h_,c in((190,560,120,(44,38,40),(96,118,130)),(420,300,54,(60,46,44),(176,150,170)),(560,330,56,(40,36,42),(66,84,130)),(250,330,46,(46,40,48),(120,110,150)),(330,440,56,(60,44,44),(150,70,110)),(470,480,62,(52,40,40),(196,190,200)),(610,500,66,(46,36,44),(120,56,84)),(700,560,58,(58,44,46),(150,60,80)),(560,590,60,(48,40,42),(84,90,140))):
        d.ellipse((x-r*1.5,y+r*.9,x+r*1.5,y+r*5),fill=c); d.ellipse((x-r*.72,y-r*.8,x+r*.72,y+r),fill=(206,170,148)); d.chord((x-r*.86,y-r*1.15,x+r*.86,y+r*.7),180,360,fill=h_)
    im=Image.blend(im,q,.86); z=im.crop((90,180,800,H)).filter(ImageFilter.GaussianBlur(5)); im.paste(z,(90,180)); d=ImageDraw.Draw(im); P=lambda u,v:((u-.05)*S,H-(v-.08)*S)
    schreib(d,P(2.45,.98),T['schule_ar1'],'cairo-arabic-700',92,(120,110,140)); schreib(d,P(2.47,.70),T['schule_ar2'],'cairo-arabic-700',165,(112,64,104))
    z=T['schule_la']; schreib(d,P(1.92,.365),z[:1],'poppins-latin-800',120,(150,56,90),'lm'); l=ImageFont.truetype(sf('poppins-latin-800'),120).getlength(z[:1]); schreib(d,(P(1.92,0)[0]+l,P(0,.365)[1]),z[1:],'poppins-latin-800',120,(70,60,120),'lm'); schreib(d,P(2.80,.36),T['schule_la2'],'poppins-latin-700',58,(120,124,150),'lm')
    # Zeichen: Kopfprofil nach links, Gehirn aus bunten Feldern
    K=lambda u,v:P(3.4+u,.05+v); a=[K(.10,1.09),K(.58,.5)]; e=(a[0][0],a[0][1],a[1][0],a[1][1]); f=Image.new('RGB',im.size); df=ImageDraw.Draw(f); mk=Image.new('L',im.size,0); ImageDraw.Draw(mk).ellipse(e,fill=255)
    for pol,c in(([(.0,.6),(.0,1.2),(.24,1.2),(.29,.76),(.12,.73)],(74,96,92)),([(.2,1.2),(.28,1.06),(.4,.95),(.28,.93),(.14,.92),(.1,1.1)],(96,84,120)),([(.26,1.2),(.6,1.2),(.46,1.0),(.40,.95),(.28,1.06)],(196,160,190)),([(.29,.94),(.4,.95),(.44,.98),(.38,.72),(.28,.76)],(204,208,170)),([(.46,1.03),(.7,1.1),(.7,.5),(.5,.5),(.54,.8),(.46,.8)],(44,54,132)),([(.44,.98),(.5,.8),(.4,.72),(.40,.8)],(116,54,84))): df.polygon([K(*p) for p in pol],fill=c)
    mk2=Image.new('L',im.size,0); ImageDraw.Draw(mk2).polygon([K(0,.73),K(.29,.76),K(.40,.71),K(.52,.8),K(.53,.56),K(.7,.4),K(.7,1.2),K(0,1.2)],fill=255); im.paste(f,mask=ImageChops.multiply(mk,mk2)); d=ImageDraw.Draw(im)
    for st in([(.12,.73,.01),(.125,.6,.012),(.11,.48,.014),(.2,.49,.02),(.31,.44,.026),(.31,.34,.026),(.27,.22,.03),(.20,.13,.03)],[(.58,.8,.02),(.57,.68,.03),(.51,.55,.03),(.475,.42,.028),(.5,.27,.028),(.57,.15,.03)]):
        for u,v,w in spline(st,30): x,y=K(u,v); r=w*S/2; d.ellipse((x-r,y-r,x+r,y+r),fill=(66,80,92))
    schreib(d,K(.22,.075),'www.school.example','poppins-latin-700',34,(130,140,150)); return im.filter(ImageFilter.GaussianBlur(1.2))
def b_fahne():
    b=Image.open(gen('banner',b_banner)).convert('RGB'); W,H=700,1080; im=Image.new('RGB',(W,H),(226,230,238)); z=b.crop((1690,30,2000,600)).resize((560,1030)).crop((0,0,560,640)); im.paste(z,(70,30)); d=ImageDraw.Draw(im); schreib(d,(W/2,735),T['schule_la'],'poppins-latin-800',165,(70,60,120)); schreib(d,(W/2,850),T['schule_ar1']+' '+T['schule_ar2'],'cairo-arabic-700',62,(112,64,104)); d.rectangle((0,905,W,H),fill=(190,36,52)); schreib(d,(W/2,985),'٠٣-٥٠٠٠٠٠٠','cairo-arabic-700',105,(240,236,236)); return im.filter(ImageFilter.GaussianBlur(1.3))
def b_streifen(text,farbe,font,n):
    def f():
        W,H=200,1600; im=Image.fromarray(np.clip(np.array((228,229,228.))+(rausch(W,H,300,n)[...,None]-.55)*26,0,255).astype('uint8')); d=ImageDraw.Draw(im); s=H/ (len(text)+.35)
        for i,c in enumerate(text): schreib(d,(W/2,s*(i+.62)),c,font,215 if n>50 else 185,farbe)
        return im
    return f
def b_marken():
    W,H=200,1600; im=Image.fromarray(np.clip(np.array((205,206,206.))+(rausch(W,H,300,77)[...,None]-.55)*26,0,255).astype('uint8')); d=ImageDraw.Draw(im)
    d.rectangle((0,230,W,330),fill=(120,96,84)); d.line([(40,310),(150,245)],fill=(40,34,34),width=16); d.rectangle((30,520,150,590),fill=(104,84,130)); d.line([(50,800),(130,770),(170,810)],fill=(40,42,48),width=12); d.line([(130,770),(80,835)],fill=(40,42,48),width=10); d.ellipse((80,1090,150,1118),fill=(130,40,50)); d.rectangle((40,1330,150,1385),fill=(40,48,90)); d.ellipse((74,1338,116,1378),fill=(200,205,215)); d.line([(60,1540),(140,1500)],fill=(150,40,40),width=14); return im.filter(ImageFilter.GaussianBlur(1.4))
def b_zahl():
    W,H=560,700; im=Image.new('RGB',(W,H),(238,178,36)); d=ImageDraw.Draw(im); d.rounded_rectangle((78,70,W-78,H-60),44,fill=(24,86,70)); d.rounded_rectangle((128,122,W-128,H-190),26,fill=(243,188,44)); d.ellipse((200,150,362,312),fill=(232,236,240)); d.pieslice((200,150,362,312),-70,60,fill=(38,88,150)); d.polygon([(290,170),(345,215),(300,230),(312,262),(252,300),(262,246)],fill=(28,60,120))
    schreib(d,(W/2,410),T['zahl1'],'cairo-arabic-700',150,(24,60,54)); schreib(d,(W/2,580),T['zahl2'],'cairo-arabic-700',84,(240,196,60)); return im
def b_obenschild():
    W,H,S=2400,540,560; n=rausch(W,H,420,21,5); im=np.array((136,168,164.))*(1-n[...,None])+np.array((176,198,190.))*n[...,None]; k=np.linspace(0,1,W)[None,:,None]; im=im*(1-k*.8)+np.array((168,186,190.))*k*.8; im=Image.fromarray(im.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im); schreib(d,(420,330),T['schild_oben'],'cairo-arabic-700',190,(52,78,84)); d.line([(120,450),(760,440)],fill=(70,110,112),width=10); d.polygon([(1250,0),(1700,0),(1450,540),(1050,540)],fill=(140,184,190)); return Image.blend(im,Image.fromarray((np.asarray(im)*(.8+.3*rausch(W,H,90,22)[...,None])).clip(0,255).astype('uint8')),.8).filter(ImageFilter.GaussianBlur(1.5))
def b_seitenschild():
    W,H=1300,700; im=Image.fromarray(np.clip(np.array((52,66,82.))+(rausch(W,H,300,31)[...,None]-.5)*22,0,255).astype('uint8')); d=ImageDraw.Draw(im); c=(150,164,176); schreib(d,(W*.42,170),T['schild_seite1'],'cairo-arabic-700',118,c); d.line([(120,290),(900,290)],fill=c,width=7); schreib(d,(W*.41,370),T['schild_seite2'],'cairo-arabic-700',62,c); d.rectangle((1010,120,1170,390),outline=c,width=12); d.line([(1010,390),(1090,200),(1170,390)],fill=c,width=12); d.line([(130,520),(620,520)],fill=(120,134,146),width=44); return im.filter(ImageFilter.GaussianBlur(1.5))
def b_tuerblatt():
    W,H=420,900; im=Image.fromarray(np.clip(np.array((206,208,210.))+(rausch(W,H,200,91)[...,None]-.5)*30,0,255).astype('uint8')); d=ImageDraw.Draw(im); d.line([(60,190),(160,150),(260,120),(400,20)],fill=(120,70,110),width=16)
    for i in range(6): x=60+i*52; d.line([(x,300+(i%3)*18),(x+g_(i)*12,400)],fill=(80,84,96),width=9); d.arc((x-20,350,x+34,410),0,190,fill=(80,84,96),width=7)
    d.ellipse((120,460,300,560),fill=(52,96,72)); d.ellipse((90,500,220,600),fill=(44,84,62)); d.rectangle((190,540,214,640),fill=(90,80,70)); d.rectangle((110,650,300,740),fill=(150,160,190)); d.rectangle((60,800,370,830),fill=(60,80,140)); return im.filter(ImageFilter.GaussianBlur(3))
g_=lambda i:(-1)**i
# ---------------------------------------------------------------- Materialien
def granit(name,c1,c2,rauh=.45,koern=170.,schmutz=.5,streifen=0.,fuss=0.,bump=.08):
    s=N(name); a=s.noise(koern,3,.7); b=s.noise(koern*.33,2,.6); c=s.mix(s.ramp(a,(.38,0.),(.62,1.)),h(c1),h(c2)); c=s.mix(s.ramp(b,(.62,0.),(.7,.55)),c,h('#17181c')); c=s.mix(schmutz*.8,c,s.ramp(s.noise(1.3,8,.7),(.32,.4),(.65,1.)),'MULTIPLY')
    if streifen: c=s.mix(streifen,c,s.ramp(s.noise(6.,5,.6,dehn=(1,1,.05)),(.36,.35),(.62,1.)),'MULTIPLY')
    if fuss: z=s.n('ShaderNodeSeparateXYZ',{'Vector':s.pos()}).outputs[2]; c=s.mix(fuss,c,s.ramp(s.ma('ADD',z,s.ma('MULTIPLY',s.noise(4.),.35)),(.12,.38),(.55,1.)),'MULTIPLY')
    s.p(Base_Color=c,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.noise(7.,5),.3),rauh-.15),Normal=s.n('ShaderNodeBump',{'Height':a,'Strength':bump,'Distance':.002}).outputs[0]); return s.m
def marmor(name,c1,c2,ader,rauh=.28,sch=.55):
    s=N(name); v=s.n('ShaderNodeMapping',{'Vector':s.pos(),'Rotation':(.2,.7,.3),'Scale':(1.,1.,.45)}).outputs[0]; a=s.noise(3.2,9,.62,vec=v); c=s.mix(s.ramp(a,(.3,0.),(.7,1.)),h(c1),h(c2)); w=s.n('ShaderNodeTexWave',{'Vector':v,'Scale':1.1,'Distortion':9.,'Detail':6.,'Detail Scale':1.6}).outputs[1]; c=s.mix(s.ramp(w,(.95,0.),(1.,.22)),c,h(ader)); c=s.mix(sch,c,s.ramp(s.noise(1.6,9,.72),(.3,.4),(.62,1.)),'MULTIPLY')
    c=s.mix(sch*.7,c,s.ramp(s.noise(7.,5,.6,dehn=(1,1,.06)),(.36,.5),(.6,1.)),'MULTIPLY'); s.p(Base_Color=c,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.noise(6.,6),.35),rauh-.12)); return s.m
def blank(name,c,rauh=.12,schmutz=.25,streif=.25,fuss=.0,bump=.012):
    """glatte lackierte oder hinterdruckte Platten: spiegeln, mit Wischspuren und Regenstreifen"""
    s=N(name); k=s.mix(schmutz,h(c),s.ramp(s.noise(1.4,9,.7),(.34,.55),(.62,1.)),'MULTIPLY'); k=s.mix(streif,k,s.ramp(s.noise(7.,6,.6,dehn=(1,1,.04)),(.36,.55),(.6,1.)),'MULTIPLY')
    if fuss: z=s.n('ShaderNodeSeparateXYZ',{'Vector':s.pos()}).outputs[2]; k=s.mix(fuss,k,s.ramp(s.ma('ADD',z,s.ma('MULTIPLY',s.noise(5.),.5)),(.8,.5),(1.5,1.)),'MULTIPLY')
    s.p(Base_Color=k,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.ramp(s.noise(5.,8,.7),(.35,0.),(.75,1.)),.3),rauh),Normal=s.n('ShaderNodeBump',{'Height':s.noise(1.8,2),'Strength':bump*8,'Distance':.01}).outputs[0]); return s.m
def rollomat(name,c,rille='#1b1c20',chips=.5,flecken=.0,rauh=.42,metall=.0,schmutz=.5,maske=None,verlauf=None,wechsel=.12,fugen=1.,leucht=0.):
    """Rollladen: Attribut lam = (x, Lamelle, Lage 0..1 in der Lamelle)"""
    s=N(name); at=s.n('ShaderNodeAttribute',attribute_name='lam').outputs['Vector']; sp=s.n('ShaderNodeSeparateXYZ',{'Vector':at}); x,i,f=sp.outputs[0],sp.outputs[1],sp.outputs[2]
    ve=lambda a,b,cc=.5:s.n('ShaderNodeCombineXYZ',{'X':s.ma('MULTIPLY',x,a),'Y':s.ma('MULTIPLY',i,b),'Z':s.ma('MULTIPLY',f,cc)}).outputs[0]
    k=h(c)
    if verlauf: k=s.mix(s.ma('MULTIPLY',s.ramp(s.ma('DIVIDE',s.n('ShaderNodeSeparateXYZ',{'Vector':s.pos()}).outputs[2],4.),(verlauf[1]/4,1.),(verlauf[2]/4,0.)),1.),k,h(verlauf[0]))
    k=s.mix(1.,k,s.ramp(s.n('ShaderNodeTexWhiteNoise',{'W':i},noise_dimensions='1D').outputs[0],(0.,1-wechsel),(1.,1.)),'MULTIPLY')
    k=s.mix(schmutz,k,s.ramp(s.noise(1.5,9,.72),(.32,.38),(.64,1.)),'MULTIPLY'); k=s.mix(schmutz*.8,k,s.ramp(s.noise(9.,6,.65,dehn=(1,1,.07)),(.34,.45),(.62,1.)),'MULTIPLY')
    k=s.mix(.85*fugen,k,s.ramp(f,*(((0.,.14),(.03,.2),(.055,.85),(.125,.85),(.155,.16),(.195,.2),(.235,.95),(.62,1.),(.955,.9),(.99,.2)) if chips<9 else ((0.,.12),(.05,.16),(.075,.7),(.125,.7),(.165,.12),(.22,.25),(.28,.9),(.62,1.),(.92,.8),(1.,.12)))),'MULTIPLY') # Staub und Schatten in den Fugen
    rand=s.ramp(s.ma('ABSOLUTE',s.ma('SUBTRACT',f,.60)),(.27-.05*chips,0.),(.40-.015*chips,1.)); a=s.ma('MULTIPLY',s.ramp(s.noise(1.,7,.68,vec=ve(3.2,5.7,1.2)),(.60-.12*chips,0.),(.64-.12*chips,1.)),rand)
    a2=s.ramp(s.noise(1.,8,.7,vec=ve(4.5,.55,.35)),(.70-.072*flecken,0.),(.712-.072*flecken,1. if flecken else 0.)); m=s.ma('MAXIMUM',s.ma('MULTIPLY',a,min(1.,chips*1.5)),a2); k=s.mix(s.ma('MULTIPLY',m,.88),k,h(rille))
    kr=s.ramp(s.noise(1.,4,.8,vec=ve(1.2,31.,14.)),(.70,0.),(.73,.35)); k=s.mix(kr,k,h('#c9c6bd'))
    if maske:
        p,x0,z0,w,hh=maske; o=s.n('ShaderNodeSeparateXYZ',{'Vector':s.pos()}); uv=s.n('ShaderNodeCombineXYZ',{'X':s.ma('DIVIDE',s.ma('SUBTRACT',x0,o.outputs[0]),w),'Y':s.ma('DIVIDE',s.ma('SUBTRACT',o.outputs[2],z0),hh)}).outputs[0]; im=bpy.data.images.load(p,check_existing=True); im.colorspace_settings.name='Non-Color'; t=s.n('ShaderNodeTexImage',{'Vector':uv},image=im,extension='CLIP').outputs[0]
        k=s.mix(s.ma('MULTIPLY',t,s.ramp(s.noise(22.,6,.7),(.3,.86),(.5,1.))),k,h('#0d0f13'))
    s.p(Base_Color=k,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.noise(8.,6),.3),rauh-.12),Metallic=metall,Normal=s.n('ShaderNodeBump',{'Height':s.noise(26.,4,.6),'Strength':.12,'Distance':.004}).outputs[0])
    if leucht: s.p(Emission_Color=k,Emission_Strength=leucht)
    return s.m
def klarglas(name,staub):
    """Schaufensterscheibe: fast farblos, spiegelt nach Fresnel, Wischspuren"""
    s=N(name); fr=s.n('ShaderNodeFresnel',{'IOR':1.52}).outputs[0]; tr=s.n('ShaderNodeBsdfTransparent',{'Color':(.965,.985,.98,1)}); gl=s.n('ShaderNodeBsdfGlossy',{'Roughness':.012,'Color':(1,1,1,1),'Normal':s.n('ShaderNodeBump',{'Height':s.noise(1.1,1),'Strength':.04,'Distance':.02}).outputs[0]}); a=s.n('ShaderNodeMixShader',{0:s.ma('MINIMUM',s.ma('MULTIPLY',fr,1.45),1.),1:tr.outputs[0],2:gl.outputs[0]})
    di=s.n('ShaderNodeBsdfDiffuse',{'Color':h('#b5b2a8')}); w=s.ma('MULTIPLY',s.ramp(s.noise(2.6,9,.72),(.42,.15),(.75,1.)),s.ramp(s.noise(9.,4,.6,dehn=(1,1,.08)),(.4,.5),(.6,1.))); e=s.n('ShaderNodeMixShader',{0:s.ma('MULTIPLY',w,staub),1:a.outputs[0],2:di.outputs[0]}); s.t.links.new(e.outputs[0],s.out.inputs[0]); return s.m
def materialien():
    blank('op_weiss','#d5e0e2',.09,.2,.12,.22); blank('op_weiss_innen','#e4e8e7',.35,.12,.05); farbe('op_vordach','#e3e6e8',.5,0,.32)
    s=farbe('op_vordach_unten','#dfe0dc',.6,0,.35); farbe('op_fuge','#23262c',.8,0,.2); farbe('op_nachtblau','#1d2140',.45,0,.3); farbe('op_schrift_dunkel','#1c2333',.4,0,.15)
    granit('op_granit','#6f6e6e','#94918e',.5,190.,.5,.3,.45); granit('op_granit_kante','#7c7875','#a09a94',.3,170.,.4,.2); granit('op_granit_dunkel','#3b3937','#66625e',.45,95.,.5,.6)
    for i,(a,b) in enumerate((('#918f90','#a9a7a5'),('#898889','#a09f9d'),('#999796','#b1afac'))): marmor(f'op_kachel{i}',a,b,'#5a6472')
    for i,(a,b) in enumerate((('#6b6866','#878380'),('#63605f','#7d7a77'),('#74706d','#8f8b87'))): granit(f'op_kachel_g{i}',a,b,.42,90.,.6,.55,.3)
    farbe('op_moertel','#3a3a3e',.9,0,.4); farbe('op_winkel','#8d8172',.5,.35,.5); farbe('op_schiene','#6f7176',.45,.6,.5); farbe('op_stahl_dunkel','#2c2d31',.5,.5,.4); farbe('op_schloss','#a89664',.3,.9,.3); farbe('op_alu','#b9bcc0',.32,.85,.3); farbe('op_rahmen_hell','#d5dadd',.4,.25,.3)
    farbe('op_tuerkis','#0d8f9c',.35,0,.18); farbe('op_tuerkis_kante','#0a5f6b',.4,0,.25); farbe('op_schrift_weiss','#f0f3f2',.4,0,.12); farbe('op_silber_klein','#a7adb0',.25,.7,.2)
    farbe('op_soffitte','#3c2422',.55,0,.5); s=N('op_deckel'); s.p(Base_Color=h('#e9dfc9'),Roughness=.5,Emission_Color=h('#e9dfc9'),Emission_Strength=.10)
    klarglas('op_glas',.07); farbe('op_bildschirm','#0b0c0f',.08,0,.1); farbe('op_rot','#a3202b',.4,0,.15); farbe('op_innen_dunkel','#2a2c30',.8,0,.3); farbe('op_creme','#d8d6c4',.45,0,.2)
    rollomat('op_rollo_optik','#a9c6d3','#33424f',.12,0,.3,0,.28,None,('#69b0dd',.6,1.9),.06,.95,.09); rollomat('op_rollo_seite','#4c5a68','#1b1f26',.3,0,.45,0,.45)
    rollomat('op_rollo_foto','#8f8b8e','#24232c',.2,0,.45,.1,.45,(gen('rollofarbe',b_rollofarbe),17.45,1.25,1.75,1.2)); rollomat('op_rollo_licht','#9b927c','#1e1f24',1.25,1.15,.55,.0,.5,None,None,.14); rollomat('op_rollo_mobil','#8f8d90','#2a2a2e',.3,0,.42,.25,.5); rollomat('op_rollo_nachbar','#aeb0b2','#3a3a40',.3,0,.42,.2,.45)
    bildmat('op_b_foto',gen('fotoschild',b_fotoschild),.48,0,False,.35); s=bpy.data.materials['op_b_foto'].node_tree; b=s.nodes.new('ShaderNodeBump'); n=s.nodes.new('ShaderNodeTexNoise'); mp=s.nodes.new('ShaderNodeMapping'); g=s.nodes.new('ShaderNodeNewGeometry'); mp.inputs['Rotation'].default_value=(0,.75,0); mp.inputs['Scale'].default_value=(.9,1,4.5); n.inputs['Scale'].default_value=1.6; b.inputs['Strength'].default_value=.2; b.inputs['Distance'].default_value=.02; s.links.new(g.outputs['Position'],mp.inputs[0]); s.links.new(mp.outputs[0],n.inputs['Vector']); s.links.new(n.outputs[0],b.inputs['Height']); s.links.new(b.outputs[0],next(q for q in s.nodes if q.type=='BSDF_PRINCIPLED').inputs['Normal'])
    marmor('op_kalkstein','#d3d4cf','#e4e4de','#a9a79e',.5,.38); farbe('op_blende_kante','#8f8a80',.7,0,.6); farbe('op_blende_unten','#b5ae9d',.75,0,.5); farbe('op_leiste','#33302f',.6,0,.4)
    farbe('op_buchst_vorn','#c3b9af',.42,.2,.3); farbe('op_buchst_rand','#7d3f4c',.5,.1,.3)
    blank('op_blau','#1f3284',.2,.45,.3); farbe('op_blau_dunkel','#131b47',.32,0,.25); farbe('op_blau_platte','#1b2460',.25,0,.2); farbe('op_up','#1f1760',.3,0,.15); farbe('op_up_seite','#15104a',.35,0,.2); farbe('op_date','#cfd2d2',.3,.35,.2); farbe('op_date_seite','#8b9096',.4,.3,.3); farbe('op_gruen','#128a4a',.35,0,.15); farbe('op_gruen_seite','#0a4f2c',.4,0,.2); blank('op_kasten_weiss','#d9dcdd',.35,.35,.35); farbe('op_schwarz','#17181c',.4,0,.15); blank('op_plakatweiss','#d3d4d2',.35,.5,.45,.6); farbe('op_braun','#5d4c42',.7,0,.6)
    bildmat('op_b_h',gen('streifen1',b_streifen(T['streifen1'],(196,52,58),'arimo-latin-700',12)),.35,0,False,.6); bildmat('op_b_s',gen('streifen2',b_streifen(T['streifen2'],(30,66,150),'archivo-narrow-latin-700',62)),.35,0,False,.6); bildmat('op_b_marken',gen('marken',b_marken),.35,0,False,.6); bildmat('op_b_zahl',gen('zahl',b_zahl),.35,0,False,.6); farbe('op_gelb','#dea226',.4,0,.6)
    bildmat('op_b_schulfahne',gen('schulfahne',b_fahne),.4,0,False,.5); bildmat('op_b_banner',gen('banner',b_banner),.4,0,False,.4); bildmat('op_b_oben',gen('obenschild',b_obenschild),.4,0,False,.4); bildmat('op_b_seite',gen('seitenschild',b_seitenschild),.45,0,False,.35); bildmat('op_b_tuer',gen('tuerblatt',b_tuerblatt),.3)
    for i in range(6): bildmat(f'op_b_plakat{i}',gen(f'plakat{i}',b_plakat(i)),.12,0,False,.3)
    farbe('op_fensterrahmen','#20284a',.4,.1,.35); farbe('op_wand_dunkel','#2e313c',.7,0,.5); farbe('op_plane','#4a4742',.8,0,.6); farbe('op_plane_rolle','#d9d6cb',.6,0,.3); farbe('op_kabel','#17171a',.6,0,.2); farbe('op_kabel_hell','#a9a48f',.6,0,.2); farbe('op_rohr_iso','#5b5d5c',.8,0,.4); farbe('op_verzinkt','#7f8284',.5,.6,.6); farbe('op_fluter','#6e6a60',.6,.2,.7); farbe('op_fluterglas','#c9c4ae',.15,0,.3); farbe('op_arm_gruen','#1f6b52',.5,.1,.4); farbe('op_mast','#8f98a3',.38,.55,.35)
    pbr('op_beton','concrete_wall_008',2.4,'#bdb09e',1.1,1.,.45,.22,res='2k',nor=.8,dreh=1.571); pbr('op_putz','concrete_wall_008',3.,'#c6b8a2',1.15,1.,.4,.2,res='2k',nor=.6,dreh=1.571); pbr('op_unterseite','concrete_wall_008',2.7,'#9a7d62',.95,1.,.5,0,res='2k',nor=.6); farbe('op_fensterglas_oben','#1d2430',.08,0,.25); farbe('op_laden_holz','#5b4634',.6,0,.5)
# ---------------------------------------------------------------- Bauteile
def rollo(name,x0,x1,z0,z1,y,mat,teil=.1,seed=1,durch=.004,kante=.0,beulen=5,tiefe=1.,M=None,schienen='op_schiene',schloss=(.5,)):
    """echte gewoelbte Lamellen als Netz. kante: Lamellen laufen am linken Rand um dieses Mass hoch"""
    g=np.random.default_rng(seed); PF=((0.,-.007),(.025,-.0055),(.05,.0002),(.09,.0012),(.13,.0002),(.155,-.0055),(.18,-.007),(.205,-.0045),(.24,.0012),(.34,.0030),(.50,.0042),(.68,.0042),(.84,.0030),(.94,.0012),(.98,-.0035)) if tiefe<=1 else ((0.,-.011),(.035,-.006),(.06,.0002),(.10,.0022),(.14,.0002),(.165,-.006),(.195,-.011),(.225,-.0045),(.28,.0022),(.38,.0065),(.52,.0088),(.66,.0085),(.80,.0055),(.90,.0015),(.97,-.005)); w=x1-x0; nx=max(24,int(w/.055)); n=int(math.ceil((z1-z0-.07)/teil)); X=np.linspace(x0,x1,nx+1)
    kipp=g.normal(0,.0012,n+1); hub=g.normal(0,.0016,n+1); vor=g.normal(0,.0012,n+1); t=(X-x0)/w; bogen=-durch*np.sin(t*math.pi)+kante*np.exp(-(x1-X)/.17); V=[];L=[]
    B=[(g.uniform(x0+.2,x1-.2),g.uniform(z0+.3,z1-.5),g.uniform(.06,.2),g.uniform(-.016,-.005)) for _ in range(beulen)]; ph=g.uniform(0,6,4)
    for i in range(n+1):
        for f,yy in PF:
            if i==n and f>0: break
            z=z0+.07+(i+f)*teil+hub[i]*(1-f)+hub[min(i+1,n)]*f+kipp[i]*(t-.5)*2+bogen*min(1,(z1-z0-.07-(i+f)*teil)/.6+.25); Y=y+(yy+vor[i])*tiefe+.004*np.sin(X*2.1+ph[0]+z*.9)+.0022*np.sin(X*6.3+ph[1]+i*.7)
            for bx,bz,br,bt in B: Y=Y+bt*np.exp(-((X-bx)**2+(z-bz)**2)/br**2)
            V.append(np.stack([X,Y,np.minimum(z,z1+.02)],1)); L.append(np.stack([X,np.full_like(X,i+seed*37.),np.full_like(X,f)],1))
    m=len(V); V=np.concatenate(V); L=np.concatenate(L); a=(np.arange(m-1)[:,None]*(nx+1)+np.arange(nx)[None]).ravel(); fa=np.stack([a+1,a,a+nx+1,a+nx+2],1); me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],fa.tolist()); me.materials.append(bpy.data.materials[mat]); me.polygons.foreach_set('use_smooth',[True]*len(fa)); me.attributes.new('lam','FLOAT_VECTOR','POINT').data.foreach_set('vector',L.astype('f').ravel()); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); b=MB(); b.box(x0,y-.018,z0+.012,x1,y+.014,z0+.075,schienen); b.box(x0+.02,y+.014,z0+.030,x1-.02,y+.024,z0+.046,schienen)
    for xa,xb in((x0-.035,x0+.012),(x1-.012,x1+.035)): b.box(xa,y+.012,z0,xb,y+.034,z1,schienen); b.box(xa,y-.03,z0,xb,y-.012,z1,schienen)
    for q in schloss: xs=x0+w*q; b.box(xs-.05,y+.014,z0+.02,xs+.05,y+.032,z0+.066,'op_stahl_dunkel'); b.box(xs-.022,y+.032,z0-.012,xs+.022,y+.05,z0+.03,'op_schloss'); b.tube([(xs-.014,y+.041,z0+.03),(xs-.014,y+.041,z0+.05),(xs-.007,y+.041,z0+.06),(xs+.007,y+.041,z0+.06),(xs+.014,y+.041,z0+.05),(xs+.014,y+.041,z0+.03)],.0035,'op_alu',6)
    q=stell(b,name+'_schienen',.002)
    if M is not None: o.matrix_world=M; q.matrix_world=M
    return o
def lochplatte(name,ecken,loecher,mat,z,oben=False):
    """waagrechte Platte (Untersicht) mit runden Loechern; loecher [(x,y,r)]"""
    P=[[Vector((x,y,0)) for x,y in ecken]]+[[Vector((x+r*math.cos(a/28*math.tau),y+r*math.sin(a/28*math.tau),0)) for a in range(28)] for x,y,r in loecher]; v=[p for k in P for p in k]; f=[]
    for d in tessellate_polygon(P): a,b,c=[v[i] for i in d]; q=(b-a).cross(c-a).z; f.append(d if (q<0)!=oben else d[::-1])
    me=bpy.data.meshes.new(name); me.from_pydata([(p.x,p.y,z) for p in v],[],f); me.materials.append(bpy.data.materials[mat]); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def einbaustrahler(b,x,y,z,r=.055):
    b.lathe([(r,0),(r*1.28,0),(r*1.30,-.004),(r*1.22,-.007),(r*.98,-.004),(r*.94,.012),(r*.7,.05)],'op_rahmen_hell',28,(x,y,z)); b.lathe([(r*.72,.046),(r*.5,.040),(.0001,.037)],'op_deckel',20,(x,y,z)); b.lathe([(r*1.05,.09),(.0001,.09)],'op_fuge',16,(x,y,z))
def kacheln(b,x0,x1,z0,z1,y,spalten,hoehe,mats,versatz=0.,tief=.05,fuge=.0035):
    """Steinplatten mit Fugen, leicht verschieden hoch und tief"""
    b.box(x0+.002,y-tief,z0,x1-.002,y-.012,z1,'op_moertel'); sp=[x0]+[x0+(x1-x0)*s for s in spalten]+[x1]; z=z0-versatz
    while z<z1-.01:
        a,c=max(z,z0),min(z+hoehe,z1)
        for p,q in zip(sp,sp[1:]):
            if c-a>.01: d=R.uniform(-.0015,.0015); b.box(p+fuge/2,y-.03,a+fuge/2,q-fuge/2,y+d,c-fuge/2,R.choice(mats))
        z+=hoehe
def kabel(name,wege,mat='op_kabel',r=.006,glatt=14):
    b=MB()
    for w in wege: b.tube([tuple(p[:3]) for p in spline([tuple(q) for q in w],glatt)],r,mat,6)
    return stell(b,name,0)
_klima={}
def klima(x,y,z,dreh=0.,kopf=1.,rost=False,kippe=0.):
    """Aussengeraet; Netzdaten geteilt"""
    if not _klima:
        for o in modell('exterior_aircon_unit'):
            if o.type=='MESH': _klima['rusted' in o.name]=o.data; [setattr(m,'name','op_klima_'+m.name) for m in o.data.materials if not m.name.startswith('op_')]
            bpy.data.objects.remove(o)
    o=bpy.data.objects.new('op_klima',_klima[rost]); bpy.context.scene.collection.objects.link(o); o.matrix_world=Matrix.Translation((x,y,z))@Matrix.Rotation(dreh,4,'Z')@Matrix.Rotation(kippe,4,'Y')@Matrix.Scale(kopf,4); return o
def fluter(b,x,y,z,nick=.5,dreh=0.,mat='op_fluter'):
    O=b.M; b.M=O@Matrix.Translation((x,y,z))@Matrix.Rotation(dreh,4,'Z')@Matrix.Rotation(-nick,4,'X'); b.box(-.17,-.05,-.11,.17,.06,.11,mat); b.box(-.19,.06,-.13,.19,.075,.13,mat); b.box(-.155,.072,-.095,.155,.079,.095,'op_fluterglas'); [b.box(-.15,-.075,-.09+i*.036,.15,-.05,-.078+i*.036,mat) for i in range(6)]; b.box(-.205,-.012,-.02,-.19,.012,.17,mat); b.box(.19,-.012,-.02,.205,.012,.17,mat); b.box(-.205,-.012,.17,.205,.012,.182,mat); b.M=O
# ---------------------------------------------------------------- Optiker (x 8 .. 14.48)
def optiker():
    b=MB(); y0=-.95; W='op_weiss'; f=.0014
    # Sockel und gerundete Bank, um die Ecke
    for a,c in((8.,9.62),(9.624,11.3),(11.304,12.9),(12.904,14.5)): b.box(a,-.1,0,c,.035,.605,'op_granit')
    for a,c in((7.94,10.1),(10.104,12.3),(12.304,14.52)): b.prism([(-.12,.605),(.058,.605),(.070,.612),(.076,.626),(.072,.642),(.060,.650),(-.12,.650)],a,c,'op_granit_kante')
    # Vorderwand aus glatten Platten
    b.box(14.0,-.06,.65,14.48,0,3.12,W); b.box(10.52,-.30,.65,10.92,0,3.125,W); b.box(8.0,-.06,.65,8.25,0,3.125,W)
    for a,c in((8.,8.25),(8.25+f,10.52),(10.52+f,10.92),(10.92+f,12.47),(12.47+f,14.0),(14.0+f,14.48)): b.box(a,-.06,3.125+f,c,R.uniform(-.0008,.0008),3.775,W)
    b.box(8.05,-.08,.6,8.24,-.061,3.8,'op_fuge'); b.box(8.05,-.08,3.14,14.46,-.061,3.8,'op_fuge')
    # Leibungen, dunkelblaue Glasleisten
    b.box(14.0,-.30,.65,14.02,-.001,3.12,W); b.box(10.92,-.32,3.10,14.0,-.02,3.125,W); b.box(10.92,-.34,.62,14.0,-.02,.652,'op_rahmen_hell')
    for x in(10.935,13.985): b.box(x-.012,-.045,.655,x+.012,-.006,3.12,'op_nachtblau')
    b.box(10.95,-.04,3.095,13.97,-.01,3.118,'op_alu')
    for x in(8.275,10.495): b.box(x-.011,-.045,.655,x+.011,-.006,3.12,'op_nachtblau')
    # Schaukasten
    b.box(8.25,-.92,.60,10.52,-.02,.655,'op_weiss_innen'); b.box(8.25,-.95,.62,10.52,-.90,3.3,'op_weiss_innen'); b.box(8.22,-.93,.62,8.25,-.02,3.3,'op_weiss_innen'); b.box(10.50,-.93,.62,10.519,-.31,3.3,'op_weiss_innen'); b.box(8.25,-.95,3.14,10.52,-.02,3.2,'op_weiss_innen')
    # Bildschirm in breitem weissem Rahmen, dahinter Pfosten, rote Aufsteller
    a0,a1,z0,z1=8.74,10.23,1.70,2.645; i0,i1,k0,k1=8.87,10.02,1.88,2.49
    for q in((a0,z0,a1,k0),(a0,k1,a1,z1),(a0,k0,i0,k1),(i1,k0,a1,k1)): b.box(q[0],-.22,q[1],q[2],-.14,q[3],'op_kasten_weiss')
    b.box(i0,-.2,k0,i1,-.165,k1,'op_bildschirm'); b.box(9.1,-.24,1.75,9.9,-.22,2.6,'op_innen_dunkel')
    for x in(9.86,9.48,9.12): b.box(x-.035,-.36,.655,x+.035,-.29,3.14,'op_creme')
    b.box(9.93,-.5,.655,10.2,-.3,1.42,'op_rot'); b.box(9.62,-.62,.655,9.80,-.42,1.42,'op_rot'); b.box(9.22,-.56,.655,9.40,-.38,1.40,'op_rot'); b.box(9.20,-.58,1.40,9.42,-.36,1.415,'op_kasten_weiss'); b.lathe([(.05,0),(.055,.02),(.04,.1),(.02,.16),(.03,.2),(.0001,.2)],'op_innen_dunkel',16,(9.38,-.2,.655)); b.box(9.35,-.26,.655,9.60,-.12,.665,'op_kasten_weiss')
    # Vordach: umlaufende weisse Platte, vorn und an der Seite
    b.box(8.02,.012,3.985,14.44,.59,3.992,'op_vordach'); b.box(7.50,-4.6,3.985,8.02,.59,3.992,'op_vordach')
    for a,c in((7.5,10.62),(10.622,14.44)): b.box(a,.572,3.77,c,.592,3.992,'op_vordach')
    b.box(7.5,-4.6,3.77,7.52,.572,3.992,'op_vordach'); b.box(14.42,0,3.77,14.44,.572,3.992,'op_vordach')
    # Seitenwand zur Seitenstrasse (Ebene x=8)
    M=Matrix(((0,-1,0,8.),(1,0,0,0),(0,0,1,0),(0,0,0,1))); b.M=M; b.box(-.70,-.06,.62,-.0615,.0,3.775,W); b.box(-1.36,-.06,.62,-.70-f,.0,3.775,W); b.box(-1.36,-.12,0,-.101,.03,.604,'op_granit'); b.box(-1.36,-.12,.605,-.121,.062,.65,'op_granit_kante')
    b.box(-3.98,-.06,3.70,-1.36-f,0,3.775,W); b.box(-5.2,-.06,.62,-3.98,0,3.775,W); b.box(-5.2,-.12,0,-3.98,.03,.62,'op_granit'); b.box(-1.36,-.3,0,-1.33,-.05,3.7,W); b.box(-4.,-.3,0,-3.97,-.05,3.7,W); b.box(-3.97,-.32,2.9,-1.36,-.06,2.97,'op_innen_dunkel')
    b.box(-3.93,.0,2.95,-1.40,.075,3.69,'op_tuerkis'); b.box(-3.945,.0,2.935,-1.385,.06,3.705,'op_tuerkis_kante'); b.M=Matrix.Identity(4)
    # Fahnenschild am Eck
    b.box(8.16,.03,3.045,8.25,.98,3.575,'op_tuerkis'); [b.box(8.152,q,3.039,8.258,q+.013,3.581,'op_tuerkis_kante') for q in(.024,.973)]; [b.box(8.152,.03,q,8.258,.98,q+.013,'op_tuerkis_kante') for q in(3.039,3.568)]; [b.box(8.19,-.02,z,8.22,.03,z+.03,'op_alu') for z in(3.15,3.45)]
    L=[(x,.33,.056) for x in(13.95,12.92,11.88,10.86,9.84,8.86)]; [einbaustrahler(b,x,y,3.771) for x,y,r in L]; stell(b,'op_optiker',.0018)
    lochplatte('op_vordach_u',[(7.52,-4.6),(8.0,-4.6),(8.0,0.),(14.42,0.),(14.42,.572),(7.52,.572)],L,'op_vordach_unten',3.771)
    # Scheiben (zwei grosse vor dem Rollladen mit offener Fuge, eine am Schaukasten)
    G=bpy.data.materials['op_glas']; [tafel('op_scheibe',(a,-.022,.652),(c,-.022,.652),(c,-.022,3.10),(a,-.022,3.10),G) for a,c in((13.975,12.474),(12.468,10.945),(10.485,8.285))]; b=MB(); b.box(12.4695,-.027,.652,12.4725,-.019,3.10,'op_stahl_dunkel'); stell(b,'op_glasfuge',0)
    rollo('op_rollo_a',10.97,13.99,.655,3.12,-.20,'op_rollo_optik',.108,3,.003,0,4,1.02,schienen='op_weiss_innen',schloss=(.03,))
    rollo('op_rollo_b',-3.95,-1.38,.0,2.95,-.16,'op_rollo_seite',.1,4,.004,0,5,1.,M=M)
    # Schriften
    platten('op_url',einpassen(umriss(T['optik_url'],'arimo-latin-700',.1,.012),.105),.012,'op_schrift_dunkel','op_schrift_dunkel',front(13.15,0,3.205),.001)
    k=umriss(T['optik_ar'],'amiri-arabic-700',.5); s=1.40/breite(k); k=biege(k,lambda x,y:(x*s+y*.12,y*s*.60+x*.11)); platten('op_script',fett(k,.012),.085,'op_tuerkis','op_tuerkis_kante',front(9.62,0,3.44),.004,.02)
    platten('op_script_klein',biege(umriss(T['optik_ar_klein'],'amiri-arabic-700',.13),lambda x,y:(x*.9,y+x*.10)),.03,'op_silber_klein','op_silber_klein',front(8.78,0,3.665),.0015,.015)
    la=umriss(T['optik_la'],'open-sans-latin-800',.21); la=biege(la,lambda x,y:(x*1.0+y*.10,y)); un=umriss(T['optik_unter'],'poppins-latin-700',.062,.42)
    for o,r,q,na,m in(((8.253,.51,3.345),(0,1,0),.76,'op_fahne',la),((8.157,.51,3.33),(0,-1,0),.66,'op_fahne_ar',None)):
        if m is None: m=fett(biege(umriss(T['optik_ar'],'amiri-arabic-700',.30),lambda x,y:(x*1.15+y*.1,y+x*.08)),.003)
        s=q/breite(m); platten(na,biege(m,lambda x,y:(x*s,y*s)),.012,'op_schrift_weiss','op_schrift_weiss',lage(o,r,(0,0,1)),.001)
        if na=='op_fahne_ar': platten('op_fahne_kl',umriss(T['optik_ar_klein'],'amiri-arabic-700',.065),.008,'op_schrift_weiss','op_schrift_weiss',lage((o[0],.28,3.50),r,(0,0,1)),0); continue
        s2=.50/breite(un); platten(na+'_u',biege(un,lambda x,y:(x*s2,y*s2)),.008,'op_schrift_weiss','op_schrift_weiss',lage((o[0],o[1],3.13),r,(0,0,1)),0)
    s=1.75/breite(la); platten('op_seite_la',biege(la,lambda x,y:(x*s,y*s)),.03,'op_schrift_weiss','op_schrift_weiss',lage((7.925,-2.62,3.42),(0,-1,0),(0,0,1)),.002); s2=1.2/breite(un); platten('op_seite_u',biege(un,lambda x,y:(x*s2,y*s2)),.02,'op_schrift_weiss','op_schrift_weiss',lage((7.925,-2.62,3.045),(0,-1,0),(0,0,1)),.001)
    l=bpy.data.lights.new('op_kastenlicht','AREA'); l.energy=13; l.size=1.9; l.size_y=.5; l.shape='RECTANGLE'; l.color=(1.,.97,.92); o=bpy.data.objects.new('op_kastenlicht',l); bpy.context.scene.collection.objects.link(o); o.location=(9.4,-.42,3.12)
    # schlanker Lichtmast am Bordstein
    b=MB(); b.lathe([(.105,0),(.105,.02),(.075,.025),(.072,.5),(.066,.55),(.058,.56),(.050,4.),(.042,7.6),(.0001,7.62)],'op_mast',20,(7.64,1.15,0)); b.box(7.57,1.215,.55,7.71,1.228,.80,'op_mast'); [b.lathe([(.012,0),(.012,.03),(.0001,.032)],'op_stahl_dunkel',6,(7.64+.085*math.cos(a),1.15+.085*math.sin(a),.02)) for a in(.8,2.4,3.9,5.5)]; o=stell(b,'op_mast_eck',.002); o.matrix_world=Matrix.Translation((7.64,1.15,0))@Matrix.Rotation(.012,4,'Y')@Matrix.Translation((-7.64,-1.15,0))
# ---------------------------------------------------------------- Fotoladen (14.48 .. 18.53)
def fotoladen():
    b=MB(); kacheln(b,18.07,18.53,0,3.40,0,(.52,),.368,['op_kachel0','op_kachel1','op_kachel2'],.0,.06); kacheln(b,14.50,14.775,0,3.40,0,(),.362,['op_kachel_g0','op_kachel_g1','op_kachel_g2'],-.03+.03,.06)
    # Leibung der Pfeiler, helle Metallkante
    b.box(18.075,-.34,0,18.12,-.032,3.4,'op_kachel1'); b.box(18.52,-.34,0,18.56,-.06,3.4,'op_moertel'); b.box(14.735,-.34,0,14.77,-.032,3.4,'op_kachel_g1'); b.box(18.066,-.03,0,18.074,.003,2.9,'op_winkel'); b.box(14.772,-.03,0,14.780,.003,2.9,'op_winkel')
    # Schildkasten
    x0,x1,z0,z1,y=14.45,18.18,2.87,4.225,.66; b.box(x0,.0,z0,x0+.02,y-.02,z1,'op_schwarz'); b.box(x1-.02,.0,z0,x1,y-.02,z1,'op_schwarz'); b.box(x0,.0,z1-.02,x1,y-.02,z1,'op_schwarz')
    for q in((x0,z0,x1,z0+.027),(x0,z1-.027,x1,z1),(x0,z0+.027,x0+.027,z1-.027),(x1-.027,z0+.027,x1,z1-.027)): b.box(q[0],y-.05,q[1],q[2],y+.004,q[3],'op_rahmen_hell')
    for x in(15.72,16.92): b.box(x,y-.049,z0-.0005,x+.004,y+.005,z0+.028,'op_fuge')
    # Untersicht: dunkelrote Bretter, dahinter Sturz
    for i in range(5): b.box(x0+.02,-.34+i*.196,2.885+R.uniform(-.002,.002),x1-.02,-.34+i*.196+.193,2.9,'op_soffitte')
    b.box(14.77,-.36,2.88,18.1,-.24,3.5,'op_innen_dunkel')
    for x,yy in((17.31,.33),(16.84,.345),(16.53,.36),(16.15,.37),(15.76,.385)): b.lathe([(.098,.0),(.098,-.008),(.090,-.013),(.0001,-.016)],'op_deckel',28,(x,yy,2.886)); b.lathe([(.103,0),(.106,-.006),(.098,-.009)],'op_rahmen_hell',28,(x,yy,2.886))
    # Haken unter dem Schild, Zettel auf dem Pfeiler
    for x,yy in((17.9,.52),(14.62,.55),(14.9,.2)): b.tube([(x,yy,2.89),(x,yy,2.85),(x+.012,yy,2.835),(x+.025,yy,2.85)],.004,'op_stahl_dunkel',6)
    b.cbox(18.43,.0025,1.74,.135,.002,.19,'op_plakatweiss',ry=.03); b.cbox(18.27,.0025,1.50,.12,.0015,.20,'op_kachel2',ry=-.02); stell(b,'op_foto',.002)
    tafel('op_foto_tafel',(x1-.027,y-.012,z0+.027),(x0+.027,y-.012,z0+.027),(x0+.027,y-.012,z1-.027),(x1-.027,y-.012,z1-.027),bpy.data.materials['op_b_foto'])
    rollo('op_rollo_c',14.80,18.09,.0,2.90,-.19,'op_rollo_foto',.0895,11,.006,.028,6,1.,schloss=(.12,.88))
    kabel('op_foto_kabel',[[(17.80,.60,4.6),(17.79,.70,4.18),(17.77,.69,3.6),(17.76,.69,2.98),(17.74,.67,2.75),(17.80,.66,2.52),(17.81,.66,2.42),(17.78,.65,2.33)]],'op_kabel_hell',.0055)
# ---------------------------------------------------------------- Lampenladen (18.53 .. 21.76)
def lampenladen():
    b=MB(); kacheln(b,20.83,21.10,0,3.34,0,(),.362,['op_kachel_g0','op_kachel_g1','op_kachel_g2'],.05,.06); b.box(20.84,-.34,0,20.875,-.032,3.4,'op_kachel_g0')
    for x in(20.826,18.536-V): b.box(x-.008,-.22,0,x+.008,.012,3.35,'op_winkel'); b.box(x-.03 if x>20 else x-.008,.004,0,x+.008 if x>20 else x+.03,.012,3.35,'op_winkel')
    # Blende mit gerundeten unteren Ecken, Naturstein
    x0,x1,z0,z1=18.42-V,21.77,3.475,4.44; r0,r1=.33,.19; bog=lambda cx,cz,r,a,e:[(cx+r*math.cos(a+(e-a)*i/10),cz+r*math.sin(a+(e-a)*i/10)) for i in range(11)]
    rand=[(x0,z1)]+bog(x0+r0,z0+r0,r0,math.pi,1.5*math.pi)+bog(x1-r1,z0+r1,r1,1.5*math.pi,2*math.pi)+[(x1,z1)]; b.prismy(rand,-.05,.56,'op_kalkstein')
    b.prism([(-.35,3.33),(-.15,3.315),(.53,3.462),(.53,3.52),(-.35,3.52)],x0+.2,x1-.12,'op_blende_unten'); b.box(x0,-.05,z1,x1+.01,.60,4.475,'op_blende_kante'); b.prism([(-.05,4.475),(.625,4.475),(.632,4.485),(.63,4.515),(.60,4.525),(-.05,4.53)],x0-.01,x1+.02,'op_blende_kante')
    innen=[(x+(.022 if x<20 else -.022)*(x<x0+.12 or x>x1-.12),z+.022) for x,z in rand[1:-1]]; b.tube([(x0+.022,.563,z1-.01)]+[(x,.563,z) for x,z in innen]+[(x1-.022,.563,z1-.01)],.0055,'op_leiste',6)
    for x in(21.28,20.72,20.14,19.56,19.02,18.58): b.box(x-.0014,.5595,z0+.03,x+.0014,.5607,z1,'op_leiste')
    stell(b,'op_licht',.003)
    if 'licht_la' in F:
        for k in('licht_la','licht_ar'):
            f=F[k]; M=front(f['x'],.56,f['z']); platten('op_'+k,f['teile'],.05,'op_buchst_vorn','op_buchst_rand',M,.003,.03)
            platten('op_'+k+'_rand',biege(f['teile'],lambda x,y:(x+.006,y-.006)),.012,'op_buchst_rand','op_buchst_rand',M,0,.018); kl=MB()
            for t in f['teile']:
                for p in(t[0][0],t[0][len(t[0])//2]): kl.box(f['x']-p[0]-.006,.555,f['z']+p[1]-.03,f['x']-p[0]+.006,.6,f['z']+p[1]-.02,'op_stahl_dunkel')
    else: platten('op_licht_la',umriss(T['licht_la'],'archivo-narrow-latin-700',.5),.05,'op_buchst_vorn','op_buchst_rand',front(20.75,.56,3.95),.003,.03); platten('op_licht_ar',umriss(T['licht_ar'],'changa-arabic-800',.55),.05,'op_buchst_vorn','op_buchst_rand',front(19.2,.56,3.95),.003,.03)
    rollo('op_rollo_d',18.56-V,20.82,.0,3.345,-.19,'op_rollo_licht',.107,21,.007,.012,9,1.,schloss=(.2,.8))
    q=lambda x:(x,.575,3.49+.02*math.sin(x*5)); kabel('op_licht_kabel',[[(21.9,.3,3.78),(21.72,.60,3.74),(21.5,.62,3.70),(21.3,.60,3.66),(21.05,.59,3.60)],[q(21.3),(20.6,.575,3.50),(20.1,.575,3.53),(19.7,.575,3.57),(19.3,.575,3.50),(18.7,.575,3.52)]],r=.0042)
# ---------------------------------------------------------------- Handyladen (21.1 .. 24.9) und Nachbar
def handyladen():
    b=MB(); x0,x1,z0,z1,y=21.71,24.88,2.16,3.64,.73; B='op_blau'
    b.box(x0,-.02,z0,x0+.03,y-.02,z1,'op_blau_dunkel'); b.box(x1-.03,-.02,z0,x1,y-.02,z1,B); b.box(x0,-.02,z1-.02,x1,y-.02,z1,B); b.box(x0,0,z0,x1,y-.02,z0+.02,'op_innen_dunkel'); b.box(21.10,-.06,2.10,x0,-.005,3.62,'op_blau_dunkel')
    # Rahmenfront, zurueckgesetztes weisses Feld, vorgesetzte blaue Platte
    a0,a1,c0,c1=21.87,24.60,2.36,3.555
    for q in((x0,z0,x1,c0),(x0,c1,x1,z1),(x0,c0,a0,c1),(a1,c0,x1,c1)): b.box(q[0],y-.05,q[1],q[2],y,q[3],B)
    b.box(a0,y-.09,c0,a1,y-.07,c1,'op_kasten_weiss')
    for q in((a0,c0,a1,c0+.02),(a0,c1-.02,a1,c1),(a0,c0+.02,a0+.02,c1-.02)): b.box(q[0],y-.07,q[1],q[2],y+.012,q[3],'op_kasten_weiss')
    stell(b,'op_mobil_kasten',.003); M=front(25.0,y-.07,2.0); e=.035; P=[(1.42,.52),(3.17,.52),(3.2,.55),(3.2,1.36),(3.17,1.39),(1.60,1.35)]; platten('op_mobil_platte',[[P]],.075,'op_blau_platte','op_blau_dunkel',M,.004)
    k=umriss(T['mobil1'],'poppins-latin-800',.74); s=.84/breite(k); platten('op_mobil_up',biege(k,lambda x,y:(x*s+.945,y+.905)),.095,'op_up','op_up_seite',M,.004)
    k=umriss(T['mobil2'],'archivo-narrow-latin-700',.53); s=1.40/breite(k); platten('op_mobil_date',biege(k,lambda x,y:(x*s+2.36,y+.865+(x*s)*.02)),.075,'op_date','op_date_seite',M,.004,.075)
    platten('op_mobil_pfeil',[[[(1.33,.51),(1.47,.51),(1.585,1.10),(1.70,1.10),(1.60,1.37),(1.36,1.14),(1.46,1.12)]]],.15,'op_gruen','op_gruen_seite',M,.004)
    # kleine weisse Plaettchen mit schwarzen Buchstaben
    b=MB(); u=.50; L=[]
    for wi,wort in enumerate(T['mobil3']):
        for c in wort: w=.098+R.uniform(-.004,.004); dz=R.uniform(-.006,.006); X=25.0-u-w/2; b.cbox(X,y+.006,2.225+dz,w-.006,.01,.165,'op_plakatweiss',ry=R.uniform(-.03,.03)); L.append((c,X,2.225+dz)); u+=w
        u+=.0 if wi==0 else .06
    stell(b,'op_mobil_plaettchen',.001); [platten('op_mobil_kl',biege(umriss(c,'archivo-narrow-latin-700',.11),lambda x,yy:(x*.85,yy)),.002,'op_schwarz','op_schwarz',front(X,y+.011,z),0) for c,X,z in L]
    # Saeulen mit senkrechter Schrift
    b=MB(); b.box(23.72,-.05,0,23.98,.30,2.03,'op_plakatweiss'); b.box(23.68,-.06,2.03,24.02,.34,2.16,'op_braun'); b.box(21.18,-.06,0,21.44,.20,2.13,'op_plakatweiss')
    for x in(22.35,22.75,23.15): b.lathe([(.04,0),(.045,-.01),(.03,-.04),(.0001,-.055)],'op_deckel',16,(x,.42,2.16))
    b.box(21.44,-.3,2.02,23.72,-.06,2.2,'op_innen_dunkel'); b.tube([(21.45,.03,2.06),(23.72,.02,2.04)],.012,'op_alu',8)
    o=b; tafel('op_h',(23.976,.302,.02),(23.724,.302,.02),(23.724,.302,2.02),(23.976,.302,2.02),bpy.data.materials['op_b_h']); tafel('op_h2',(23.718,.295,.02),(23.718,-.03,.02),(23.718,-.03,2.02),(23.718,.295,2.02),bpy.data.materials['op_b_marken']); tafel('op_s',(21.436,.202,.0),(21.184,.202,.0),(21.184,.202,1.80),(21.436,.202,1.80),bpy.data.materials['op_b_s'])
    b.cbox(21.29,.46,1.84,.60,.035,.73,'op_gelb',ry=.05,rz=-.05); b.tube([(21.45,.46,2.2),(21.45,.46,2.17)],.006,'op_stahl_dunkel'); b.tube([(21.12,.46,2.19),(21.12,.46,2.15)],.006,'op_stahl_dunkel'); stell(b,'op_mobil_saeulen',.003)
    M=Matrix.Translation((21.29,.46,1.84))@Matrix.Rotation(-.05,4,'Z')@Matrix.Rotation(.05,4,'Y'); t=tafel('op_zahl',(.285,.019,-.35),(-.285,.019,-.35),(-.285,.019,.35),(.285,.019,.35),bpy.data.materials['op_b_zahl']); t.matrix_world=M
    platten('op_roter_punkt',[[[(.13*math.cos(a/20*math.pi),.13*math.sin(a/20*math.pi)) for a in range(40)]]],.004,'op_rot','op_rot',front(21.62,-.003,2.62),0)
    rollo('op_rollo_e',21.47,23.70,.0,2.05,-.06,'op_rollo_mobil',.088,31,.004,.006,4,.9)
    # Markise: aufgerollte helle Plane auf dem Rohr, dunkle schraege Plane darueber, Arme, Fluter
    b=MB(); p,q=Vector((24.42,1.60,3.375)),Vector((21.12,1.58,3.515)); N_=22; pts=[p.lerp(q,i/N_)+Vector((0,0,-.012*math.sin(i/N_*math.pi))) for i in range(N_+1)]; b.tube(pts,[.042+R.uniform(-.004,.006) for _ in pts],'op_plane_rolle',12); b.tube([p+Vector((.04,0,-.002)),p],.02,'op_alu'); 
    for t in(.28,.63): c=p.lerp(q,t); d=(q-p).normalized(); b.tube([c-d*.014,c+d*.014],.055,'op_stahl_dunkel',12)
    gx,gy=16,8; v=[];o0=(24.38,1.60,3.42);A=lambda s,t:(24.40-3.25*s+.95*s*t-.1*(1-s)*t,1.60-1.47*t,3.415+.14*s+(4.50-3.415-.14*s)*t-.05*math.sin(t*math.pi)-.02*math.sin(s*9)*math.sin(t*3)); 
    for j in range(gy+1): v+=[A(i/gx,j/gy) for i in range(gx+1)]
    b.add(v,[(j*(gx+1)+i,j*(gx+1)+i+1,(j+1)*(gx+1)+i+1,(j+1)*(gx+1)+i) for j in range(gy) for i in range(gx)],'op_plane',True)
    for x in(24.2,21.45): b.tube([(x,.08,4.0),(x,.85,3.62),(x,1.57,3.40+(24.2-x)*.043)],.014,'op_alu'); b.tube([(x,.08,4.48),(x,1.57,3.42+(24.2-x)*.043)],.011,'op_stahl_dunkel')
    b.tube([(24.5,1.25,3.45),(24.1,.75,3.40)],.018,'op_alu'); b.tube([(21.9,.5,4.35),(21.93,.95,3.75),(21.96,1.15,3.55)],.017,'op_arm_gruen'); fluter(b,21.95,1.22,3.40,-.95,.3); b.tube([(24.6,.1,4.0),(24.75,.7,3.55),(24.8,1.1,3.35)],.017,'op_stahl_dunkel'); fluter(b,24.8,1.18,3.15,-.35,-.5,'op_stahl_dunkel'); stell(b,'op_markise',.002)
    kabel('op_mobil_kabel',[[(23.8,.06,4.3),(23.2,.7,3.95),(22.6,.9,3.75),(22.1,1.15,3.62)],[(24.5,.06,4.2),(23.7,.55,3.85),(22.9,.62,3.72),(22.2,.4,3.8),(21.7,.1,4.1)],[(22.9,.1,4.2),(22.6,.95,3.68),(22.3,.8,3.72),(21.95,.6,3.95)],[(21.6,.1,4.2),(21.5,.9,3.75),(21.2,.58,3.62),(20.9,.575,3.56)]],r=.005)
    # Nachbar links: halb hochgezogenes Rollo, Ladentuer, dunkler Pfeiler
    b=MB(); b.box(24.0,-.9,2.62,27.65,-.03,3.9,'op_beton'); b.box(27.12,-.9,0,27.5,.02,2.62,'op_granit_dunkel'); b.box(24.0,-.95,0,27.2,-.90,2.7,'op_innen_dunkel'); b.box(24.0,-.9,-.02,27.2,-.05,.0,'op_innen_dunkel'); b.box(26.14,-.24,.05,26.18,-.20,1.6,'op_alu'); b.box(27.04,-.24,.0,27.10,-.18,1.62,'op_alu'); b.box(24.0,-.24,1.58,27.12,-.18,1.64,'op_stahl_dunkel'); b.box(24.4,-.24,0,24.46,-.18,1.6,'op_plakatweiss'); b.box(24.0,-.22,0,24.42,-.2,1.6,'op_plakatweiss')
    [b.box(25.55,-.235,z,25.67,-.232,z+.17,'op_plakatweiss') for z in(1.0,1.28)]; stell(b,'op_nachbar',.004); tafel('op_tuerblatt',(27.04,-.21,.0),(26.18,-.21,.0),(26.18,-.21,1.58),(27.04,-.21,1.58),bpy.data.materials['op_b_tuer']);
    rollo('op_rollo_f',24.02,27.10,1.56,2.66,-.12,'op_rollo_nachbar',.062,41,.003,.0,2,.7,schloss=())
# ---------------------------------------------------------------- erster Stock und Balkone
def fenster(b,x0,x1,z0,z1,n,plak=True,y=.0,mat='op_fensterrahmen'):
    """Alufenster mit n Feldern, Plakate innen an der Scheibe"""
    r=.05; b.box(x0,y-.10,z0,x1,y+.0,z0+r,mat); b.box(x0,y-.10,z1-r,x1,y+.0,z1,mat); w=(x1-x0)/n; b.box(x0-.03,y-.05,z0-.05,x1+.03,y+.07,z0,'op_beton'); b.box(x0,y-.5,z0,x1,y-.45,z1,'op_innen_dunkel')
    for i in range(n+1): x=x0+i*w; b.box(max(x0,x-r/2),y-.09,z0+r,min(x1,x+r/2),y+.0,z1-r,mat)
    for i in range(n):
        a,c=x0+(i+1)*w-r/2,x0+i*w+r/2; tafel('op_fglas',(a,y-.035,z0+r),(c,y-.035,z0+r),(c,y-.035,z1-r),(a,y-.035,z1-r),bpy.data.materials['op_glas'])
        if plak: d=R.uniform(-.012,.012); k=R.uniform(0,.06); tafel('op_plakat',(a-.02,y-.05,z0+r+k),(c+.02,y-.05,z0+r+k+d),(c+.02,y-.05,z1-r-.02+d),(a-.02,y-.05,z1-r-.02),bpy.data.materials[f'op_b_plakat{R.randrange(6)}'])
        else: b.box(c,y-.30,z0+r,a,y-.28,z1-r,'op_fensterglas_oben')
def obergeschoss():
    b=MB(); D='op_granit_dunkel'; Fe=[(8.75,10.85,4),(11.3,13.6,4),(14.75,17.35,4),(18.3,20.79+V,4),(22.05+V,24.62+V,4),(25.1+V,27.9,4)]; z0,z1=5.95,7.38
    # Verkleidung: dunkle Steinplatten mit Fugen, unter und zwischen den Fenstern
    ks=[8.,8.15,10.06,12.02,13.98,15.9,17.8,19.75,21.7,23.6,25.88,28.]
    for a,c in zip(ks,ks[1:]): b.box(a+.003,-.06,3.45,c-.003,R.uniform(-.004,.004),z0-.02,D if a<18 else 'op_wand_dunkel')
    x=8.
    for a,c,n in Fe+[(28.,28.,0)]:
        if a-x>.02: b.box(x,-.06,z0-.02,a,0,z1+.1,D if a<18.2 else 'op_wand_dunkel')
        x=c
    b.box(8.,-.12,3.4,28.,-.062,z0-.05,'op_fuge')
    for a,c,n in Fe: fenster(b,a,c,z0,z1,n)
    # Rumpf dahinter (haelt Licht ab)
    b.box(8.3,-5.2,.0,28.,-1.,11.6,'op_innen_dunkel'); b.box(8.3,-1.,3.35,28.,-.55,3.45,'op_innen_dunkel'); b.box(8.3,-1.,3.9,28.,-.55,3.95,'op_innen_dunkel'); b.box(8.3,-1.,7.3,28.,-.5,7.45,'op_innen_dunkel')
    M=Matrix(((0,-1,0,8.),(1,0,0,0),(0,0,1,0),(0,0,0,1))); b.M=M; b.box(-5.2,-.4,3.99,-.0,-.001,7.45,'op_putz'); b.box(-.35,-.05,3.99,.0,.01,7.45,'op_beton'); b.M=Matrix.Identity(4)
    # Geschossdecken und Balkone
    for z,obs in((7.45,((6.95,11.3),(12.5,16.3),(17.6,21.1),(23.7,28.))),(10.45,((6.95,11.3),(12.5,16.3),(17.6,21.1),(23.7,28.)))):
        b.box(8.,-.6,z,28.,.02,z+.22,'op_beton')
        for a,c in obs:
            b.box(a,-(3.4 if a<8 else .0),z-.02,c,1.25,z+.18,'op_beton'); b.box(a+.03,.03,z-.03,c-.03,1.22,z-.018,'op_unterseite')
            for q in((a,1.13,c,1.27),(a,-(3.4 if a<8 else 0),a+.12,1.13),(c-.12,.0,c,1.13)): b.box(q[0],q[1],z+.14,q[2],q[3],z+1.12,'op_putz')
            b.box(a-.02,1.10,z+1.12,c+.02,1.30,z+1.17,'op_beton'); 
            if a<8 or R.random()<.35: # verglaster Balkon
                k=int((c-a)/.72); [b.box(a+i*(c-a)/k-.02,1.15,z+1.17,a+i*(c-a)/k+.02,1.20,z+2.95,'op_plakatweiss') for i in range(k+1)]; b.box(a,1.165,z+1.17,c,1.18,z+2.95,'op_fensterglas_oben'); b.box(a,1.14,z+1.9,c,1.21,z+1.94,'op_plakatweiss')
    for z in(7.67,10.67):
        b.box(8.,-.12,z,28.,.0,min(z+2.78,11.6),'op_putz')
        for x in(9.4,12.1,14.6,16.9,19.4,22.,25.4): b.box(x-.55,-.01,z+.02,x+.55,.03,min(z+2.2,11.6),'op_laden_holz'); [b.box(x-.5,.03,z+.1+i*.075,x+.5,.042,z+.14+i*.075,'op_laden_holz') for i in range(9 if z>10 else 26)]
    # langes Schild ueber dem Optiker, leicht nach vorn gekippt, Rohr an der Unterkante
    b.box(8.45,.05,4.64,12.95,.30,4.70,'op_stahl_dunkel'); b.tube([(8.5,.40,4.66),(10.7,.41,4.64),(12.9,.40,4.66)],.022,'op_verzinkt'); [b.tube([(x,.0,5.5),(x,.32,5.55)],.015,'op_verzinkt') for x in(8.7,10.7,12.7)]; [b.box(x-.02,.0,4.62,x+.02,.42,4.65,'op_stahl_dunkel') for x in(8.9,10.6,12.4)]
    # Schild an der Seitenwand, Halter
    b.M=M; b.box(-2.35,.05,4.45,.15,.13,5.95,'op_stahl_dunkel'); b.M=Matrix.Identity(4)
    # Banner auf Rahmen
    b.box(21.52+V,.10,4.66,25.82+V,.235,4.70,'op_verzinkt'); b.box(21.52+V,.10,5.93,25.82+V,.235,5.96,'op_verzinkt'); [b.box(x,.0,4.66,x+.03,.23,5.96,'op_verzinkt') for x in(21.86,23.2,24.7,26.11)]; stell(b,'op_oben',.004)
    B=bpy.data.materials; tafel('op_oben_schild',(12.95,.44,4.66),(8.45,.44,4.66),(8.45,.36,5.62),(12.95,.36,5.62),B['op_b_oben']); tafel('op_seitenschild',(7.868,.14,4.47),(7.868,-2.34,4.47),(7.868,-2.34,5.93),(7.868,.14,5.93),B['op_b_seite'])
    gx=30; v=[(25.82+V-4.30*i/gx,.243+.008*math.sin(i*1.3)*math.sin(j*1.1+i*.4),4.67+1.28*j/6) for j in range(7) for i in range(gx+1)]; me=bpy.data.meshes.new('op_banner'); me.from_pydata(v,[],[(j*(gx+1)+i,j*(gx+1)+i+1,(j+1)*(gx+1)+i+1,(j+1)*(gx+1)+i) for j in range(6) for i in range(gx)]); l=me.uv_layers.new(name='UVMap').data; [setattr(l[q],'uv',((me.loops[q].vertex_index%(gx+1))/gx,(me.loops[q].vertex_index//(gx+1))/6)) for q in range(len(l))]; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(B['op_b_banner']); o=bpy.data.objects.new('op_banner',me); bpy.context.scene.collection.objects.link(o)
    fx=27.25; [tafel('op_schulfahne',(fx+q*.03,2.23 if q<0 else 1.17,4.88),(fx+q*.03,1.17 if q<0 else 2.23,4.88),(fx+q*.03,1.17 if q<0 else 2.23,6.52),(fx+q*.03,2.23 if q<0 else 1.17,6.52),B['op_b_schulfahne']) for q in(-1,1)]
    # Klimageraete auf Winkeln, Schlaeuche, Kabel
    b=MB(); b.box(fx-.028,1.16,4.87,fx+.028,2.24,6.53,'op_kasten_weiss'); [b.tube([(fx,.0,z),(fx,1.2,z)],.02,'op_verzinkt') for z in(5.1,6.3)]; K=[(20.72+V,.70,4.66,0.,.9,False),(25.75+V,.60,4.60,0.,.92,True),(26.95+V,.52,4.52,.0,.95,False),(15.6,.45,5.05,0.,.9,True),(27.28+V,.42,3.02,0.,.95,True)]
    for x,y,z,d,s,r in K:
        klima(x,y,z,math.pi+d,s,r)
        for k in(-.28,.28): b.box(x+k-.02,.0,z-.034,x+k+.02,y+.22,z-.002,'op_verzinkt'); b.tube([(x+k,.0,z-.42),(x+k,y+.05,z-.03)],.012,'op_verzinkt'); b.box(x+k-.03,-.002,z-.46,x+k+.03,.006,z+.05,'op_verzinkt')
    b.tube([(26.6,.12,3.9),(26.6,.12,6.6)],.035,'op_plakatweiss',10); b.tube([(13.9,.05,3.99),(13.9,.05,7.4)],.04,'op_verzinkt',10); stell(b,'op_halter',.002)
    q=lambda *p:[(x+V,y,z) for x,y,z in p]; kabel('op_schlaeuche',[q((20.36,.66,4.95),(20.2,.64,4.98),(20.08,.5,5.1),(20.05,.2,5.4),(20.1,.05,6.2),(20.05,.05,7.3)),q((20.36,.62,4.85),(20.15,.58,4.8),(19.98,.42,4.9),(19.95,.15,5.25),(20.05,.06,6.3)),q((20.38,.6,4.78),(20.1,.5,4.6),(19.9,.35,4.6),(19.85,.1,4.9),(20.0,.04,5.5)),q((25.38,.5,4.8),(25.2,.4,4.9),(25.2,.1,5.2),(25.3,.05,6.)),[(15.2,.35,4.95),(15.0,.25,5.2),(15.05,.05,5.8)]],'op_rohr_iso',.016,10)
    kabel('op_stromkabel',[[(21.9,.62,4.60),(20.8,1.15,3.95),(19.8,1.40,3.82),(18.9,1.5,3.62),(17.6,1.5,3.70)],[(23.,.2,6.9),(20.2,1.45,4.55),(18.8,1.55,4.05),(17.,1.6,4.0),(14.,1.4,4.6),(7.64,1.15,6.9)],[(21.72,.62,4.0),(20.9,.75,3.88),(20.2,.95,3.83),(19.2,1.2,3.92),(18.,1.3,4.2),(16.,1.3,4.7)],[(12.6,.45,5.2),(11.6,.64,4.05),(11.1,.62,3.75)],[(26.9,.1,6.4),(24.,.5,6.05),(21.4,.6,5.4),(20.6,.7,5.0)]],r=.0055)
def bauen():
    R.seed(7); materialien(); optiker(); fotoladen(); vor=set(bpy.data.objects); lampenladen(); handyladen()
    for o in set(bpy.data.objects)-vor: o.matrix_world=Matrix.Translation((V,0,0))@o.matrix_world
    obergeschoss()
# ---------------------------------------------------------------- Probe
def fotokamera(k):
    o,g,n,r,f=FOTO[k]; d=Vector((-math.sin(g)*math.cos(n),-math.cos(g)*math.cos(n),math.sin(n))); return kamera(o,Vector(o)+d,f,r)
def umgebung():
    """einfacher Ersatz fuer Strasse, Gehweg und Gegenseite (nur Probe)"""
    pbr('op_t_weg','concrete_floor_worn_001',1.6,'#b9b1a6',1.,1.,.3,res='2k'); pbr('op_t_str','concrete_floor_worn_001',3.,'#77746f',1.,1.,.3,res='2k'); farbe('op_t_wand','#b3a894',.8); farbe('op_t_haus','#a99a84',.8); farbe('op_t_auto','#22262c',.25)
    b=MB(); b.box(-20,-9,-.4,45,2.1,0,'op_t_weg'); b.box(-20,2.1,-.4,45,14,-.15,'op_t_str'); b.box(-20,14,-.4,45,14.3,3.2,'op_t_wand'); b.box(-20,30,-.4,8,40,22,'op_t_haus'); b.box(14,34,-.4,45,44,16,'op_t_haus'); b.box(-14,-12,0,0,-.0,14,'op_t_haus'); b.box(15.,2.4,.2,19.,4.1,.62,'op_t_auto') ; stell(b,'op_t',0)
if __name__=='__main__':
    a=dict(x.split('=') for x in sys.argv[1:] if '=' in x); k=a.get('foto','10'); leer(); bauen(); umgebung(); licht(eval(a['sonne']) if 'sonne' in a else SONNE)
    if k in FOTO: fotokamera(k)
    else: kamera(eval(a['von']),eval(a['nach']),float(a.get('brenn',24)))
    print('Flaechen',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH')); b=int(a.get('b',640)); bild(a.get('ziel',f'{HG}/out/op_{k}.png'),b,int(a.get('h',b*1200/1290)),int(a.get('p',32)),int(a.get('kerne',2)),float(a.get('bel',0)))
