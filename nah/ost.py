"""Ostseite gegenueber dem Nahstueck, nach den Fotos 1,2,3,8,9 ausgemessen: Schulmauer mit Betontafeln, Gehweg aus Feldplatten, junge
Strassenbaeume, Reklametafeln auf Masten, Laterne, Muellcontainer, Moschee mit Minarett, Palmen. Die Reklame ist frei erfunden."""
from basis import *
import random,numpy as np
from mathutils import noise
R=random.Random(23); YB=11.13; YM=12.96; HM=2.42; RT=-.14; X0,X1=-26.4,39. # Bordkante, Mauerflucht, Mauerhoehe, Fahrbahn, Ausdehnung
TAFELN=[(-14.43,-9.28,3,4.95),(-8.84,.04,5,5.0),(.74,2.40,1,4.9),(7.97,21.39,8,5.15),(21.79,26.07,2,5.0),(26.56,30.48,2,4.9)]
BAEUME=[(-13.9,12.2,1.75),(-11.7,12.3,1.0),(-1.2,12.0,1.12),(5.45,12.4,.86),(8.6,12.1,.95),(17.6,12.2,.8),(29.6,12.35,.72)]
SCHILDER=[(-23.4,'a'),(-9.95,'b'),(5.6,'c'),(13.2,'d'),(35.4,'e')]
PALMEN=[(24.5,23,9.2),(28.6,21,8.6),(32.2,17.6,10.4),(34.6,16.4,7.6),(37.6,18.2,8.8),(41.5,17.2,9.6),(-6,33,9),(1.5,36,8.2),(12,35,9.5)]
fr=lambda x,y,z,s=1.,o=4:noise.fractal(Vector((x*s,y*s,z*s)),1.,2.,o)
def mats():
    pbr('os_mauer','concrete_wall_008',3.7,ton='#c9c1b0',hell=1.35,schmutz=.62,streifen=.13,rauh=.05,nor=.6,fuss=.6); pbr('os_kappe','concrete_wall_008',1.7,ton='#b3ac9d',hell=1.1,schmutz=.8,res='2k')
    pbr('os_tafel','concrete_wall_008',2.9,ton='#bdb5a3',hell=1.3,schmutz=.8,streifen=.22,rauh=.05,nor=.8); farbe('os_stahl','#4b4038',.7,.3,schmutz=.7); pbr('os_rost','rust_coarse_01',1.2,hell=.8,schmutz=.5,res='2k')
    farbe('os_mast','#d9d8d2',.42,.1,schmutz=.75); farbe('os_kasten','#8c8f8f',.45,.5,schmutz=.7); farbe('os_schwarz','#23211f',.55,.2,schmutz=.5); farbe('os_sack','#141416',.3,schmutz=.3); farbe('os_lampe','#dcd3b4',.2,schmutz=.3)
    pbr('os_grau','plastered_wall_04',2.6,ton='#62625e',hell=1.1,schmutz=.5,streifen=.5,res='2k'); pbr('os_hell','plastered_wall_04',2.6,ton='#c9c6bc',hell=1.15,schmutz=.5,streifen=.4,res='2k'); farbe('os_gitter','#1d1c1d',.4,.5,schmutz=.45); farbe('os_ocker','#7d6a3c',.5,.4,schmutz=.5); farbe('os_rot','#6b2622',.6,schmutz=.5)
    pbr('os_putz','grey_plaster_03',3.4,ton='#a99c86',hell=1.25,schmutz=.7,streifen=.75,nor=1.4); pbr('os_rinde','bark_brown_02',.7,ton='#8a7761',hell=.8,res='2k',schmutz=.2); pbr('os_palmst','palm_tree_bark',.9,hell=1.1,satt=.7,res='2k',schmutz=.3); pbr('os_bord','concrete_wall_008',1.4,ton='#7d7466',hell=.85,schmutz=.95,res='2k')
    s=N('os_platte'); a=s.n('ShaderNodeAttribute',attribute_name='ton').outputs['Color']; f=textur('concrete_wall_008','2k'); g=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeTexCoord').outputs['UV']},image=bpy.data.images.load(f['diff'],check_existing=True)).outputs[0]
    c=s.mix(.7,a,s.n('ShaderNodeHueSaturation',{'Color':g,'Saturation':.2,'Value':1.75}).outputs[0],'MULTIPLY'); c=s.mix(.8,c,s.ramp(s.noise(.9,10,.72),(.33,.36),(.6,1.)),'MULTIPLY'); c=s.mix(s.ma('MULTIPLY',s.ramp(s.noise(2.3,9,.7),(.45,0.),(.7,1.)),.55),c,h('#8f8268')); s.p(Base_Color=c,Roughness=.86,Normal=s.n('ShaderNodeBump',{'Height':s.noise(140.,6,.7),'Strength':.35,'Distance':.002}).outputs[0])
    for n,rau,tl in(('os_laub',.42,.42),('os_fach',.5,.3),('os_duerr',.9,.12)): # Blaetter: Farbe je Blatt, durchscheinend
        s=N(n); a=s.n('ShaderNodeAttribute',attribute_name='ton').outputs['Color']; a=s.mix(.16,a,h('#8d8263'),'MIX') if n!='os_duerr' else a; s.p(Base_Color=a,Roughness=rau); t=s.n('ShaderNodeBsdfTranslucent',{'Color':s.mix(1.,a,(1.2,1.45,.55,1),'MULTIPLY')}); m=s.n('ShaderNodeMixShader',{0:tl,1:s.b.outputs[0],2:t.outputs[0]}); s.t.links.new(m.outputs[0],s.out.inputs[0])
