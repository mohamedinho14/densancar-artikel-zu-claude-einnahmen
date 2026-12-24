import pyarrow.parquet as pq, collections as C, shapely, numpy as np, json, base64, struct, hashlib, re
from shapely import affinity, STRtree
from shapely.geometry import box, Polygon, Point
OUT='data/'
LON,LAT,MX,MY=29.95,31.2275,95200.,110870.; T=320.
def proj(g): return shapely.transform(g,lambda c:np.stack([(c[:,0]-LON)*MX,-(c[:,1]-LAT)*MY],1))
def P(lon,lat): return ((lon-LON)*MX,-(lat-LAT)*MY)
r=lambda n:pq.read_table(f'raw/{n}.parquet').to_pylist()
def geo(R): return proj(shapely.make_valid(shapely.force_2d(shapely.from_wkb([x['geometry'] for x in R]))))
nm=lambda x:(x.get('names') or {}).get('primary')
en=lambda x:dict((x.get('names') or {}).get('common') or []).get('en')
W,E=(29.865-LON)*MX,(30.035-LON)*MX; N,S=-(31.300-LAT)*MY,-(31.155-LAT)*MY
world=box(W,N,E,S); print('world',world.bounds)
def polys(g):
    if g.is_empty: return []
    if g.geom_type=='Polygon': return [g]
    return [q for p in getattr(g,'geoms',[]) for q in polys(p)]
# ---------- roads
SEG=r('segment'); G=geo(SEG)
WID={'motorway':11,'trunk':11,'primary':10,'secondary':9,'tertiary':8,'residential':6,'unclassified':6.5,'living_street':5,'service':4.5,'unknown':5,'pedestrian':5,'footway':2.5,'path':2,'steps':3,'track':4,'tram':3,'standard_gauge':3.4}
CLS=['motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','service','unknown','pedestrian','footway','path','steps','track','tram','standard_gauge']
names=[['','']]; nidx={}
use=C.Counter(); segs=[]
for s,g in zip(SEG,G):
    if g.geom_type!='LineString' or not g.intersects(world): continue
    c=s['class']
    if s['subtype']=='rail' and c=='unknown': c='tram' if 'ترام' in (nm(s) or '') else 'standard_gauge'
    if c not in WID: continue
    pts=[(round(x*4),round(y*4)) for x,y in g.coords]; q=[pts[0]]
    for p in pts[1:]:
        if p!=q[-1]: q.append(p)
    if len(q)<2: continue
    segs.append((s,c,q))
    for p in set(q): use[p]+=1
edges=[]
for s,c,q in segs:
    fl=0
    for a in s['access_restrictions'] or []:
        w=a.get('when') or {}
        if a['access_type']=='denied' and w.get('heading') and not w.get('mode') and not w.get('vehicle'): fl|=1 if w['heading']=='backward' else 2
    if fl==3: fl=0
    n=nm(s); w=WID[c]
    if n=='طريق الجيش': w=13
    elif fl==0 and c in('trunk','primary'): w=13
    k=0
    if n:
        e=en(s) or ''
        if n not in nidx: nidx[n]=len(names); names.append([n,e])
        k=nidx[n]
    br=False
    for f in s['road_flags'] or []:
        if 'is_bridge' in (f.get('values') or []): br=True
        if 'is_tunnel' in (f.get('values') or []): br=br
    cur=[q[0]]
    for i,p in enumerate(q[1:],1):
        cur.append(p); L=sum(np.hypot(cur[j+1][0]-cur[j][0],cur[j+1][1]-cur[j][1]) for j in range(len(cur)-1))/4
        if i==len(q)-1 or use[p]>1 or L>400 or len(cur)>200:
            edges.append((CLS.index(c),fl|(4 if br else 0),w,k,cur)); cur=[p]
print('edges',len(edges),'names',len(names))
eb=bytearray()
for c,fl,w,k,p in edges:
    p=[(min(32767,max(-32768,x)),min(32767,max(-32768,y))) for x,y in p]
    eb+=struct.pack('<BBBBH',len(p),c,fl,int(w*10),k); eb+=np.array(p,'<i2').tobytes()
    if len(eb)%2: eb+=b'\0'
