"""Szene zusammensetzen. Aufruf: python build.py -> out/corniche.blend"""
import math, random, sys, os, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from city import *
import cars2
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
def fanpalm(b,seed):
    r=random.Random(seed); ht=r.uniform(1.6,2.6); b.tube([(0,0,ht*i/9) for i in range(10)],[.2+(.03 if i%2 else -.01) for i in range(10)],'trunk',11)
    for k in range(34):
        a=k*2.399; el=1.35-1.9*k/34; L=r.uniform(.8,1.15); o=Vector((0,0,ht)); d=Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el))); q=o+d*L; mt='leaf_dead' if k>31 else 'leaf'; b.tube([o,q],[.018,.01],mt,4); s_=Vector((-math.sin(a),math.cos(a),0)); u=s_.cross(d)
        for i in range(19): t=(i-9)/9*1.75; e=(d*math.cos(t)+s_*math.sin(t)).normalized(); w=s_.cross(e).normalized()*.0+(s_*math.cos(t)-d*math.sin(t))*.028; m=q+e*.42+u*.02; tip=q+e*.78+Vector((0,0,-.13)); b.add([q,m-w,tip,m+w],[(0,1,2,3)],mt)
def cone(b): b.box(-.19,-.19,0,.19,.19,.04,'black'); b.lathe([(.14,.04),(.1,.27)],'cone',14); b.lathe([(.1,.27),(.075,.42)],'kerb_a',14); b.lathe([(.075,.42),(.03,.7),(0,.7)],'cone',14)
def bench(b):
    for x in(-.75,.75): b.box(x-.06,-.25,0,x+.06,.25,.42,'concrete')
    for y in(-.2,-.07,.06,.19): b.box(-.95,y-.05,.42,.95,y+.05,.46,'wood_brown')
    for z in(.6,.75): b.cbox(0,-.27,z,1.9,.03,.1,'wood_brown',rx=.12)
    [b.cbox(x,-.27,.6,.05,.04,.45,'iron',rx=.12) for x in(-.75,.75)]
def block(b,seed):
    r=random.Random(seed); s=[r.uniform(.8,1.15) for _ in range(3)]; b.box(-s[0],-s[1],-s[2]*.8,s[0],s[1],s[2]*.8,'seawall')
