"""python fern_daten.py HAEUSER.json KARTE.json -> ferne_ekbal.json : alles, was man von der Ekbal-Strasse und vom Meer aus nur in der Ferne sieht.
Echte Umrisse und gemessene Hoehen (Google Open Buildings v3 + 2.5D Temporal, CC BY 4.0), Kuestenlinie und Corniche (OpenStreetMap, ODbL). Szenenmeter: x Osten, y Norden."""
import json,os,sys,numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,linemerge
from shapely.validation import make_valid
HG=os.path.dirname(os.path.abspath(__file__)); OX,OZ=2385,-2535; P=lambda r:[(r[i]-OX,OZ-r[i+1]) for i in range(0,len(r),2)]
U=json.load(open(sys.argv[1])); K=json.load(open(sys.argv[2])); rd=lambda c,n=1:[[round(float(a),n),round(float(b),n)] for a,b in c]
a=linemerge([LineString(P(e['p'])) for e in K['e'] if e['c']==1 and len(e['p'])>3]); a=list(a.geoms)
def von(p,q): g=min(a,key=lambda g:min(Point(g.coords[0]).distance(Point(p))+Point(g.coords[-1]).distance(Point(q)),Point(g.coords[0]).distance(Point(q))+Point(g.coords[-1]).distance(Point(p)))); c=list(g.coords); return c if Point(c[0]).distance(Point(p))<Point(c[-1]).distance(Point(p)) else c[::-1]
def glatt(c,st=8.):
    l=LineString(c); n=int(l.length/st); q=np.array([l.interpolate(l.length*i/n).coords[0] for i in range(n+1)]); w=np.ones(7)/7; z=np.r_[q[:1].repeat(3,0),q,q[-1:].repeat(3,0)]; g=np.c_[np.convolve(z[:,0],w,'valid'),np.convolve(z[:,1],w,'valid')]; g[0],g[-1]=q[0],q[-1]; return g
mitte=von((-586,-107),(83,510)) # Fahrbahn auf der Seeseite, Ekbal-Strasse liegt in der Mitte
see=von((-907,-484),(-677,-206))+mitte+von((132,545),(476,912)); land=von((-910,-526),(-648,-214))+von((-557,-111),(60,467))+von((152,519),(310,680))+von((310,680),(562,848))
def seit(c,o):
    c=np.asarray(c); d=np.gradient(c,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); return c+np.c_[-d[:,1],d[:,0]]*o
G=glatt(see); ufer=seit(G,20.); GL=glatt(land)
wasser=Polygon([*ufer,(476,2600),(-3000,2600),(-3000,-526)]).buffer(0); L=unary_union([make_valid(Polygon(P(r[0]))) for r in K['l'] if len(r[0])>7]).buffer(1.5).buffer(-1.5)
vor=L.intersection(wasser); teile=lambda g,m:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>m]
rand=LineString(ufer).buffer(46); mole=teile(vor.difference(rand).buffer(-2).buffer(2),400); sand=teile(vor.intersection(rand).buffer(-3).buffer(3),500)
mole=[q for m in mole for q in teile(m.intersection(Point(-100,350).buffer(620)),400)]
H=[]; K_=LineString(ufer); BU=[]; vs=vor.buffer(-1)
for u in U: # Strandcafes und Kabinen auf der Seeseite
    q=make_valid(Polygon(P(u['p']))).buffer(0)
    if q.geom_type=='Polygon' and 14<q.area<900 and u['h']<14 and vs.contains(q.centroid) and Point(-100,350).distance(q)<700 and K_.distance(q)>1.5: BU.append([max(2.6,min(7.,u['h'])),*[v for c in rd(q.simplify(.5).exterior.coords[:-1]) for v in c]])
for u in U:
    q=make_valid(Polygon(P(u['p']))).buffer(0)
    if q.geom_type!='Polygon' or u['h']<5 or q.area<38: continue
    c=q.centroid; d=K_.distance(c)
    if wasser.contains(c) or d<24 or not(d<330 and Point(-100,350).distance(c)<1050 or Point(0,100).distance(c)<560): continue
    q=q.simplify(.7); H.append([u['h'],*[v for c in rd(q.exterior.coords[:-1]) for v in c]])
json.dump(dict(haeuser=H,buden=BU,ufer=rd(ufer),strasse=[rd(G),rd(GL)],mole=[rd(q.simplify(1.).exterior.coords) for q in mole],sand=[rd(q.simplify(1.).exterior.coords) for q in sand]),open(HG+'/ferne_ekbal.json','w'))
print(len(H),'Haeuser',len(BU),'am Strand, Mole',[round(q.area) for q in mole],'Sand',[round(q.area) for q in sand],os.path.getsize(HG+'/ferne_ekbal.json')//1024,'kB'); M=json.load(open(HG+'/out/meer.json')); print('Abstand zur gebauten Ufermauer',max(K_.distance(Point(p)) for p in M['ufer']))
if len(sys.argv)>3:
    from PIL import Image,ImageDraw
    i=Image.new('RGB',(1000,1000),(120,170,210)); d=ImageDraw.Draw(i); T=lambda q:(500+q[0]*.55,600-q[1]*.55)
    d.polygon([T(q) for q in [*ufer,(476,-600),(-910,-600)]],fill=(225,220,210))
    for q in mole: d.polygon([T(c) for c in q.exterior.coords],fill=(120,110,90))
    for q in sand: d.polygon([T(c) for c in q.exterior.coords],fill=(240,220,150))
    for h in H: d.polygon([T((h[k],h[k+1])) for k in range(1,len(h),2)],fill=(255,max(0,int(230-h[0]*4)),130))
    for l in(G,GL): d.line([T(q) for q in l],fill=(60,60,60),width=4)
    d.line([T(q) for q in M['ufer']],fill=(255,0,0),width=2); i.save(sys.argv[3])
