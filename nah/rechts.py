"""Abschnitt rechts vom Schuhladen, x -10.3 bis -18: dunkler Rollladen, Pfeiler, zwei graue Rolllaeden, lange Balkone (nach Foto 4)"""
from basis import *
import random
R=random.Random(5)
def mats():
    pbr('re_putz','plastered_wall_04',2.6,ton='#cfcabc',schmutz=.6,streifen=.55,fuss=.55); pbr('re_beton','concrete_wall_008',2.2,ton='#a49d90',schmutz=.75,streifen=.6,fuss=.6); pbr('re_weiss','plastered_wall_04',3.,ton='#e6e2d8',hell=1.1,schmutz=.4,streifen=.45)
    pbr('re_rollo','painted_metal_shutter',2.,ton='#8f959a',hell=.95,schmutz=.7,streifen=.6,fuss=.6,nor=.4,res='2k',Metallic=.25); pbr('re_dunkel','painted_metal_shutter',2.,ton='#34373a',schmutz=.6,streifen=.4,nor=.4,res='2k',Metallic=.3); pbr('re_ziegel','concrete_block_wall',1.6,ton='#b9b0a0',schmutz=.5,streifen=.4,res='2k')
    farbe('re_eisen','#2b2a29',.5,.6,schmutz=.6); farbe('re_holz','#5a4030',.6,schmutz=.5); farbe('re_schwarz','#141517',.35,schmutz=.4); farbe('re_kabel','#1b1b1b',.6); farbe('re_rahmen','#b8bab8',.4,.7,schmutz=.5); farbe('re_gruen','#1f9a55',.4,schmutz=.3); farbe('re_innen','#0b0b0c',.9); glas('re_glas',.3)
def rollo(b,x0,x1,z0,z1,y,mat,seed=0):
    """gewoelbte Lamellen, leicht verbeult, mit Schienen, Endstab und Schloessern"""
    q=random.Random(seed); T=.082; n=int((z1-z0)/T)+1; b.box(x0-.05,y-.12,z0-.1,x1+.05,y-.1,z1+.1,'re_innen'); xs=[x0+(x1-x0)*i/14 for i in range(15)]; db=[(q.uniform(x0,x1),q.uniform(z0+.2,z0+1.6),q.uniform(.004,.016),q.uniform(.12,.4)) for _ in range(5)]
    def beule(x,z): return -sum(t*math.exp(-((x-a)**2+(z-c)**2)/r**2) for a,c,t,r in db)
    prof=[(0,-.002),(.12,.007),(.35,.0135),(.62,.0125),(.86,.004),(.93,-.004)]; V=[];F=[]; m=len(xs)
    for i in range(n):
        s=q.gauss(0,.0012); k=q.gauss(0,.0006)
        for t,o in prof:
            z=z0+(i+t)*T
            for x in xs: V.append((x,y+o+beule(x,z)+s*.6,z+s+k*(x-x0)))
    r=n*len(prof)
    for a in range(r-1):
        for c in range(m-1): F.append((a*m+c+1,a*m+c,(a+1)*m+c,(a+1)*m+c+1))
    b.add(V,F,mat); b.box(x0,y-.012,z0-.055,x1,y+.026,z0+.012,'re_rahmen')
    for x in(x0,x1): sg=1 if x==x0 else -1; b.box(min(x-sg*.05,x+sg*.03),y-.03,z0-.05,max(x-sg*.05,x+sg*.03),y+.045,z1,'re_rahmen')
    for f in(.12,.88): x=x0+(x1-x0)*f; b.box(x-.05,y+.02,z0-.02,x+.05,y+.045,z0+.05,'re_eisen'); b.tube([(x-.02,y+.05,z0-.0),(x-.02,y+.055,z0-.05),(x+.02,y+.055,z0-.05),(x+.02,y+.05,z0)],.006,'re_eisen',6)