lines=[shapely.LineString(np.array(p)/4) for *_,p in edges]
drv=[i for i,e in enumerate(edges) if e[0]<=9 or e[0]>=15]
rb=shapely.buffer(np.array([lines[i] for i in drv]),[edges[i][2]/2+(1.3 if edges[i][0]<8 else .3) for i in drv],quad_segs=2)
rt=STRtree(rb)
# ---------- areas
wa=r('water'); wg=geo(wa); la=r('land'); lg=geo(la); lu=r('land_use'); ug=geo(lu); inf=r('infrastructure'); ig=geo(inf)
sea=shapely.union_all([g.intersection(world) for x,g in zip(wa,wg) if x['subtype'] in('ocean',) or x['class']=='bay' and g.geom_type.endswith('Polygon')])
fresh=shapely.union_all([g.intersection(world) for x,g in zip(wa,wg) if x['subtype'] in('lake','canal','reservoir','pond','water') and g.geom_type.endswith('Polygon') and g.area>60])
pier=shapely.union_all([g if g.geom_type.endswith('Polygon') else g.buffer(3.5 if x['class']=='breakwater' else 2,quad_segs=2) for x,g in zip(inf,ig) if x['class'] in('pier','breakwater')])
water=shapely.make_valid(sea.union(fresh).difference(pier)).simplify(.8)
land=shapely.make_valid(world.difference(water))
land=shapely.union_all([p for p in polys(land) if p.area>40])
print('land km2',land.area/1e6,'sea',sea.area/1e6)
AT={'grass':1,'garden':1,'park':1,'village_green':1,'meadow':1,'grassland':1,'wood':1,'forest':1,'scrub':1,'wetland':1,'zoo':1,'beach':2,'sand':2,'pitch':3,'playground':4,'pedestrian':4,'cemetery':5,'farmland':6,'farmyard':6,'construction':7,'brownfield':7,'landfill':7,'industrial':8,'military':8,'swimming_pool':9,'track':3}
areas=[]
for R,Gs in((lu,ug),(la,lg),(wa,wg)):
    for x,g in zip(R,Gs):
        k=AT.get(x['class'])
        if k is None: continue
        for p in polys(g): 
            if p.area>15: areas.append((k,p))
areas+= [(4,g) for x,g in zip(inf,ig) if x['class']=='parking' and g.geom_type=='Polygon']
order={8:0,7:1,6:2,5:3,1:4,2:5,4:6,3:7,9:8}; areas.sort(key=lambda a:(order[a[0]],-a[1].area))
# ---------- landmarks
LM={'qaitbay':(29.88539,31.21374,48),'library':(29.90915,31.20885,82),'montaza':(30.0157,31.2885,45),'mursi':(29.88235,31.20555,34),'qaed':(29.9039,31.20327,22),'pompey':(29.8964,31.1825,45),'roman':(29.90407,31.19466,32),'soldier':(29.8953,31.2002,20),'stadium':(29.9133,31.1969,110),'misr':(29.9045,31.1926,0),'zaghloul':(29.8994,31.2012,0),'stanley':(29.9490,31.2355,0),'sanstefano':(29.96676,31.24553,0),'rastin':(29.8655,31.2005,0)}
lmp={k:P(a,b) for k,(a,b,_) in LM.items()}
# ---------- buildings
B=r('building'); bg=geo(B); 
keep=[(i,max(polys(g),key=lambda p:p.area)) for i,g in enumerate(bg) if polys(g)]
gi=np.array([k[1] for k in keep],object)
q=rt.query(gi,predicate='intersects'); hit=C.defaultdict(list)
for a,b in q.T: hit[a].append(b)
coast=sea.boundary
Bp=[p for p in r('place')]; pg=geo(Bp)
mosq=[g for p,g in zip(Bp,pg) if p['basic_category']=='muslim_place_of_worship']; mt=STRtree(mosq)
allp=STRtree(list(pg)); dens=np.array([len(x) for x in [allp.query(g.buffer(18)) for g in gi]])
res=[]; drop=0; cent=shapely.centroid(gi); cd=shapely.distance(cent,coast)
ind=STRtree([p for k,p in areas if k==8]); inh=set(ind.query(cent,predicate='within')[0].tolist())
near=C.Counter(); bt=STRtree(gi)
nb=C.Counter(bt.query(cent,predicate='dwithin',distance=60)[0].tolist())
for j,(i,g) in enumerate(keep):
    c=cent[j]
    if any(rr and (c.x-lmp[k][0])**2+(c.y-lmp[k][1])**2<rr*rr for k,(_,_,rr) in LM.items()): drop+=1; continue
    if j in hit:
        g=g.difference(shapely.union_all([rb[h] for h in hit[j]])); ps=polys(g)
        if not ps: drop+=1; continue
        g=max(ps,key=lambda p:p.area)
        g=g.buffer(-.4,join_style=2).buffer(.4,join_style=2); ps=polys(g)
        if not ps: drop+=1; continue
        g=max(ps,key=lambda p:p.area)
    g=Polygon(g.exterior).simplify(.45)
    if g.area<18 or not g.is_valid or g.geom_type!='Polygon': drop+=1; continue
    b=B[i]; h=int(hashlib.md5(b['id'].encode()).hexdigest()[:8],16); u=(h%1000)/1000; cl=b['class']; a=g.area; kind=0
    x,z=c.x,c.y
    rural = nb[j]<14
    if cl in('mosque',): kind=3
    elif cl in('church','cathedral','synagogue'): kind=4
    elif j in inh or cl=='industrial' or a>3500 and cl not in('residential','apartments','hotel') : kind=2
    elif cl in('hotel','commercial','office','retail'): kind=5
    elif cl in('school','university','hospital','train_station','post_office'): kind=6
    elif cl in('roof','shelter','parking'): kind=7
    elif cl=='house' or a<55: kind=1
    # floors
    if kind==2: f=2+u*2
    elif kind in(3,4): f=4
    elif kind==7: f=1.3
    elif kind==1: f=1+int(u*2.4)
    elif kind==6: f=3+int(u*3)
    else:
        base=5 if rural else 7
        if cd[j]<120: base=10
        elif cd[j]<500: base=9
        if x<-3200 and z>1000: base-=2      # Altstadt, Karmouz, Wardian
        f=base*(.6+.75*u)+ (2 if a>350 else 0)
        if u>.94 and a>150: f+=5
        if rural and a<140: f=2+u*3
        if kind==5: f=max(f,8)
        f=max(2,min(19 if a>220 else 12 if a>130 else 7 if a>85 else 5,f))
    if b['num_floors']: f=b['num_floors']
    if (x-lmp['sanstefano'][0])**2+(z-lmp['sanstefano'][1])**2<70**2 and a>5000: f=6
    res.append((g,kind,int(round(f)),h&255,b))
