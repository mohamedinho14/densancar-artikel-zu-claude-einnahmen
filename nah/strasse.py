"""Gehweg aus einzelnen Pflastersteinen im Fischgraet, Bordsteine, staubiger rissiger Asphalt, Rampe, Kleinkram"""
from basis import *
import random,bmesh,numpy as np
from shapely.geometry import Polygon,Point,LineString,box
from shapely.ops import unary_union
from shapely.prepared import prep
from mathutils import noise
GW=1.35; RT=-.14 # Breite des Gehwegs bis Aussenkante Bordstein, Hoehe der Fahrbahn
R=random.Random(11)
def ecke(x0,rich):
    """Gehweg vor einer Hausecke: rich=-1 Haus liegt bei x<x0, rich=1 bei x>x0; schmaler Streifen auch in der Seitenstrasse"""
    r=1.0; s=.95; X=x0-rich*s; far=x0+rich*(10.45 if rich<0 else 22); P=[(far,0),(far,GW)]; P+=[(X+rich*r-rich*r*math.sin(a),GW-r+r*math.cos(a)) for a in [i/12*math.pi/2 for i in range(13)]]; P+=[(X,-16),(x0,-16),(x0,0)]
    return Polygon(P)
def material():
    s=N('st_pflaster'); f=textur('concrete_wall_008','2k'); uv=s.n('ShaderNodeTexCoord').outputs['UV']; a=s.n('ShaderNodeAttribute',attribute_name='ton').outputs['Color']; g=s.n('ShaderNodeTexImage',{'Vector':uv},image=bpy.data.images.load(f['diff'],check_existing=True)).outputs[0]
    c=s.mix(.75,a,s.n('ShaderNodeHueSaturation',{'Color':g,'Saturation':.2,'Value':1.75}).outputs[0],'MULTIPLY'); c=s.mix(.75,c,s.ramp(s.noise(1.1,10,.72),(.35,.34),(.62,.95)),'MULTIPLY'); c=s.mix(.9,c,s.ramp(s.noise(7.,8,.7),(.3,.3),(.47,1.)),'MULTIPLY')
    kg=s.n('ShaderNodeTexVoronoi',{'Vector':s.pos(),'Scale':2.2}).outputs[0]; c=s.mix(s.ma('MULTIPLY',s.ramp(kg,(.035,1.),(.05,0.)),.55),c,h('#3b3733')) # Kaugummi
    b=s.n('ShaderNodeBump',{'Height':s.noise(120.,6,.7),'Strength':.35,'Distance':.002}).outputs[0]; s.p(Base_Color=c,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.noise(14.),.3),.62),Normal=b)
    s=N('st_sand'); c=s.mix(s.noise(3.,9),h('#6f6656'),h('#a3967f')); s.p(Base_Color=s.mix(s.ramp(s.noise(60.,4),(.4,0.),(.6,.5)),c,h('#4a443b')),Roughness=.95,Normal=s.n('ShaderNodeBump',{'Height':s.noise(220.,5),'Strength':.6,'Distance':.003}).outputs[0])
    pbr('st_bord','concrete_wall_008',1.4,ton='#b8a98f',hell=1.15,schmutz=.85,res='2k',fuss=0.); pbr('st_rampe','concrete_floor_worn_001',3.4,ton='#a39c8d',hell=1.2,schmutz=.75)
    # Fahrbahn: heller, vom Staub gebleichter Asphalt, dunklere Fahrspur, Risse, Flicken, Oel
    s=N('st_asphalt'); f=textur('asphalt_04'); g=textur('asphalt_02'); P=s.pos(); mp=s.n('ShaderNodeMapping',{'Vector':P,'Scale':(.33,.33,.33)}).outputs[0]; m2=s.n('ShaderNodeMapping',{'Vector':P,'Scale':(.62,.62,.62),'Rotation':(0,0,.7)}).outputs[0]
    im=lambda p,v,far:s.n('ShaderNodeTexImage',{'Vector':v},image=(lambda i:(None if far else setattr(i.colorspace_settings,'name','Non-Color'),i)[1])(bpy.data.images.load(p,check_existing=True))).outputs[0]
    gr=lambda q,v:s.n('ShaderNodeHueSaturation',{'Color':q,'Saturation':.25,'Value':v}).outputs[0]
    c=s.mix(s.ramp(s.noise(.35,8,.65),(.4,0.),(.6,1.)),gr(im(f['diff'],mp,1),.78),gr(im(g['diff'],m2,1),1.25))
    x=s.n('ShaderNodeSeparateXYZ',{'Vector':P}); y=x.outputs[1]; warp=s.ma('ADD',y,s.ma('MULTIPLY',s.noise(.5,6),1.8)); rand=s.ramp(s.ma('DIVIDE',warp,14.),(.2,.9),(.36,.22),(.72,.16),(.86,.8))
    c=s.mix(1.,c,h('#c9c0ae'),'MULTIPLY'); c=s.mix(s.ma('MULTIPLY',rand,s.ramp(s.noise(1.3,10,.7),(.3,.45),(.65,1.))),c,h('#94886f')) # Staub am Rand
    c=s.mix(.65,c,s.ramp(s.noise(1.6,9,.7,dehn=(.12,1.6,1)),(.35,.62),(.6,1.)),'MULTIPLY') # Reifenspuren laengs
    c=s.mix(s.ramp(s.noise(.8,7,.62,dehn=(1,1,1)),(.7,0.),(.8,.5)),c,h('#38332c')) # Oel
    wv=s.n('ShaderNodeVectorMath',{0:P,1:s.n('ShaderNodeVectorMath',{0:s.n('ShaderNodeTexNoise',{'Vector':P,'Scale':2.6,'Detail':9.}).outputs[1],1:(.42,.42,0)},operation='MULTIPLY').outputs[0]},operation='ADD').outputs[0]
    ri=s.n('ShaderNodeTexVoronoi',{'Vector':wv,'Scale':.55},feature='DISTANCE_TO_EDGE').outputs[0]; wo=s.ramp(s.noise(.28,4),(.46,0.),(.56,1.)); r1=s.ma('MULTIPLY',s.ramp(ri,(.0012,1.),(.0052,0.)),wo); c=s.mix(s.ma('MULTIPLY',r1,.8),c,h('#3d3730')); r2=s.ma('MULTIPLY',s.ramp(s.n('ShaderNodeTexVoronoi',{'Vector':wv,'Scale':2.6},feature='DISTANCE_TO_EDGE').outputs[0],(.004,1.),(.014,0.)),s.ramp(s.noise(.4,4),(.56,0.),(.63,.7))); c=s.mix(r2,c,h('#4a4339')); c=s.mix(.55,c,s.ramp(s.noise(95.,3,.6),(.33,.35),(.6,1.)),'MULTIPLY')
    hh=s.ma('ADD',s.ma('MULTIPLY',im(g['disp'] if 'disp' in g else g['rough'],m2,0),.5),s.ma('MULTIPLY',r1,-1.4)); s.p(Base_Color=c,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.noise(5.),.25),.68),Normal=s.n('ShaderNodeBump',{'Height':hh,'Strength':.55,'Distance':.012}).outputs[0])
