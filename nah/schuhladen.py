"""Zwei Ladenfronten an der Hausecke (Bekleidung, daneben Schuhe), Pfeiler, Zwischengeschoss, Vorsprung mit Balkonkaesten.
Masse aus den Referenzfotos zurueckgerechnet: Bekleidung x 0..-5.05, Tuer -5.35..-6.3, Schaufenster -6.35..-8.5, Pfeiler bis -10.3.
Schilder: frei erfundene Namen, eigene Farben und Buchstaben (NAME_*), keine Nachbildung der wirklichen Logos."""
import sys,os,math,random,io,tarfile,urllib.request
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from basis import *
NAME_A,NAME_B,NAME_B_AR,ZEILE_B='MARSA','LAMOUN','لمون','SHOES & BAGS'
XA,XT0,XT1,XF0,XF1,XP=-5.05,-5.35,-6.30,-6.35,-8.50,-10.3
R=random.Random(16)
# ---------- Schrift als Kurven, arabisch richtig verbunden ----------
SCHNITT={'rakkas':('rakkas','rakkas-latin-400-normal'),'rakkas_ar':('rakkas','rakkas-arabic-400-normal'),'pop':('poppins','poppins-latin-700-normal'),'popx':('poppins','poppins-latin-800-normal'),'changa':('changa','changa-arabic-800-normal')}
def fontdatei(k):
    fam,dat=SCHNITT[k]; p=f'{HG}/echt/{dat}.woff'
    if not os.path.exists(p):
        os.makedirs(HG+'/echt',exist_ok=True); m=json.load(urllib.request.urlopen(f'https://registry.npmjs.org/@fontsource/{fam}/latest',timeout=60)); t=tarfile.open(fileobj=io.BytesIO(urllib.request.urlopen(m['dist']['tarball'],timeout=120).read()))
        open(p,'wb').write(t.extractfile(f'package/files/{dat}.woff').read())
    return p
RECHTS=set('اأإآدذرزوؤةىء') # verbinden sich nicht nach links
def formen(f,text):
    """Glyphnamen in Sichtreihenfolge; init/medi/fina und Lam-Alif aus der GSUB-Tabelle"""
    cm=f.getBestCmap(); ar=any('\u0600'<=c<='\u06ff' for c in text); g=[[c,cm.get(ord(c),'.notdef')] for c in text]
    if not ar: return [x[1] for x in g]
    gs=f['GSUB'].table; tab={}
    for fr in gs.FeatureList.FeatureRecord:
        if fr.FeatureTag in('init','medi','fina','rlig','liga'):
            for li in fr.Feature.LookupListIndex:
                for st in gs.LookupList.Lookup[li].SubTable:
                    st=getattr(st,'ExtSubTable',st)
                    if hasattr(st,'mapping'): tab.setdefault(fr.FeatureTag,{}).update(st.mapping)
                    if hasattr(st,'ligatures'): tab.setdefault('lig',{}).update({(a,)+tuple(l.Component):l.LigGlyph for a,ls in st.ligatures.items() for l in ls if 'uniFEF5'<=l.LigGlyph[:7]<='uniFEFC'}) # nur Lam-Alif
    ab=lambda c:'\u0621'<=c<='\u064a'; o=[]
    for i,(c,n) in enumerate(g):
        v=i>0 and ab(c) and c!='ء' and ab(g[i-1][0]) and g[i-1][0] not in RECHTS; w=i+1<len(g) and ab(c) and ab(g[i+1][0]) and c not in RECHTS and g[i+1][0]!='ء'
        t='medi' if v and w else 'fina' if v else 'init' if w else None; o.append(tab.get(t,{}).get(n,n) if t else n)
    i=0
    while i<len(o)-1:
        l=tab.get('lig',{}).get((o[i],o[i+1]))
        if l: o[i:i+2]=[l]
        i+=1
    # Zahlen behalten ihre Richtung
    r=o[::-1]; return r
