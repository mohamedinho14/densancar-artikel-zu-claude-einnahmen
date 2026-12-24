"""Alles zusammen: python szene.py bauen  -> out/nah.blend;  python szene.py bild name[,name] Breite Hoehe Proben Kerne"""
from basis import *
KAM=json.load(open(HG+'/kameras.json')) if os.path.exists(HG+'/kameras.json') else {}
def bauen():
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/umgebung.blend'); licht(); import strasse; strasse.bauen()
    for m in('schuhladen','optiker','rechts','autos_nah'):
        if os.path.exists(f'{HG}/{m}.py'):
            try: __import__(m).bauen(); print(m,'ok',flush=True)
            except Exception as e: import traceback; traceback.print_exc()
    bpy.ops.wm.save_as_mainfile(filepath=HG+'/out/nah.blend',compress=False)
def bilder(namen,b,hh,p,k):
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/nah.blend')
    for n in namen: v=KAM[n]; kamera(v['von'],v['nach'],v.get('brenn',22),v.get('roll',0)); bild(f'{HG}/out/n_{n}.png',b,hh,p,k,v.get('ev',0))
if __name__=='__main__':
    if sys.argv[1]=='bauen': bauen()
    else: bilder(sys.argv[2].split(','),*map(int,sys.argv[3:7]))