def gitter(name,x0,y0,x1,y1,d,z,mat,wo=None):
    nx=int((x1-x0)/d)+1; ny=int((y1-y0)/d)+1; X=np.linspace(x0,x1,nx+1); Y=np.linspace(y0,y1,ny+1); V=[(x,y,z(x,y)) for y in Y for x in X]; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx) if wo is None or wo((X[i]+X[i+1])/2,(Y[j]+Y[j+1])/2)]
    me=bpy.data.meshes.new(name); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); uv=me.uv_layers.new(name='UVMap').data; co=[V[l.vertex_index][:2] for l in me.loops]; uv.foreach_set('uv',[c for q in co for c in q]); me.materials.append(bpy.data.materials[mat]); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
n2=lambda x,y,s=1.:noise.fractal(Vector((x*s,y*s,3.7)),1.,2.,4)
def senke(x,y): return .012*n2(x,y,.35)+.004*n2(x,y,2.)
def bauen():
    material(); G=unary_union([ecke(0,-1),ecke(8,1)]); innen=prep(G.buffer(-.14)); L=.2; B_=.1; farben=['#d9c9b8','#cfbdac','#d6c4b5','#c8b8aa','#dccfbf','#c9b3a2','#bfb2a6']
    V=[];F=[];T=[];UV=[]
    fehlt=[(R.uniform(-10,-1),R.uniform(.2,1.15)) for _ in range(3)]+[(R.uniform(9,28),R.uniform(.2,1.15)) for _ in range(6)]
    def stein(cx,cy,w,d):
        if not innen.contains(Point(cx,cy)) or any(math.dist((cx,cy),q)<R.uniform(.08,.24) for q in fehlt): return
        t=h(R.choice(farben)); k=R.uniform(.82,1.08); t=tuple(k*v for v in t[:3])+(1,); z=senke(cx,cy)*.8+R.gauss(0,.0016); kx,ky=R.gauss(0,.006),R.gauss(0,.006); a=R.gauss(0,.008); g=.0022; u,v=R.random()*4,R.random()*4; f=.006; n0=len(V)
        for (ix,iy,zz) in [(w/2-g,d/2-g,-.05),(w/2-g,d/2-g,-f),(w/2-g-f,d/2-g-f,0)]:
            for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1)):
                x,y=sx*ix,sy*iy; V.append((cx+x*math.cos(a)-y*math.sin(a),cy+x*math.sin(a)+y*math.cos(a),z+zz+x*kx+y*ky)); UV.append((u+x,v+y))
        F.append((n0+8,n0+9,n0+10,n0+11)); T.append(t)
        for r in(0,4):
            for i in range(4): j=(i+1)%4; F.append((n0+r+i,n0+r+j,n0+r+4+j,n0+r+4+i)); T.append(t)
    # Fischgraet: Treppen aus liegenden und stehenden Steinen
    x0,y0,x1,y1=G.bounds
    for i in range(int((x0-1)/B_),int((x1+1)/B_)):
        for j in range(int((y0-1)/B_),int((y1+1)/B_)):
            m=(i-j)%4
            if m==0: stein(i*B_+L/2,j*B_+B_/2,L,B_)
            elif m==3: stein(i*B_+B_/2,j*B_+L/2,B_,L)
    me=bpy.data.meshes.new('st_pflaster'); me.from_pydata(V,[],F); at=me.color_attributes.new('ton','FLOAT_COLOR','CORNER'); q=[]; [q.extend(t*4) for t in T]; at.data.foreach_set('color',q); uv=me.uv_layers.new(name='UVMap').data; uv.foreach_set('uv',[c for l in me.loops for c in UV[l.vertex_index]]); me.materials.append(bpy.data.materials['st_pflaster']); o=bpy.data.objects.new('st_pflaster',me); bpy.context.scene.collection.objects.link(o); print('Steine',len(V)//12)
    pg=prep(G); gitter('st_bett',x0,-6,x1,GW,.06,lambda x,y:senke(x,y)*.8-.0045+.004*n2(x,y,5.)-(.03 if y>GW-.12 else 0),'st_sand',lambda x,y:pg.contains(Point(x,y)))
    # Bordsteine entlang der Aussenkante
    for rich,x_ in((-1,0),(1,8)):
        P=ecke(x_,rich); c=[q for q in P.exterior.coords]; li=LineString(c[1:-3] if c[0][1]<c[1][1] else c); d=.0
        while d<li.length-.3:
            l=min(R.choice((.5,.8,.8,.9)),li.length-d)
            if d+l/2>12 and False: break
            a,b=li.interpolate(d+.006),li.interpolate(d+l-.006); w=math.atan2(b.y-a.y,b.x-a.x); le=a.distance(b); mb=MB(); n=max(2,int(le/.05)); me=bpy.data.meshes.new('st_bord'); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.scale(bm,vec=(le,.13,.3),verts=bm.verts); bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.014,segments=3,affect='EDGES'); bmesh.ops.subdivide_edges(bm,edges=[e for e in bm.edges if e.calc_length()>.06],cuts=5,use_grid_fill=True); sd=R.random()*99
            for v in bm.verts:
                k=noise.fractal(v.co*7+Vector((sd,0,0)),1.,2.,4); kante=max(0,v.co.z/.15)*(.3+.7*(abs(v.co.y)/.065)**2); v.co-=v.co.normalized()*max(0,k-.12)*.07*kante; v.co+=Vector((0,0,.002*k))
            bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); uv=me.uv_layers.new(name='UVMap').data
            for l_ in me.loops: v=me.vertices[l_.vertex_index].co; uv[l_.index].uv=(v.x+sd,v.z+v.y)
            me.materials.append(bpy.data.materials['st_bord']); o=bpy.data.objects.new('st_bord',me); bpy.context.scene.collection.objects.link(o); nx,ny=-math.sin(w),math.cos(w); inn=Point((a.x+b.x)/2+nx*.07,(a.y+b.y)/2+ny*.07); g_=1 if P.contains(inn) else -1; o.location=((a.x+b.x)/2+g_*nx*.065,(a.y+b.y)/2+g_*ny*.065,-.146+R.gauss(0,.005)); o.rotation_euler=(R.gauss(0,.012),R.gauss(0,.006),w); d+=l
    strin=prep(G.buffer(-.09)); gitter('st_strasse',-32,-22,42,11.2,.12,lambda x,y:RT+senke(x,y)*1.6-.02*math.exp(-((y-GW-.25)/.3)**2)*(y>GW-.2),'st_asphalt',lambda x,y:not strin.contains(Point(x,y)) and(y>-.5 or 0<x<8))
    # Rampe rechts: Beton laeuft auf die Fahrbahn aus, davor das aufgebrochene Loch
    def rampe(x,y):
        t=min(1,max(0,(y-.2)/2.9)); loch=max(0,1-((x+14.6)**2/.16+(y-2.)**2/.09)); u=min(1,max(0,min(-10.4-x,x+20)/1.3)); st=min(1,max(0,(y-GW+.12)/.12)); t=t*t*(3-2*t)*u+st*(1-u); return -.002+(RT+.012)*t+.006*n2(x,y,1.5)-.12*min(1,loch*2.5)-(.05 if y>2.95+.5*n2(x,0,1.2) or y>GW and -10.4-x<.3+.5*n2(0,y,1.4) else 0)
    gitter('st_rampe',-20,0,-10.4,3.4,.04,rampe,'st_rampe')
    # Einbahnschild an der Ecke
    farbe('st_rot','#b3161c',.35,schmutz=.35); farbe('st_weiss','#e6e4de',.4,schmutz=.35); farbe('st_mast','#a5a9a8',.42,.6,schmutz=.5); b=MB(); b.tube([(.6,-1.65,-.1),(.61,-1.65,2.75)],.028,'st_mast',14); O=b.M; b.M=Matrix.Translation((.63,-1.6,2.45))@Matrix.Rotation(-.7,4,'Z')@Matrix.Rotation(-math.pi/2,4,'X'); b.lathe([(0,0),(.3,0),(.302,.004),(.3,.006),(0,.006)],'st_rot',40,smooth=False); b.box(-.22,-.05,.0065,.22,.05,.008,'st_weiss'); b.M=O; stell(b,'st_schild',0)
    kleinkram()