def main():
    t0=time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); mats.build(); sc=bpy.context.scene; C=City(); r=C.r
    E,road,mainr,land=layers(); V=box(-330,-190,380,330); road=road.intersection(V.buffer(250)); land=land.intersection(V.buffer(300))
    sq=[Polygon(P(a['r'][0]),[P(q) for q in a['r'][1:]]).buffer(0) for a in D['a'] if a['k'] in(1,3)]; green=unary_union(sq).difference(road.buffer(1)).intersection(land)
    foot=unary_union([l.buffer(1.6) for c,w,l in E if c>=10 and c<15]); green=green.difference(foot).buffer(-.3)
    med=unary_union([road.buffer(7).buffer(-7)]).difference(road.buffer(.05)); kerb=road.buffer(.28).difference(road).intersection(land); pav=land.difference(road.buffer(.28)).difference(green)
    north=LineString(sorted([p for p in land.exterior.coords if -460<p[0]<430 and p[1]>-200 and p[1]<345 and not(abs(p[1])>340)],key=lambda p:p[0])).simplify(.8); prom=north.buffer(24).intersection(pav); pav=pav.difference(prom)
    g=MB(); tri(g,road.intersection(land.buffer(-.1)),0,'asphalt'); tri(g,pav,KERB,'paving'); tri(g,prom,KERB,'promenade'); tri(g,green,KERB+.05,'grass')
    # Bordstein, schwarz-weiss
    for ring in [r_ for q in getattr(road,'geoms',[road]) for r_ in [q.exterior,*q.interiors]]:
        L=LineString(ring.coords); 
        if not L.intersects(V): continue
        n=int(L.length/.9)
        for i in range(n):
            a,b_=L.interpolate(i*.9),L.interpolate((i+1)*.9-.012); d=Vector((b_.x-a.x,b_.y-a.y))
            if d.length<.3 or not V.contains(a): continue
            nx=Vector((-d.y,d.x)).normalized()*.28
            if road.contains(Point((a.x+b_.x)/2+nx.x,(a.y+b_.y)/2+nx.y)): nx=-nx
            A,B=Vector((a.x,a.y)),Vector((b_.x,b_.y)); v=[A,B,B+nx,A+nx]
            if (B-A).cross(nx)<0: v=v[::-1]
            w=[(p.x,p.y,z) for z in(0,KERB+.012) for p in v]; g.add(w,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'kerb_a' if i%2 else 'kerb_b')
    # Fahrbahnmarkierung
    from shapely.ops import linemerge
    mm=linemerge(mainr); mm=[l for l in getattr(mm,'geoms',[mm]) if l.length>60]
    for l in mm:
        for off,dash in((-1.75,1),(1.75,1),(-5.05,0),(5.05,0)):
            o=l.offset_curve(off); s=0 
            while s<o.length-3.2:
                a,m_=s,s+(3 if dash else 3.02); pa=[o.interpolate(a+(m_-a)*q/2) for q in range(3)]; s+=9 if dash else 3
                if not V.contains(pa[1]): continue
                q=LineString(pa).buffer(.065,cap_style=2); tri(g,q.intersection(road),.006,'paint')
    for cx,cy in((8,-3.),):
        for l in mm:
            s=l.project(Point(cx,cy)); p=l.interpolate(s); q=l.interpolate(s+1); d=Vector((q.x-p.x,q.y-p.y)).normalized(); nn=Vector((-d.y,d.x))
            if abs(p.y-cy)<30: [tri(g,LineString([(p.x+nn.x*k*1.0-d.x*1.8,p.y+nn.y*k*1.0-d.y*1.8),(p.x+nn.x*k*1.0+d.x*1.8,p.y+nn.y*k*1.0+d.y*1.8)]).buffer(.25,cap_style=2).intersection(road),.007,'paint') for k in range(-5,6)]
    C.big.append((g.mesh('boden',0),(1,1,1,1)))
    # Ufermauer
    w=MB(); co=list(north.coords); 
    prof=[(-.55,KERB-.1),(-.55,.86),(-.62,.9),(-.62,1.04),(.12,1.04),(.12,.9),(.03,.86),(.1,-3.2)]; k=len(prof); v=[]
    for i,p in enumerate(co):
        d=(Vector(co[min(i+1,len(co)-1)])-Vector(co[max(i-1,0)])).normalized(); nn=Vector((-d.y,d.x)); v+=[(p[0]+nn.x*o,p[1]+nn.y*o,z) for o,z in prof]
    w.add(v,[(i*k+j+1,i*k+j,(i+1)*k+j,(i+1)*k+j+1) for i in range(len(co)-1) for j in range(k-1)],'seawall'); C.big.append((w.mesh('ufermauer',.0),(1,1,1,1)))
    M=modules.build()
    for i in range(3): b=MB(); palm(b,i); M[f'PALM_{i}']=(b,0); b=MB(); block(b,i); M[f'BLOCK_{i}']=(b,.09)
    b=MB(); lamp(b); M['LAMP']=(b,.006); b=MB(); bench(b); M['BENCH']=(b,.005)
    b=MB(); lamp2(b); M['LAMP2']=(b,0); b=MB(); cone(b); M['CONE']=(b,0)
    for i in range(2): b=MB(); fanpalm(b,i); M[f'FAN_{i}']=(b,0)
    for k,v in(('TAXI','taxi'),('HATCH','hatch'),('SEDAN','sedan'),('MICRO','micro')): M['CAR_'+k]=(cars2.car(v),0)
    s=0
    while s<north.length:
        p=north.interpolate(s); q=north.interpolate(min(north.length,s+.5)); d=Vector((q.x-p.x,q.y-p.y)).normalized(); nn=Vector((-d.y,d.x)); a=math.atan2(d.y,d.x)
        if V.buffer(60).contains(p):
            for row in range(3): dd=1.6+row*1.9+r.uniform(-.3,.3); C.put(f'BLOCK_{r.randrange(3)}',0,0,0,M=Matrix.Translation((p.x+nn.x*dd,p.y+nn.y*dd,-.95-row*.55+r.uniform(-.2,.2)))@Matrix.Rotation(a+r.uniform(-.5,.5),4,'Z')@Matrix.Rotation(r.uniform(-.45,.45),4,'X')@Matrix.Rotation(r.uniform(-.4,.4),4,'Y'))
        s+=2.0
    s=6
    while s<north.length: 
        p=north.interpolate(s); q=north.interpolate(min(north.length,s+.5)); d=Vector((q.x-p.x,q.y-p.y)).normalized(); nn=Vector((-d.y,d.x)); a=math.atan2(d.y,d.x)
        if V.contains(p): C.put('BENCH',p.x-nn.x*5,p.y-nn.y*5,KERB,a+math.pi*0)
        s+=17
    # Mittelstreifen: Palmen und Laternen; Autos auf beiden Fahrbahnen
    med=[]; hull=shapely.concave_hull(unary_union([Point(p) for l in mm for p in l.segmentize(3).coords if V.contains(Point(p))]),.2) if 0 else None
    nl=[l for l in mm if l.length>60]; allp=unary_union(nl); s=0
    for l in sorted(nl,key=lambda l:-l.length):
        s=0
        while s<l.length:
            p=l.interpolate(s); q0=l.interpolate(min(l.length,s+.5)); s+=9
            if not V.contains(p): continue
            d=Vector((q0.x-p.x,q0.y-p.y)); 
            if d.length<.1: continue
            d.normalize(); nn=Vector((-d.y,d.x))
            for sd in(-1,1):
                ray=LineString([(p.x+nn.x*sd*4,p.y+nn.y*sd*4),(p.x+nn.x*sd*32,p.y+nn.y*sd*32)]); hit=ray.intersection(allp)
                if hit.is_empty: continue
                q=getattr(hit,'geoms',[hit])[0]; m=Point((p.x+q.x)/2,(p.y+q.y)/2)
                if road.contains(m) or any(m.distance(k)<6.5 for k in med): continue
                med.append(m); j=len(med)
                if j%4==0: C.put('LAMP',m.x,m.y,KERB,math.atan2(nn.y,nn.x))
                else: C.put(f'PALM_{j%3}',m.x,m.y,KERB,r.uniform(0,6),(1,1,1,1),r.uniform(.8,1.12))
    print('Mittelstreifen',len(med))
    pc=lambda c:mats.h(c); COL=['#d9d9d6','#d9d9d6','#8d9196','#2b2d31','#7a1c1c','#1f3c63','#b9b3a4','#5b6b5a']
    for l in nl:
        for off in(-4.1,-1.5,1.4,4.0):
            o=l.offset_curve(off); s=r.uniform(3,14)
            while s<o.length-4:
                p=o.interpolate(s); q=o.interpolate(s+.5); s+=r.choice((6.2,7,8.5,11,15,22)); lat=r.uniform(-.45,.45); d_=Vector((q.x-p.x,q.y-p.y)).normalized(); p=Point(p.x-d_.y*lat,p.y+d_.x*lat); q=Point(p.x+d_.x,p.y+d_.y)
                if p.distance(Point(-88.5,-46.9))<6.5 or p.distance(Point(-79,-31.6))<5: continue
               
                if not V.contains(p) or not road.buffer(-1).contains(p): continue
                k=r.choice(('TAXI','TAXI','TAXI','HATCH','SEDAN','SEDAN','SEDAN','MICRO')); C.put('CAR_'+k,p.x,p.y,.0,math.atan2(q.y-p.y,q.x-p.x)+r.uniform(-.055,.055),pc('#111112') if k=='TAXI' else pc('#e4e2da') if k=='MICRO' else pc(r.choice(COL)))
    k=0
    for l in nl:
        for sd in(-1,1):
            o=l.offset_curve(sd*8.2); s=5
            while s<o.length-3:
                p=o.interpolate(s); q=o.interpolate(s+.5); s+=r.uniform(7,16); k+=1
                if V.contains(p) and pav.buffer(-.8).contains(p) and not any(p.distance(m)<9 for m in med): C.put(r.choice(('PH_metal_trash_can','PH_power_box_01','PH_shrub_01','PH_concrete_road_barrier','PH_metal_trash_can')),p.x,p.y,KERB,math.atan2(q.y-p.y,q.x-p.x)+(math.pi if sd>0 else 0))
    cp=Polygon(P([h_ for h_ in D['b'] if abs(sum(h_['p'][0::2])/len(h_['p'])*2+4909)<8 and abs(sum(h_['p'][1::2])/len(h_['p'])*2-2970)<8][0]['p'])); rg=LineString(cp.exterior.coords).parallel_offset(3.2,'right') if 0 else cp.buffer(3.2,join_style=2).exterior; s=0; j=0
    while s<rg.length:
        p=rg.interpolate(s); q=rg.interpolate(s+.3); s+=5.2; j+=1
        if pav.contains(p): C.put('LAMP2' if j%4==0 else f'FAN_{j%2}',p.x,p.y,KERB,math.atan2(q.y-p.y,q.x-p.x))
    C.put('CAR_HERO',-88.5,-46.9,0.,math.radians(17.5))
    # Haeuser
    n=0
    for i,h_ in enumerate(D['b']):
        pg=Polygon(P(h_['p'])).buffer(0); 
        if pg.geom_type!='Polygon' or not V.intersects(pg) or pg.area<60: continue
        ce=pg.centroid; dist=pg.distance(mainr); cel=abs(ce.x+109)<8 and abs(ce.y+90)<8; rr=random.Random(i*7+1); cla=cel or rr.random()<(.62 if dist<70 else .4)
        if dist>190: continue
        if cel: cecil(C,list(pg.exterior.coords)[:-1]); n+=1; continue
        fl=6 if cel else max(1,min(h_['f']-1,rr.randint(5,8) if cla else rr.randint(8,12))); building(C,list(pg.exterior.coords)[:-1],'classic' if cla else 'modern',fl,mainr,15 if cel else None,2 if dist<75 else 1,i); n+=1
    fp=unary_union([Polygon(P(h_['p'])).buffer(0) for h_ in D['b']]); pl=unary_union([Polygon(P(a['r'][0])).buffer(0) for a in D['a']]).buffer(3); gap=land.intersection(V.buffer(40)).difference(road.buffer(3.6)).difference(fp.buffer(.6)).difference(pl).difference(north.buffer(45)).buffer(-7).buffer(6.6,join_style=2); m=0
    for g_ in getattr(gap,'geoms',[gap]):
        if g_.area<150: continue
        c_=list(g_.minimum_rotated_rectangle.exterior.coords); a_=max(range(4),key=lambda i:math.dist(c_[i],c_[i+1])); A,B=Vector(c_[a_]),Vector(c_[a_+1]); L=(B-A).length; u=(B-A)/L; vv=Vector((-u.y,u.x)); k=max(1,round(L/26))
        for j in range(k):
            pt=[A+u*L*j/k-vv*200,A+u*L*(j+1)/k-vv*200,A+u*L*(j+1)/k+vv*200,A+u*L*j/k+vv*200]; pc_=g_.intersection(Polygon([tuple(p) for p in pt]))
            for q in getattr(pc_,'geoms',[pc_]):
                if q.geom_type!='Polygon' or q.area<140: continue
                q=Polygon(q.exterior).simplify(1.5); dist=q.distance(mainr); 
                if q.geom_type!='Polygon' or q.area<140 or dist>190 or dist<9: continue
                m+=1; rr=random.Random(900+m); cla=rr.random()<.55; building(C,list(q.exterior.coords)[:-1],'classic' if cla else 'modern',rr.randint(4,7) if cla else rr.randint(6,10),mainr,None,2 if dist<75 else 1,900+m)
    print('ergaenzt',m); F=json.load(open(H+'/far.json')); f=MB(); fv=[]; rr=random.Random(5)
    for h_ in F['b']:
        pg=Polygon(P(h_['p'])).buffer(0)
        if pg.geom_type!='Polygon' or pg.area<30 or (V.intersects(pg) and pg.distance(mainr)<190) : continue
        pg=shapely.geometry.polygon.orient(pg.simplify(.5)); co=list(pg.exterior.coords)[:-1]; n_=len(co); z=max(1,h_['f'])*3.2+1; f.add([(x,y,0) for x,y in co]+[(x,y,z) for x,y in co],[(i,(i+1)%n_,n_+(i+1)%n_,n_+i) for i in range(n_)]+[tuple(range(n_,2*n_))],'farwall'); fv+=[mats.h(rr.choice(C_CL+C_MO))]*(2*n_)
    fl_=unary_union([Polygon(P(l[0]),[P(q) for q in l[1:]]).buffer(0) for l in F['l']]).difference(V.buffer(300).intersection(land)); tri(f,fl_,-.02,'paving'); fv+=[(.5,.5,.5,1)]*(len(f.v)-len(fv)); me=f.mesh('ferne_stadt',0); at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); at.data.foreach_set('color',[x for c in fv[:len(me.vertices)] for x in c]); C.big.append((me,(1,1,1,1)))
    SI=[i for i,t in enumerate(C.inst) if t[0].startswith('SIGN_') and t[0]!='SIGN_15']; ok=0; far=[]
    for j,sh_ in enumerate(signs.SHOPS):
        i=min(SI,key=lambda i:(C.inst[i][1].translation.x-sh_[0])**2+(C.inst[i][1].translation.y-sh_[1])**2); dd=math.dist(C.inst[i][1].translation[:2],sh_[:2])
        if dd<40: C.inst[i]=(f'SIGN_{16+j:02}',*C.inst[i][1:]); SI.remove(i); ok+=1
        else: far.append((sh_[2],round(dd)))
    print('echte Laeden gesetzt',ok,'zu weit',far)
    print('Haeuser',n,'Instanzen',len(C.inst),round(time.time()-t0))
    # nach Blender
    ME={k:b.mesh(k,bv) for k,(b,bv) in M.items() if k!='AC'}
    for k in list(ME):
        if k.startswith('CAR_'):
            me=ME[k]; me.set_sharp_from_angle(angle=.7); o=bpy.data.objects.new('t',me); sc.collection.objects.link(o); w_=o.modifiers.new('w','WEIGHTED_NORMAL'); w_.keep_sharp=True; w_.weight=80; ME[k]=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o)
    import props; ME.update(props.load())
    col=bpy.data.collections.new('Stadt'); sc.collection.children.link(col)
    for me,c in C.big: o=bpy.data.objects.new(me.name,me); o.color=c; col.objects.link(o)
    ci=bpy.data.collections.new('Bauteile'); sc.collection.children.link(ci)
    for i,(m,mx,c) in enumerate(C.inst): o=bpy.data.objects.new(f'{m}.{i}',ME[m]); o.matrix_world=mx; o.color=c; ci.objects.link(o)
    # Meer
    bpy.ops.mesh.primitive_plane_add(size=9000,location=(0,3000,-3.3)); sea=bpy.context.object; sea.name='meer_fern'; sea.data.materials.append(bpy.data.materials['sea'])
    bpy.ops.mesh.primitive_plane_add(location=(0,0,-2.0)); o=bpy.context.object; o.name='meer'; m=o.modifiers.new('o','OCEAN'); m.geometry_mode='GENERATE'; m.resolution=16; m.viewport_resolution=16; m.spatial_size=110; m.size=1.; m.repeat_x=9; m.repeat_y=6; m.wave_scale=.45; m.wave_scale_min=.05; m.wind_velocity=6; m.choppiness=1.1; m.random_seed=3; o.location=(-500,-190,-1.9); o.data.materials.append(bpy.data.materials['sea']); 
    # Himmel, Sonne
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; t=wd.node_tree; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); en=t.nodes.new('ShaderNodeTexEnvironment'); en.image=bpy.data.images.load(H+'/tex/ph/kloppenheim_06_puresky_4k.hdr'); t.links.new(tc.outputs['Generated'],mp.inputs[0]); t.links.new(mp.outputs[0],en.inputs[0]); bg=[x for x in t.nodes if x.type=='BACKGROUND'][0]; t.links.new(en.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.62
    AZ=math.radians(168); mp.inputs['Rotation'].default_value=(0,0,-(AZ-math.radians(180-360*.612+360*0)) ) # Sonne im Foto auf AZ drehen
    su=bpy.data.lights.new('sonne','SUN'); su.energy=5.2; su.color=(1,.83,.62); su.angle=math.radians(.6); so=bpy.data.objects.new('sonne',su); sc.collection.objects.link(so); el=math.radians(19); so.rotation_euler=Vector((-math.cos(AZ)*math.cos(el),-math.sin(AZ)*math.cos(el),-math.sin(el))).to_track_quat('-Z','Y').to_euler()
    sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=48; c.use_denoising=True; c.max_bounces=6; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; c.caustics_reflective=c.caustics_refractive=False; sc.render.use_persistent_data=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
    os.makedirs(H+'/out',exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=H+'/out/corniche.blend',compress=True); print('fertig',round(time.time()-t0))
if __name__=='__main__': main()
