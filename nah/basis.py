"""Gemeinsame Grundlage fuer das Nahstueck (40 m Westseite der Ekbal-Strasse) in hoechster Qualitaet, Blender/Cycles.
Achsen: Meter. y=0 Fassadenebene, +y zur Strasse, z=0 Oberkante Gehweg. Von der Strasse gesehen liegt +x LINKS.
x=0: Hausecke an der Seitenstrasse; Laden 16 und Schuhladen bei x<0, Seitenstrasse 0..8, Optiker und weitere bei x>8.
Texturen und Modelle: Poly Haven (CC0), werden bei Bedarf geladen."""
import sys,os,math,json,urllib.request,concurrent.futures as cf
HG=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HG+'/../corniche')
import bpy
from mathutils import Vector,Matrix
from mb import MB
API='https://api.polyhaven.com/files/'
def hole(url,ziel):
    if not os.path.exists(ziel):
        os.makedirs(os.path.dirname(ziel),exist_ok=True); r=urllib.request.Request(url,headers={'User-Agent':'blender-script'})
        open(ziel+'.teil','wb').write(urllib.request.urlopen(r,timeout=120).read()); os.replace(ziel+'.teil',ziel)
    return ziel
def karte(name):
    p=f'{HG}/tex/{name}/dateien.json'; hole(API+name,p); return json.load(open(p))
def textur(name,res='4k'):
    """-> {'diff':pfad,'nor':..,'rough':..,'disp':..}"""
    d=karte(name); r={}; jobs=[]
    for k,keys in(('diff',('Diffuse','diffuse','col_1','coll1')),('nor',('nor_gl',)),('rough',('Rough','rough')),('disp',('Displacement','disp'))):
        q=next((d[x] for x in keys if x in d),None)
        if q: z=q.get(res) or q[sorted(q)[-1]]; u=z['jpg']['url'] if 'jpg' in z else z['png']['url']; r[k]=f'{HG}/tex/{name}/{os.path.basename(u)}'; jobs.append((u,r[k]))
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda a:hole(*a),jobs))
    return r
def modell(name,res='2k'):
    """Poly-Haven-Modell laden -> Liste der Objekte (frisch importiert, am Ursprung)"""
    g=karte(name)['gltf']; g=(g.get(res) or g[sorted(g)[0]])['gltf']; ziel=f'{HG}/modelle/{name}/{os.path.basename(g["url"])}'; hole(g['url'],ziel)
    with cf.ThreadPoolExecutor(4) as ex: list(ex.map(lambda a:hole(a[1]['url'],f'{HG}/modelle/{name}/{a[0]}'),g['include'].items()))
    vor=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=ziel); return [o for o in bpy.data.objects if o not in vor]
def h(c):
    c=c.lstrip('#'); f=lambda v:v/12.92 if v<=.04045 else((v+.055)/1.055)**2.4
    return tuple(f(int(c[i:i+2],16)/255) for i in(0,2,4))+(1,)
