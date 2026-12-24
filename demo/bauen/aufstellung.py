"""python aufstellung.py ZIEL : Lage aller Einzelteile der Szene und Himmelsbild fuer die Demo"""
import bpy,sys,os,json,collections,numpy as np; from PIL import Image
HD=os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=HD+'/../../gasse/out/'+os.environ.get('ORT','ekbal')+'.blend'); A=collections.defaultdict(list)
for o in bpy.context.scene.objects:
    if o.type=='MESH' and not o.name.startswith(('haus_','gassenboden','mauern','gehweg','kabel_','kleinmuell','umgebung','pfuetzen')): A[o.name.rsplit('.',1)[0]].append([round(float(x),4) for r in np.array(o.matrix_world)[:3] for x in r]+[round(x,4) for x in o.color[:3]])
json.dump(A,open(sys.argv[1]+'/aufstellung.json','w')); print({k:len(v) for k,v in A.items()})
im=bpy.data.images.load(HD+'/../../corniche/tex/ph/kloppenheim_06_puresky_4k.hdr'); w,h=im.size; a=np.empty(w*h*4,'f'); im.pixels.foreach_get(a); a=a.reshape(h,w,4)[:,:,:3]*2.3; print('Himmel',w,h,a.mean((0,1)),np.percentile(a,(50,99,99.9)),a.max()); Image.fromarray((np.clip(np.sqrt(a/24),0,1)*255+.5).astype('u1')[::-1]).save(HD+'/../web/d/himmel.jpg',quality=93)
