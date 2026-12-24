"""Ekbal-Strasse, letzter Abschnitt: Strassenbahn-Kreuzung El Saraya, Mauer und Wellenhaus, Corniche, Strand.
Lage von Gleisen, Fahrbahnen und Haeusern aus der Karte; Aussehen nachempfunden, keine Bilder uebernommen."""
import math,random,importlib.util,os,sys,json
import shapely
import saft
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union,linemerge
from mathutils import Matrix,Vector
from mb import MB
from city import tri
HG=os.path.dirname(os.path.abspath(__file__))
def corniche(): sp=importlib.util.spec_from_file_location('corniche_build',HG+'/../corniche/build.py'); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
class Meer:
    """Geometrie: V (Baufeld), Gleise, Fahrbahnen, Uferlinie"""
    def __init__(s,D,P,HA,neben):
        from shapely.affinity import translate
        s.HA=HA; s.E0=Point(HA.coords[0] if HA.coords[0][1]>HA.coords[-1][1] else HA.coords[-1]); vx,vz=neben
        G=[translate(LineString(P(e['p'])),vx,-vz) for e in D['e'] if e['c']==16 and len(e['p'])>3]; G=[g for g in getattr(linemerge(G),'geoms',[linemerge(G)]) if g.distance(HA)<40]
        s.X=min((g.intersection(HA).centroid if g.intersects(HA) else g.interpolate(g.project(HA.interpolate(HA.length/3))) for g in G),key=lambda q:q.distance(HA)); s.gleise=[g.intersection(s.X.buffer(82)) for g in G]; s.gleise=[g for g in s.gleise if g.length>40]
        a=linemerge([LineString(P(e['p'])) for e in D['e'] if e['c']==1 and len(e['p'])>3]); a=[g.intersection(s.E0.buffer(100)) for g in getattr(a,'geoms',[a])]; a=[q for g in a for q in getattr(g,'geoms',[g]) if q.length>30]; a.sort(key=lambda g:g.distance(Point(0,0)))
        s.see=max(a,key=lambda g:(g.length>100)*g.distance(HA.interpolate(HA.length/2)))
        ax=LineString([c for c in (HA.coords if HA.coords[0][1]>HA.coords[-1][1] else HA.coords[::-1]) if c[1]>112])
        def seit(l,o): # Parallele auf der Seeseite
            c=[]; n=int(l.length/3)
            for i in range(n+1):
                p=l.interpolate(l.length*i/n); q,u=l.interpolate(max(0,l.length*i/n-4)),l.interpolate(min(l.length,l.length*i/n+4)); d=Vector((u.x-q.x,u.y-q.y)).normalized(); m=Vector((-d.y,d.x)); m=m if m.dot(Vector((p.x,p.y)))>0 else -m; c.append((p.x+m.x*o,p.y+m.y*o))
            return LineString(c)
        s.seit=seit; s.land=seit(s.see,-20.); s.fahr=[s.land,s.see]; s.ufer=seit(s.see,20.); s.strand=seit(s.see,62.)
        band=Polygon([*seit(s.land,-15.).coords,*s.ufer.coords[::(-1 if Point(s.ufer.coords[0]).distance(Point(seit(s.land,-15.).coords[0]))<Point(s.ufer.coords[-1]).distance(Point(seit(s.land,-15.).coords[0])) else 1)]]).buffer(0)
        s.V=unary_union([ax.buffer(40,cap_style=2),*[g.buffer(15,cap_style=2) for g in s.gleise],band]).buffer(3,join_style=2).buffer(-3,join_style=2)
        s.V=max(getattr(s.V,'geoms',[s.V]),key=lambda g:g.area).simplify(.1)
        s.bett=unary_union([g.buffer(1.75,cap_style=2) for g in s.gleise]).buffer(1.2).buffer(-1.2)
        s.mitte=[g for g in (s.V.difference(unary_union([l.buffer(6.5) for l in s.fahr])),)]
        print('Meer: Gleise',[round(g.length) for g in s.gleise],'Kreuzung',(round(s.X.x),round(s.X.y)),'Corniche',[round(g.length) for g in s.fahr],'Abstand der Fahrbahnen',round(s.land.distance(s.see),1),'Baufeld',round(s.V.area),'m2')
