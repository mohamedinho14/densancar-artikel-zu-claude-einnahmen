"""Alles zusammen: python szene.py bauen  -> out/nah.blend;  python szene.py bild name[,name] Breite Hoehe Proben Kerne"""
from basis import *
BL=os.environ.get('NAH_BLEND','nah.blend') # fremde Namen: SL_ERSATZ=1 OP_ERSATZ=1 INNEN=1 NAH_BLEND=neutral.blend
KAM=json.load(open(HG+'/kameras.json')) if os.path.exists(HG+'/kameras.json') else {}
def blau():
    # Sommerhimmel: kraeftiges Blau, nur fuer das direkt sichtbare Bild gesaettigter
    t=bpy.context.scene.world.node_tree; sk=next(n for n in t.nodes if n.type=='TEX_SKY'); bg=next(n for n in t.nodes if n.type=='BACKGROUND'); q=t.nodes.new('ShaderNodeHueSaturation'); q.inputs['Saturation'].default_value=1.45; q.inputs['Value'].default_value=.8; m=t.nodes.new('ShaderNodeMix'); m.data_type='RGBA'; lp=t.nodes.new('ShaderNodeLightPath')
    t.links.new(sk.outputs[0],q.inputs['Color']); t.links.new(lp.outputs[0],m.inputs[0]); t.links.new(sk.outputs[0],m.inputs[6]); t.links.new(q.outputs[0],m.inputs[7]); t.links.new(m.outputs[2],bg.inputs[0])
def bauen():
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/umgebung.blend'); licht(staerke=5.2,himmel=2.); blau(); import strasse; strasse.bauen()
    for m in('ost','hochhaus','schuhladen','optiker','rechts','seite','ferne','autos_nah','autos_park','taxi'):
        if os.path.exists(f'{HG}/{m}.py'):
            try: __import__(m).bauen(); print(m,'ok',flush=True)
            except Exception as e: import traceback; traceback.print_exc()
    if os.environ.get('INNEN'): import innen; innen.bauen(); print('innen ok',flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=HG+'/out/'+BL,compress=False)
def bilder(namen,b,hh,p,k):
    if len(namen)>1: # je Bild ein eigener Lauf, sonst sammelt sich der Speicher an
        import subprocess; [subprocess.run([sys.executable,__file__,'bild',n,*map(str,(b,hh,p,k))]) for n in namen]; return
    bpy.ops.wm.open_mainfile(filepath=HG+'/out/'+BL)
    for n in namen: v=KAM[n]; kamera(v['von'],v['nach'],v.get('brenn',22),v.get('roll',0)); bild(f'{HG}/out/n_{n}.png',b,hh,p,k,v.get('ev',0))
if __name__=='__main__':
    if sys.argv[1]=='bauen': bauen()
    else: bilder(sys.argv[2].split(','),*map(int,sys.argv[3:7]))