def flammen():
    from PIL import Image,ImageDraw,ImageFilter
    im=Image.new('RGB',(1000,370),'#0d0d10'); d=ImageDraw.Draw(im)
    for y0,c in((120,'#c4513c'),(165,'#e9e4dc'),(210,'#d2674c'),(250,'#efeae2')):
        for k in range(4): x=300+k*95; P=[(x-150+t*14,y0+22*math.sin(t*.45+k)-t*(2.2+k*.4)) for t in range(22)]; d.line(P,fill=c,width=9-k); d.line([(a,b+7) for a,b in P[:14]],fill=c,width=5)
    d.arc((210,95,420,300),50,318,fill='#f4f1ea',width=30); d.rectangle((700,0,1000,370),fill='#24485a'); d.ellipse((760,150,960,350),fill='#111'); d.ellipse((805,195,915,305),fill='#8b979c'); [d.line((860,250,860+50*math.cos(a),250+50*math.sin(a)),fill='#22282b',width=9) for a in [k*1.256 for k in range(5)]]; d.polygon([(690,150),(790,60),(1000,40),(1000,130),(780,170)],fill='#7fa3b3')
    im.filter(ImageFilter.GaussianBlur(1)).save(HG+'/out/flammen.png')
def fenster(b,x,z,w,hh,zu):
    b.box(x-w/2,-.26,z,x+w/2,-.25,z+hh,'re_innen'); b.box(x-w/2-.07,-.05,z-.07,x+w/2+.07,.09,z,'re_beton')
    for s in(-1,1):
        if zu:
            xa,xb=sorted((x+s*.006,x+s*(w/2-.01))); b.box(xa,-.1,z+.01,xb,-.075,z+hh-.01,'re_holz'); [b.cbox((xa+xb)/2,-.068,z+.08+k*.055,xb-xa-.12,.012,.045,'re_holz',rx=.6) for k in range(int((hh-.16)/.055))]
        else:
            O=b.M; b.M=O@Matrix.Translation((x+s*w/2,.0,0))@Matrix.Rotation(s*R.uniform(.15,.4),4,'Z'); xa,xb=sorted((0,s*w/2)); b.box(xa,.01,z+.01,xb,.035,z+hh-.01,'re_holz'); [b.cbox((xa+xb)/2,.042,z+.08+k*.055,abs(xb-xa)-.12,.012,.045,'re_holz',rx=.6) for k in range(int((hh-.16)/.055))]; b.M=O; b.quad((x-w/2,-.15,z),(x+w/2,-.15,z),(x+w/2,-.15,z+hh),(x-w/2,-.15,z+hh),'re_glas'); b.box(x-.025,-.17,z,x+.025,-.13,z+hh,'re_holz')
def wand(b,x0,x1,z0,z1,loch,mat,y0=-.3):
    X=sorted({x0,x1,*[v for l in loch for v in(l[0]-l[2]/2,l[0]+l[2]/2)]}); Z=sorted({z0,z1,*[v for l in loch for v in(l[1],l[1]+l[3])]})
    for a,c in zip(X,X[1:]):
        for d,e in zip(Z,Z[1:]):
            m=((a+c)/2,(d+e)/2)
            if not any(abs(m[0]-l[0])<l[2]/2 and l[1]<m[1]<l[1]+l[3] for l in loch): b.box(a,y0,d,c,0,e,mat,skip='') 
