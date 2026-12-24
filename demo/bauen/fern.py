"""python fern.py ZIEL : vereinfachte Fassungen der Einzelteile fuer groessere Entfernung (teile_*.npz -> fern.npz)

Bauteile bestehen aus vielen kleinen Kaesten. Die werden nie zusammengezogen (sonst verschwinden Rahmen und Fenster),
sondern kleine Teile fallen ganz weg und nur runde Teile werden groeber."""
import bpy,sys,glob,os,numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
Z=sys.argv[1]; aus={}; n0=n1=0
def grob(P,U,L,ziel):
    q=P.reshape(-1,3); v,iv=np.unique(np.round(q,4),axis=0,return_inverse=True); iv=iv.ravel(); me=bpy.data.meshes.new('f'); t=iv.reshape(-1,3); gut=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])&(L!=249); t=t[gut]; u=U[gut].reshape(-1,2); l=L[gut]
    me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f').ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel().astype('i')); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,'i')); me.update(calc_edges=True)
    a=me.uv_layers.new(name='U'); a.data.foreach_set('uv',u.astype('f').ravel()); ar=np.unique(l)
    for m in ar: me.materials.append(bpy.data.materials.new(str(m)))
    me.polygons.foreach_set('material_index',np.searchsorted(ar,l).astype('i')); me.polygons.foreach_set('use_smooth',np.ones(len(t),bool)); me.validate(); o=bpy.data.objects.new('f',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,ziel/max(1,len(t))); m.use_collapse_triangulate=True; g=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); g.calc_loop_triangles(); c=len(g.loop_triangles); li=np.empty(c*3,'i'); g.loop_triangles.foreach_get('loops',li); co=np.empty(len(g.vertices)*3,'f'); g.vertices.foreach_get('co',co); vi=np.empty(len(g.loops),'i'); g.loops.foreach_get('vertex_index',vi); uu=np.empty(len(g.loops)*2,'f'); g.uv_layers['U'].data.foreach_get('uv',uu); mi=np.empty(len(g.polygons),'i'); g.polygons.foreach_get('material_index',mi); tp=np.empty(c,'i'); g.loop_triangles.foreach_get('polygon_index',tp); p=co.reshape(-1,3)[vi[li]].reshape(-1,3,3)
    fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fl=np.linalg.norm(fn,axis=1,keepdims=True); fn/=np.maximum(fl,1e-12); vn=np.zeros((len(g.vertices),3)); w=vi[li]; np.add.at(vn,w,np.repeat(fn*fl,3,0)); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; N=vn[w].reshape(-1,3,3); hart=(N*fn[:,None]).sum(2)<.7; N=np.where(hart[...,None],fn[:,None],N)
    bpy.data.objects.remove(o); return p,N.astype('f'),uu.reshape(-1,2)[li].reshape(-1,3,2),ar[mi[tp]]
def kaesten(P,N,U,L,weit=0):
    g=(L==254)&(N[:,:,1].mean(1)<-.7)&(P[:,:,1].max(1)<-.05); P,N,U=P.copy(),N.copy(),U.copy(); P[g]=P[g][:,::-1]; U[g]=U[g][:,::-1]; N[g]*=-1 # Fensterscheiben zeigen im Bauteil nach innen: umdrehen, sonst fallen sie weg
    wand=N[:,:,1].mean(1)>-.7; P,N,U,L=P[wand],N[wand],U[wand],L[wand] # Seiten zur Hauswand sieht niemand
    b,h,a=((.02,.012,.4),(.05,.035,.12))[weit]
    k=len(P); v,iv=np.unique(np.round(P.reshape(-1,3),3),axis=0,return_inverse=True); t=iv.ravel().reshape(-1,3); c=connected_components(coo_matrix((np.ones(3*k),(t.ravel(),np.roll(t,1,1).ravel())),shape=(len(v),)*2),False)[1][t[:,0]]
    fl=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1)/2; flach=np.zeros(k,bool); rund=np.zeros(k,bool)
    for q in np.unique(c):
        m=c==q; e=np.sort(np.ptp(P[m].reshape(-1,3),axis=0))
        if (e[1]<b and e[2]<(.5,9)[weit]) or e[2]<(.06,.2)[weit]: continue
        (rund if m.sum()>40 else flach)[m]=True
    lg=np.max([np.linalg.norm(P[:,i]-P[:,i-1],axis=1) for i in range(3)],axis=0); flach&=(fl>3e-4)&(2*fl/np.maximum(lg,1e-9)>h)
    if not (flach.any() or rund.any()): return P,N,U,L
    T=[(P[flach],N[flach],U[flach],L[flach])]
    if rund.any(): T.append(grob(P[rund],U[rund],L[rund],max(24,int(rund.sum()*a))))
    return [np.concatenate(x) for x in zip(*T)]
for f in sorted(glob.glob(Z+'/teile_*.npz')):
    d=np.load(f); auto='auto' in f
    for i,n in enumerate(d['namen']):
        s=(d['T']==i)&(d['L']!=249); P,U,L=d['P'][s],d['U'][s],d['L'][s]; k=len(P); n=str(n)
        bau='bau' in os.path.basename(f)
        if k<(1500 if auto else 80 if bau or n.startswith('BAUM_') else 260) or n in('SHOP_roll','SHOP_burger'): continue # Rolltor bleibt, wie es ist
        if n.startswith('SHOP_'): q=P[:,:,1].max(1)>-.4; P,U,L,Nn=P[q],U[q],L[q],d['N'][s][q] # aus der Ferne sieht man nicht hinein
        else: Nn=d['N'][s]
        r=kaesten(P,Nn,U,L) if bau else grob(P,U,L,2600 if auto else max(90,int(k*(.5 if 'PALME' in n else .16))))
        aus.update({f'{n}|{b}':x for b,x in zip('PNUL',r)}); n0+=k; n1+=len(r[0])
        r2=kaesten(P,Nn,U,L,1) if bau and n!='BM_rail' else grob(P,U,L,260) if n.startswith('BAUM_') and 'PALME' not in n else grob(P,U,L,int(k*.2)) if 'PALME' in n else grob(P,U,L,720) if auto else None # noch einfacher, ab 95 m
        if r2 is not None and len(r2[0])<.8*len(r[0]): aus.update({f'{n}~2|{b}':x for b,x in zip('PNUL',r2)}); print(n,k,len(r[0]),len(r2[0]),end='; ')
print('Fern',len(aus)//4,'Teile',n0,'->',n1,'Dreiecke'); np.savez(Z+'/fern.npz',**aus)