def raeumen():
    """alte einfache Ostseite in diesem Abschnitt entfernen"""
    import bmesh
    S=bpy.context.scene; o=S.objects['mauern.001']; W=o.matrix_world; bm=bmesh.new(); bm.from_mesh(o.data); f=[q for q in bm.faces if (lambda c:X0-.6<c.x<X1+.05 and c.y<28)(W@q.calc_center_median())]; bmesh.ops.delete(bm,geom=f,context='FACES'); bm.to_mesh(o.data); bm.free()
    for n in('gehweg','kleinmuell','gassenboden'):
        o=S.objects.get(n)
        if not o: continue
        W=o.matrix_world.copy(); I=W.inverted()
        for v in o.data.vertices:
            w=W@v.co
            if X0-.3<w.x<X1-.2 and 9.6<w.y<13.4 and w.z<1.: w.z-=.5; v.co=I@w
    weg=[]
    for o in list(S.objects):
        if o.parent or o.type not in('MESH','EMPTY','CURVE'): continue
        x,y,z=o.matrix_world.translation; n=o.name.split('.')[0]
        if X0-.5<x<X1 and 9.4<y<14 and(n.startswith(('BAUM','MAST','PH_','TAFEL','EK_TAFEL','EK_CONT','P_','MUELL','SIGN'))) or n.startswith('EK_PALME') and -40<x<60 and 14<y<42: weg.append(o)
    k=[c for o in weg for c in o.children_recursive]; print('Ost weg',sorted({o.name.split('.')[0] for o in weg})); [bpy.data.objects.remove(o) for o in {*weg,*k}]
def netz(name,V,F,mats_,mi=None,ton=None,uv=None,glatt=False):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in V],[],F); [me.materials.append(bpy.data.materials[m]) for m in mats_]
    if mi: me.polygons.foreach_set('material_index',mi)
    if ton: # je Flaeche eine Farbe
        at=me.color_attributes.new('ton','FLOAT_COLOR','CORNER'); q=[]; [q.extend(tuple(t)*len(f)) for t,f in zip(ton,F)]; at.data.foreach_set('color',q)
    if uv: l=me.uv_layers.new(name='UVMap').data; l.foreach_set('uv',[c for e in me.loops for c in uv[e.vertex_index]])
    if glatt: me.polygons.foreach_set('use_smooth',[True]*len(F))
    return me
