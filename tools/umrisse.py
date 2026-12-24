"""Echte Hausumrisse und Hoehen fuer die Orte in gasse/: Google Open Buildings v3 und 2.5D Temporal 2023 (CC BY 4.0).
python tools/umrisse.py  (braucht rasterio, pyproj, shapely; laedt ca. 110 MB nach raw/)"""
import json,os,csv,gzip,re,urllib.request,numpy as np,rasterio,time
from rasterio.windows import Window
from rasterio.features import rasterize
from pyproj import Transformer
from shapely.geometry import Polygon
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif',GDAL_HTTP_TIMEOUT='40',GDAL_HTTP_MAX_RETRY='3',GDAL_HTTP_MULTIPLEX='YES')
if os.environ.get('SSL_CERT_FILE'): os.environ['CURL_CA_BUNDLE']=os.environ['SSL_CERT_FILE']
LON,LAT,MX,MY=29.95,31.2275,95200.,110870.; T=Transformer.from_crs(4326,32635,always_xy=True); U=lambda x,z:T.transform(LON+x/MX,LAT-z/MY)
def kacheln(x0,z0,x1,z1):
    q=[U(x,z) for x in(x0,x1) for z in(z0,z1)]; a=min(p[0] for p in q);b=max(p[0] for p in q);c=min(p[1] for p in q);d=max(p[1] for p in q)
    for f in('m_15_EPSG_32635.json','m_17_EPSG_32635.json'):
        M=json.load(open(f))
        for s in M['tilesets'][0]['sources']:
            t=s['affineTransform']; w=s['dimensions']['width']*.5; h=s['dimensions']['height']*.5; X,Y=t['translateX'],t['translateY']
            if X<b and X+w>a and Y-h<d and Y>c: yield M['uriPrefix']+s['uris'][0],(a,b,c,d)
HIER=os.path.dirname(os.path.abspath(__file__))+'/../'; R=HIER+'gasse/'; os.makedirs(HIER+'raw',exist_ok=True); os.chdir(HIER+'raw'); GS='https://storage.googleapis.com/'
for u in('open-buildings-data/v3/polygons_s2_level_6_gzip_no_header/14f5_buildings.csv.gz','open-buildings-temporal-data/v1/manifests/15_EPSG_32635_2023_06_30.json','open-buildings-temporal-data/v1/manifests/17_EPSG_32635_2023_06_30.json'):
    z=u.split('/')[-1]; z='m_'+z.replace('_2023_06_30','') if z.endswith('.json') else z
    if not os.path.exists(z): urllib.request.urlretrieve(GS+u,z+'.teil'); os.rename(z+'.teil',z)
def ring(w): return [(round((float(p.split()[0])-LON)*MX,2),round(-(float(p.split()[1])-LAT)*MY,2)) for p in re.search(r'\(\(+([^)]*)\)',w).group(1).split(',')]
G=[(float(r[3]),ring(r[4])) for r in csv.reader(gzip.open('14f5_buildings.csv.gz','rt')) if 29.865<float(r[1])<30.035 and 31.155<float(r[0])<31.300]; print('Haeuser im Spielgebiet',len(G))
for n,(ox,oz) in {'gasse':(-4222,5262),'sultan':(-4705,4511)}.items():
    t0=time.time(); B=(ox-250,oz-250,ox+250,oz+250); out=[]
    H=[(c,p) for c,p in G if min(q[0] for q in p)<B[2] and max(q[0] for q in p)>B[0] and min(q[1] for q in p)<B[3] and max(q[1] for q in p)>B[1]]
    for u,(a,b,c,d) in kacheln(*B):
        with rasterio.open(u.replace('gs://','/vsicurl/https://storage.googleapis.com/')) as f:
            w=rasterio.windows.from_bounds(a,c,b,d,f.transform).round_offsets().round_lengths().intersection(Window(0,0,f.width,f.height)); A=f.read([2,3],window=w,boundless=False); tr=f.window_transform(w); print(n,u[-40:],A.shape,f.block_shapes[0],f.compression,'max',A[0].max(),round(time.time()-t0),'s')
        L=rasterize([(Polygon([U(*q) for q in p]),i+1) for i,(_,p) in enumerate(H)],out_shape=A.shape[1:],transform=tr,fill=0,dtype='int32')
        for i,(cf,p) in enumerate(H):
            h=A[0][L==i+1]; h=h[h>-50]
            if len(h)>8: out.append(dict(p=[v for q in p[:-1] for v in q],c=round(cf,2),h=round(float(np.percentile(h,70)),1)))
    h=np.array([o['h'] for o in out]); print(n,len(H),'mit Hoehe',len(out),'Hoehen Quantile',np.percentile(h,[5,25,50,75,95]).round(1)); K={}
    for o in out:
        k=tuple(o['p'])
        if k not in K or o['h']>K[k]['h']: K[k]=o
    json.dump([dict(p=[round(v,1) for v in o['p']],h=o['h'],c=o['c']) for o in K.values() if any(abs(o['p'][i]-ox)<150 and abs(o['p'][i+1]-oz)<170 for i in range(0,len(o['p']),2))],open(f'{R}umrisse_{n}.json','w'),separators=(',',':'))
