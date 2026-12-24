"""Laedt die Menschen-Daten von MakeHuman (alles CC0) nach gasse/mh. Braucht git. Einmal starten, etwa 500 MB."""
import io,os,subprocess,sys,urllib.request,zipfile
ZIEL=sys.argv[1] if len(sys.argv)>1 else os.path.join(os.path.dirname(os.path.abspath(__file__)),'mh'); U='https://files.makehumancommunity.org/asset_packs/'; STAND='a8bc2d54ff0ac92e78ff71431b1023eda42bf482'
os.makedirs(ZIEL,exist_ok=True)
for ordner,paket in(('a','makehuman_system_assets/makehuman_system_assets_cc0.zip'),('s','shirts01/shirts01_cc0.zip'),('p','pants01/pants01_cc0.zip')):
    d=os.path.realpath(os.path.join(ZIEL,ordner))
    if os.path.exists(d): print(ordner,'schon da'); continue
    print('lade',paket,flush=True); z=zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(U+paket,timeout=120).read()))
    for n in z.namelist():
        if not os.path.realpath(os.path.join(d,n)).startswith(d+os.sep): raise SystemExit('unsicherer Pfad im Paket: '+n)
    z.extractall(d)
d=os.path.join(ZIEL,'d')
if not os.path.exists(d):
    print('lade Grundfigur und Skelett',flush=True); g=lambda *a:subprocess.run(['git','-C',d,*a],check=True)
    subprocess.run(['git','clone','-q','--filter=blob:none','--no-checkout','https://github.com/makehumancommunity/makehuman.git',d],check=True); g('sparse-checkout','set','--no-cone','/makehuman/data/3dobjs/base.obj','/makehuman/data/rigs/default*','/makehuman/data/targets/macrodetails/','/LICENSE*'); g('checkout','-q',STAND)
print('fertig')