def dazu(me,M=None,name=None): o=bpy.data.objects.new(name or me.name,me); bpy.context.scene.collection.objects.link(o); o.matrix_world=M or Matrix.Identity(4); return o
def mauer():
    """Putzflaeche leicht wellig, senkrechte Fugen mit Rostfahnen, unregelmaessige Krone"""
    d=.08; nx=int((X1+15.0)/d); nz=int(HM/d); fug=[-15+4.55*i+R.uniform(-.3,.3) for i in range(1,12)]
    def hh(x): return HM+.018*fr(x,0,3,.7)+.03*max(0,fr(x,5,1,2.2)-.25)*-1
    V=[];F=[];UV=[]
    for i in range(nx+1):
        x=-15+(X1+15)*i/nx; k=min(abs(x-q) for q in fug); t=.012*max(0,1-k/.045)
        for j in range(nz+1): z=RT*0-.02+(hh(x)+.02)*j/nz; V.append((x,YM+t+.012*fr(x,z,7,.55)+.0035*fr(x,z,2,4.),z)); UV.append((x,z))
    F=[(i*(nz+1)+j,(i+1)*(nz+1)+j,(i+1)*(nz+1)+j+1,i*(nz+1)+j+1) for i in range(nx) for j in range(nz)]; dazu(netz('os_mauer',V,F,['os_mauer'],uv=UV,glatt=True))
    V=[];UV=[] # Krone und Rueckseite
    for i in range(nx+1):
        x=-15+(X1+15)*i/nx; z=hh(x); q=.02*fr(x,9,9,3.); V+=[(x,YM+.012*fr(x,z,7,.55),z),(x,YM+.02+q*.3,z+.012+q*.2),(x,YM+.2,z+.014),(x,YM+.24,z-.01),(x,YM+.24,-.1)]; UV+=[(x,z),(x,z+.03),(x,z+.2),(x,z+.25),(x,z+2.6)]
    dazu(netz('os_krone',V,[(i*5+j,(i+1)*5+j,(i+1)*5+j+1,i*5+j+1) for i in range(nx) for j in range(4)],['os_kappe'],uv=UV,glatt=True))
    b=MB(); b.box(X1-.02,YM-.09,-.1,X1+.34,YM+.34,2.75,'os_mauer'); b.box(X1-.07,YM-.14,2.75,X1+.39,YM+.39,2.85,'os_kappe') # Torpfeiler
    # Eisenstummel und alte schwarze Lampenkoepfe auf der Krone
    x=-14.2
    while x<X1-1: b.box(x-.02,YM+.09,HM-.02,x+.02,YM+.12,HM+R.uniform(.06,.17),'os_rost') if R.random()<.8 else b.tube([(x,YM+.1,HM),(x+.02,YM+.05,HM+.15),(x+.1,YM-.03,HM+.17)],.009,'os_rost',6); x+=R.uniform(1.2,2.1)
    for x in(-5.4,-7.0,-2.9,1.3,2.9,6.9,11.3,15.9,20.9,23.1,24.9,27.1,29.0,30.8,32.9,36.2):
        O=b.M; b.M=Matrix.Translation((x,YM+.12,HM+.0))@Matrix.Rotation(R.uniform(-.3,.3),4,'Z')@Matrix.Rotation(R.uniform(-.06,.06),4,'X')@Matrix.Scale(.72,4); a=.13
        b.box(-.05,-.05,0,.05,.05,.06,'os_schwarz'); [b.box(u*a-.012,v*a-.012,.05,u*a+.012,v*a+.012,.24,'os_schwarz') for u in(-1,1) for v in(-1,1)]; b.box(-.1,-.1,.06,.1,.1,.2,'os_schwarz'); b.box(-.2,-.2,.24,.2,.2,.26,'os_schwarz'); b.add([(-.2,-.2,.26),(.2,-.2,.26),(.2,.2,.26),(-.2,.2,.26),(0,0,.36)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'os_schwarz'); b.M=O
    stell(b,'os_eisen',.003)
def tafeln():
    b=MB(); s=MB(); Y=13.62
    for x0,x1,n,H in TAFELN:
        w=(x1-x0)/n; zr=[1.62,2.72,3.83,H]
        for i in range(n):
            for k in range(3):
                O=b.M; b.M=Matrix.Translation((x0+(i+.5)*w,Y+R.gauss(0,.008),(zr[k]+zr[k+1])/2))@Matrix.Rotation(R.gauss(0,.004),4,'X')@Matrix.Rotation(R.gauss(0,.002),4,'Y'); a,c=w/2-.005,(zr[k+1]-zr[k])/2-.003; b.box(-a,0,-c,a,.09,c,'os_tafel'); b.M=O
        s.box(x0,Y+.092,1.62,x1,Y+.1,H-.03,'os_stahl')
        for i in range(n+1): x=x0+i*w; s.box(x-.022,Y-.012,0,x+.022,Y+.02,H+R.uniform(-.02,.05),'os_stahl'); s.box(x-.012,Y+.05,0,x+.012,Y+.16,H,'os_stahl'); s.box(x-.045,Y+.16,0,x+.045,Y+.19,H,'os_stahl')
    for x,H in((3.95,5.2),(5.55,5.0),(6.9,5.1),(31.9,4.7),(33.6,4.9)): s.box(x-.05,Y,0,x+.05,Y+.012,H,'os_rost'); s.box(x-.008,Y,0,x+.008,Y+.1,H,'os_rost'); s.box(x-.05,Y+.1,0,x+.05,Y+.112,H,'os_rost')
    stell(b,'os_tafel',.006); stell(s,'os_stahl',.002)
def gehweg():
    """Felder aus quadratischen Platten, abwechselnd gelblich und rosagrau, verschoben, einzelne fehlen; Bordsteine mit Abplatzern"""
    V=[];F=[];T=[];UV=[]; g=.004; A=['#cbc0a4','#c3b799','#d0c6ae','#bdb196']; B=['#b3a49a','#a99b91','#baaca2','#a0938b']; p=.25; nx=int((X1-X0)/p); ny=7; y0=YB+.14; q=(YM-y0)/ny; baum=[(x,y) for x,y,_ in BAEUME]
    for i in range(nx):
        x=X0+(i+.5)*p; fe=int((x-X0)//1.5)%2
        for j in range(ny):
            y=y0+(j+.5)*q
            if any(abs(x-u)<.3 and abs(y-v)<.3 for u,v in baum) or R.random()<.006: continue
            t=h(R.choice(B if fe else A)); k=R.uniform(.8,1.08); z=.012*fr(x,y,1,.5)+R.gauss(0,.0015); kx,ky=R.gauss(0,.005),R.gauss(0,.005); n0=len(V); u,v=R.random()*4,R.random()*4
            for ix,iy,zz in((p/2-g,q/2-g,-.05),(p/2-g,q/2-g,-.005),(p/2-g-.005,q/2-g-.005,0)):
                for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)): V.append((x+sx*ix,y+sy*iy,z+zz+sx*ix*kx+sy*iy*ky)); UV.append((u+sx*ix,v+sy*iy))
            c=tuple(k*w for w in t[:3])+(1,); F.append((n0+8,n0+9,n0+10,n0+11)); T.append(c)
            for r in(0,4):
                for a in range(4): e=(a+1)%4; F.append((n0+r+a,n0+r+e,n0+r+4+e,n0+r+4+a)); T.append(c)
    dazu(netz('os_platte',V,F,['os_platte'],ton=T,uv=UV))
    import strasse; strasse.gitter('os_bett',X0,YB+.02,X1,YM+.03,.06,lambda x,y:.012*fr(x,y,1,.5)-.006+.004*strasse.n2(x,y,5.)+.02*max(0,1-(YM-y)/.09)-(.02 if y<YB+.12 else 0),'st_sand')
    b=MB(); x=X0
    while x<X1:
        l=min(R.choice((.6,.8,.8,1.)),X1-x); O=b.M; b.M=Matrix.Translation((x+l/2,YB+.07+R.gauss(0,.006),-.135+R.gauss(0,.006)))@Matrix.Rotation(R.gauss(0,.008),4,'Z')@Matrix.Rotation(R.gauss(0,.02),4,'X'); n=8; P=[]
        prof=[(-.07,-.15),(-.07,.09),(-.055,.135),(-.03,.147),(.07,.145),(.07,-.15)]
        for i in range(n+1):
            u=-l/2+.005+(l-.01)*i/n
            for y,z in prof: e=max(0,fr(u+x,y*3,z*3,5.)-.1)*.05*(z>.08); P.append((u,y+(e if y<0 else 0),z-e+.002*fr(u+x,y,z,14.)))
        m=len(prof); b.add(P,[(i*m+j,(i+1)*m+j,(i+1)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)]+[tuple(range(m)),tuple(range(n*m,(n+1)*m))[::-1]],'os_bord'); b.M=O; x+=l
    stell(b,'os_bord',0)