print('buildings',len(res),'dropped',drop)
# merge mosques
mos=0
rt2=STRtree([x[0] for x in res]); mark=set()
for m in mosq:
    k=rt2.nearest(m)
    if k is not None and res[k][0].distance(m)<15 and 60<res[k][0].area<3000: mark.add(int(k))
res=[(g,3 if i in mark else k,4 if i in mark else f,s,b) for i,(g,k,f,s,b) in enumerate(res)]; print('mosques',sum(x[1]==3 for x in res))
# ---------- tiles
def ringb(p,ox,oz,q=10):
    out=struct.pack('<B',0)
def enc_poly(p,ox,oz):
    rs=[p.exterior]+list(p.interiors); rs=[np.round((np.array(r.coords)[:-1]-[ox,oz])*50).astype('<i2') for r in rs]
    o=struct.pack('<H',len(rs))
    for c in rs: o+=struct.pack('<H',len(c))+c.tobytes()
    return o
tiles={}
ix0,iz0=int(np.floor(W/T)),int(np.floor(N/T)); ix1,iz1=int(np.floor(E/T)),int(np.floor(S/T))
bb=C.defaultdict(bytearray); nbld=C.Counter()
for g,k,f,s,b in res:
    c=g.centroid; ix,iz=int(np.floor(c.x/T)),int(np.floor(c.y/T)); ox,oz=(ix+.5)*T,(iz+.5)*T
    g=shapely.geometry.polygon.orient(g,1); pts=np.array(g.exterior.coords)[:-1]
    if len(pts)>120: pts=np.array(g.simplify(1.5).exterior.coords)[:-1]
    e=np.clip(np.round((pts-[ox,oz])*50),-32768,32767).astype('<i2')
    bb[ix,iz]+=struct.pack('<BBBB',len(e),k,f,s)+e.tobytes(); nbld[ix,iz]+=1
