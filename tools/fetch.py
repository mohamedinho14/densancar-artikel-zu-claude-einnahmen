# Laedt Overture-Maps-Daten fuer Alexandria nach raw/ (im Hauptordner starten)
import os
os.makedirs('raw',exist_ok=True)
import pyarrow.fs as fs, pyarrow.dataset as ds, pyarrow.compute as pc, pyarrow.parquet as pq, sys, time, concurrent.futures as cf
W,S,E,N=29.865,31.155,30.035,31.300
f=fs.S3FileSystem(anonymous=True,region='us-west-2',proxy_options=os.environ.get('HTTPS_PROXY'),tls_ca_file_path=os.environ.get('SSL_CERT_FILE'))
def one(info,cols):
    for k in range(4):
        try:
            p=pq.ParquetFile(f.open_input_file(info.path)); break
        except Exception as e:
            if k==3: raise
            time.sleep(2)
    m=p.metadata; names=[m.schema.column(i).path for i in range(m.num_columns)]
    ix={c:names.index('bbox.'+c) for c in('xmin','xmax','ymin','ymax')}
    out=[]
    for g in range(m.num_row_groups):
        r=m.row_group(g); s={c:r.column(ix[c]).statistics for c in ix}
        if s['xmin'].min>E or s['xmax'].max<W or s['ymin'].min>N or s['ymax'].max<S: continue
        t=p.read_row_group(g,columns=[c for c in cols if c in p.schema_arrow.names])
        b=t['bbox']; x0,x1,y0,y1=[pc.struct_field(b,c) for c in('xmin','xmax','ymin','ymax')]
        t=t.filter(pc.and_(pc.and_(pc.less(x0,E),pc.greater(x1,W)),pc.and_(pc.less(y0,N),pc.greater(y1,S))))
        if len(t): out.append(t)
    return out
import pyarrow as pa
for th,ty,cols in [('base','water',['id','geometry','bbox','subtype','class','names']),('base','land_use',['id','geometry','bbox','subtype','class','names']),('base','land',['id','geometry','bbox','subtype','class','names']),('base','infrastructure',['id','geometry','bbox','subtype','class','names']),('places','place',['id','geometry','bbox','names','categories','basic_category','taxonomy','confidence']),('transportation','segment',['id','geometry','bbox','subtype','class','names','road_flags','level_rules','access_restrictions','width_rules']),('buildings','building',['id','geometry','bbox','height','num_floors','class','subtype','names','sources'])]:
    t0=time.time(); L=f.get_file_info(fs.FileSelector(f'overturemaps-us-west-2/release/2026-12-16.0/theme={th}/type={ty}/'))
    with cf.ThreadPoolExecutor(12) as ex: r=[t for o in ex.map(lambda i:one(i,cols),L) for t in o]
    if not r: print(ty,'none'); continue
    t=pa.concat_tables(r,promote_options='default'); pq.write_table(t,f'raw/{ty}.parquet'); print(ty,len(t),round(time.time()-t0),'s',flush=True)