def materialien():
    from mats import simple,h
    simple('schotter',h('#675b4b'),.95,noise=.6,sc=14); simple('schiene',h('#5a4c42'),.45,.7,noise=.3); simple('schwelle',h('#6f675c'),.9,noise=.4,sc=6); simple('sand',h('#b3a385'),.95,noise=.35,sc=3); simple('ufer',h('#ada491'),.75,noise=.35,sc=2); simple('fels',h('#8d8676'),.9,noise=.5,sc=2)
    simple('tram_blau',h('#1d4a8f'),.35,noise=.22,sc=2); simple('tram_creme',h('#e6dcc0'),.4,noise=.22,sc=2); simple('tram_dach',h('#9a978e'),.7,noise=.4); simple('tram_dunkel',h('#25272a'),.7,noise=.3); simple('tram_sitz',h('#3d6fa8'),.6); simple('dach_gruen',h('#2e6b57'),.5,noise=.25); simple('obst_o',h('#e8861c'),.55); simple('obst_g',h('#e8c53a'),.55); simple('obst_r',h('#b8322a'),.55); simple('wiese',h('#6f7d3f'),.95,noise=.6,sc=4)
    saft.farben(simple,h)
    simple('meer',h('#1f5f73'),.12,noise=.2,sc=.3)