at=STRtree([p for _,p in areas]); shapely.prepare(land)
rec=[]
for ix in range(ix0,ix1+1):
  for iz in range(iz0,iz1+1):
    t=box(ix*T,iz*T,(ix+1)*T,(iz+1)*T); ox,oz=(ix+.5)*T,(iz+.5)*T; o={'x':ix,'z':iz}
    if land.contains(t): o['l']=1; L=t
    else:
        L=land.intersection(t); ab=b''.join(enc_poly(p,ox,oz) for p in polys(L) if p.area>2)
        o['l']=0
        if ab: o['g']=base64.b64encode(ab).decode()
    ab=b''
    for k in sorted(at.query(t)):
        kk,p=areas[k]
        try: c=p.intersection(t)
        except Exception: c=p.buffer(0).intersection(t)
        c=c.intersection(L) if not o['l'] else c
        for q in polys(c.simplify(.5)):
            if q.area>8: ab+=struct.pack('<H',kk)+enc_poly(q,ox,oz)
    if ab: o['a']=base64.b64encode(ab).decode()
    if (ix,iz) in bb: o['b']=base64.b64encode(bytes(bb[ix,iz])).decode()
    if o['l'] or len(o)>3: rec.append(o)
json_l=lambda R:'[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in R)+'\n]\n'
open(OUT+'city.json','w').write(json_l(rec))
open(OUT+'roads.json','w').write(json_l([{'n':n} for n in names]+[{'edges':base64.b64encode(bytes(eb)).decode()}]))
# ---------- poi
poi=[]
def add(t,x,z,**k): poi.append(dict(t=t,x=round(float(x),1),z=round(float(z),1),**k))
for k,(x,z) in lmp.items(): add('lm',x,z,k=k)
for x,g in zip(inf,ig):
    c=x['class']
    if c=='stop_position' and nm(x): add('tram',g.x,g.y,n=nm(x),e=en(x) or nm(x))
    if c=='traffic_signals' and g.geom_type=='Point': add('sig',g.x,g.y)
    if c=='fountain' : q=g.centroid; add('fountain',q.x,q.y)
for x,g in zip(la,lg):
    if x['class']=='tree' and g.geom_type=='Point': add('tree',g.x,g.y)
for p,g in zip(Bp,pg):
    c=p['basic_category']; cf=p['confidence'] or 0
    m={'hospital':'hosp','police_station':'police','gas_station':'gas','fueling_station':'gas'}.get(c)
    if m and cf>(.9 if m=='hosp' else .5) and world.buffer(-200).contains(g): add(m,g.x,g.y)
for d,g in zip(r('division'),geo(r('division'))):
    if d['subtype'] in('neighborhood','macrohood','locality','county') and world.contains(g): add('hood',g.x,g.y,n=nm(d),e=en(d) or nm(d),s=d['subtype'][0])
open(OUT+'poi.json','w').write(json_l(poi)); print(C.Counter(p['t'] for p in poi))
print('tiles',len(rec),'max bld/tile',max(nbld.values()))
import os
for f in os.listdir(OUT): print(f,os.path.getsize(OUT+f)//1024,'KB')
# preview
from PIL import Image,ImageDraw
sc=8; im=Image.new('RGB',(int((E-W)/sc*1),int((S-N)/sc)),(60,120,160)); d=ImageDraw.Draw(im); t=lambda c:[((x-W)/sc,(z-N)/sc) for x,z in c]
for p in polys(land): d.polygon(t(p.exterior.coords),fill=(215,205,180)); [d.polygon(t(h.coords),fill=(60,120,160)) for h in p.interiors]
col={1:(120,170,90),2:(240,220,150),3:(80,180,90),4:(190,190,190),5:(170,160,130),6:(150,180,100),7:(180,150,110),8:(190,180,180),9:(80,200,230)}
for k,p in areas: d.polygon(t(p.exterior.coords),fill=col[k])
for g,k,f,s,b in res: d.polygon(t(g.exterior.coords),fill=(140-f*5,100,90) if k==0 else (200,40,40) if k==3 else (90,90,120))
for e,l in zip(edges,lines):
    if e[0]<5: d.line(t(l.coords),fill=(255,255,255),width=2)
    if e[0]==15: d.line(t(l.coords),fill=(0,0,255),width=2)
for k,(x,z) in lmp.items(): a,b=t([(x,z)])[0]; d.ellipse((a-5,b-5,a+5,b+5),outline=(255,0,255),width=2); d.text((a+6,b-6),k,fill=(255,0,255))
im.save('map.png')