def baum(nr,saat):
    """junger Ficus: duenner krummer Stamm, runde dichte Krone aus einzelnen Blaettern -> (Stamm, Laub)"""
    r=random.Random(saat); b=MB(); H=2.35; w=[r.uniform(-.05,.05),r.uniform(-.05,.05)]; st=[(w[0]*i*.5+.03*math.sin(i*.8+saat),w[1]*i*.5+.03*math.sin(i*.9),-.05+H*i/7) for i in range(8)]; b.tube(st,[.045-.0028*i for i in range(8)],'os_rinde',9); top=Vector(st[-1]); Z=[]
    def ast(p,d,l,rad,tiefe):
        q=[p]; e=d.normalized()
        for i in range(4): e=(e+Vector((r.gauss(0,.16),r.gauss(0,.16),r.gauss(.05,.1)))).normalized(); q.append(q[-1]+e*l/4)
        b.tube([tuple(v) for v in q],[rad*(1-.13*i) for i in range(5)],'os_rinde',6 if tiefe<2 else 4)
        if tiefe==2: Z.append(q); return
        for i in range(6 if tiefe else 5): ast(q[1+i%4],(e+Vector((r.gauss(0,.75),r.gauss(0,.75),r.gauss(.12,.45)))),l*r.uniform(.5,.75),rad*.5,tiefe+1)
        if tiefe: Z.append(q)
    for i in range(6): a=i*1.05+r.uniform(-.3,.3); ast(top-Vector((0,0,r.uniform(0,.25))),Vector((math.cos(a),math.sin(a),r.uniform(.55,1.9))),r.uniform(.42,.6),.02,0)
    V=[];F=[];T=[]; G=[h(c)[:3] for c in('#26401b','#2f4f22','#203617','#3b5d2a','#46692f','#2a4520')]; mitte=top+Vector((0,0,.45))
    for q in Z:
        for _ in range(62):
            k=r.randrange(1,5); p=q[k-1].lerp(q[k],r.random())+Vector((r.gauss(0,.075),r.gauss(0,.075),r.gauss(0,.065))); aus=(p-mitte); d=(aus.normalized()*.6+Vector((r.gauss(0,.6),r.gauss(0,.6),r.gauss(-.1,.5)))).normalized(); up=Vector((r.gauss(0,.5),r.gauss(0,.5),1)).normalized(); s_=d.cross(up).normalized(); n=s_.cross(d); L=r.uniform(.055,.095); B=L*r.uniform(.24,.32); f=r.uniform(.1,.4)*B; n0=len(V)
            V+=[p,p+d*L*.35+s_*B+n*f,p+d*L*.75+s_*B*.7+n*f,p+d*L-n*L*.12,p+d*L*.75-s_*B*.7+n*f,p+d*L*.35-s_*B+n*f,p+d*L*.5]; c=r.choice(G); k=r.uniform(.75,1.3); c=(c[0]*k,c[1]*k,c[2]*k,1); F+=[(n0,n0+1,n0+2,n0+6),(n0+6,n0+2,n0+3),(n0+6,n0+3,n0+4),(n0,n0+6,n0+4,n0+5)]; T+=[c]*4
    return b.mesh(f'os_stamm{nr}',0),netz(f'os_laub{nr}',V,F,['os_laub'],ton=T)
def palme(nr,saat):
    """Washingtonia: Stamm mit Ringen, Schuerze aus duerren Wedeln, Krone aus gefalteten Faechern; Hoehe des Stamms 1 -> Krone extra"""
    r=random.Random(saat); V=[];F=[];T=[];MI=[]; gr=[h(c)[:3] for c in('#5a7038','#6b8042','#4d6431','#7c8a4a')]; du=[h(c)[:3] for c in('#8d7650','#a08a60','#75603f','#665238')]
    def wedel(az,el,stiel,rad,tot,schlaff):
        d=Vector((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el))); q=Vector((-math.sin(az),math.cos(az),0)); n=q.cross(d)*-1; c=r.choice(du if tot else gr); k=r.uniform(.8,1.2); c=(c[0]*k,c[1]*k,c[2]*k,1); m=1 if tot else 0
        p0=Vector((0,0,0)); P=[p0+d*stiel*t+Vector((0,0,-1))*schlaff*.35*stiel*t*t for t in(0,.33,.66,1)]; w=.022
        for a,e in zip(P,P[1:]): n0=len(V); V.extend([a-q*w,a+q*w,e+q*w*.7,e-q*w*.7]); F.append((n0,n0+1,n0+2,n0+3)); T.append(c); MI.append(m)
        z=P[-1]; d2=(P[-1]-P[-2]).normalized(); n2=q.cross(d2)*-1; N_=30; sp=math.radians(r.uniform(105,125))
        for i in range(N_):
            a=-sp+2*sp*(i+.5)/N_; da=sp/N_; L=rad*(1-.28*abs(a)/sp)*r.uniform(.9,1.06); dr=schlaff*r.uniform(.6,1.5); n0=len(V); st=5
            for j in range(st+1):
                t=j/st; o=lambda x:z+(d2*math.cos(x)+q*math.sin(x))*L*t+Vector((0,0,-1))*dr*L*t**2.4*.75+n2*.10*L*math.sin(t*2.2)*(1-abs(a)/sp); b_=da*(1 if t<.55 else max(.04,(1-t)/.45)); f=.018*t*(1-t)*4
                V.extend([o(a-b_),o(a)+n2*f,o(a+b_)])
            for j in range(st): e=n0+3*j; F.extend([(e,e+1,e+4,e+3),(e+1,e+2,e+5,e+4)]); T.extend([c]*2); MI.extend([m]*2)
    for i in range(34): u=i/34; wedel(i*2.399+r.uniform(-.2,.2),1.35-1.75*u+r.uniform(-.12,.12),r.uniform(.75,1.05),r.uniform(.72,.92),0,.35+.6*u)
    for i in range(40): wedel(i*2.399+r.uniform(-.3,.3),-1.05-.45*r.random(),r.uniform(.5,.9),r.uniform(.55,.8),1,.5)
    V=[v+Vector((0,0,-1.1*(m2:=0)))*0 for v in V]; return netz(f'os_wedel{nr}',V,F,['os_fach','os_duerr'],mi=MI,ton=T)
def pflanzen():
    M=[baum(i,40+i) for i in range(3)]; b=MB()
    for i,(x,y,k) in enumerate(BAEUME):
        A=Matrix.Translation((x,y,0))@Matrix.Rotation(R.uniform(0,6.3),4,'Z')@Matrix.Rotation(R.uniform(-.07,.07),4,'X')@Matrix.Diagonal((k*1.22,k*1.22,min(1.05,.55+.45*k),1)); [dazu(m,A) for m in M[i%3]]; b.lathe([(.0,.012),(.2,.012),(.26,-.004)],'st_sand',14,at=(x,y,0))
    stell(b,'os_erde',0); W=[palme(i,70+i) for i in range(2)]; b=MB()
    for i,(x,y,H) in enumerate(PALMEN):
        w=R.uniform(-.25,.25); pts=[(x+w*(j/14)**2,y,H*j/14-.2) for j in range(15)]; b.tube(pts,[.26-.09*min(1,j/4)-.003*j for j in range(15)],'os_palmst',14)
        for q in range(int(H/.13)): z=q*.13; t=(z+.2)/H; b.lathe([(.262-.09*min(1,t*3.5)-.042*t-.012,-.02),(.262-.09*min(1,t*3.5)-.042*t+.007,0),(.262-.09*min(1,t*3.5)-.042*t-.012,.03)],'os_palmst',12,at=(x+w*t*t,y,z))
        for u,k in((0,1.),(-.45,.95)): dazu(W[i%2],Matrix.Translation((x+w,y,H-.25+u*.6))@Matrix.Rotation(R.uniform(0,6),4,'Z')@Matrix.Diagonal((k*1.15,k*1.15,1.15,1)))
    stell(b,'os_palmstamm',0)
