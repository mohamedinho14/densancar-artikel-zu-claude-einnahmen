"""Materialien fuer Gasse und Tuktuk (zusaetzlich zu corniche/mats.py)"""
import bpy,os
import mats
from mats import N,h,simple
HG=os.path.dirname(os.path.abspath(__file__))
def bild(n,datei,ro=.45):
    s=N(n); im=bpy.data.images.load(f'{HG}/tex/{datei}',check_existing=True); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=im); s.pbr(t.outputs[0],ro)
def build():
    simple('gummi',h('#1b1a19'),.9); simple('rost',h('#5a3a26'),.85,.3); simple('sitz',h('#7a1f1a'),.42,noise=.15,sc=4); simple('perle',h('#1650b8'),.08); simple('tacho',h('#d8d8d0'),.2); simple('streif',h('#e3b21c'),.35)
    s=N('canvas'); g=s.geo(); c=s.mix(s.ramp(s.noise(g,2.2,6),.4,.75),h('#141312'),h('#4a4238')); s.pbr(c,.62,s.bump(s.math('ADD',s.noise(g,260,2),s.math('MULTIPLY',s.noise(g,9,4),2.)),.25,.004)); simple('canvas2',h('#0d0d0d'),.5)
    mats.glass('folie',.12,.3,.8,.12)
    bild('tt_heck','heck.png'); bild('tt_front','front.png')
    import schrift
    for i in range(len(schrift.NAMEN)): bild(f'name_{i:02}',f'name_{i:02}.png',.3)
    for i in range(len(schrift.WAND)):
        s=N(f'wand_{i}'); im=bpy.data.images.load(f'{HG}/tex/wand_{i}.png',check_existing=True); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=im); p=s.pbr(t.outputs[0],.9); s.t.links.new(t.outputs[1],p.inputs['Alpha'])
    # Rohe Ziegelwand mit Schmutz
    for n,tx,sz,k in(('ziegel','red_bricks_04',1.9,(1.15,.95,.85,1)),('ziegel2','red_brick_03',2.0,(1.1,.92,.8,1))):
        s=N(n); g=s.geo(); c=s.mix(1,s.tex(tx,'diff',sz),k,'MULTIPLY'); o=s.tex('dirty_concrete','diff',3.1); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,.35,7,.68),.5,.68),.75),c,s.mix(1,o,(1.25,1.12,.95,1),'MULTIPLY')); st=s.noise(s.map(g,(2.4,2.4,.12)),1.,6,.65); c=s.mix(s.math('MULTIPLY',s.ramp(st,.5,.8),.55),c,h('#40362b')); z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; lo=s.math('MULTIPLY',s.math('MAXIMUM',s.math('SUBTRACT',1,s.math('DIVIDE',z,2.2)),0),s.noise(g,2.2)); c=s.mix(lo,c,h('#5a4c3c')); s.pbr(c,.92,s.bump(s.bw(s.tex(tx,'diff',sz)),.9,.02))
    # Staubiger Gassenboden auf altem Asphalt
    s=N('gasse'); g=s.geo(); a=s.mix(1,s.tex('dirt_floor','diff',2.6),(1.75,1.62,1.4,1),'MULTIPLY'); b=s.mix(1,s.tex('brown_mud_dry','diff',3.2),(1.5,1.38,1.18,1),'MULTIPLY'); c=s.mix(s.ramp(s.noise(g,.3,6,.6),.42,.6),a,b); t=s.mix(1,s.tex('asphalt_04','diff',2.4),(1.55,1.45,1.3,1),'MULTIPLY'); m=s.ramp(s.math('ADD',s.noise(g,.24,10,.75),s.math('MULTIPLY',s.noise(g,2.2,5,.7),.12)),.545,.575); c=s.mix(m,t,c)
    vz=s.n('ShaderNodeVectorMath',{0:g,1:s.n('ShaderNodeVectorMath',{0:s.n('ShaderNodeTexNoise',{'Vector':g,'Scale':1.1,'Detail':8,'Roughness':.7}).outputs[1],'Scale':1.6},operation='SCALE').outputs[0]},operation='ADD').outputs[0]; ri=s.n('ShaderNodeTexVoronoi',{'Vector':vz,'Scale':.55},feature='DISTANCE_TO_EDGE').outputs[0]; riss=s.math('MULTIPLY',s.ramp(ri,.007,.0),s.math('SUBTRACT',1,m)); c=s.mix(s.math('MULTIPLY',riss,.6),c,h('#2b241d')); oel=s.ramp(s.noise(g,.55,4,.6),.64,.72); c=s.mix(s.math('MULTIPLY',oel,.5),c,h('#1d1814'))
    z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; nass=s.ramp(z,.004,-.022); c=s.mix(nass,c,s.mix(1,c,(.32,.29,.26,1),'MULTIPLY')); ro=s.mix(nass,(.93,.93,.93,1),(.25,.25,.25,1)); s.pbr(c,s.bw(ro),s.bump(s.math('ADD',s.math('ADD',s.bw(s.mix(m,s.tex('asphalt_04','diff',2.4),s.tex('dirt_floor','diff',2.6))),s.math('MULTIPLY',m,.6)),s.math('MULTIPLY',riss,-.8)),1.,.03))
    s=N('pfuetze'); g=s.geo(); s.pbr(h('#2b241b'),.03,s.bump(s.noise(g,3,2),.02,.01),IOR=1.33)
    s=N('blech'); g=s.geo(); c=s.mix(s.ramp(s.noise(g,1.4,7,.7),.42,.62),h('#9aa0a0'),s.mix(1,s.tex('corrugated_iron_02','diff',1.6),(1.1,.9,.75,1),'MULTIPLY')); s.pbr(c,.6,None,.35)
    for n,c in(('tuer_gruen','#28503c'),('tuer_blau','#2f5d80'),('tuer_braun','#54341f')): simple(n,h(c),.5,.2,noise=.35,sc=3)
    simple('kabel',h('#121212'),.6); simple('oel',h('#5a3208'),.06); simple('falafel',h('#6b3f14'),.85,noise=.5,sc=60,bump=.6); simple('brot',h('#c89a5c'),.9,noise=.35,sc=30); simple('edelstahl',h('#b8bab8'),.28,1.,noise=.15); simple('schirm0',h('#b3281e'),.8); simple('schirm1',h('#e9e2d0'),.8); simple('glas_tee',h('#8a2f0c'),.1); mats.glass('vitrine',.02,.04,1.,.02)
    for i,c in enumerate(('#d3271f','#f0b81c','#1f7f4a','#1d64b4','#d6d6d0','#c22a78')): simple(f'wimpel{i}',h(c),.8,noise=.1)
    mats.glass('frontglas',.01,.03,.3,.0)
    s=N('birne'); s.pbr((1,1,1,1),.4,**{'Emission Color':h('#ffd08a'),'Emission Strength':12.})