def wort(text,name,mat,hoehe,ort,tiefe=.04,font='pop',fase=.003,schraeg=0.,sperr=0.,breit=1.,roll=0.,yrot=0.):
    """Erhabene Schrift, von der Strasse lesbar. ort=Mitte der Rueckseite. hoehe=Gesamthoehe der Umrisse in m"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f=TTFont(fontdatei(font)); gs=f.getGlyphSet(); x=0; K=[]; G=[]; em=f['head'].unitsPerEm
    for zahl,n in enumerate(formen(f,text)):
        p=DecomposingRecordingPen(gs); gs[n].draw(p); akt=[]
        for op,a in p.value:
            if op=='moveTo': akt=[[a[0],None,None]]
            elif op=='lineTo': akt.append([a[0],None,None])
            elif op=='curveTo': akt[-1][2]=a[0]; akt.append([a[2],a[1],None])
            elif op=='qCurveTo':
                q=list(a); s=akt[-1][0]; 
                if q[-1] is None: q=q[:-1]; e=((q[-1][0]+q[0][0])/2,(q[-1][1]+q[0][1])/2); akt=[[e,None,None]]; s=e; q.append(e)
                for j in range(len(q)-1):
                    c=q[j]; e=q[-1] if j==len(q)-2 else((q[j][0]+q[j+1][0])/2,(q[j][1]+q[j+1][1])/2); akt[-1][2]=(s[0]+2/3*(c[0]-s[0]),s[1]+2/3*(c[1]-s[1])); akt.append([e,(e[0]+2/3*(c[0]-e[0]),e[1]+2/3*(c[1]-e[1])),None]); s=e
            elif op in('closePath','endPath') and akt:
                if len(akt)>1 and math.dist(akt[0][0],akt[-1][0])<1: akt[0][1]=akt[-1][1]; akt.pop()
                K.append([[tuple((q[0]+x+schraeg*q[1],q[1])) if q else None for q in k] for k in akt])
        G+=[zahl]*(len(K)-len(G)); x+=gs[n].width+sperr*em
    P=[k[0] for s in K for k in s]; x0,x1=min(p[0] for p in P),max(p[0] for p in P); y0,y1=min(p[1] for p in P),max(p[1] for p in P); m=hoehe/(y1-y0)
    t=lambda p:((p[0]-(x0+x1)/2)*m*breit,(p[1]-(y0+y1)/2)*m,0)
    for z in sorted(set(G)): # je Buchstabe eine Kurve, sonst loeschen sich ueberlappende Verbindungen aus
        c=bpy.data.curves.new(name,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; c.extrude=max(tiefe/2-fase,.0003); c.bevel_depth=fase; c.offset=-fase; c.bevel_resolution=2; c.resolution_u=8
        for s in (k for k,q in zip(K,G) if q==z):
            sp=c.splines.new('BEZIER'); sp.bezier_points.add(len(s)-1); sp.use_cyclic_u=True
            for b,(p,l,r) in zip(sp.bezier_points,s): b.handle_left_type=b.handle_right_type='FREE'; b.co=t(p); b.handle_left=t(l or p); b.handle_right=t(r or p)
        c.materials.append(mat); o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); o.location=(ort[0],ort[1]+tiefe/2,ort[2]); o.rotation_euler=(math.pi/2,roll,math.pi+yrot)
    return o
# ---------- Material ----------
def objfarbe(name,rauh=.5,bump=.0,sc=300.,**p):
    """Farbe kommt vom Objekt (obj.color): ein Netz, viele Farben"""
    s=N(name); o=s.n('ShaderNodeObjectInfo'); c=s.mix(.45,o.outputs['Color'],s.ramp(s.noise(14.,6,.7),(.3,.35),(.65,1.)),'MULTIPLY'); s.p(Base_Color=c,Roughness=rauh)
    if bump: s.p(Normal=s.n('ShaderNodeBump',{'Height':s.noise(sc,3),'Strength':bump,'Distance':.002}).outputs[0])
    return s.p(**p).m
def altern(m):
    """Jahrzehnte Wetter: dunkle Wasserfahnen unter den Bruestungskronen, Staub, Rost, abgeplatzter Putz"""
    s=N.__new__(N); s.m=m; s.t=m.node_tree; s.b=next(k for k in s.t.nodes if k.type=='BSDF_PRINCIPLED'); i=s.b.inputs['Base Color']; c=i.links[0].from_socket
    z=s.n('ShaderNodeSeparateXYZ',{'Vector':s.pos()}).outputs[2]; t=s.ma('FRACT',s.ma('DIVIDE',s.ma('SUBTRACT',36.53,z),3.05)); fahne=s.ma('MULTIPLY',s.ramp(t,(0.,1.),(.34,0.)),s.ramp(s.noise(4.5,8,.72,dehn=(1,1,.06)),(.38,0.),(.62,1.)))
    c=s.mix(s.ma('MULTIPLY',fahne,.88),c,h('#2c251e')); unten=s.ma('MULTIPLY',s.ramp(t,(.27,0.),(.345,1.),(.36,0.)),s.ramp(s.noise(2.6,8,.7),(.35,.2),(.65,1.))); c=s.mix(s.ma('MULTIPLY',unten,.7),c,h('#5b3a26'))
    ab=s.ramp(s.noise(1.35,11,.68),(.635,0.),(.655,1.)); c=s.mix(s.ma('MULTIPLY',ab,.8),c,h('#7b6f62')); c=s.mix(s.ma('MULTIPLY',s.ramp(s.noise(.55,9,.75),(.42,0.),(.72,1.)),.5),c,h('#c4b394')); s.set(s.b,'Base Color',c); return m
def laufspur(name,c,rauh,st):
    """Blech mit senkrechten Regenspuren, Staubschleier und blasser Stelle"""
    s=N(name); sp=s.ramp(s.noise(16.,7,.7,dehn=(1.,1.,.045)),(.40,.35),(.66,1.)); k=s.mix(st,h(c),sp,'MULTIPLY'); k=s.mix(st*.6,k,s.ramp(s.noise(1.8,9,.72),(.34,.45),(.62,1.)),'MULTIPLY'); k=s.mix(s.ma('MULTIPLY',s.ramp(s.noise(3.1,9,.75),(.48,0.),(.8,1.)),st*.38),k,h('#9d9482'))
    nz=s.n('ShaderNodeSeparateXYZ',{'Vector':s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; k=s.mix(s.ramp(nz,(.4,0.),(1.,.8)),k,h('#83775f')); s.p(Base_Color=k,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.noise(7.,7),.4),rauh-.16),Normal=s.n('ShaderNodeBump',{'Height':s.noise(1.3,2),'Strength':.25,'Distance':.02}).outputs[0]); return s.m
def materialien():
    pbr('sl_beton','concrete_wall_008',2.6,ton='#b8a88e',schmutz=.45,streifen=.32,res='2k')
    pbr('sl_beton_hell','plaster_grey_04',2.2,ton='#c2b59d',schmutz=.45,streifen=.3,res='2k')
    pbr('sl_untersicht','plaster_grey_04',2.6,ton='#a06c52',schmutz=.5,res='2k')
    pbr('sl_putz_rau','plaster_grey_04',1.3,ton='#a8967c',schmutz=.55,streifen=.4,fuss=.5,res='2k',nor=1.8)
    altern(pbr('sl_beton_alt','plaster_grey_04',2.4,ton='#b39c7e',schmutz=.6,streifen=.55,res='2k',nor=1.6))
    pbr('sl_stein_dunkel','rough_concrete',2.2,ton='#8d8170',schmutz=.7,streifen=.7,fuss=.6,res='2k',nor=1.)
    pbr('sl_marmor','marble_01',1.4,hell=.85,satt=.5,schmutz=.45,res='2k',nor=.5)
    pbr('sl_innenwand','plaster_grey_04',2.,ton='#cfd0c2',schmutz=.15,res='1k')
    pbr('sl_boden','marble_tiles',1.2,hell=.8,schmutz=.35,res='1k')
    # Tuer: verwitterte beige Oelfarbe auf Holz, an Flecken bis aufs Holz abgerieben
    s=N('sl_holz'); v=s.pos(); fas=s.noise(26.,8,.65,dehn=(1.,1.,.035)); fl=s.ramp(s.noise(5.5,10,.72),(.63,0.),(.70,1.)); c=s.mix(s.ramp(fas,(.35,0.),(.7,.55)),h('#cdae95'),h('#b8967c')); c=s.mix(s.ma('MULTIPLY',fl,.55),c,h('#6d5341'))
    ao=s.n('ShaderNodeAmbientOcclusion',{'Distance':.03},samples=6).outputs['AO']; c=s.mix(.75,c,s.ramp(ao,(.35,.22),(.9,1.)),'MULTIPLY'); z=s.n('ShaderNodeSeparateXYZ',{'Vector':v}).outputs[2]; c=s.mix(.7,c,s.ramp(s.ma('ADD',z,s.ma('MULTIPLY',s.noise(6.),.6)),(.3,.4),(.85,1.)),'MULTIPLY'); c=s.mix(.45,c,s.ramp(s.noise(1.6,8,.7),(.35,.5),(.65,1.)),'MULTIPLY')
    s.p(Base_Color=c,Roughness=s.ma('ADD',s.ma('MULTIPLY',fas,.3),.42),Normal=s.n('ShaderNodeBump',{'Height':s.ma('SUBTRACT',fas,s.ma('MULTIPLY',fl,.5)),'Strength':.35,'Distance':.003}).outputs[0])
    farbe('sl_eisen','#1d1a18',.6,.3,.5); farbe('sl_gitter','#2a2321',.5,.4,.55); farbe('sl_alu','#b9bbbd',.36,.75,.4); farbe('sl_alu_dunkel','#55524e',.45,.6,.5)
    laufspur('sl_paneel','#d8dbe0',.34,.24); farbe('sl_fuge','#3a3a3a',.8); laufspur('sl_schild','#0b454c',.33,.5); farbe('sl_gelb','#f2b31c',.36,0,.28); farbe('sl_creme','#e9e4d6',.45,0,.25); farbe('sl_navy','#1c2c5c',.35,0,.25); farbe('sl_senf','#d9962e',.4,0,.25)
    farbe('sl_gruenwand','#34491f',.65,0,.6); farbe('sl_dunkel','#0d0c0b',.8); farbe('sl_bronze','#241d19',.45,.4,.6); farbe('sl_klima','#4f1a33',.55,0,.55); farbe('sl_klima_gitter','#77746c',.55,.3,.7); farbe('sl_strahler','#a9a596',.5,.3,.6)
    laufspur('sl_laden_braun','#6a452b',.6,.5); laufspur('sl_laden_gruen','#4b5f4c',.6,.5); laufspur('sl_geraet','#d3cfc0',.5,.5); laufspur('sl_markise','#a5583c',.85,.45); laufspur('sl_markise_hell','#cfc0a2',.85,.45)
    farbe('sl_kabel','#16151a',.6); farbe('sl_kabel_hell','#8f8a80',.7); farbe('sl_papier','#e6e8ea',.7,0,.12); farbe('sl_tinte','#23262e',.7,0,.05); farbe('sl_rosa','#d2375c',.45,0,.15); farbe('sl_rund_gruen','#12957a',.3,0,.15); farbe('sl_rund_weiss','#dfe6c4',.4,0,.15); farbe('sl_karton','#a58356',.8,0,.4); farbe('sl_stoffweiss','#cfcdc5',.9,0,.2)
    farbe('sl_sohle','#e4e0d4',.55,0,.3); farbe('sl_innen','#1a1614',.9); farbe('sl_chrom','#c8c8c8',.18,1.,.1); farbe('sl_rauchglas','#0e1214',.08,0,.5)
    objfarbe('sl_leder',.38,.15,220.); objfarbe('sl_stoff',.8,.5,500.); objfarbe('sl_lack',.12)
    s=N('sl_glasbrett'); s.p(Base_Color=h('#bfe0d2'),Roughness=.05,Alpha=.3)
    glas('sl_glas',.045)
def ding(name,me,ort,rot=(0,0,0),gr=1.,col=(1,1,1,1)):
    o=bpy.data.objects.new(name,me); o.location=ort; o.rotation_euler=rot; o.scale=(gr,)*3 if isinstance(gr,(int,float)) else gr; o.color=col; bpy.context.scene.collection.objects.link(o); return o
def H(c): return h(c)
LAMPE_A,LAMPE_B=42.,11. # Watt der Ladenbeleuchtung
def lampe(name,ort,b,t,watt):
    l=bpy.data.lights.new(name,'AREA'); l.shape='RECTANGLE'; l.size=b; l.size_y=t; l.energy=watt; l.color=(.95,.98,1.); o=bpy.data.objects.new(name,l); o.location=ort; o.visible_camera=False; o.visible_glossy=False; bpy.context.scene.collection.objects.link(o); return o
# ---------- Schuhe und Taschen ----------
def schuhnetz(name,L=.28,B=.098,auf=(.05,.46),hoch=.085,spitz=.045,sohle=.026,absatz=.0,schnur=False,obermat='sl_leder',spitzig=.0,kragen=0.,lasche=False):
    """Leistenform: Querschnitte von Ferse (t=0) bis Spitze (t=1). auf=Bereich der Oeffnung"""
    b=MB(); n=26; m=16
    def breite(t): 
        ferse=math.sqrt(max(0,1-((.16-t)/.16)**2)) if t<.16 else 1; sp=max(0,(t-.72)/.28); v=(1-sp**(2.6-spitzig*1.2))**.5 if sp<1 else 0
        return B/2*(.70+.30*min(1,max(0,(t-.12)/.5))**1.3)*ferse*v
    mitte=lambda t:.010*math.sin(t*math.pi*1.1) # leicht gekruemmter Fuss
    heb=lambda t:absatz*max(0,1-t/.55)**1.4+.010*max(0,(t-.75)/.25)**2
    def hoehe(t):
        if t<auf[1]: return (hoch*(1-.18*math.sin(t/auf[1]*math.pi))+kragen*(1-t/auf[1]))*(.5+.5*min(1,t/auf[0])**.5)
        q=(t-auf[1])/(1-auf[1]); return (hoch*(1-q)**1.25+spitz*(1-(1-q)**1.25))*(1-max(0,(q-.75)/.25)**2.2*.55)
    T=[.5-.5*math.cos(math.pi*i/n) for i in range(n+1)]
    # Sohle
    for lage,(z0,z1,ueb) in enumerate(((0,sohle*.45,.002),(sohle*.45,sohle,.0045))):
        v=[];f=[]
        for t in T:
            w=breite(t)+ueb*min(1,breite(t)/.02); y=(t-.5)*(L+2*ueb)
            for z in(z0,z1): zz=z+heb(t) if z else heb(t)*(1 if absatz<.02 else 1); v+=[(mitte(t)-w,y,zz),(mitte(t)+w,y,zz)]
        for i in range(n):
            a,c=i*4,i*4+4; f+=[(a,a+1,c+1,c),(a+3,a+2,c+2,c+3),(a+2,a,c,c+2),(a+1,a+3,c+3,c+1)]
        b.add(v,f,'sl_sohle' if lage or not absatz else 'sl_innen',False)
    if absatz>.02: b.cbox(0,-L*.40,absatz*.5-.002,B*.5,L*.16,absatz,'sl_innen')
    # Oberteil
    v=[]; tiefen=[]
    for t in T:
        w=breite(t); H_=hoehe(t); y=(t-.5)*L; offen=auf[0]<t<auf[1]
        for j in range(m+1):
            a=math.pi*j/m; cx=math.copysign(abs(math.cos(a))**.62,math.cos(a)); sz=math.sin(a)**.62; z=H_*sz; tief=0
            if offen:
                q=min(1,min(t-auf[0],auf[1]-t)/.05); g=.42+.5*q*.62
                if abs(math.cos(a))<g*.80: z=H_*(1-.86*q); tief=1
                else: z=H_*min(1,(1-abs(math.cos(a)))/(1-g*.80))**.6
                cx=math.copysign(min(1,abs(cx)*(1 if tief else 1)),cx)*(1-.14*(z/H_ if H_ else 0))
            v.append((mitte(t)-w*cx,y,sohle+heb(t)+z)); tiefen.append(tief)
    k=m+1; F=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(n) for j in range(m)]
    b.add(v,[f for f in F if not any(tiefen[q] for q in f)],obermat,True); b.add(v,[f for f in F if any(tiefen[q] for q in f)],'sl_innen',True)
    if schnur:
        if obermat=='sl_stoff': # Gummikappe
            i0=next(i for i,t in enumerate(T) if t>.84); vv=[tuple(q+(0 if a else 0) for a,q in enumerate(p)) for p in v[i0*k:]]; c0=(mitte(.8),(.72-.5)*L,sohle); vv=[tuple(c0[a]+(q[a]-c0[a])*1.03 for a in range(3)) for q in vv]; nn=len(vv)//k; b.add(vv,[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(nn-1) for j in range(m)],'sl_sohle',True)
        else:
            for sd in(-1,1): # schraege Seitenbahnen
                for q in range(2):
                    t0=.50+q*.075; pts=[]
                    for a in range(6): t=t0-.10*a/5; j=round((1.2+a*1.0)); j=j if sd<0 else m-j; i=min(range(n+1),key=lambda i:abs(T[i]-t)); P_=Vector(v[i*k+j]); pts.append((P_.x+sd*.0012,P_.y,P_.z+.0008))
                    b.tube(pts,.0032,'sl_sohle',5)
        for i in range(5):
            t=auf[1]+.015+i*.042; z=sohle+hoehe(t)+.0025; w=breite(t)*.42; y=(t-.5)*L; b.tube([(mitte(t)-w,y-.006,z-.007),(mitte(t)-w*.5,y,z),(mitte(t)+w*.5,y,z),(mitte(t)+w,y+.006,z-.007)],.0034,'sl_sohle',5)
        b.cbox(mitte(auf[1]),(auf[1]-.5)*L-.012,sohle+hoch*1.02,.036,.012,.04,obermat,rx=.5)
    if lasche: t=.60; b.cbox(mitte(t),(t-.5)*L,sohle+hoehe(t)+.003,.034,.012,.006,'sl_chrom',rx=-.35)
    me=b.mesh(name,0); return me
def latschen(name):
    """Pantolette: Sohle, Fussbett, breiter Riemen"""
    b=MB(); n=20; L=.26; w=lambda t:.047*(.72+.28*t)*(1-abs(2*t-1)**5)**.5
    v=[]
    for i in range(n+1):
        t=.5-.5*math.cos(math.pi*i/n); 
        for z in(0,.024+.012*(1-t)): v+=[(-w(t),(t-.5)*L,z),(w(t),(t-.5)*L,z)]
    f=[]
    for i in range(n): a,c=i*4,i*4+4; f+=[(a,a+1,c+1,c),(a+3,a+2,c+2,c+3),(a+2,a,c,c+2),(a+1,a+3,c+3,c+1)]
    b.add(v,f,'sl_leder')
    for y0,y1 in((.01,.05),(.055,.085)):
        v=[]; m=12
        for y in(y0,y1):
            for j in range(m+1): a=math.pi*j/m; v.append((-.05*math.cos(a),y,.016+.05*math.sin(a)**.8))
        b.add(v,[(j,j+1,m+2+j,m+1+j) for j in range(m)],'sl_lack',True)
    return b.mesh(name,0)
def taschen():
    r={}
    # Henkeltasche: bauchig, nach oben schmaler, Klappe, zwei Riemen
    def koerper(b,B,T_,HH,ein,mat,bauch=.12):
        v=[];n=20;m=8
        for i in range(m+1):
            q=i/m; s=1-ein*q; d=(1-.65*q**1.5)*(1+bauch*math.sin(q*math.pi))
            for j in range(n): a=math.tau*j/n; c,si=math.cos(a),math.sin(a); v.append((B/2*s*math.copysign(abs(c)**.35,c),T_/2*d*math.copysign(abs(si)**.45,si),HH*q-.006*math.sin(q*9+j)))
        b.add(v,[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m) for j in range(n)]+[tuple(range(n))[::-1],tuple(range(m*n,m*n+n))],mat,True)
    def buegel(b,B,y,z,hh,mat,r_=.006): b.tube([(-B/2*math.cos(a)*(1 if .25<a<2.9 else 1),y,z+hh*math.sin(a)) for a in(math.pi*i/14 for i in range(15))],r_,mat,6)
    b=MB(); koerper(b,.34,.13,.25,.14,'sl_leder'); [buegel(b,.17,y,.22,.15,'sl_leder') for y in(-.035,.035)]; b.cbox(0,.062,.17,.03,.012,.03,'sl_chrom'); b.cbox(0,.064,.215,.25,.006,.012,'sl_chrom'); r['henkel']=b.mesh('sl_tasche_henkel',0)
    b=MB(); koerper(b,.30,.09,.36,.02,'sl_stoff',.05); [buegel(b,.13,y,.34,.17,'sl_leder',.005) for y in(-.02,.02)]; r['beutel']=b.mesh('sl_tasche_beutel',0)
    b=MB(); koerper(b,.31,.17,.42,.18,'sl_stoff',.2); b.M=Matrix.Translation((0,.085,.03)); koerper(b,.24,.07,.19,.05,'sl_stoff',.2); b.M=Matrix.Identity(4); b.tube([(-.10,.122,.215),(0,.127,.222),(.10,.122,.215)],.003,'sl_chrom',5); buegel(b,.08,0,.40,.05,'sl_stoff'); b.tube([(-.13,.07,.30),(-.06,.085,.385),(.06,.085,.385),(.13,.07,.30)],.004,'sl_innen',5); r['ruck']=b.mesh('sl_tasche_ruck',0)
    b=MB(); koerper(b,.24,.07,.16,.0,'sl_lack',.1); b.cbox(0,.045,.11,.225,.01,.10,'sl_lack',rx=.06); b.cbox(0,.053,.07,.03,.008,.02,'sl_chrom'); buegel(b,.22,0,.14,.26,'sl_chrom',.003); r['klappe']=b.mesh('sl_tasche_klappe',0)
    return r
BUNT=['#e4e1d8','#d9d8d4','#17181c','#17181c','#1f1d1e','#2b2523','#26324e','#7a3d22','#5d6a72','#b32338','#c79b34','#cf3f86','#7f95a8','#3a4a34','#8d7a62','#93b7c9','#5a1f28']
# ---------- Bauteile ----------
def strahler(name,ort,zrot,neig,arm,gr=1.2):
    """Alter Halogenstrahler: Halbtonne mit Kuehlrippen, Rahmen, Buegel, Rohr zur Wand"""
    b=MB(); r=.125; w=.19; n=14; pr=[(-r*1.15*math.cos(math.pi*i/n),r*math.sin(math.pi*i/n)**.8) for i in range(n+1)]
    b.prism(pr,-w,w,'sl_strahler',True); 
    for x in(-w,w): b.prism([(y*1.05,z*1.05) for y,z in pr],x-.006,x+.006,'sl_strahler',True)
    b.box(-w-.03,-r*1.3,-.022,w+.03,r*1.3,-.002,'sl_strahler'); b.box(-w,-r*1.05,-.027,w,r*1.05,-.021,'sl_rauchglas')
    for x in(-.165,-.14,.14,.165): b.prism([(y*1.1,z*1.1) for y,z in pr[2:-2]],x-.003,x+.003,'sl_strahler')
    b.prism([(y*1.12,z*1.12) for y,z in pr[3:-3]],-.075,.075,'sl_bronze')
    b.tube([(-w-.02,-.02,.02),(-w-.025,-.10,.26),(w+.025,-.10,.26),(w+.02,-.02,.02)],.009,'sl_strahler',6)
    M=Matrix.Translation(ort)@Matrix.Rotation(zrot,4,'Z')@Matrix.Rotation(neig,4,'X')@Matrix.Scale(gr,4); o=stell(b,name,.002,M); g=M@Vector((0,-.10,.26)); b=MB(); b.tube([tuple(g),arm[0]],.019,'sl_strahler',10); b.tube([arm[0],arm[1]],.017,'sl_strahler',10); b.cbox(arm[1][0],arm[1][1],arm[1][2],.12,.02,.12,'sl_bronze')
    k=Vector(arm[1])+Vector((.05,.02,-.05)); q=M@Vector((.05,-.05,.17)); b.tube([tuple(q.lerp(k,t)+Vector((.05*math.sin(t*3),0,-.16*math.sin(math.pi*t)))) for t in(i/12 for i in range(13))],.006,'sl_kabel',6); stell(b,name+'_arm',0)
def haenge(b,a,c,durch,r=.006,mat='sl_kabel',n=20,wirr=.0):
    a,c=Vector(a),Vector(c); b.tube([tuple(a.lerp(c,t)+Vector((wirr*math.sin(t*11),wirr*math.sin(t*7+1),-durch*4*t*(1-t)))) for t in(i/n for i in range(n+1))],r,mat,6)
def bekleidung():
    z0,z1=2.42,3.27; b=MB()
    # Blende aus Verbundplatten, um die Ecke herum
    fug=(0.02,-1.75,-3.62,XA)
    for i in range(3): b.box(fug[i+1]+.003,-.02,z0,fug[i]-.003,.10+.003*(i==1),z1,'sl_paneel')
    for i in range(3): b.box(-.05,-1.42*(i+1)+.04,z0,.02,-1.42*i-.024,z1,'sl_paneel')
    b.box(XA,-.3,z0+.02,-.02,.085,z1-.02,'sl_fuge'); b.box(XA,-.3,z1-.015,.0,.09,z1,'sl_alu_dunkel'); b.box(XA,-.2,z0-.045,-.02,.06,z0,'sl_bronze'); b.box(-.2,-4.2,z0-.045,-.01,0,z0,'sl_bronze')
    # Pfosten
    b.box(-.055,-.055,.02,.0,.0,z0,'sl_alu'); b.box(XA,-.05,.02,XA+.115,.055,z0,'sl_alu'); b.box(XA+.115,-.04,.02,XA+.135,.03,z0,'sl_alu_dunkel'); b.box(-.05,-4.24,.02,0,-4.18,z0,'sl_alu')
    # Sockel und Schwelle
    b.box(XA,-.18,-.1,.03,.05,.13,'sl_marmor'); b.box(-.15,-4.2,-.1,.03,-.18,.13,'sl_marmor'); b.box(XA,-.03,.13,0,.012,.165,'sl_alu'); b.box(-.04,-4.2,.13,-.01,0,.165,'sl_alu')
    # Glasstoesse
    for x in(-1.62,-2.22,-3.36,-4.3): b.box(x-.006,-.012,.165,x+.006,.004,z0-.04,'sl_alu_dunkel')
    for y in(-1.4,-2.8): b.box(-.03,y-.012,.165,-.012,y+.012,z0-.04,'sl_alu_dunkel')
    stell(b,'sl_bekl_front',.003)
    g=MB(); g.quad((-3.36,0,.165),(XA+.13,0,.165),(XA+.13,0,z0-.04),(-3.36,0,z0-.04),'sl_glas'); g.quad((-.05,0,.165),(-2.24,0,.165),(-2.24,0,z0-.04),(-.05,0,z0-.04),'sl_glas'); g.quad((-.02,-4.2,.165),(-.02,-.05,.165),(-.02,-.05,z0-.04),(-.02,-4.2,z0-.04),'sl_glas'); g.quad((-2.24,-.10,.165),(-3.36,-.10,.165),(-3.36,-.10,z0-.04),(-2.24,-.10,z0-.04),'sl_glas'); stell(g,'sl_bekl_glas',0)
    # Scherengitter-Tuer: Rahmen, dichte Staebe, versetzte Querstege, Blechband
    b=MB(); a,e,u,o=-2.27,-3.31,.17,2.37; y=.035
    for x in(a,e): b.box(x-.022,y-.02,u,x+.022,y+.02,o,'sl_gitter')
    for z in(u+.02,o-.02): b.box(e,y-.018,z-.02,a,y+.018,z+.02,'sl_gitter')
    b.box(e,y-.022,1.10,a,y+.022,1.32,'sl_gitter'); b.box(e,y-.028,1.31,a,y+.028,1.335,'sl_gitter'); b.box(e,y-.028,1.08,a,y+.028,1.105,'sl_gitter')
    xs=[e+(a-e)*i/7 for i in range(8)]
    for i,x in enumerate(xs[1:-1]): b.box(x-.008,y-.008,u,x+.008,y+.008,o,'sl_gitter')
    for i in range(7):
        for z in ((.42,.86,1.52,1.92,2.2) if i%2 else(.30,.62,.98,1.7,2.08)):
            if i in(0,6) or R.random()<.8: q=z+R.uniform(-.012,.012); b.box(xs[i],y-.007,q-.008,xs[i+1],y+.007,q+.008,'sl_gitter')
    b.cbox(e+.05,y+.035,1.2,.06,.03,.11,'sl_eisen'); b.tube([(e+.05,y+.05,1.14),(e+.05,y+.075,1.10),(e+.05,y+.05,1.06)],.006,'sl_chrom'); stell(b,'sl_bekl_gitter',.002)
    # Innenraum
    b=MB(); i='sl_innenwand'; b.quad((XA,-4.2,.15),(0,-4.2,.15),(0,-4.2,2.9),(XA,-4.2,2.9),i); b.quad((XA,0,.15),(XA,-4.2,.15),(XA,-4.2,2.9),(XA,0,2.9),i); b.quad((XA,0,.15),(0,0,.15),(0,-4.2,.15),(XA,-4.2,.15),'sl_boden'); b.quad((XA,-4.2,2.62),(0,-4.2,2.62),(0,-.1,2.62),(XA,-.1,2.62),i)
    b.box(-1.62,-.72,.15,-1.05,-.36,2.62,i); b.box(XA+.15,-.62,1.80,-3.4,-.54,2.62,i); b.box(-2.2,-.62,2.0,-.06,-.56,2.62,'sl_alu_dunkel')
    b.box(-3.9,-3.4,.15,-2.2,-2.9,1.1,'sl_karton')
    for x in(-1.2,-3.6): lampe('sl_licht_bekl',(x,-1.5,2.55),1.3,2.,LAMPE_A)
    lampe('sl_licht_bekl_vorn',(-4.1,-.25,2.36),1.4,.2,7.)
    for x0,x1,yy in((XA+.3,-3.6,-1.0),(-2.1,-.4,-1.7),(-1.0,-.2,-3.0)): b.tube([(x0,yy,1.5),(x1,yy,1.5)],.013,'sl_chrom'); [b.tube([(x,yy,.15),(x,yy,1.5)],.013,'sl_chrom') for x in(x0,x1)]
    stell(b,'sl_bekl_raum',0)
    k=[]
    for vv in range(3): # Kleidungsstuecke am Buegel, faltig
        b=MB(); n=22; v=[]
        for ii in range(9):
            q=ii/8; w=.05+.17*min(1,q*4)*(1+.15*q)
            for j in range(n): a=math.tau*j/n; v.append((w*math.copysign(abs(math.cos(a))**.8,math.cos(a)),(.028+.012*q)*math.sin(a)+.014*q*math.sin(j*1.9+vv),-.02-q*(.62+.2*vv)))
        b.add(v,[(p*n+j,p*n+(j+1)%n,(p+1)*n+(j+1)%n,(p+1)*n+j) for p in range(8) for j in range(n)],'sl_stoff',True); b.tube([(0,0,-.03),(0,0,.03),(.02,0,.045)],.003,'sl_chrom',5); k.append(b.mesh(f'sl_kleid{vv}',0))
    for x0,x1,yy in((XA+.3,-3.6,-1.0),(-2.1,-.4,-1.7),(-1.0,-.2,-3.0)):
        x=x0+.05
        while x<x1: ding('sl_kleid',R.choice(k),(x,yy,1.47),(0,0,math.pi/2+R.uniform(-.25,.25)),1,H(R.choice(BUNT))); x+=R.uniform(.045,.10)
    for x in(-.55,-3.75,-4.45): ding('sl_kleid',R.choice(k),(x,-.38,1.62),(0,0,R.uniform(-.3,.3)),1.15,H(R.choice(BUNT)))
    # Aufkleber, Papier
    b=MB()
    def rund(x,z,r,mat): b.add([(x+r*math.cos(math.tau*i/40),.004,z+r*math.sin(math.tau*i/40)) for i in range(40)],[tuple(range(40))[::-1]],mat)
    rund(-3.78,1.20,.135,'sl_rund_gruen'); rund(-4.18,.96,.15,'sl_rund_weiss')
    b.cbox(-3.88,.004,1.94,.21,.002,.27,'sl_papier',ry=.03); b.cbox(-4.21,.004,1.95,.21,.002,.27,'sl_papier',ry=-.025); b.cbox(-1.42,.004,1.60,.19,.002,.25,'sl_papier',ry=.05); b.cbox(-1.44,.0035,1.36,.18,.002,.22,'sl_rosa',ry=-.04)
    for x,z in((-3.88,1.94),(-4.21,1.95),(-1.42,1.6)):
        for q in range(7): w=R.uniform(.08,.15); b.box(x-w/2,.0052,z+.09-q*.028,x+w/2,.0058,z+.098-q*.028,'sl_tinte')
    stell(b,'sl_bekl_papier',0); wort('%','sl_rund_text',bpy.data.materials['sl_papier'],.12,(-3.78,.004,1.2),.003,'popx',.0002)
    for c,x,z,r in zip('SALE',(-1.29,-1.52,-1.86,-2.10),(1.97,1.79,1.99,1.80),(.06,-.05,.04,-.07)): wort(c,'sl_sale',bpy.data.materials['sl_papier'],.225,(x,.002,z),.003,'popx',.0002,roll=r); wort(c,'sl_sale',bpy.data.materials['sl_rosa'],.18,(x,.005,z),.003,'popx',.0002,roll=r)
    # Schriftzug (eigener Entwurf): Scheibe mit Welle, daneben schmale Buchstaben
    zm=2.86; wort(NAME_A,'sl_name_a',bpy.data.materials['sl_navy'],.21,(-2.72,.10,zm),.045,'pop',.004,sperr=.10)
    b=MB(); b.M=Matrix.Translation((-1.98,.103,zm))@Matrix.Rotation(-math.pi/2,4,'X'); b.lathe([(.165,0),(.165,.03),(.155,.04),(.0001,.04)],'sl_senf',48); b.M=Matrix.Identity(4)
    for q in(-.045,.03): b.tube([(-1.98-.11+.22*t,.147,zm+q+.018*math.sin(t*math.tau*1.5)) for t in(i/24 for i in range(25))],.011,'sl_paneel',8)
    stell(b,'sl_name_a_scheibe',0)
def tuer():
    b=MB(); u,o=.16,2.0; xm=(XT0+XT1)/2; hb=(XT0-XT1)/2; W='sl_holz'; fh=.36; y0=-.13
    # Putzstreifen links, Bogenlaibung, Wand darueber
    b.box(XT0,-.35,-.1,XA,.0,2.42,'sl_putz_rau'); b.box(XT1-.05,-.35,-.1,XT0,.02,u-.02,'sl_marmor')
    n=28; bog=[(xm+hb*math.cos(math.pi*i/n),o+fh*math.sin(math.pi*i/n)) for i in range(n+1)]
    for i in range(n): (xa,za),(xb,zb)=bog[i],bog[i+1]; b.add([(xa,0,za),(xb,0,zb),(xb,0,2.42),(xa,0,2.42),(xa,-.3,za),(xb,-.3,zb)],[(0,3,2,1),(0,1,5,4)],'sl_putz_rau')
    b.box(XT1-.05,-.35,u,XT1,0,2.42,'sl_putz_rau'); b.quad((XT0,-.30,u),(XT1,-.30,u),(XT1,-.30,2.42),(XT0,-.30,2.42),'sl_dunkel')
    # Oberlicht: Rahmenbogen, Mittelsprosse, Strahlen
    def ring(r0,r1,ya,yb):
        for i in range(n):
            q=[math.pi*i/n,math.pi*(i+1)/n]; p=lambda r,a,y:(xm+(hb-r)*math.cos(a),y,o+(fh-r)*math.sin(a)); v=[p(r,a,y) for y in(ya,yb) for r,a in((r0,q[0]),(r0,q[1]),(r1,q[1]),(r1,q[0]))]; b.add(v,[(0,1,2,3),(7,6,5,4),(3,2,6,7),(0,4,5,1)],W)
    ring(.0,.055,y0-.05,y0+.04); ring(.055,.075,y0-.05,y0+.02)
    b.box(XT1,y0-.05,o-.055,XT0,y0+.045,o+.03,W); b.box(XT1,y0-.05,o+.03,XT0,y0+.02,o+.05,W); b.box(xm-.03,y0-.05,o,xm+.03,y0+.035,o+fh-.04,W)
    for s in(-1,1): # je Haelfte ein Faecher duenner Staebe
        for i in range(11): a=math.radians(8+i*7.4); e=(xm+s*(.03+(hb-.09)*math.cos(a)),y0-.015,o+.03+(fh-.10)*math.sin(a)); b.tube([(xm+s*.05,y0-.015,o+.05),e],.0065,W,5)
        b.tube([(xm+s*(.04+.15*math.cos(a)),y0-.012,o+.05+.13*math.sin(a)) for a in(math.radians(5+i*8.5) for i in range(10))],.007,W,5)
    b.quad((XT0,y0-.04,o),(XT1,y0-.04,o),(XT1,y0-.04,2.4),(XT0,y0-.04,2.4),'sl_rauchglas')
    # Fluegel: Rahmenholz, gefaeltete Fuellung aus Brettern mit Nuten, kleine Schraubkoepfe an den Nutenden
    for s in(1,-1):
        xi=xm+s*.004; xa=xm+s*hb; x0,x1=min(xi,xa),max(xi,xa); d=y0+(.006 if s>0 else 0); f0,f1=x0+.062,x1-.062
        b.box(x0,d-.045,u,f0,d,o-.055,W); b.box(f1,d-.045,u,x1,d,o-.055,W)
        for za,zb in((u,u+.16),(.83,.97),(1.86,o-.055)): b.box(f0,d-.045,za,f1,d,zb,W)
        for za,zb in((.97,1.86),(u+.16,.83)):
            for qa,qb,qc,qd in((f0,f0+.014,za,zb),(f1-.014,f1,za,zb),(f0,f1,za,za+.014),(f0,f1,zb-.014,zb)): b.box(qa,d-.04,qc,qb,d+.007,qd,W)
            k=3; w=(f1-f0-.028)/k; 
            for i in range(k): xx=f0+.014+i*w; b.box(xx+.002,d-.045,za+.014,xx+w-.002,d-.012-.002*(i%2),zb-.014,W)
            b.box(f0,d-.05,za,f1,d-.032,zb,'sl_dunkel')
            if za>.9:
                for i in range(1,k):
                    xx=f0+.014+i*w
                    for zz in(za+.11+.05*(i%2),zb-.10-.05*(i%2)): b.M=Matrix.Translation((xx,d-.014,zz))@Matrix.Rotation(-math.pi/2,4,'X'); b.lathe([(.0085,0),(.0085,.006),(.004,.009)],'sl_eisen',8); b.M=Matrix.Identity(4)
        # Langbaender aussen
        for z in(1.90,.90):
            z+=R.uniform(-.008,.008); a=xa-s*.005; e=xa-s*.21; m=Matrix.Translation(((a+e)/2,d+.004,z))@Matrix.Rotation(R.uniform(-.025,.025),4,'Y'); b.M=m; b.box(-.105,-.003,-.017,.105,.004,.017,'sl_eisen'); [b.cbox(q,.006,0,.012,.006,.012,'sl_eisen') for q in(-.075,-.02,.045)]; b.M=Matrix.Identity(4); b.tube([(xa,d+.008,z-.035),(xa,d+.008,z+.035)],.011,'sl_eisen',8)
    b.box(xm-.022,y0,u,xm+.018,y0+.016,o-.06,W) # Schlagleiste
    # Riegel mit Ueberwurf und Vorhaengeschloss, schief
    b.M=Matrix.Translation((xm-.115,y0+.022,.86))@Matrix.Rotation(-.05,4,'Y'); b.box(-.20,-.004,-.024,.20,.006,.024,'sl_eisen'); b.tube([(-.19,.014,0),(.19,.014,0)],.010,'sl_eisen',8); [b.cbox(q,.014,0,.025,.018,.045,'sl_eisen') for q in(-.15,-.03,.10,.17)]; b.tube([(-.03+.022*math.cos(a),.022,-.045+.03*math.sin(a)) for a in(math.pi*i/8 for i in range(9))],.0045,'sl_chrom',6); b.cbox(-.03,.022,-.075,.055,.022,.05,'sl_bronze'); b.M=Matrix.Identity(4)
    b.tube([(xm+.06,y0+.01,1.02),(xm+.06,y0+.04,1.03),(xm+.06,y0+.04,1.13),(xm+.06,y0+.01,1.14)],.007,'sl_eisen',8)
    haenge(b,(XT0-.02,y0+.02,.80),(xm-.1,y0+.03,.80),.02,.004,'sl_kabel')
    stell(b,'sl_tuer',.003)
def schuhfenster():
    z0,z1=.24,2.38; tief=-.62; b=MB()
    b.box(XF1-.13,-.4,-.1,XF0+.02,.0,z0-.06,'sl_putz_rau'); b.box(XF1-.13,-.12,z0-.06,XF0+.05,.10,z0,'sl_marmor')
    b.box(XF0-.03,-.05,z0,XF0+.0,.02,z1,'sl_alu'); b.box(XF1-.13,-.35,z0,XF1,.035,z1,'sl_stein_dunkel'); b.box(XF1,-.04,z0,XF1+.03,.012,z1,'sl_bronze'); b.box(XF1,-.04,z0,XF0,.012,z0+.025,'sl_alu'); b.box(-7.352,-.01,z0,-7.346,.004,z1,'sl_alu_dunkel')
    # Rueckwand gruen mit Brettfugen, Seiten, Boden, Decke
    n=9
    for i in range(n): x0=XF1+(XF0-XF1)*i/n; b.box(x0+.002,tief-.03,z0,x0+(XF0-XF1)/n-.002,tief+.002*(i%2),z1,'sl_gruenwand')
    b.box(XF1,tief-.05,z0,XF0,tief-.03,z1,'sl_dunkel'); b.box(XF1,tief,z0,XF1+.012,0,z1,'sl_gruenwand'); b.box(XF1,tief,z0-.02,XF0,0,z0+.004,'sl_stoffweiss'); b.quad((XF1,tief,z1),(XF0,tief,z1),(XF0,0,z1),(XF1,0,z1),'sl_innenwand'); b.box(XF0,tief-.03,z0,XF0+.02,-.0,z1,'sl_gruenwand'); lampe('sl_licht_schuh',(-7.4,-.22,z1-.03),1.9,.25,LAMPE_B)
    BR=[(.60,-6.42,-8.47,.33),(1.00,-7.42,-8.47,.30),(1.02,-6.42,-7.05,.27),(1.50,-6.50,-8.47,.30),(1.92,-6.72,-8.47,.27)]
    for z,xa,xe,t in BR:
        b.box(xe,tief+.01,z,xa,tief+.01+t,z+.008,'sl_glasbrett'); b.box(xe,tief+.008+t,z-.001,xa,tief+.012+t,z+.009,'sl_chrom')
        for x in(xa-.12,(xa+xe)/2,xe+.12): b.box(x-.006,tief,z-.03,x+.006,tief+t*.85,z-.001,'sl_chrom')
    b.cbox(-6.62,-.20,.36,.24,.24,.22,'sl_karton',rz=.15); b.cbox(-6.95,-.13,.275,.4,.2,.06,'sl_papier',rz=-.04); b.cbox(-7.9,-.2,.29,.34,.2,.10,'sl_papier',rz=.1)
    stell(b,'sl_schuh_fenster',.002); g=MB(); g.quad((XF0-.03,0,z0+.02),(XF1+.03,0,z0+.02),(XF1+.03,0,z1),(XF0-.03,0,z1),'sl_glas'); stell(g,'sl_schuh_glas',0)
    # Ware
    S=[schuhnetz('sl_schuh_turn',schnur=True),schuhnetz('sl_schuh_turn_hoch',hoch=.10,kragen=.035,schnur=True,obermat='sl_stoff'),schuhnetz('sl_schuh_ballerina',L=.25,B=.083,auf=(.07,.70),hoch=.045,spitz=.032,sohle=.009,obermat='sl_lack',lasche=True),schuhnetz('sl_schuh_slipper',L=.28,B=.092,auf=(.05,.44),hoch=.066,spitz=.04,sohle=.018,lasche=True),schuhnetz('sl_schuh_pumps',L=.24,B=.08,auf=(.07,.68),hoch=.048,spitz=.03,sohle=.008,absatz=.055,obermat='sl_lack',spitzig=.8)]
    P=latschen('sl_schuh_pantolette'); T=taschen()
    def reihe(z,xa,xe,y,art,dreh=.55,dicht=(.108,.135),farben=BUNT,paar=.6):
        x=xa-.07
        while x>xe+.06:
            a=R.choice(art); c=H(R.choice(farben)); w=dreh+R.uniform(-.16,.16)
            for q in range(2 if R.random()<paar else 1):
                if x>xe+.06: ding('sl_schuh',a,(x,y+R.uniform(-.025,.025),z+.009),(0,0,w+R.uniform(-.07,.07)),(-1 if q else 1,1,1) if a.name!='x' else 1,c); x-=R.uniform(*dicht)
            if R.random()<.12: x-=.08
    y=tief+.18; T1,T2,BA,SL,PU=S
    reihe(1.92,-6.75,-8.1,y,[BA,PU,SL],.7,farben=['#3a1d18','#17181c','#5a1f28','#7a3d22','#8d7a62'])
    reihe(1.50,-6.52,-8.45,y,[BA,SL,T1,PU],.65,farben=BUNT)
    reihe(1.02,-6.44,-7.05,y,[T1,T2],.6,farben=['#ece9e2','#7f95a8','#17181c'])
    reihe(1.00,-7.62,-8.45,y+.02,[T1,T2],.5,farben=['#17181c','#7a3d22','#ece9e2','#c9c08a','#5d7388'])
    reihe(.60,-6.44,-8.45,y+.03,[T1,T1,T2,SL],.6,farben=['#6f8fae','#ece9e2','#17181c','#7a3d22','#26324e','#aeb8b2','#c86a1f','#cf3f86'])
    reihe(z0-.004,-6.80,-8.45,-.44,[BA,P],.35); reihe(z0-.004,-7.2,-7.75,-.17,[BA],.35,farben=['#b32338','#cf6a86','#d9b43a']); reihe(.297,-6.8,-7.2,-.13,[P,BA],.35,farben=['#d9b43a','#d9b43a','#b32338'])
    def tasche(k,x,yy,z,c,rz=0,gr=1.,ry=0): ding('sl_tasche',T[k],(x,yy,z),(0,ry,rz),gr,H(c))
    # links am Fenster uebereinander haengende Taschen
    b=MB(); b.tube([(XF0-.17,-.17,z0),(XF0-.17,-.17,z1)],.008,'sl_chrom',8)
    for z in(2.12,1.72,1.30): b.tube([(XF0-.17,-.17,z+.06),(XF0-.17,-.08,z+.06),(XF0-.17,-.07,z+.09)],.004,'sl_chrom',6)
    stell(b,'sl_haken',0)
    tasche('ruck',XF0-.18,-.13,1.72,'#17203a',.15,.92); tasche('henkel',XF0-.19,-.12,1.32,'#6b1f22',-.12,.98,.04); tasche('beutel',XF0-.18,-.12,.86,'#bfc6c6',.1,.9,-.03)
    tasche('beutel',-8.20,-.16,1.80,'#d8b9a0',-.25,.85); tasche('beutel',-8.38,-.24,1.79,'#b98b94',.3,.8)
    tasche('ruck',-7.32,-.30,1.03,'#17181c',.1,1.0); tasche('henkel',-7.93,-.24,1.16,'#9a9c94',.05,.95); tasche('henkel',-8.33,-.17,.84,'#a85f62',-.2,.85); tasche('klappe',-7.85,-.20,.66,'#17181c',.1,.95); tasche('klappe',-8.22,-.17,.42,'#17181c',-.1); tasche('henkel',-6.93,-.44,1.54,'#3a1418',.1,.9); tasche('klappe',-6.72,-.36,1.96,'#8d8a80',.1,1.1)
    # Aufkleber und Zettel (allgemeine Hinweise)
    b=MB(); n=48; ox,oz=-7.37,2.145; b.add([(ox+.36*math.cos(math.tau*i/n),.004,oz+.145*math.sin(math.tau*i/n)) for i in range(n)],[tuple(range(n))[::-1]],'sl_navy'); b.add([(ox+.348*math.cos(math.tau*i/n),.0055,oz+.135*math.sin(math.tau*i/n)) for i in range(n)],[tuple(range(n))[::-1]],'sl_papier')
    b.cbox(-7.585,.005,1.845,.33,.002,.27,'sl_papier',ry=.035)
    # kleine Laterne auf dem Aufkleber
    for p in([(-.026,-.09),(.026,-.09),(.034,-.075),(-.034,-.075)],[(-.022,-.07),(.022,-.07),(.032,.0),(-.032,.0)],[(-.036,.004),(.036,.004),(.012,.05),(-.012,.05)],[(-.004,.05),(.004,.05),(.004,.075),(-.004,.075)]): b.add([(ox+.235-x,.0065,oz+z) for x,z in p],[(0,1,2,3)],'sl_tinte')
    b.add([(ox+.235-x,.0072,oz+z) for x,z in((-.012,-.06),(.012,-.06),(.017,-.012),(-.017,-.012))],[(0,1,2,3)],'sl_senf'); stell(b,'sl_schuh_papier',0)
    ti=bpy.data.materials['sl_tinte']; wort('30%','sl_rabatt',ti,.095,(ox+.05,.0055,oz),.002,'pop',.0002,breit=.9); wort('خصم','sl_rabatt_ar',ti,.12,(ox-.20,.0055,oz-.01),.002,'changa',.0002)
    wort('يوجد','sl_zettel1',ti,.062,(-7.585,.0062,1.895),.002,'changa',.0002,roll=.035); wort('شنط مدارس','sl_zettel2',ti,.066,(-7.585,.0062,1.795),.002,'changa',.0002,roll=.035)
    for x,z,r in((-6.85,1.75,.3),(-7.75,1.72,-.2),(-8.2,1.33,.25),(-7.1,1.27,.2),(-6.95,.45,-.1),(-7.5,.42,.15)): wort('لمون','sl_wandschrift',bpy.data.materials['sl_dunkel'],.085,(x,tief+.004,z),.003,'changa',.0003,roll=r) # Aufdruck der Rueckwand
def schuhschild():
    """Kastenschild, eigener Entwurf"""
    x0,x1=-5.17,-8.42; z0,z1=2.38,3.53; y=.115; M=Matrix.Translation(((x0+x1)/2,0,(z0+z1)/2))@Matrix.Rotation(.006,4,'Y')@Matrix.Translation((-(x0+x1)/2,0,-(z0+z1)/2)); b=MB(); b.box(x1,-.36,z0,x0,y,z1,'sl_schild')
    for za,zb in((z0,z0+.018),(z1-.018,z1)): b.box(x1-.002,y-.02,za,x0+.002,y+.006,zb,'sl_schild')
    for xa,xb in((x1-.002,x1+.018),(x0-.018,x0+.002)): b.box(xa,y-.02,z0,xb,y+.006,z1,'sl_schild')
    b.box(-6.795,y,z0+.02,-6.79,y+.0015,z1-.02,'sl_fuge'); b.box(-6.98,y,2.605,-5.50,y+.012,2.632,'sl_creme'); stell(b,'sl_schild_kasten',.003,M); g=lambda n:bpy.data.materials[n]
    wort(NAME_B,'sl_name_b',g('sl_gelb'),.42,(-6.60,y,3.10),.075,'rakkas',.007,sperr=.035); wort(ZEILE_B,'sl_zeile_b',g('sl_creme'),.085,(-6.05,y,2.74),.015,'pop',.0015,sperr=.09); wort(NAME_B_AR,'sl_name_b_ar',g('sl_creme'),.36,(-7.75,y,2.69),.03,'changa',.003)
def pfeiler():
    b=MB(); s='sl_stein_dunkel'; q=XF1-.13; b.box(XP,-.5,-.1,q,-.02,3.3,s); b.box(q-.01,-.7,2.38,XA,-.37,3.3,'sl_putz_rau')
    # Platten mit unruhigen Fugen
    xs=[q,-9.35,XP]; 
    for i in range(2):
        z=-.05
        while z<3.25: hh=R.uniform(.75,1.0); b.box(xs[i+1]+.006,-.05,z+.004,xs[i]-.006,.0+R.uniform(-.006,.012),min(z+hh,3.3)-.004,s); z+=hh
    b.box(XP,-.08,-.1,q,.05,.22,'sl_putz_rau')
    # Leitungen am Pfeiler
    b.tube([(-8.86,.02,.3),(-8.87,.025,1.4),(-8.85,.022,2.3),(-8.9,.03,3.2)],.013,'sl_kabel_hell',8); b.box(-8.95,.0,1.32,-8.80,.05,1.50,'sl_alu_dunkel'); haenge(b,(-8.75,.05,3.45),(-9.05,.03,2.6),.10,.007,'sl_kabel_hell',wirr=.01); haenge(b,(-8.9,.04,2.9),(-9.8,.03,3.2),.18); stell(b,'sl_pfeiler',.006)
def zwischengeschoss():
    zu,zo=3.2,4.85; b=MB(); s='sl_stein_dunkel'
    # Dach der Ladenblenden, dunkle Raeume, Pfeiler
    b.box(XA,-.9,3.12,0,-.25,3.26,'sl_beton'); b.box(XP,-.9,3.12,XA,-.3,3.26,'sl_beton'); b.box(XP,-1.0,zu,0,-.92,zo,'sl_dunkel')
    b.box(-5.58,-.6,zu,-5.20,-.08,zo,'sl_beton_hell'); b.box(-2.02,-.6,zu,-1.55,-.08,zo,'sl_beton_hell')
    b.box(-1.55,-.8,zu,0,-.28,zo,'sl_putz_rau'); b.box(-.06,-4.2,3.27,0,-.28,zo,'sl_putz_rau')
    xs=[-6.62,-7.36,-8.13,-8.92,-9.62,XP]
    for i in range(5):
        for za,zb in((zu,3.86+.05*(i%2)),(3.87+.05*(i%2),zo)): b.box(xs[i+1]+.008,-.7,za,xs[i]-.008,-.10+R.uniform(-.008,.008),zb-.006,s)
    b.box(XP,-.7,zu,-6.64,-.13,zo,'sl_dunkel')
    # Fenster hinter Gittern: Rahmen, schmutziges Glas, helle Lamellenreste
    for a,e in((-2.02,-5.20),(-5.58,-6.62)):
        n=max(1,round((a-e)/.8)); w=(a-e)/n
        for i in range(n+1): x=a-i*w; b.box(x-.025,-.66,zu,x+.025,-.60,zo,'sl_bronze')
        for z in(zu+.12,3.95,zo-.05): b.box(e,-.66,z-.025,a,-.60,z+.025,'sl_bronze')
        b.quad((a,-.63,zu),(e,-.63,zu),(e,-.63,zo),(a,-.63,zo),'sl_rauchglas'); x=a-.035
        while x>e+.02: b.box(x-.009,-.36+R.uniform(-.004,.004),zu,x+.009,-.345,zo,'sl_bronze'); x-=.074
        for z in(3.42,4.12,4.74): b.box(e,-.366,z-.016,a,-.340,z+.016,'sl_bronze')
    for xa,xb,za,zb in((-2.75,-3.25,4.45,4.7),(-2.65,-3.3,4.05,4.2),(-3.05,-3.3,3.3,3.5)):
        z=za
        while z<zb: b.cbox((xa+xb)/2,-.55,z,xa-xb,.05,.008,'sl_stoffweiss',rx=.6); z+=.045
    stell(b,'sl_zwischen',.004)
    # Klimakasten auf Konsolplatte
    b=MB(); xa,xe=-7.88,-8.63; za,zb=3.565,4.055; m='sl_klima'; v=.55; b.box(xe,-.25,za,xa,v-.012,zb,m); ga,ge=-8.07,-8.50
    for q in((xe,ge,za,zb),(ga,xa,za,zb),(ge,ga,za,za+.055),(ge,ga,zb-.045,zb)): b.box(q[0],v-.012,q[2],q[1],v,q[3],m)
    for q in((ge-.012,ge+.006,za+.045,zb-.035),(ga-.006,ga+.012,za+.045,zb-.035),(ge,ga,za+.045,za+.06),(ge,ga,zb-.05,zb-.035)): b.box(q[0],v-.01,q[2],q[1],v+.012,q[3],'sl_alu')
    b.box(ge,v-.03,za,ga,v-.02,zb,'sl_dunkel'); z=za+.07
    while z<zb-.055: b.cbox((ga+ge)/2,v-.006,z,ga-ge,.016,.004,'sl_klima_gitter',rx=.7); z+=.0165
    for i in range(1,5): z=za+.05+i*.078; b.box(ge,v+.002,z-.002,ga,v+.006,z+.002,'sl_alu')
    for i in range(7): b.box(xe-.002,-.05+i*.07,za+.10,xe+.001,-.01+i*.07,za+.115,'sl_dunkel')
    stell(b,'sl_klima',.007,Matrix.Translation((xa,0,za))@Matrix.Rotation(-.015,4,'Y')@Matrix.Translation((-xa,0,-za)))
    b=MB(); b.box(-8.76,-.12,3.505,-7.74,.62,3.555,'sl_beton_hell'); 
    for x in(-7.95,-8.55): b.tube([(x,-.05,3.3),(x,.5,3.48)],.016,'sl_eisen',6)
    # Reste einer alten Halterung, Schlauchrolle, Kabel
    for p in(((-6.95,-.07,4.02),(-7.75,-.07,3.98)),((-6.95,-.06,4.02),(-7.0,.30,4.0)),((-7.05,-.06,3.78),(-7.7,-.06,3.76)),((-7.2,-.05,3.98),(-7.68,.12,3.62)),((-7.6,-.06,4.05),(-7.64,-.06,3.52))): b.tube(p,.014,'sl_bronze',6)
    b.box(-7.68,-.09,3.60,-7.02,-.05,3.76,'sl_bronze')
    for r,y in((.15,.10),(.135,.13),(.14,.16)): b.tube([(-7.74+r*.55*math.cos(a),y,3.74+r*math.sin(a)) for a in(math.tau*i/20 for i in range(21))],.014,'sl_kabel',6)
    b.cbox(-7.45,-.08,4.30,.07,.04,.07,'sl_kabel'); haenge(b,(-7.45,-.05,4.30),(-7.62,.06,3.56),-.03,.007,'sl_kabel_hell',wirr=.012); haenge(b,(-7.1,-.03,3.95),(-7.6,.1,3.56),.14,.005,'sl_kabel')
    haenge(b,(-5.35,.46,5.05),(-7.45,-.05,4.31),.28,.010,'sl_kabel_hell'); haenge(b,(-3.9,.47,5.1),(-4.35,.05,3.29),-.06,.004,'sl_kabel_hell',wirr=.03); haenge(b,(-4.2,-.3,3.75),(-5.2,.05,3.5),.05,.004,'sl_kabel_hell'); haenge(b,(-7.45,-.03,4.32),(XP,-.04,4.55),.12,.008,'sl_kabel'); haenge(b,(-2.0,-.02,3.95),(-2.6,.06,3.30),.12,.007,'sl_kabel_hell',wirr=.02); haenge(b,(-.6,-.2,4.8),(-1.5,.02,3.3),.15,.005,'sl_kabel')
    stell(b,'sl_halterung',.003)
    strahler('sl_strahler_b',(-6.98,.62,3.31),.30,-.62,((-7.03,.18,3.98),(-7.03,-.08,3.99))); strahler('sl_strahler_a',(-2.12,.42,3.45),-.15,-.5,((-2.05,.05,3.76),(-1.98,-.06,3.7)))
def oben():
    """Vorsprung ab 4,85 m mit Balkonkaesten, zwei Geschosse bis 11 m"""
    b=MB(); vor=.47; c='sl_beton_alt'; u='sl_untersicht'
    b.box(XP,-.6,4.86,0,vor-.004,5.12,c,'b'); b.quad((XP,-1,4.855),(0,-1,4.855),(0,vor,4.855),(XP,vor,4.855),u); b.box(XP,vor-.03,4.835,0,vor+.004,4.89,c); b.box(XP,-.6,5.125,0,vor-.02,5.95,c); b.box(-.25,-4.2,4.86,0,-.6,5.95,c)
    kas=[(0.0,-1.56),(-3.08,-4.33),(-6.15,-7.50),(-9.05,XP)]
    for g in range(2):
        z=5.0+g*3.05
        for i,(a,e) in enumerate(kas):
            v=1.15+R.uniform(-.01,.01); w=.085; b.box(e,vor-.1,z,a,v,z+.09,c,'b'); b.quad((e,vor-.1,z),(a,vor-.1,z),(a,v,z),(e,v,z),u); b.box(e,v-w,z+.09,a,v,z+.98,c)
            for x in(e,a-w): b.box(x,vor-.1,z+.09,x+w,v-w,z+.98,c)
            b.box(e-.012,v-w-.015,z+.98,a+.012,v+.018,z+1.03,'sl_beton_hell'); b.tube([(a-.15,v-.02,z+.02),(a-.16,v+.10,z+.0)],.018,'sl_kabel_hell',8)
        # Wand zwischen den Kaesten, dahinter zurueckgesetzte Fenster
        zz=z+.95 if g else 5.95; b.box(XP,-.6,z+2.72,0,vor-.02,z+3.05 if g<1 else 11.,c)
        if g: b.box(XP,-.6,7.95+.05,0,vor-.02,z+.95,c)
        for i in range(4):
            a,e=kas[i]; n=kas[i+1][0] if i<3 else None
            if n is not None: b.box(n,-.6,zz,e,vor-.02,z+2.72,c)
            b.box(e+.0,-.62,zz-.6,a,-.55,z+2.72,'sl_innenwand' if i==1 else 'sl_putz_rau'); xm=(a+e)/2; b.box(xm-.5,-.56,z+.1,xm+.5,-.53,z+2.4,'sl_dunkel')
            b.box(xm-.55,-.56,z+.1,xm-.48,-.49,z+2.45,'sl_bronze'); b.box(xm+.48,-.56,z+.1,xm+.55,-.49,z+2.45,'sl_bronze'); b.box(xm-.55,-.56,z+2.4,xm+.55,-.49,z+2.46,'sl_bronze')
    b.box(-.25,-4.2,5.95,0,-.6,11,c); b.tube([(-.35,.95,5.02),(-.42,.9,4.2),(-.45,.8,3.6)],.008,'sl_kabel_hell',6)
    haenge(b,(-1.2,vor+.01,5.35),(-6.1,vor+.01,5.22),.05,.006,'sl_kabel',wirr=.02); haenge(b,(0,vor+.02,5.42),(XP,vor+.01,5.3),.07,.005,'sl_kabel_hell',wirr=.03); stell(b,'sl_oben',.012)
def aussengeraet(b,x,y,z,w=.78,rohr=1.1):
    """Klimageraet auf Konsolen, Luefterseite zur Strasse, Leitung und Tropfschlauch"""
    m='sl_geraet'; b.box(x-w/2,y+.07,z,x+w/2,y+.34,z+.54,m); cx=x+w*.13; cz=z+.27; b.M=Matrix.Translation((cx,y+.341,cz))@Matrix.Rotation(-math.pi/2,4,'X'); b.lathe([(.225,0),(.225,.008),(.0001,.008)],'sl_dunkel',28); b.M=Matrix.Identity(4)
    for r_ in(.06,.10,.14,.18,.222): b.tube([(cx+r_*math.cos(a),y+.362,cz+r_*math.sin(a)) for a in(math.tau*i/24 for i in range(25))],.004,'sl_alu_dunkel',4)
    for i in range(6): a=math.pi*i/6; b.tube([(cx-.225*math.cos(a),y+.36,cz-.225*math.sin(a)),(cx+.225*math.cos(a),y+.36,cz+.225*math.sin(a))],.003,'sl_alu_dunkel',4)
    for q in(x-w*.33,x+w*.33): b.box(q-.018,y,z-.03,q+.018,y+.38,z,'sl_bronze'); b.tube([(q,y+.01,z-.26),(q,y+.33,z-.03)],.012,'sl_bronze',5)
    b.tube([(x-w/2,y+.2,z+.1),(x-w/2-.07,y+.12,z+.06),(x-w/2-.09,y+.03,z-.15),(x-w/2-.08,y+.03,z-rohr)],.017,'sl_kabel_hell',7)
def laden(b,x0,x1,z0,z1,y,mat,offen=0.):
    """Zweifluegeliger Holzladen mit Lamellen; offen=Drehwinkel des linken Fluegels"""
    w=(x1-x0)/2
    for k,(xa,s) in enumerate(((x1,-1),(x0,1))):
        b.M=Matrix.Translation((xa,y,0))@Matrix.Rotation((offen if k==0 else 0.)*-s,4,'Z'); f=lambda a,ya,za,c,yb,zb,m=mat: b.box(min(s*a,s*c),ya,za,max(s*a,s*c),yb,zb,m)
        f(0,0,z0,.055,.04,z1); f(w-.058,0,z0,w-.004,.04,z1)
        for z in(z0,(z0+z1)/2-.03,z1-.07): f(.055,0,z,w-.058,.04,z+.07)
        z=z0+.10
        while z<z1-.09:
            if abs(z-(z0+z1)/2)>.05 and R.random()>.025: b.cbox(s*w/2,.02,z,w-.115,.036,.007,mat,rx=.65)
            z+=.042
        b.M=Matrix.Identity(4)
def bewohnt():
    """Obergeschosse mit Leben: Laeden, Klimageraete, Markisen, Waesche, Schuesseln"""
    b=MB(); y=.452
    for x0,x1,z0,z1,m,o in((-2.78,-1.88,6.35,7.55,'sl_laden_braun',.5),(-5.68,-4.80,6.35,7.55,'sl_laden_gruen',0),(-8.72,-7.83,6.35,7.55,'sl_laden_braun',0),(-2.78,-1.88,9.4,10.6,'sl_laden_braun',0),(-5.68,-4.80,9.4,10.6,'sl_laden_gruen',.9),(-8.72,-7.83,9.4,10.6,'sl_laden_braun',.3)):
        b.box(x0,y,z0,x1,y+.012,z1,'sl_dunkel'); b.box(x0-.06,y,z0-.07,x1+.06,y+.09,z0,'sl_beton_alt'); [b.box(q-.03,y,z0,q+.03,y+.04,z1+.03,m) for q in(x0-.03,x1+.03)]; b.box(x0-.06,y,z1,x1+.06,y+.04,z1+.06,m); laden(b,x0,x1,z0,z1,y+.018,m,o)
    # geschlossene Laeden der Balkontueren
    for g in(0,1):
        for i,(a,e) in enumerate(((0.0,-1.56),(-3.08,-4.33),(-6.15,-7.50),(-9.05,XP))): xm=(a+e)/2; z=5.0+g*3.05; laden(b,xm-.47,xm+.47,z+.12,z+2.38,-.49,('sl_laden_braun','sl_laden_gruen')[(i+g)%3==1],(.0,.0,.55,.0)[(i+g)%4])
    aussengeraet(b,-2.35,y,5.52); aussengeraet(b,-8.25,y,5.50,.72); aussengeraet(b,-5.25,y,8.5); aussengeraet(b,-8.3,y,8.55,.84); aussengeraet(b,-.75,1.15,8.35,.74,.6); aussengeraet(b,-6.8,1.15,5.33,.74,.5)
    # Markisen: durchhaengende Stoffbahnen am Rohrgestell
    for xa,xe,z in((-2.98,-4.43,7.62),(-6.05,-7.6,10.72),(.02,-1.6,10.7)):
        n=11; w=(xa-xe)/n; f=lambda q,x:(x,y+1.0*q,z-.52*q-.05*math.sin(math.pi*q)+.012*math.sin(x*9+q*3))
        for i in range(n):
            m='sl_markise' if i%2 else 'sl_markise_hell'; x0=xa-i*w; x1=x0-w; v=[f(q/6,x) for q in range(7) for x in(x0,x1)]; b.add(v,[(2*q,2*q+1,2*q+3,2*q+2) for q in range(6)],m); e0,e1=f(1,x0),f(1,x1); hh=.16+R.uniform(-.02,.03); mi=((x0+x1)/2,e0[1]+.012,e0[2]-hh-.03); b.add([e0,e1,(x1,e1[1]+.008,e1[2]-hh+.02),mi,(x0,e0[1]+.008,e0[2]-hh+.02)],[(0,4,3,2,1)],m)
        b.tube([(xa,y+1.0,z-.54),(xe,y+1.0,z-.54)],.014,'sl_bronze',6); [b.tube([(q,y,z-.75),(q,y+1.0,z-.54)],.011,'sl_bronze',6) for q in(xa,xe)]
    stell(b,'sl_bewohnt',.002)
    # Waesche vor den Kaesten
    b=MB()
    for a,e,z in((-.05,-1.5,6.02),(-6.2,-7.45,9.08),(-3.1,-4.3,9.06)):
        for yy in(1.30,1.42): haenge(b,(a,yy,z+.03),(e,yy,z+.03),.02,.003,'sl_kabel_hell')
        for q in(a-.02,e+.02): b.tube([(q,1.1,z-.03),(q,1.46,z+.05)],.010,'sl_bronze',5)
        x=a-.08
        while x>e+.25:
            w=R.uniform(.24,.42); l=R.uniform(.38,.72); m=R.choice(('sl_stoffweiss','sl_stoffweiss','sl_navy','sl_rosa','sl_senf','sl_kabel_hell','sl_markise_hell')); yy=R.choice((1.30,1.42)); ph=R.random()*6; v=[(x-w*i/10*(1-.04*j),yy+.018*math.sin(i*1.5+ph)*(.3+j/5)+.004,z+.02-l*j/6-.012*math.sin(i*.9+ph)) for j in range(7) for i in range(11)]
            b.add(v,[(j*11+i,(j+1)*11+i,(j+1)*11+i+1,j*11+i+1) for j in range(6) for i in range(10)],m,True); x-=w+R.uniform(.03,.10)
    stell(b,'sl_waesche',0)
def bauen():
    R.seed(16); materialien(); bekleidung(); tuer(); schuhfenster(); schuhschild(); pfeiler(); zwischengeschoss(); oben(); bewohnt()
    if os.path.exists(HG+'/echt/schilder_schuhladen.py') and not os.environ.get('SL_ERSATZ'): # rein lokale Schilder fuer die private Vorschau
        sys.path.insert(1,HG+'/echt'); import schilder_schuhladen; schilder_schuhladen.ersetzen(sys.modules[__name__])
# Kameras passend zu den Referenzfotos (Seitenverhaeltnis 1290:1200, Sensor 36 mm)
def blick(gier,neig,roll,brenn=30.54,von=(-9.12,4.05,2.56)):
    g,n=math.radians(gier),math.radians(neig); return dict(von=von,nach=tuple(a+b for a,b in zip(von,(math.sin(g)*math.cos(n),-math.cos(g)*math.cos(n),math.sin(n)))),brenn=brenn,roll=math.radians(roll))
FRONT=blick(34.04,-.18,6.84); LINKS=blick(61.7,-1.37,4.69)
if __name__=='__main__':
    a=sys.argv[1:]; q=a[0] if a else 'front'; b_,h_,p_=(int(x) for x in(a[1:4] if len(a)>3 else(640,596,32))); ziel=a[4] if len(a)>4 else f'{HG}/out/sl_{q}.png'
    leer(); bauen()
    # nur fuer den Test: Gehweg, Fahrbahn, Haeuser gegenueber als Spiegelbild
    pbr('sl_test_boden','concrete_floor_worn_001',3.,res='1k'); pbr('sl_test_strasse','worn_asphalt',4.,res='1k'); t=MB(); t.box(-40,0,-.3,1.5,2.4,0,'sl_test_boden'); t.box(-40,-40,-.4,60,40,-.14,'sl_test_strasse')
    for i in range(9): t.box(-40+i*10,17,0,-30.3+i*10,27,20+3*(i%3),'sl_putz_rau'); [t.box(-39+i*10+j*2.4,16.95,1+k*3.1,-37.6+i*10+j*2.4,17,3+k*3.1,'sl_dunkel') for j in range(4) for k in range(6)]
    t.box(8,-10,0,30,0,22,'sl_beton'); stell(t,'sl_test',0); licht(staerke=5.,himmel=2.6)
    print('Polygone',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'Netze einzeln',sum(len(m.polygons) for m in bpy.data.meshes),'Objekte',len(bpy.data.objects))
    if q=='nahtuer': kamera((-6.4,2.6,1.5),(-6.3,0,1.35),30)
    elif q=='nahfenster': kamera((-7.4,2.0,1.45),(-7.4,0,1.25),28)
    elif q=='schuhe': kamera((-7.7,.75,1.62),(-7.95,-.45,1.12),30)
    elif q=='schrift': kamera((-7.6,3.2,2.45),(-7.6,0,2.45),42)
    elif q=='ganz': kamera((-6.8,12,2.0),(-5.2,0,5.4),25)
    else: kamera(**(FRONT if q=='front' else LINKS))
    bild(ziel,b_,h_,p_,2,belichtung=float(os.environ.get('EV','0')))
