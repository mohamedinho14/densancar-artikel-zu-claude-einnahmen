"""python fern.py ZIEL : vereinfachte Fassungen der Einzelteile fuer groessere Entfernung (teile_*.npz -> fern.npz)"""
import bpy,sys,glob,os,numpy as np
Z=sys.argv[1]; aus={}; n0=n1=0
for f in sorted(glob.glob(Z+'/teile_*.npz')):
    d=np.load(f); auto='auto' in f
    for i,n in enumerate(d['namen']):
        s=d['T']==i; P,U,L=d['P'][s],d['U'][s],d['L'][s]; k=len(P); lb=L==249
        if k<(1500 if auto else 260) or str(n).startswith('SHOP_'): continue # Laeden: Boden, Waende und Lamellen werden beim Vereinfachen zu Pyramiden
        ziel=2600 if auto else max(90,int(k*(.5 if 'PALME' in str(n) or n=='AC' else .16))); q=P.reshape(-1,3); v,iv=np.unique(np.round(q,4),axis=0,return_inverse=True); iv=iv.ravel(); me=bpy.data.meshes.new('f'); t=iv.reshape(-1,3); gut=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2])&~lb; t=t[gut]; u=U[gut].reshape(-1,2); l=L[gut]
        me.vertices.add(len(v)); me.vertices.foreach_set('co',v.astype('f').ravel()); me.loops.add(len(t)*3); me.loops.foreach_set('vertex_index',t.ravel().astype('i')); me.polygons.add(len(t)); me.polygons.foreach_set('loop_start',np.arange(0,len(t)*3,3,'i')); me.update(calc_edges=True)
        a=me.uv_layers.new(name='U'); a.data.foreach_set('uv',u.astype('f').ravel()); ar=np.unique(l)
        for m in ar: me.materials.append(bpy.data.materials.new(str(m)))
        me.polygons.foreach_set('material_index',np.searchsorted(ar,l).astype('i')); me.polygons.foreach_set('use_smooth',np.ones(len(t),bool)); me.validate(); o=bpy.data.objects.new('f',me); bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('d','DECIMATE'); m.ratio=min(1,ziel/max(1,len(t))); m.use_collapse_triangulate=True; g=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); g.calc_loop_triangles(); c=len(g.loop_triangles); li=np.empty(c*3,'i'); g.loop_triangles.foreach_get('loops',li); co=np.empty(len(g.vertices)*3,'f'); g.vertices.foreach_get('co',co); vi=np.empty(len(g.loops),'i'); g.loops.foreach_get('vertex_index',vi); uu=np.empty(len(g.loops)*2,'f'); g.uv_layers['U'].data.foreach_get('uv',uu); mi=np.empty(len(g.polygons),'i'); g.polygons.foreach_get('material_index',mi); tp=np.empty(c,'i'); g.loop_triangles.foreach_get('polygon_index',tp); p=co.reshape(-1,3)[vi[li]].reshape(-1,3,3)
        fn=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); fl=np.linalg.norm(fn,axis=1,keepdims=True); fn/=np.maximum(fl,1e-12); vn=np.zeros((len(g.vertices),3)); w=vi[li]; np.add.at(vn,w,np.repeat(fn*fl,3,0)); vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; N=vn[w].reshape(-1,3,3); hart=(N*fn[:,None]).sum(2)<.7; N=np.where(hart[...,None],fn[:,None],N)
        aus.update({f'{n}|P':p,f'{n}|N':N.astype('f'),f'{n}|U':uu.reshape(-1,2)[li].reshape(-1,3,2),f'{n}|L':ar[mi[tp]]}); n0+=k; n1+=c; bpy.data.objects.remove(o)
print('Fern',len(aus)//4,'Teile',n0,'->',n1,'Dreiecke'); np.savez(Z+'/fern.npz',**aus)