class N:
    """Material mit Knoten-Kurzschreibweise"""
    def __init__(s,name):
        s.m=bpy.data.materials.get(name) or bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear()
        s.out=s.t.nodes.new('ShaderNodeOutputMaterial'); s.b=s.n('ShaderNodeBsdfPrincipled'); s.t.links.new(s.b.outputs[0],s.out.inputs[0])
    def n(s,typ,ein={},**at):
        k=s.t.nodes.new(typ); [setattr(k,a,v) for a,v in at.items()]; [s.set(k,a,v) for a,v in ein.items()]; return k
    def set(s,k,a,v):
        i=k.inputs[a]
        if hasattr(v,'is_output') or hasattr(v,'links'): s.t.links.new(v,i)
        else: i.default_value=v
    def p(s,**kw): [s.set(s.b,a.replace('_',' '),v) for a,v in kw.items()]; return s
    def mix(s,f,a,b,mode='MIX'):
        k=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); s.set(k,0,f); s.set(k,6,a); s.set(k,7,b); return k.outputs[2]
    def ma(s,op,a,b=0.): k=s.n('ShaderNodeMath',operation=op); s.set(k,0,a); s.set(k,1,b); return k.outputs[0]
    def ramp(s,f,*st):
        k=s.n('ShaderNodeValToRGB',{'Fac':f}); e=k.color_ramp.elements
        while len(e)<len(st): e.new(.5)
        for q,(po,v) in zip(e,st): q.position=po; q.color=v if isinstance(v,tuple) else(v,v,v,1)
        return k.outputs[0]
    def pos(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def noise(s,sc,det=6.,ro=.6,vec=None,dehn=None):
        v=vec or s.pos()
        if dehn: v=s.n('ShaderNodeMapping',{'Vector':v,'Scale':dehn}).outputs[0]
        return s.n('ShaderNodeTexNoise',{'Vector':v,'Scale':sc,'Detail':det,'Roughness':ro}).outputs[0]
def pbr(name,tex,m,ton=None,hell=1.,satt=1.,schmutz=.35,streifen=.0,res='4k',nor=1.,rauh=0.,dreh=0.,fuss=.0,**p):
    """PBR-Material aus Poly-Haven-Textur. m=Kantenlaenge der Kachel in Metern (UV ist 1 = 1 m, macht MB.mesh).
    ton=Farbe zum Einfaerben ('#hex', dann wird die Textur entsaettigt und eingefaerbt), schmutz=Flecken und Dreck in Ecken 0..1,
    streifen=senkrechte Regenspuren 0..1, fuss=dunkler Sockelschmutz unten 0..1"""
    s=N(name); f=textur(tex,res); uv=s.n('ShaderNodeTexCoord').outputs['UV']; mp=s.n('ShaderNodeMapping',{'Vector':uv,'Scale':(1/m,1/m,1/m),'Rotation':(0,0,dreh)}).outputs[0]
    def bi(k,farbe=False):
        i=bpy.data.images.load(f[k],check_existing=True)
        if not farbe: i.colorspace_settings.name='Non-Color'
        return s.n('ShaderNodeTexImage',{'Vector':mp},image=i).outputs[0]
    c=s.n('ShaderNodeHueSaturation',{'Color':bi('diff',True),'Saturation':0. if ton else satt,'Value':hell}).outputs[0]
    if ton: c=s.mix(1.,s.ramp(c,(0.,.25),(.45,1.)),h(ton),'MULTIPLY')
    c=s.mix(schmutz*.8,c,s.ramp(s.noise(.9,9,.72),(.32,.38),(.62,1.)),'MULTIPLY')
    if schmutz:
        ao=s.n('ShaderNodeAmbientOcclusion',{'Distance':.35},samples=4).outputs['AO']; c=s.mix(schmutz,c,s.ramp(ao,(.25,.35),(.85,1.)),'MULTIPLY')
    if streifen: c=s.mix(streifen,c,s.ramp(s.noise(5.,5,.6,dehn=(1,1,.05)),(.38,.32),(.6,1.)),'MULTIPLY')
    if fuss: z=s.n('ShaderNodeSeparateXYZ',{'Vector':s.pos()}).outputs[2]; z=s.ma('ADD',z,s.ma('MULTIPLY',s.noise(3.),.7)); c=s.mix(fuss,c,s.ramp(z,(.3,.35),(.95,1.)),'MULTIPLY')
    s.p(Base_Color=c); s.farbe=c
    if 'rough' in f: r=s.ma('ADD',bi('rough'),rauh); s.p(Roughness=r)
    if 'nor' in f and nor: s.p(Normal=s.n('ShaderNodeNormalMap',{'Color':bi('nor'),'Strength':nor}).outputs[0])
    return s.p(**p).m
def farbe(name,c,rauh=.5,metall=0.,schmutz=.3,**p):
    """Lack, Kunststoff, Blech: einfarbig, aber mit Staub, Flecken und unruhigem Glanz"""
    s=N(name); k=s.mix(schmutz*.7,h(c),s.ramp(s.noise(2.2,9,.7),(.35,.45),(.62,1.)),'MULTIPLY'); st=s.n('ShaderNodeSeparateXYZ',{'Vector':s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]
    k=s.mix(s.ma('MULTIPLY',s.ramp(st,(.3,0.),(1.,1.)),s.ma('MULTIPLY',s.ramp(s.noise(4.,8,.7),(.3,.3),(.7,1.)),min(1,schmutz*1.6))),k,h('#8d8069')); s.farbe=k
    return s.p(Base_Color=k,Roughness=s.ma('ADD',s.ma('MULTIPLY',s.noise(9.,6),.35),rauh-.17),Metallic=metall,**p).m
def glas(name='glas_scheibe',staub=.12):
    """Schaufensterglas als einzelne Flaeche: spiegelt je nach Winkel, sonst durchsichtig, mit Staubschleier"""
    s=N(name); fr=s.n('ShaderNodeFresnel',{'IOR':1.5}).outputs[0]; tr=s.n('ShaderNodeBsdfTransparent',{'Color':(.86,.9,.88,1)}); gl=s.n('ShaderNodeBsdfGlossy',{'Roughness':.01,'Color':(1,1,1,1)}); a=s.n('ShaderNodeMixShader',{0:s.ma('MULTIPLY',fr,1.6),1:tr.outputs[0],2:gl.outputs[0]})
    di=s.n('ShaderNodeBsdfDiffuse',{'Color':h('#a89c86')}); e=s.n('ShaderNodeMixShader',{0:s.ma('MULTIPLY',s.ramp(s.noise(3.,9,.7),(.4,0.),(.75,1.)),staub),1:a.outputs[0],2:di.outputs[0]}); s.t.links.new(e.outputs[0],s.out.inputs[0]); return s.m
def bildmat(name,pfad,rauh=.4,leucht=0.,alpha=False,schmutz=.25):
    """Schild/Druck aus Bilddatei; Flaeche braucht UV 0..1 (siehe tafel)"""
    s=N(name); i=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeTexCoord').outputs['UV']},image=bpy.data.images.load(pfad,check_existing=True)); c=s.mix(schmutz,i.outputs[0],s.ramp(s.noise(1.7,9,.7),(.35,.5),(.65,1.)),'MULTIPLY'); s.p(Base_Color=c,Roughness=rauh)
    if leucht: s.p(Emission_Color=i.outputs[0],Emission_Strength=leucht)
    if alpha: s.p(Alpha=i.outputs[1])
    return s.m
def tafel(name,a,b,c,d,mat):
    """Rechteck mit UV 0..1; Ecken von der Strasse gesehen: a unten links, b unten rechts, c oben rechts, d oben links"""
    me=bpy.data.meshes.new(name); me.from_pydata([a,b,c,d],[],[(0,1,2,3)]); l=me.uv_layers.new(name='UVMap').data
    for i,q in enumerate(((0,0),(1,0),(1,1),(0,1))): l[i].uv=q
    me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def stell(b,name,fase=.004,wo=None):
    """MB -> Objekt in der Szene, Kanten gefast. Materialien vorher unter ihrem Namen anlegen."""
    o=bpy.data.objects.new(name,b.mesh(name,fase)); bpy.context.scene.collection.objects.link(o)
    if wo is not None: o.matrix_world=wo
    return o
def schrift(text,name,mat,hoehe,tiefe=.05,font=None,fase=.004):
    """Erhabene Buchstaben, lesbar von +y (Strasse), Mitte im Ursprung, z nach oben"""
    c=bpy.data.curves.new(name,'FONT'); c.body=text; c.extrude=tiefe/2; c.bevel_depth=fase; c.align_x='CENTER'; c.align_y='CENTER'
    if font: c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new(name,c); bpy.context.scene.collection.objects.link(o); o.data.materials.append(mat); bpy.context.view_layer.update(); c.size=hoehe/max(o.dimensions.y,1e-3); o.rotation_euler=(math.pi/2,0,math.pi); return o
def leer(): bpy.ops.wm.read_factory_settings(use_empty=True)
SONNE=(.42,.30,.86) # Richtung zur Sonne: hoch, von links (Abu Qir), leicht von vorn: streift die Westseite
def licht(sonne=SONNE,staerke=4.2,himmel=1.):
    s=bpy.context.scene; w=bpy.data.worlds.new('himmel'); s.world=w; w.use_nodes=True; t=w.node_tree; k=t.nodes.new('ShaderNodeTexSky'); v=Vector(sonne).normalized()
    k.sky_type=next(x.identifier for x in k.bl_rna.properties['sky_type'].enum_items if x.identifier in('MULTIPLE_SCATTERING','NISHITA')); k.sun_disc=False; k.sun_elevation=math.asin(v.z); k.sun_rotation=math.atan2(v.x,v.y); k.aerosol_density=1.6
    b=t.nodes['Background'] if 'Background' in t.nodes else t.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value=.11*himmel; t.links.new(k.outputs[0],b.inputs[0])
    if not any(n.type=='OUTPUT_WORLD' for n in t.nodes): o=t.nodes.new('ShaderNodeOutputWorld'); t.links.new(b.outputs[0],o.inputs[0])
    l=bpy.data.lights.new('sonne','SUN'); l.energy=staerke; l.angle=.0095; l.color=(1.,.95,.87); o=bpy.data.objects.new('sonne',l); s.collection.objects.link(o); o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
def kamera(von,nach,brenn=24.,roll=0.):
    c=bpy.data.cameras.new('kam'); c.lens=brenn; c.clip_start=.05; o=bpy.data.objects.new('kam',c); bpy.context.scene.collection.objects.link(o); o.location=von; o.rotation_euler=((Vector(nach)-Vector(von)).to_track_quat('-Z','Y')@Matrix.Rotation(roll,3,'Z').to_quaternion()).to_euler(); bpy.context.scene.camera=o; return o
def bild(ziel,b=900,hh=840,proben=48,kerne=2,belichtung=0.,video=False,folge=False):
    s=bpy.context.scene; r=s.render; r.engine='CYCLES'; r.resolution_x=b; r.resolution_y=hh; r.filepath=ziel; r.threads_mode='FIXED'; r.threads=kerne; c=s.cycles; c.device='CPU'; c.samples=proben; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.diffuse_bounces=4; c.glossy_bounces=4; c.transparent_max_bounces=12; c.sample_clamp_indirect=6.; c.texture_limit='2048' if b<1000 else '4096'
    if video: c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=3; c.texture_limit='2048'; c.adaptive_threshold=.05; c.caustics_reflective=False; c.caustics_refractive=False
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'; s.view_settings.exposure=belichtung; bpy.ops.render.render(write_still=not folge,animation=folge)