def werbung(ziel):
    """erfundene, von der Sonne ausgebleichte Reklame"""
    from PIL import Image,ImageDraw,ImageFont,ImageFilter
    import glob; os.makedirs(ziel,exist_ok=True); f=lambda s:ImageFont.truetype(HG+'/tex/op_schrift/'+SCHR[len(out)%len(SCHR)]+'.ttf',s)
    r=random.Random(3); W,H=1100,1000; out={}
    def text(d,x,y,t,s,c,a='mm'): d.text((x,y),t,font=f(s),fill=c,anchor=a,direction='rtl' if any('\u0600'<=q<='\u06ff' for q in t) else 'ltr')
    def verlauf(a,b): g=np.linspace(0,1,H)[:,None,None]; return Image.fromarray((np.array(a)*(1-g)+np.array(b)*g).repeat(W,1).astype('uint8'))
    im=verlauf((214,232,240),(120,170,200)); d=ImageDraw.Draw(im,'RGBA'); d.ellipse((300,120,800,620),fill=(255,255,255,235)); d.polygon([(420,230),(550,270),(680,230),(720,330),(660,560),(600,560),(550,430),(500,560),(440,560),(380,330)],fill=(150,200,225,255)); text(d,550,720,'مركز ابتسامة البحر',92,(20,60,110)); text(d,550,830,'طب وتجميل الأسنان',72,(200,40,50)); text(d,550,930,'لوران، بجوار الترام',52,(20,60,110)); out['a']=im
    im=verlauf((250,246,240),(232,214,208)); d=ImageDraw.Draw(im,'RGBA'); d.rectangle((0,0,W,190),fill=(178,30,60)); text(d,550,95,'صالون وبيوتي ليلى',100,(255,255,255))
    for i in range(26): a=i*.24; d.ellipse((330+150*math.cos(a)-26*(i%3),470+170*math.sin(a)-26,360+150*math.cos(a)+30,470+170*math.sin(a)+40),fill=(120,40,70,120+3*i))
    [d.rounded_rectangle((620,280+i*130,1040,380+i*130),24,fill=(200,40,80)) for i in range(4)]; [text(d,830,330+i*130,t,58,(255,255,255)) for i,t in enumerate(('قص وصبغة','عناية بالبشرة','باكيدج عروسة','حجز بالتليفون'))]; text(d,550,900,'الدور الأول، شارع الإقبال',64,(90,30,50)); out['b']=im
    im=verlauf((120,185,220),(236,222,190)); d=ImageDraw.Draw(im,'RGBA'); [d.rectangle((90+i*150,600-q,220+i*150,700),fill=(240,232,215)) for i,q in enumerate((180,300,360,250,330,200))]
    for i,q in enumerate((180,300,360,250,330,200)): [d.rectangle((105+i*150+u*38,620-q+v*44,128+i*150+u*38,645-q+v*44),fill=(90,130,160)) for u in range(3) for v in range(int(q/44)+1)]
    d.rectangle((0,700,W,H),fill=(18,74,104)); text(d,550,790,'شقق للبيع ع البحر',104,(255,214,90)); text(d,550,910,'مقدم 10% وقسط على 8 سنين',66,(255,255,255)); text(d,550,95,'أبراج نور اللؤلؤة',92,(18,74,104)); out['c']=im
    im=verlauf((72,40,96),(130,70,140)); d=ImageDraw.Draw(im,'RGBA'); text(d,550,150,'معمل تحاليل الشفاء',98,(255,255,255)); d.rounded_rectangle((455,280,645,640),30,fill=(235,235,245)); d.rectangle((470,430,630,620),fill=(200,40,60)); d.rounded_rectangle((430,250,670,310),14,fill=(90,150,200)); text(d,550,750,'تحليل السكر والدم',78,(255,220,120)); text(d,550,870,'زيارة منزلية',84,(255,255,255)); out['d']=im
    im=verlauf((255,250,235),(250,226,170)); d=ImageDraw.Draw(im,'RGBA'); d.rectangle((0,760,W,H),fill=(30,110,70)); text(d,550,140,'مدرسة المستقبل للغات',92,(30,110,70)); [d.ellipse((160+i*200,330,320+i*200,490),fill=c) for i,c in enumerate(((220,70,60),(240,170,50),(70,140,200),(110,180,90)))]; [d.rounded_rectangle((170+i*200,480,310+i*200,700),40,fill=c) for i,c in enumerate(((220,70,60),(240,170,50),(70,140,200),(110,180,90)))]; text(d,550,880,'التقديم مفتوح',110,(255,255,255)); out['e']=im
    for k,im in out.items(): # ausbleichen, Knicke, Schlieren
        a=np.asarray(im.convert('RGB')).astype(float); g=a.mean(2,keepdims=True); a=g+(a-g)*.72; a=a*.86+30; n=np.array(Image.fromarray((np.random.default_rng(ord(k)).random((14,40))*255).astype('uint8')).resize((W,H),Image.BICUBIC)).astype(float)[...,None]/255; a*=.86+.2*n; Image.fromarray(a.clip(0,255).astype('uint8')).save(f'{ziel}/{k}.png')