def kleinkram():
    farbe('st_sack','#e9e8e6',.38,schmutz=.25); farbe('st_eimer','#c9c6bd',.45,schmutz=.7); farbe('st_draht','#5c4a3c',.7,schmutz=.6)
    b=MB(); b.lathe([(.0,.0),(.105,.0),(.135,.3),(.142,.3),(.142,.315),(.13,.315),(.105,.02),(0,.02)],'st_eimer',28); o=stell(b,'st_eimer',0); o.location=(-15.35,2.75,RT); o.rotation_euler=(.03,-.04,0)
    try:
        for o in modell('trashbag','2k'):
            if o.type=='MESH' and not o.parent: o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(bpy.data.materials['st_sack']); o.location=(-15.0,2.75,RT); o.scale=[.55*k for k in o.scale]; o.name='st_sack'
    except Exception as e: print('Sack',e)
    b=MB(); [b.tube([(-14.6+.32*math.sin(i*1.7+k)*(k/9),2.05+.2*math.cos(i*2.3+k)*(k/9),RT+.02+.05*math.sin(k+i)) for k in range(10)],.004,'st_draht',5) for i in range(9)]; stell(b,'st_draht',0)
    # Papier, Kippen, Kiesel, Laub entlang Bord und Hauswand
    farbe('st_pap','#d8d4c8',.8,schmutz=.5); farbe('st_kippe','#c9a46a',.8,schmutz=.3); farbe('st_blatt','#6d5a34',.8,schmutz=.4); farbe('st_kies','#8f8778',.9,schmutz=.4); b=MB()
    for i in range(1500):
        x=R.uniform(-19,30); u=R.random(); y,z=(R.uniform(.02,.12),0) if u<.25 else (GW+abs(R.gauss(0,.28))+.02,RT-.015) if u<.8 else (R.uniform(.1,1.2),.001) if u<.88 else (R.uniform(2.1,10),RT)
        if .0<x<8 and y<GW: continue
        if -20<x<-10.35 and y<3.4: continue
        O=b.M; b.M=Matrix.Translation((x,y,z+senke(x,y)+.002))@Matrix.Rotation(R.uniform(0,6.3),4,'Z'); k=R.random()
        if k<.5: r=R.uniform(.003,.013); b.lathe([(0,-r*.3),(r,.2*r),(r*.7,r*.8),(0,r)],'st_kies',6,smooth=True)
        elif k<.72: b.M=b.M@Matrix.Rotation(math.pi/2,4,'Y')@Matrix.Translation((-.004,0,0)); b.lathe([(0,0),(.0038,0),(.0038,.024),(0,.024)],'st_kippe',7)
        elif k<.92: l=R.uniform(.012,.035); q=R.uniform(.003,.012); b.add([(-l,0,0),(0,-l*.4,q),(l,0,.001),(0,l*.4,q)],[(0,1,2,3)],'st_blatt')
        else: l=R.uniform(.02,.06); w=l*R.uniform(.5,1); v=[(sx*l,sy*w,R.uniform(0,.018)) for sx,sy in((-1,-1),(0,-1),(1,-1),(1,1),(0,1),(-1,1))]; b.add(v,[(0,1,4,5),(1,2,3,4)],'st_pap')
        b.M=O
    stell(b,'st_klein',0)
if __name__=='__main__':
    leer(); licht(); bauen(); pbr('w','plastered_wall_04',3.); b=MB(); b.box(-30,-.4,-.3,0,0,5,'w'); b.box(8,-.4,-.3,40,0,5,'w'); stell(b,'w'); import time; t=time.time()
    kamera((13.5,4.6,1.9),(10.2,.6,-.2),26); bild(HG+'/out/st_a.png',640,460,24,2) if 'a' in sys.argv else 0; kamera((-9.5,5.,2.),(-15,1.5,0),26); bild(HG+'/out/st_b.png',640,460,24,2) if 'b' in sys.argv else 0