def tram(b):
    """Ein Wagen der blau-weissen Ramleh-Bahn, 14 m, Fahrtrichtung +X"""
    L,B_=7.,1.24; pl=[(L-.05,.55),(L-.3,.95),(L-.75,1.18),(L-1.1,B_)]; R=[(L,0.)]+pl; um=[(x,y) for x,y in R]+[(-x,y) for x,y in R[::-1]]; um=um+[(x,-y) for x,y in um[::-1][1:-1]]; n=len(um); z=lambda a,e,m,k0=1.,k1=1.:b.add([(x*(1 if abs(x)<L-1.2 else k0),y*k0,a) for x,y in um]+[(x*(1 if abs(x)<L-1.2 else k1),y*k1,e) for x,y in um],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],m,True)
    z(.42,.95,'tram_dunkel',.96,.98); z(.95,1.70,'tram_blau'); z(1.70,1.80,'tram_creme',1.004,1.004); z(2.72,3.05,'tram_creme'); z(3.05,3.25,'tram_dach',1.,.93); z(3.25,3.36,'tram_dach',.93,.7); b.add([(x*(1 if abs(x)<L-1.2 else .7),y*.7,3.36) for x,y in um],[tuple(range(n))],'tram_dach')
    b.box(-L+.4,-1.18,.92,L-.4,1.18,.96,'tram_dunkel'); b.box(-L+.5,-1.1,2.95,L-.5,1.1,2.98,'tram_creme')
    X=L-1.1; T=[-4.4,0,4.4]
    for s in(-1,1):
        y=s*B_; F=lambda x0,x1,z0,z1,m,o=0.:b.box(x0,min(y-s*.05,y+s*o),z0,x1,max(y-s*.05,y+s*o),z1,m); x=-X
        while x<X-.01:
            t=next((c for c in T if abs(x+.01-(c-.65))<.02 or c-.65<=x+.01<c+.65),None); e=min(X,(t+.65) if t is not None else min([c-.65 for c in T if c-.65>x+.02]+[X]))
            if t is not None:
                F(x,e,.95,1.8,'tram_creme',.012); F(x,x+.06,1.8,2.72,'tram_creme',.012); F(e-.06,e,1.8,2.72,'tram_creme',.012); F(t-.035,t+.035,.95,2.72,'tram_dunkel',.016); [b.quad((c1,y+s*.004,1.25),(c0,y+s*.004,1.25),(c0,y+s*.004,2.66),(c1,y+s*.004,2.66),'autoglas') for c0,c1 in((x+.08,t-.05),(t+.05,e-.08))]
            else:
                k=max(1,round((e-x)/1.12)); g=(e-x)/k
                for i in range(k): F(x+g*i-.0,x+g*i+.07,1.8,2.72,'tram_creme',.004); b.quad((x+g*(i+1),y-s*.02,1.8),(x+g*i+.07,y-s*.02,1.8),(x+g*i+.07,y-s*.02,2.72),(x+g*(i+1),y-s*.02,2.72),'autoglas'); F(x+g*i+.07,x+g*(i+1),2.32,2.35,'tram_dunkel',-.005)
            x=e
        F(X-.05,X+.02,1.8,2.72,'tram_creme')
        for i in range(-5,6):
            if abs(i*1.1%4.4)>1 : b.box(i*1.1-.22,s*.55-.4,1.35,i*1.1+.22,s*.55+.4,1.42,'tram_sitz'); b.box(i*1.1-.24,s*.55-.4,1.4,i*1.1-.18,s*.55+.4,1.9,'tram_sitz')
    for s in(-1,1): # Stirnseiten
        for y0,y1,(xa,ya),(xb,yb) in((0,1,R[0],R[1]),(1,2,R[1],R[2]),(2,3,R[2],R[3])):
            for q in(-1,1): b.quad((s*(xa-.01),q*ya,1.8),(s*(xb-.01),q*yb,1.8),(s*(xb-.01),q*yb,2.72),(s*(xa-.01),q*ya,2.72),'autoglas'); b.box(min(s*xb,s*(xb-.05)),q*yb-.03,1.8,max(s*xb,s*(xb-.05)),q*yb+.03,2.72,'tram_creme')
        b.box(min(s*(L-.3),s*L+.0),-.45,2.78,max(s*(L-.3),s*(L+.03)),.45,3.0,'tram_dunkel')
        for q in(-1,1): b.box(min(s*(L-.35),s*(L-.12)),q*.72-.13,1.1,max(s*(L-.35),s*(L-.12)),q*.72+.13,1.3,'streuglas'); b.box(min(s*(L-.45),s*(L-.2)),q*.86-.08,1.36,max(s*(L-.45),s*(L-.2)),q*.86+.08,1.48,'ruecklicht')
        b.box(min(s*L,s*(L+.35)),-.12,.55,max(s*L,s*(L+.35)),.12,.75,'tram_dunkel')
        for x in(-.85,.85):
            for q in(-1,1): b.M=Matrix.Translation((s*4.3+x,q*.72,.34))@Matrix.Rotation(math.pi/2,4,'X'); b.lathe([(0,-.06),(.33,-.06),(.34,.06),(0,.06)],'tram_dunkel',18); b.M=Matrix.Identity(4)
        b.box(s*4.3-1.3,-.95,.3,s*4.3+1.3,.95,.5,'tram_dunkel')
    b.box(-1.6,-.75,3.36,1.4,.75,3.6,'tram_dach'); b.box(2.6,-.6,3.36,4.4,.6,3.52,'tram_dach')
    for q in(-.4,.4): b.tube([(2.9,q,3.5),(4.1,q*.8,4.25),(3.2,q*.6,5.05)],.022,'tram_dunkel',5)
    b.tube([(3.2,-.8,5.03),(3.2,-.55,5.1),(3.2,.55,5.1),(3.2,.8,5.03)],.02,'tram_dunkel',5)
