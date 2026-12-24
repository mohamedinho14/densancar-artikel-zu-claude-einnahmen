"""Fremde Modelle laden: Poly Haven (CC0) und CarConcept (CC BY 4.0, Khronos/Unity Fan, Logos entfernt)."""
import bpy, os, math
from mathutils import Matrix, Vector
H=os.path.dirname(os.path.abspath(__file__))
def join(path,rot=0,drop=(),keep=None):
    before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=path); new=[o for o in bpy.data.objects if o not in before]; bpy.context.view_layer.update()
    ms=[o for o in new if o.type=='MESH' and not any(d in o.name for d in drop) and (keep is None or keep(o))]; import bmesh; me=bpy.data.meshes.new(os.path.basename(path)); 
    bpy.ops.object.select_all(action='DESELECT')
    for o in ms: o.data=o.data.copy(); o.data.transform(o.matrix_world); o.parent=None; o.matrix_world=Matrix.Identity(4); o.select_set(True)
    bpy.context.view_layer.objects.active=ms[0]
    if len(ms)>1: bpy.ops.object.join()
    me=ms[0].data; me.transform(Matrix.Rotation(rot,4,'Z')); z=min(v.co.z for v in me.vertices); me.transform(Matrix.Translation((0,0,-z)))
    me=me.copy()
    for o in new:
        try: bpy.data.objects.remove(o)
        except ReferenceError: pass
    return me
def size(me): return [round(max(v.co[i] for v in me.vertices)-min(v.co[i] for v in me.vertices),2) for i in range(3)]
def load():
    R={}
    for n in('metal_trash_can','plastic_monobloc_chair_01','outdoor_table_chair_set_01','concrete_road_barrier','power_box_01','shrub_01','covered_car','exterior_aircon_unit'):
        first=[None]
        def keep(o,n=n,first=first):
            if n in('metal_trash_can','shrub_01','power_box_01','exterior_aircon_unit'):
                k=o.name.split('.')[0]; pre=o.parent.name if o.parent else o.name
                if first[0] is None: first[0]=pre
                return pre==first[0]
            return True
        me=join(f'{H}/models/{n}/{n}.gltf',0,keep=keep); 
        c=[(max(v.co[i] for v in me.vertices)+min(v.co[i] for v in me.vertices))/2 for i in range(2)]; me.transform(Matrix.Translation((-c[0],-c[1],0))); R['PH_'+n]=me; print(n,size(me),len(me.polygons))
    ac=R.pop('PH_exterior_aircon_unit'); s=size(ac)
    if s[1]>s[0]: ac.transform(Matrix.Rotation(math.pi/2,4,'Z')); s=size(ac)
    ac.transform(Matrix.Rotation(math.pi,4,'Z')); ac.transform(Matrix.Translation((0,s[1]/2+.06,0))); R['AC']=ac
    R['CAR_HERO']=join(f'{H}/models/car_concept.glb',math.pi/2,drop=('Emblem','Logo','License')); print('hero',size(R['CAR_HERO']),len(R['CAR_HERO'].polygons)); return R