SCHR=['cairo-arabic-700','lalezar-arabic-400','changa-arabic-800','el-messiri-arabic-700']
def schilder():
    """Kastenschilder quer zur Strasse auf weissem Rohrmast, Bild zur Fahrtrichtung (+x)"""
    Z=HG+'/tex/os_werbung'; werbung(Z); b=MB()
    for i,(x,k) in enumerate(SCHILDER):
        y=12.15; A=Matrix.Translation((x,y,0))@Matrix.Rotation(R.uniform(-.12,.2),4,'Z')@Matrix.Rotation(R.uniform(-.012,.012),4,'X'); O=b.M; b.M=A; w,z0,z1=.98,2.16,3.94; b.lathe([(.17,.0),(.17,.015),(.075,.02),(.075,.06),(.0625,.07),(.0625,2.2)],'os_mast',20)
        for u in(-1,1): [b.lathe([(.012,.015),(.012,.04)],'os_rost',6,at=(.12*u,.12*v,0)) for v in(-1,1)]
        b.box(-.13,-w,z0,.12,w,z1,'os_kasten'); t=.035; [b.box(.115,*c,.14,*e,'os_kasten') for c,e in(((-w,z0),(w,z0+t)),((-w,z1-t),(w,z1)),((-w,z0),(-w+t,z1)),((w-t,z0),(w,z1)))]; b.box(-.05,-.9,z0-.05,.05,.9,z0,'os_kasten'); b.M=O
        m=bildmat('os_werb_'+k,f'{Z}/{k}.png',.32,schmutz=.45); q=.125; P=[A@Vector(v) for v in((q,-w+t,z0+t),(q,w-t,z0+t),(q,w-t,z1-t),(q,-w+t,z1-t))]; tafel('os_werb',*P,m)
    stell(b,'os_schild',.004)
def strassenzeug():
    b=MB(); x,y=25.45,11.75; b.lathe([(.16,-.05),(.16,.02),(.11,.05),(.10,1.2),(.082,1.25),(.055,8.0)],'os_stahl',16,at=(x,y,0)); b.tube([(x,y,7.9),(x,y-.5,8.35),(x,y-1.6,8.6),(x,y-2.0,8.6)],.035,'os_stahl',10); O=b.M; b.M=Matrix.Translation((x,y-2.35,8.6))@Matrix.Rotation(.08,4,'X'); b.box(-.14,-.36,-.06,.14,.36,.07,'os_kasten'); b.box(-.11,-.32,-.10,.11,.1,-.06,'os_lampe'); b.M=O
    b.box(x-.10,y-.02,.55,x+.10,y+.0,1.1,'os_kasten') # Klappe am Mast
    x,y=26.1,11.55; b.tube([(x,y,-.05),(x,y,1.25)],.028,'os_schwarz',10); b.box(x-.24,y-.12,1.2,x+.24,y+.1,1.88,'os_schwarz'); b.box(x-.26,y-.15,1.86,x+.26,y+.12,1.90,'os_schwarz'); stell(b,'os_laterne',.004)
    farbe('os_tonne','#24302a',.55,.35,schmutz=.75); pbr('os_tonnerost','rust_coarse_01',1.1,hell=.6,schmutz=.6,res='2k')
    try: sack=[o for o in modell('trashbag','2k') if o.type=='MESH']
    except Exception as e: sack=[]; print(e)
    for x,y,a in((21.15,10.35,.04),(22.45,10.4,-.06)):
        b=MB(); A=Matrix.Translation((x,y,RT))@Matrix.Rotation(a,4,'Z'); b.M=A; w,d,H=.56,.45,1.06; t=.018
        for q in range(2): s=1 if q else -1; b.box(-w,s*d-t/2,.1,w,s*d+t/2,H,'os_tonne'); b.box(s*w-t/2,-d,.1,s*w+t/2,d,H,'os_tonne'); [b.box(u-.025,s*(d+.02)-.02,.12,u+.025,s*(d+.02)+.02,H-.05,'os_tonne') for u in(-.35,0,.35)]; b.box(-w-.03,s*d-.035,H-.05,w+.03,s*d+.035,H,'os_tonnerost'); b.box(s*w-.035,-d,H-.05,s*w+.035,d,H,'os_tonnerost')
        b.box(-w,-d,.08,w,d,.12,'os_tonnerost'); [b.lathe([(0,-.02),(.07,-.02),(.07,.02),(0,.02)],'os_schwarz',14,at=(u*.45,v*.36,.05)) for u in(-1,1) for v in(-1,1)]; b.M=Matrix.Identity(4); stell(b,'os_tonne',.004)
        for i in range(5):
            for s in sack[:1]: o=s.copy(); bpy.context.scene.collection.objects.link(o); o.parent=None; o.matrix_world=A@Matrix.Translation((R.uniform(-.3,.3),R.uniform(-.2,.2),.62+.08*i))@Matrix.Rotation(R.uniform(0,6),4,'Z')@Matrix.Rotation(R.uniform(-.5,.5),4,'X')@Matrix.Scale(.9,4)
    for x,y,k in((23.4,10.5,1.),(23.8,10.8,.8),(20.1,10.7,.75),(11.6,12.5,1.1),(12.1,12.6,.9)): # Saecke daneben
        for s in sack[:1]: o=s.copy(); bpy.context.scene.collection.objects.link(o); o.parent=None; o.matrix_world=Matrix.Translation((x,y,RT if y<11.1 else 0))@Matrix.Rotation(R.uniform(0,6),4,'Z')@Matrix.Scale(k,4)
    [bpy.data.objects.remove(o) for o in sack]
    b=MB() # Kleinkram in der Gosse und an der Mauer
    for i in range(900):
        u=R.random(); x=R.uniform(X0,X1); y=YB-.03-abs(R.gauss(0,.22)) if u<.6 else YM-abs(R.gauss(0,.08))-.02 if u<.85 else R.uniform(YB+.15,YM-.1); z=RT+.004 if y<YB else .004; O=b.M; b.M=Matrix.Translation((x,y,z))@Matrix.Rotation(R.uniform(0,6.3),4,'Z'); k=R.random()
        if k<.45: r=R.uniform(.004,.016); b.lathe([(0,-r*.3),(r,.2*r),(r*.7,r*.8),(0,r)],'st_kies',6)
        elif k<.85: l=R.uniform(.015,.035); b.add([(-l,0,0),(0,-l*.4,.006),(l,0,.001),(0,l*.4,.008)],[(0,1,2,3)],'st_blatt')
        else: l=R.uniform(.02,.07); w=l*.7; b.add([(sx*l,sy*w,R.uniform(0,.02)) for sx,sy in((-1,-1),(0,-1),(1,-1),(1,1),(0,1),(-1,1))],[(0,1,4,5),(1,2,3,4)],'st_pap')
        b.M=O
    stell(b,'os_klein',0)