def teile(mk):
    K=corniche()
    for i in range(3): mk(f'BAUM_PALME_{i}',lambda b,i=i:K.palm(b,i+4))
    for i in range(3): mk(f'FELS_{i}',lambda b,i=i:K.block(b,i))
    mk('EK_LAMPE_C',K.lamp); mk('EK_LAMPE_P',K.lamp2); mk('EK_BANK',K.bench)
    def welle(b): # Balkonband mit geschwungener Bruestung, laeuft ueber die ganze Hausfront durch
        X,n=1.65,14; f=lambda x:1.05+.38*math.cos(math.tau*x/3.3); p=[(-X+2*X*i/n,f(-X+2*X*i/n)) for i in range(n+1)]
        for z0,z1,o,m in((-.2,0.,.0,'trim'),(0.,.92,-.09,'plaster'),(.92,1.0,.03,'trim')):
            q=[(x,y+o) for x,y in p]; k=len(q); b.add([(x,y,z0) for x,y in q]+[(x,y,z1) for x,y in q],[(i+1,i,k+i,k+i+1) for i in range(k-1)],m,True); b.add([(x,y,z1) for x,y in q]+[(x,y-.14 if z0>=0 else 0,z1) for x,y in q],[(i+1,i,k+i,k+i+1) for i in range(k-1)],m,True)
            b.add([(x,y,z0) for x,y in q]+[(x,0 if z0<0 else y-.14,z0) for x,y in q],[(i,i+1,k+i+1,k+i) for i in range(k-1)],m,True)
            if z0==0.: b.add([(x,y-.14,z0) for x,y in q]+[(x,y-.14,z1) for x,y in q],[(i,i+1,k+i+1,k+i) for i in range(k-1)],m,True)
    mk('EK_WELLE',welle)
def station(b,L=34.):
    """Bahnsteig mit Dach, Laenge entlang X"""
    b.box(-L/2,-1.35,0,L/2,1.35,.42,'concrete'); b.box(-L/2,1.2,.42,L/2,1.35,.44,'mark_hell'); b.box(-L/2,-1.35,.42,L/2,-1.2,.44,'mark_hell'); x=-9.
    while x<9.1: b.box(x-.08,-.08,.42,x+.08,.08,3.1,'dach_gruen'); b.tube([(x,0,2.5),(x,1.1,3.12)],.04,'dach_gruen',6); b.tube([(x,0,2.5),(x,-1.1,3.12)],.04,'dach_gruen',6); x+=4.5
    b.add([(-10,-1.7,3.05),(10,-1.7,3.05),(10,0,3.35),(-10,0,3.35),(10,1.7,3.05),(-10,1.7,3.05)],[(0,1,2,3),(3,2,4,5)],'dach_gruen'); b.add([(-10,-1.7,3.0),(10,-1.7,3.0),(10,0,3.3),(-10,0,3.3),(10,1.7,3.0),(-10,1.7,3.0)],[(3,2,1,0),(5,4,2,3)],'ek_weiss')
    for x in(-6.7,-2.2,2.3,6.8): b.box(x-.9,-.22,.82,x+.9,.22,.88,'wood_brown'); [b.box(x+q-.04,-.2,.42,x+q+.04,.2,.82,'iron') for q in(-.7,.7)]