def bauen():
    mats(); b=MB()
    # Erdgeschoss
    b.box(-11.15,-.4,0,-10.3,.05,3.3,'re_beton'); b.box(-13.1,-.5,2.55,-11.15,.12,3.3,'re_schwarz'); rollo(b,-13.05,-11.2,.05,2.55,-.16,'re_dunkel',3); b.box(-13.35,-.4,0,-13.1,.1,3.3,'re_beton'); b.box(-13.36,.1,.3,-13.3,.115,2.4,'re_gruen')
    b.box(-14.1,-.3,0,-13.35,-.06,3.0,'re_ziegel'); b.box(-14.32,-.4,0,-14.1,.22,.95,'re_beton'); b.box(-14.32,-.4,.95,-14.1,.02,3.3,'re_beton')
    rollo(b,-15.98,-14.36,.05,2.72,-.14,'re_rollo',7); b.box(-16.35,-.4,0,-16.02,.02,3.3,'re_beton'); rollo(b,-17.6,-16.4,.05,2.72,-.14,'re_rollo',9); b.box(-18.,-.4,0,-17.64,.02,3.3,'re_beton'); b.box(-17.64,-.4,2.72,-13.1,.0,3.3,'re_beton')
    for z in(.7,1.4,2.1): b.box(-14.325,-.0,z,-14.095,.224 if z<.95 else .024,z+.006,'re_eisen')
    # Obergeschosse: weisser Putz, lange Balkone mit geschlossener Bruestung
    b.box(-18.,-.4,3.3,-10.3,.05,3.75,'re_beton')
    for g,z in enumerate((3.75,7.)):
        L=[(-11.6,z+.95,1.1,1.45),(-13.6,z+.1,1.15,2.3),(-15.4,z+.1,1.15,2.3),(-17.,z+.95,1.1,1.45)]; wand(b,-18.,-10.3,z,z+3.25,L,'re_weiss' if g==0 else 're_putz')
        for i,l in enumerate(L): fenster(b,l[0],l[1],l[2],l[3],(i+g)%3!=1)
        d=1.35; x0,x1=-17.8,-12.6; b.box(x0,0,z-.16,x1,d,z,'re_beton'); b.box(x0,d-.1,z,x1,d,z+.95,'re_putz'); b.box(x0,0,z,x0+.1,d-.1,z+.95,'re_putz'); b.box(x1-.1,0,z,x1,d-.1,z+.95,'re_putz'); b.box(x0-.02,d-.13,z+.95,x1+.02,d+.03,z+1.02,'re_beton')
        [b.box(x0+.6+k*1.05,d,z+.02,x0+.66+k*1.05,d+.025,z+.93,'re_beton') for k in range(5)]
        for y_ in(d+.18,d+.32): b.tube([(x0,y_,z+.98),*[(x0+(x1-x0)*k/8,y_,z+.98-.05*math.sin(k/8*math.pi)) for k in range(1,8)],(x1,y_,z+.98)],.003,'re_kabel',5)
        for x_ in(x0+.1,x1-.1): b.tube([(x_,d-.05,z+.96),(x_,d+.4,z+1.)],.011,'re_eisen',6)
    # Fallrohr, Kabel an der Wand
    b.tube([(-10.75,.13,0),(-10.75,.13,10.4)],.055,'re_rahmen',12); [b.box(-10.83,0,z,-10.67,.19,z+.05,'re_eisen') for z in(1.2,3.6,6.,8.6)]
    for k in range(7): z=3.36+.03*k+R.uniform(-.02,.02); b.tube([(-18+.77*i,.07+.012*k+R.uniform(0,.03),z-.10*abs(math.sin(i*1.1+k*.7))) for i in range(11)],R.choice((.006,.009,.013)),'re_kabel',6)
    [b.tube([(-13.9+.3*math.cos(i*.7)*(.6+.05*k),.1+.02*k,2.95+.17*math.sin(i*.7)+.02*k) for i in range(10)],.008,'re_kabel',6) for k in range(4)]
    # gruen verkleideter Laden am Nachbarhaus, Papierlaterne, dunkle Tafel mit Flammen
    farbe('re_laden','#0c5a30',.38,schmutz=.75); farbe('re_ladenw','#d9dcd6',.4,schmutz=.35)
    for x_ in(-20.9,-23.9): # Pfeiler aus einzelnen Blechtafeln mit Fugen, Sockel und Kante
        for z0,z1 in((.32,1.22),(1.235,2.05),(2.065,2.74)): b.box(x_-.2,-.1,z0,x_+.2,.12,z1,'re_laden')
        b.box(x_-.195,-.1,.3,x_+.195,.113,2.75,'re_schwarz'); b.box(x_-.21,-.1,0,x_+.21,.135,.31,'re_beton'); b.box(x_-.205,.0,.32,x_-.185,.128,2.74,'re_rahmen')
    for k in range(4): b.box(-24.1+.85*k+.005,-.1,2.76,-23.25+.85*k-.005,.2,3.44,'re_laden')
    b.box(-24.12,-.1,3.44,-20.68,.23,3.5,'re_rahmen'); b.box(-24.12,-.1,2.72,-20.68,.23,2.76,'re_rahmen'); b.box(-24.09,-.1,2.76,-20.71,.19,3.44,'re_schwarz')
    b.box(-23.7,-.95,0,-21.1,-.9,2.72,'re_innen'); b.box(-23.7,-.9,-.02,-21.1,.05,.06,'re_beton') # zurueckgesetzter Eingang: Glastuer und Fenster
    for x0,x1 in((-23.68,-22.5),(-22.48,-21.8),(-21.78,-21.12)):
        for u,v,w,q in((x0,.06,x0+.05,2.7),(x1-.05,.06,x1,2.7),(x0,2.63,x1,2.7),(x0,.06,x1,.16)): b.box(u,-.3,v,w,-.24,q,'re_rahmen')
        b.quad((x0,-.27,.1),(x1,-.27,.1),(x1,-.27,2.7),(x0,-.27,2.7),'re_glas')
    for z in(.5,.95,1.4,1.85): b.box(-23.6,-.8,z,-22.55,-.5,z+.02,'re_ladenw'); [b.box(-23.55+.11*k,-.72,z+.02,-23.47+.11*k,-.62,z+.02+R.uniform(.09,.24),R.choice(('re_ladenw','re_laden','re_holz','re_rahmen'))) for k in range(9)]
    b.box(-21.95,-.23,1.0,-21.92,-.19,1.3,'re_rahmen')
    b.box(-20.78,.25,3.55,-20.62,1.0,4.6,'re_laden'); b.box(-20.79,.23,3.53,-20.61,.26,4.62,'re_rahmen'); b.box(-20.79,.99,3.53,-20.61,1.02,4.62,'re_rahmen'); b.tube([(-20.7,0,3.8),(-20.7,.27,3.8)],.02,'re_eisen',6); b.tube([(-20.7,0,4.4),(-20.7,.27,4.4)],.02,'re_eisen',6)
    farbe('re_later','#b98a52',.7,schmutz=.4); O=b.M; b.M=Matrix.Translation((-10.75,.45,2.75)); b.lathe([(0,0),(.09,.0),(.11,.05),(.1,.26),(.13,.28),(.05,.36),(.012,.42),(0,.43)],'re_later',6,smooth=False); b.tube([(0,0,.42),(0,-.1,.95)],.003,'re_kabel',5); b.M=O
    stell(b,'re_haus',.004); flammen(); tafel('re_tafel',(-11.17,.125,2.57),(-13.08,.125,2.57),(-13.08,.125,3.28),(-11.17,.125,3.28),bildmat('re_flammen',HG+'/out/flammen.png',.35))
    try: # grosser dichter Strassenbaum weiter rechts
        T=modell('island_tree_02','1k'); w=[o for o in T if not o.parent]; print('Baum',[(o.name,[round(v,1) for v in o.dimensions]) for o in T][:6])
        o=w[0]; k=6.6/max(1,max(q.dimensions.z for q in T)); r=random.Random(8)
        import bmesh # Stamm und Krone trennen: nur ein Stamm, sonst haengen die Fuesse der Kopien in der Luft
        def teil(m,weg,name):
            q=m.copy(); q.name=name; e=bmesh.new(); e.from_mesh(q); bmesh.ops.delete(e,geom=[f for f in e.faces if (f.material_index==0)==weg],context='FACES'); e.to_mesh(q); e.free(); return q
        gz=o.data; st=o.copy(); st.data=teil(gz,False,'baum_stamm'); bpy.context.scene.collection.objects.link(st); o.data=teil(gz,True,'baum_krone'); bpy.data.meshes.remove(gz)
        for i in range(7): # mehrere Kronen ineinander: dichter Gummibaum wie auf Foto 4
            q=o if i==0 else o.copy()
            if i: bpy.context.scene.collection.objects.link(q); [(lambda c:(bpy.context.scene.collection.objects.link(c),setattr(c,'parent',q)))(c.copy()) for c in o.children]
            q.location=(-27.5+(0 if i==0 else r.uniform(-1.6,1.6)),1.2+(0 if i==0 else r.uniform(-1.,1.4)),-.1+(0 if i==0 else r.uniform(.6,3.2))); q.rotation_mode='XYZ'; q.rotation_euler=(o.rotation_euler.x,o.rotation_euler.y,r.uniform(0,6.3)); q.scale=[k*(1 if i==0 else r.uniform(.85,1.1))]*3
            if i==0: st.location,st.rotation_mode,st.rotation_euler,st.scale=q.location.copy(),'XYZ',q.rotation_euler.copy(),q.scale.copy()
    except Exception as e: print('Baum',e)
    for i,(x,z) in enumerate(((-12.05,5.9),(-16.9,9.4),(-11.2,8.5))):
        V=[o for o in modell('exterior_aircon_unit','1k') if o.type=='MESH']
        for k,o in enumerate(V):
            if k!=(i%len(V)): bpy.data.objects.remove(o); continue
            o.parent=None; o.location=(x,.32,z); o.rotation_euler=(math.pi/2 if False else o.rotation_euler[0],0,math.pi); o.name='re_klima'
if __name__=='__main__':
    leer(); licht(); bauen(); pbr('w','concrete_floor_worn_001',3.); b=MB(); b.box(-30,0,-.3,8,14,0,'w'); stell(b,'w'); kamera((-18.,4.2,1.7),(-22.6,0,2.2),22); bild(HG+'/out/re2.png',800,600,16,2)