def zinnen(b,x0,x1,y,z,mat='os_grau',s=.36,d=.09,k=1.):
    n=int((x1-x0)/s); s=(x1-x0)/n
    for i in range(n): x=x0+(i+.5)*s; p=[(-.15,0),(.15,0),(.15,.16),(.08,.24),(.08,.3),(0,.46),(-.08,.3),(-.08,.24),(-.15,.16)]; b.prismy([(x+u*k,z+v*k) for u,v in p],y,y+d,mat)
def moschee():
    b=MB(); g=MB(); Y=YM
    # Zaun: niedriger Sockel, schwarzes Gitter mit ockerfarbenen Sternfeldern
    b.box(-23.4,Y,-.1,-17.3,Y+.22,.42,'os_grau'); b.box(-23.4,Y-.02,.42,-17.3,Y+.24,.47,'os_hell'); g.box(-23.4,Y+.07,2.72,-17.3,Y+.13,2.80,'os_gitter'); g.box(-23.4,Y+.07,.55,-17.3,Y+.13,.62,'os_gitter')
    n=6; w=6.1/n
    for i in range(n+1): x=-23.4+i*w; g.box(x-.05,Y+.05,.47,x+.05,Y+.15,2.95,'os_gitter')
    for i in range(n):
        x=-23.4+(i+.5)*w; g.box(x-w/2+.05,Y+.105,.62,x+w/2-.05,Y+.112,2.72,'os_gitter')
        for u in range(4):
            for v in range(9):
                cx,cz=x+(-1.5+u)*.225,.78+v*.225
                for a in range(4): e=a*math.pi/4; dx,dz=.105*math.cos(e),.105*math.sin(e); g.tube([(cx-dx,Y+.09,cz-dz),(cx+dx,Y+.09,cz+dz)],.0075,'os_ocker',4)
    for i in range(44): x=-23.3+i*.1385; g.tube([(x,Y+.1,2.8),(x,Y+.1,3.0)],.008,'os_gitter',5); g.lathe([(.016,0),(0,.07)],'os_gitter',5,at=(x,Y+.1,3.0))
    # Bau dahinter: dunkelgraue Waende mit hellen Lisenen und Zinnen
    def wand(x0,x1,y0,y1,H): b.box(x0,y0,-.1,x1,y1,H,'os_grau'); b.box(x0-.06,y0-.06,H-.32,x1+.06,y1+.06,H-.2,'os_hell'); b.box(x0-.06,y0-.06,H-.02,x1+.06,y1+.06,H+.06,'os_hell'); zinnen(b,x0,x1,y0-.02,H+.06)
    wand(-23.4,-16.6,15.9,26,5.0); wand(-16.6,-14.6,14.9,24,5.6); [b.box(x-.07,14.86,.5,x+.07,14.92,5.3,'os_hell') for x in(-16.5,-14.7)]
    n=8
    for i in range(n): b.M=Matrix.Rotation(math.pi/2,4,'Z')@Matrix.Identity(4); b.M=Matrix.Translation((-14.55,15.0+i*1.1,5.66))@Matrix.Rotation(math.pi/2,4,'Z'); zinnen(b,0,1.1,0,0,s=.37); b.M=Matrix.Identity(4)
    b.box(-14.62,15.2,1.4,-14.56,23.8,1.55,'os_hell'); [b.box(-14.62,15.6+i*2.1,1.8,-14.54,17.0+i*2.1,4.6,'os_hell') for i in range(4)]; [b.box(-14.6,15.75+i*2.1,1.95,-14.52,16.85+i*2.1,4.45,'os_grau') for i in range(4)]
    for i in range(3): # Fenster zur Strasse mit Spitzbogen
        x=-22.2+i*2.2; p=[(-.5,1.3),(.5,1.3),(.5,3.2),(.38,3.62),(0,3.98),(-.38,3.62),(-.5,3.2)]; b.prismy([(x+u*1.2,z+(z-2.6)*.09) for u,z in p],15.82,15.9,'os_hell'); b.prismy([(x+u,z) for u,z in p],15.78,15.83,'os_gitter')
    b.box(-18.9,14.2,5.2,-17.1,16.1,5.35,'os_hell') # Vordach
    # Minarett
    cx,cy=-16.2,14.15; b.M=Matrix.Translation((cx,cy,0)); b.box(-1.18,-1.18,-.1,1.18,1.18,2.32,'os_grau'); b.box(-1.24,-1.24,2.32,1.24,1.24,2.42,'os_hell'); a=.92; b.box(-a,-a,2.42,a,a,6.75,'os_grau')
    for u in(-1,1):
        for v in(-1,1): b.box(u*a-.07,v*a-.07,2.42,u*a+.07,v*a+.07,6.75,'os_hell')
    maean=[(0,0),(.2,0),(.2,.13),(.07,.13),(.07,.2),(.2,.2)] # Maeander aus hellen Stegen
    for d in range(4):
        b.M=Matrix.Translation((cx,cy,0))@Matrix.Rotation(d*math.pi/2,4,'Z')
        for i in range(15):
            z=2.62+i*.27; s=1 if i%2 else -1; b.box(-.17,-a-.03,z,.17,-a,z+.045,'os_hell'); b.box(min(s*.17,s*.125),-a-.03,z,max(s*.17,s*.125),-a,z+.27,'os_hell'); b.box(min(-s*.17,-s*.02),-a-.03,z+.13,max(-s*.17,-s*.02),-a,z+.172,'os_hell')
    # Konsole aus Stalaktitenreihen, Balkon mit durchbrochener Bruestung
        for r_,(o,z) in enumerate(((.98,6.72),(1.12,6.86),(1.27,7.0),(1.42,7.14))):
            b.box(-o,-o,z,o,-o+.3,z+.14,'os_hell' if r_%2 else 'os_grau'); m=9+r_*2
            for i in range(m): x=-o+(i+.5)*2*o/m; b.prismy([(x-.05,z),(x,z-.09),(x+.05,z)],-o,-o+.1,'os_hell')
        o=1.52; b.box(-o,-o,7.28,o,-o+.1,7.36,'os_hell'); b.box(-o,-o,8.12,o,-o+.12,8.24,'os_hell'); b.box(-o+.02,-o+.055,7.36,o-.02,-o+.075,8.12,'os_grau')
        rn=random.Random(5)
        for i in range(17):
            for j in range(4): x=-o+.1+(i+.5*(j%2))*.178; z=7.46+j*.18; b.lathe([(.075,-.012),(.085,.0),(.075,.012),(.05,.012),(.045,0),(.05,-.012),(.075,-.012)],'os_hell',7) if 0 else b.M and [b.tube([(x+.08*math.cos(t0+rn.uniform(-.1,.1)),-o+.045,z+.08*math.sin(t0)),(x+.08*math.cos(t0+1.05),-o+.045,z+.08*math.sin(t0+1.05))],.013,'os_hell',4) for t0 in(0,1.05,2.1,3.15,4.2,5.25)]
        b.box(-o-.05,-o-.05,7.28,-o+.08,-o+.08,8.32,'os_hell')
    b.M=Matrix.Translation((cx,cy,0)); b.box(-1.45,-1.45,7.2,1.45,1.45,7.3,'os_grau'); b.lathe([(.86,7.3),(.86,11.2),(1.02,11.35),(1.02,11.55)],'os_grau',8,smooth=False)
    for i in range(8): t=i*math.pi/4; c,s=math.cos(t),math.sin(t); b.tube([(.87*c,.87*s,7.3),(.87*c,.87*s,11.3)],.05,'os_hell',6); t+=math.pi/8; b.M=Matrix.Translation((cx,cy,0))@Matrix.Rotation(t,4,'Z'); b.box(.76,-.17,8.6,.83,.17,10.3,'os_gitter'); b.box(.75,-.23,8.5,.815,.23,10.45,'os_hell'); b.M=Matrix.Translation((cx,cy,0))
    b.lathe([(1.06,11.55),(1.06,11.7),(.8,11.75),(.62,12.6),(.36,14.4),(.12,16.0),(0,16.1)],'os_grau',8,smooth=False)
    for i in range(8): t=i*math.pi/4; c,s=math.cos(t),math.sin(t); b.tube([(q*c,q*s,z) for q,z in((.82,11.75),(.64,12.6),(.38,14.4),(.13,16.0))],.035,'os_hell',5)
    b.lathe([(.05,16.0),(.13,16.2),(.05,16.4),(.03,16.5),(.1,16.65),(.03,16.8),(.02,17.4),(0,17.4)],'os_ocker',12); b.M=Matrix.Identity(4)
    for u in(-.35,.35): b.M=Matrix.Translation((cx+u,cy-1.5,8.35))@Matrix.Rotation(math.pi/2-.15,4,'X'); b.lathe([(.03,-.15),(.05,.0),(.16,.2),(.165,.22),(.15,.21),(.04,.02),(0,.02)],'os_kasten',16); b.M=Matrix.Identity(4) # Lautsprecher
    stell(b,'os_moschee',.006); stell(g,'os_zaun',0)