def ferne(f,FE,V,tri,ME,fv):
    """Corniche, Ufermauer, Straende und Molen ausserhalb des Baufelds, einfach gehalten"""
    from shapely.prepared import prep
    Vp=prep(V.buffer(-.6)); r=random.Random(77)
    def band(l,o0,o1,z0,z1,m,frei=True): # Streifen entlang einer Linie
        q=[Vector(p) for p in l]
        for i in range(len(q)-1):
            if frei and (Vp.contains(Point(q[i])) and Vp.contains(Point(q[i+1]))): continue
            n=[]
            for j in(i,i+1): d=(q[min(len(q)-1,j+1)]-q[max(0,j-1)]).normalized(); n.append(Vector((-d.y,d.x)))
            A=((*(q[i]+n[0]*o0),z0),(*(q[i+1]+n[1]*o0),z0),(*(q[i+1]+n[1]*o1),z1),(*(q[i]+n[0]*o1),z1)); f.quad(*A[::-1],m)
    G,L=FE['strasse']; U=FE['ufer']
    for l in(G,L): band(l,6.6,-6.6,.0,.0,'asphalt')
    band(U,.3,-.3,.8,.8,'trim'); band(U,.3,.3,-2.6,.8,'ufer'); band(U,-.3,-.3,.8,-.1,'ufer') ; band(U,-.5,-13.,.06,.06,'gehweg')
    innen=ME.ufer.buffer(7.5,cap_style=2)
    for q in FE['sand']:
        g=Polygon(q).buffer(0).difference(innen)
        for z in getattr(g,'geoms',[g]):
            if z.geom_type!='Polygon' or z.area<60: continue
            tri(f,Polygon(z.exterior),-1.55,'sand'); c=list(shapely.geometry.polygon.orient(Polygon(z.exterior)).exterior.coords); w=list(shapely.geometry.polygon.orient(Polygon(z.exterior)).buffer(0).exterior.coords)
            for a,e in zip(c,c[1:]): d=(Vector(e)-Vector(a)); d=d.normalized() if d.length>.01 else Vector((1,0)); n=Vector((d.y,-d.x))*9; f.quad((a[0]+n.x,a[1]+n.y,-2.7),(e[0]+n.x,e[1]+n.y,-2.7),(*e,-1.55),(*a,-1.55),'sand')
    for q in FE['mole']: # Mole: Betonkrone, aussen Bloecke
        g=shapely.geometry.polygon.orient(Polygon(q).buffer(0)); g=max(getattr(g,'geoms',[g]),key=lambda p:p.area); tri(f,Polygon(g.exterior),1.1,'concrete'); c=[Vector(p) for p in shapely.segmentize(LineString(g.exterior.coords),4.).coords]
        for a,e in zip(c,c[1:]):
            d=e-a
            if d.length<.05: continue
            d.normalize(); n=Vector((d.y,-d.x)); k=r.uniform(4.5,8); f.quad((*(a+n*k),-3.),(*(e+n*k),-3.),(*e,.7),(*a,.7),'fels'); f.quad((*a,.7),(*e,.7),(*e,1.1),(*a,1.1),'ufer')
            for _ in range(4 if a.length<620 and Vector((a.x+100,a.y-350)).length<330 else 1): # Betonbloecke, kreuz und quer
                p=a+d*r.uniform(0,4)+n*r.uniform(.3,k); t=r.uniform(.6,1.25); h=.75-(p-a).dot(n)/k*3.2; f.M=Matrix.Translation((p.x,p.y,h))@Matrix.Rotation(r.uniform(0,3.14),4,'Z')@Matrix.Rotation(r.uniform(-.55,.55),4,'X')@Matrix.Rotation(r.uniform(-.45,.45),4,'Y'); f.box(-t,-t*.62,-.9,t,t*.62,r.uniform(.15,.6),'fels','b')
            f.M=Matrix.Identity(4)
    fv+=[(.5,.5,.5,1)]*(len(f.v)-len(fv))
    for h,*c in FE.get('buden',[]): # Cafes und Kabinen am Strand
        q=shapely.geometry.polygon.orient(Polygon(list(zip(c[::2],c[1::2]))).buffer(0))
        if q.geom_type!='Polygon' or innen.intersects(q): continue
        co=list(q.exterior.coords)[:-1]; n=len(co); z=min(3.4,h)-1.5; col=r.choice(((.40,.37,.32,1),(.17,.27,.34,1),(.33,.25,.16,1),(.42,.39,.34,1),(.12,.20,.14,1))); f.add([(x,y,-2.4) for x,y in co]+[(x,y,z) for x,y in co],[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))],'farwall'); fv+=[col]*(2*n)
    # Sonnenschirme in Reihen, wie sie die Strandpaechter aufstellen
    from shapely.ops import unary_union as uu
    bud=uu([Polygon(list(zip(c[1::2],c[2::2]))).buffer(1.6) for c in FE.get('buden',[])]+[Polygon(q).buffer(2.5) for q in FE['mole']]); FA=[(.55,.03,.03,1),(.02,.10,.42,1),(.62,.40,.03,1),(.02,.26,.13,1),(.55,.53,.50,1),(.60,.16,.02,1)]
    for q in FE['sand']:
        g=Polygon(q).buffer(0).buffer(-3.).difference(bud).difference(innen.buffer(2)); 
        if g.is_empty: continue
        gp=prep(g); L=shapely.segmentize(LineString(U),3.3); c=[Vector(p) for p in L.coords]
        for i in range(1,len(c)-1):
            if Vector((c[i].x+100,c[i].y-350)).length>520: continue
            d=(c[i+1]-c[i-1]).normalized(); n=Vector((-d.y,d.x)); fa=FA[(i//14)%len(FA)]
            for k in range(3,18):
                if r.random()<.42: continue
                p=c[i]+n*(k*3.3+r.uniform(-.3,.3))+d*r.uniform(-.3,.3)
                if not gp.contains(Point(p)): continue
                z=-1.55; R=r.uniform(1.05,1.3); m=8; f.box(p.x-.03,p.y-.03,z,p.x+.03,p.y+.03,z+2.1,'iron','bt'); fv+=[(.5,.5,.5,1)]*(len(f.v)-len(fv)); col=fa if r.random()<.8 else r.choice(FA)
                f.add([(p.x+R*math.cos(j*math.tau/m),p.y+R*math.sin(j*math.tau/m),z+1.95) for j in range(m)]+[(p.x,p.y,z+2.35)],[(j,(j+1)%m,m) for j in range(m)],'farwall'); fv+=[col]*(m+1)
def bauen(C,ME,HA,an,V,free,hz,FAHR,GEHW,h,signs,FEST,schrift=None):
    """Alles, was nicht aus der gemeinsamen Strassenlogik kommt. an(s,off): s ab Meer"""
    r=random.Random(91); W=(1,1,1,1); b=MB(); T=lambda x,y,z,a,k=1.:Matrix.Translation((x,y,z))@Matrix.Rotation(a,4,'Z')@Matrix.Scale(k,4)
    def lauf(l,st,s0=0.):
        s=s0
        while s<l.length: p=l.interpolate(s); q=l.interpolate(min(l.length,s+.5)); u=l.interpolate(max(0,s-.5)); yield s,p.x,p.y,math.atan2(q.y-u.y,q.x-u.x); s+=st
    kreuz=HA.buffer(FAHR/2+.6)
    # Gleise: Schotterbett, Schwellen, Schienen; auf der Kreuzung nur die Schienen im Asphalt
    bett=ME.bett.intersection(V).difference(kreuz)
    for g in getattr(bett,'geoms',[bett]): tri(b,g,.03,'schotter')
    for g in ME.gleise:
        for s,x,y,a in lauf(g,.72):
            if not kreuz.contains(Point(x,y)): b.M=T(x,y,0,a); b.box(-.12,-1.15,.02,.12,1.15,.09,'schwelle')
        b.M=Matrix.Identity(4)
        for o in(-.72,.72):
            q=[(x-math.sin(a)*o,y+math.cos(a)*o,(.035 if kreuz.contains(Point(x,y)) else .16)) for s,x,y,a in lauf(g,1.5)]
            for p,u in zip(q,q[1:]):
                d=(Vector(u)-Vector(p)); a=math.atan2(d.y,d.x); b.M=T(p[0],p[1],0,a); L=math.hypot(d.x,d.y)+.01; z=min(p[2],u[2]); b.box(0,-.035,0,L,.035,z,'schiene')
                if z<.05: b.box(0,-.10,0,L,-.05,z-.012,'tram_dunkel')
            b.M=Matrix.Identity(4)
    # Oberleitung zwischen den Gleisen
    mi=ME.gleise[0]; m2=ME.gleise[-1]
    for s,x,y,a in lauf(mi,27.,9.):
        q=m2.interpolate(m2.project(Point(x,y))); X,Y=(x+q.x)/2,(y+q.y)/2
        if kreuz.contains(Point(X,Y)): continue
        b.tube([(X,Y,0),(X,Y,6.6)],.09,'iron',8); w=Vector((q.x-x,q.y-y)); w=w.normalized() if w.length>.5 else Vector((-math.sin(a),math.cos(a))); b.tube([(X-w.x*2.4,Y-w.y*2.4,5.9),(X+w.x*2.4,Y+w.y*2.4,5.9)],.035,'iron',6); b.tube([(X,Y,6.5),(X-w.x*2.2,Y-w.y*2.2,5.92)],.012,'iron',4); b.tube([(X,Y,6.5),(X+w.x*2.2,Y+w.y*2.2,5.92)],.012,'iron',4)
    for g in(mi,m2): b.tube([(x,y,5.62) for s,x,y,a in lauf(g,6.)],.012,'kabel',4)
    # Haltestelle El Saraya oestlich der Kreuzung, zwischen den Gleisen geht es nicht: Bahnsteige aussen
    lo,ro=sorted((mi,m2),key=lambda g:g.centroid.y); ST=[]
    for g,sg in((ro,1),(lo,-1)):
        k=g.project(ME.X); d=1 if g.interpolate(min(g.length,k+20)).x>g.interpolate(max(0,k-20)).x else -1; s=k+d*30; p=g.interpolate(s); q=g.interpolate(s+d*2); a=math.atan2(q.y-p.y,q.x-p.x); nn=Vector((-math.sin(a),math.cos(a))); o=2.75*sg*(1 if nn.y>0 else -1); x,y=p.x+nn.x*o,p.y+nn.y*o; b.M=T(x,y,.05,a); station(b); b.M=Matrix.Identity(4); ST.append((x,y,a))
    nr=signs.IDX('محطة السراي'); FEST.add(nr)
    for x,y,a in ST:
        for o in(0,math.pi): C.inst.append((f'SIGN_{nr:02}',T(x,y,2.78,a+o)@Matrix.Translation((0,.12,0))@Matrix.Diagonal((.62,1,.62,1)),W))
        for q,wer in((-3.,'P_mann2'),(2.6,'P_frau2'),(6.,'P_mann4')): C.inst.append((wer,T(x+math.cos(a)*q,y+math.sin(a)*q,.47,a+math.pi/2*(1 if r.random()<.5 else -1)),W))
    # Eine Bahn steht fuer das Standbild und als Vorlage im Spiel
    k=ro.project(ME.X)
    for i in range(2): p=ro.interpolate(min(ro.length-1,max(1,k+(1 if ro.interpolate(min(ro.length,k+20)).x>ME.X.x else -1)*(23+14.6*i)))); q=ro.interpolate(min(ro.length,ro.project(p)+1)); u=ro.interpolate(max(0,ro.project(p)-1)); C.inst.append(('CAR_TRAM',T(p.x,p.y,.16,math.atan2(q.y-u.y,q.x-u.x)),W))
    # Corniche: Mittelstreifen mit Palmen und Doppellaternen, Promenade, Ufermauer
    sf=[]; mitte=V.difference(unary_union([l.buffer(6.75) for l in ME.fahr]))
    for s,x,y,a in lauf(ME.see,8.5,3.):
        q=ME.land.interpolate(ME.land.project(Point(x,y))); X,Y=(x+q.x)/2,(y+q.y)/2
        if math.dist((x,y),(q.x,q.y))<15 or ME.E0.distance(Point(X,Y))>93: continue
        i=round(s/8.5); C.inst.append(('EK_LAMPE_C',T(X,Y,.15,a+math.pi/2),W) if i%4==0 else (f'BAUM_PALME_{i%3}',T(X,Y,.15,r.uniform(0,6),r.uniform(.85,1.15)),W))
    U=ME.ufer; q=[(x,y,a) for s,x,y,a in lauf(U,2.)]; c0=Vector((U.centroid.x,U.centroid.y)).normalized()
    for (x,y,a),(u,v,_) in zip(q,q[1:]):
        L=math.dist((x,y),(u,v))+.02; a=math.atan2(v-y,u-x); b.M=T(x,y,0,a); b.box(0,-.24,-2.6,L,.24,.72,'ufer'); b.box(0,-.34,.72,L,.34,.86,'trim')
    b.M=Matrix.Identity(4); innen=lambda x,y,a,o:(x-math.sin(a)*o*(1 if (-math.sin(a)*c0.x+math.cos(a)*c0.y)<0 else -1),y+math.cos(a)*o*(1 if (-math.sin(a)*c0.x+math.cos(a)*c0.y)<0 else -1))
    for i,(s,x,y,a) in enumerate(lauf(U,9.,4.)):
        X,Y=innen(x,y,a,3.2); zu=math.atan2(y-Y,x-X)
        if i%2==0: C.inst.append(('EK_LAMPE_P',T(X,Y,.15,a),W))
        elif i%4==1: C.inst.append(('EK_BANK',T(X,Y,.15,zu-math.pi/2),W))
        if i%3==1: X,Y=innen(x,y,a,.55); C.inst.append((('P_mann4','P_mann2','P_junge','P_frau1')[i//3%4],T(X,Y,.15,zu+r.uniform(-.4,.4)),W))
        if i%5==2: # Angler: Rute ueber die Mauer
            X,Y=innen(x,y,a,.5); C.inst.append(('P_mann2',T(X+.6*math.cos(a),Y+.6*math.sin(a),.15,zu),W)); d=Vector((math.cos(zu),math.sin(zu))); p0=Vector((X+.6*math.cos(a),Y+.6*math.sin(a))); b.tube([(p0.x+d.x*.25,p0.y+d.y*.25,1.15),(p0.x+d.x*4.4,p0.y+d.y*4.4,3.6)],.012,'iron',4); b.tube([(p0.x+d.x*4.4,p0.y+d.y*4.4,3.6),(p0.x+d.x*9.,p0.y+d.y*9.,-2.)],.003,'kabel',3)
    p=U.interpolate(U.length*.42); a=math.atan2(U.interpolate(U.length*.43).y-p.y,U.interpolate(U.length*.43).x-p.x); X,Y=innen(p.x,p.y,a,7.); C.inst.append(('FALAFEL',T(X,Y,.15,a),W))
    # Felsbloecke und Strand bis unter die Wasserlinie
    st=MB(); aussen=lambda x,y,a,o:innen(x,y,a,-o); PR=[(.2,-1.1),(3,-1.45),(6,-1.85),(9.5,-2.25),(14,-2.9),(24,-4.),(70,-8.)]; Q=[(x,y,a) for s,x,y,a in lauf(U,3.)]; vs=[(*aussen(x,y,a,o),z+.12*math.sin(x*.4+o)*math.cos(y*.33)*(o<30)) for x,y,a in Q for o,z in PR]; k=len(PR); f=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(len(Q)-1) for j in range(k-1)]; st.add(vs,f,'sand',True)
    for s,x,y,a in lauf(U,1.35):
        for o in(1.1,2.5) if r.random()<.75 else (1.3,): X,Y=aussen(x,y,a,o+r.uniform(-.4,.4)); C.inst.append((f'FELS_{r.randrange(3)}',T(X,Y,-1.05-.25*o+r.uniform(-.2,.2),r.uniform(0,3.14))@Matrix.Rotation(r.uniform(-.5,.5),4,'X'),W))
    C.big.append((st.mesh('strand',0),W)); w=MB(); w.quad((-1500,-200,-2.2),(1500,-200,-2.2),(1500,2500,-2.2),(-1500,2500,-2.2),'meer'); C.big.append((w.mesh('meer',0),W))
    # Saftbude an der Ecke
    x,y,a=an(16,FAHR/2+GEHW+2.6); b.M=T(x,y,.15,a+math.pi); saft.bude(b); b.M=Matrix.Identity(4); nr=signs.IDX('عصائر أبو فراس'); FEST.add(nr); C.inst.append((f'SIGN_{nr:02}',T(x,y,3.25,a+math.pi)@Matrix.Translation((0,2.42,0))@Matrix.Diagonal((1.5,1,1.05,1)),W)); vk=(T(x,y,.15,a+math.pi)@Matrix.Translation((.98,.35,0))).translation; C.inst.append(('P_verkaeufer',T(vk.x,vk.y,.15,a-math.pi/2),W))
    C.big.append((b.mesh('bahn',0),W))
    return dict(gleise=[[list(c) for c in g.coords] for g in ME.gleise],corniche=[[list(c) for c in g.coords] for g in ME.fahr],ufer=[list(c) for c in U.coords],ufer_lang=json.load(open(HG+'/ferne_ekbal.json'))['ufer'],strand=[list(c) for c in ME.strand.coords],kreuz=[ME.X.x,ME.X.y],station=[list(q) for q in ST],bude=[x,y,a])