def nachbar():
    """Haus seewaerts der Moschee: fensterlose rauhe Brandwand, Ecke mit heller Rustika"""
    b=MB(); x=-24.25; b.box(-26.75,YM-.02,-.1,x,26,12.6,'os_putz'); b.box(-26.8,YM-.06,12.6,x+.05,26,12.85,'os_hell'); b.box(x-.36,YM-.1,-.1,x+.04,YM+.42,8.8,'os_hell')
    for z in np.arange(.5,8.7,.55): b.box(x-.38,YM-.105,z,x+.06,YM+.44,z+.02,'os_stahl')
    b.tube([(x+.09,YM+.75,0),(x+.09,YM+.75,12.4)],.055,'os_mast',10); b.tube([(x+.08,YM+1.0,0),(x+.08,YM+1.0,9.2)],.04,'os_rot',10); [b.box(x,YM+.68,z,x+.16,YM+.82,z+.03,'os_stahl') for z in np.arange(1,12,1.6)]
    b.box(x,17.6,7.6,x+.22,17.95,11.0,'os_rot'); b.box(x,18.3,7.9,x+.3,19.1,11.3,'os_rot'); b.box(x,18.62,7.9,x+.31,18.72,11.3,'os_stahl'); stell(b,'os_nachbar',.006)
def bauen():
    mats(); raeumen(); mauer(); tafeln(); gehweg(); pflanzen(); schilder(); strassenzeug(); moschee(); nachbar()
if __name__=='__main__': # Einzeltest: ost.py ziel ansicht[,ansicht] Breite Hoehe Proben Kerne
    leer(); licht(staerke=5.2,himmel=2.); import strasse; strasse.material(); farbe('st_pap','#d8d4c8',.8,schmutz=.5); farbe('st_blatt','#6d5a34',.8,schmutz=.4); farbe('st_kies','#8f8778',.9,schmutz=.4)
    for n in('mauern.001',): bpy.context.scene.collection.objects.link(bpy.data.objects.new(n,bpy.data.meshes.new(n)))
    bauen(); strasse.gitter('st_strasse',-32,-4,42,11.2,.2,lambda x,y:RT,'st_asphalt'); K=json.load(open(HG+'/kameras.json')); a=sys.argv; print('Flaechen',sum(len(o.data.polygons) for o in bpy.context.scene.objects if o.type=='MESH'))
    for n in a[2].split(','): v=K[n]; kamera(v['von'],v['nach'],v.get('brenn',22),v.get('roll',0)); bild(f'{HG}/out/{a[1]}_{n}.png',*map(int,a[3:7]),v.get('ev',0))
