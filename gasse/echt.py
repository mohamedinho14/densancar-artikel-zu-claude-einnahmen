"""Fotorealistische Schicht: gescannte Waende mit Relief, runde Kanten, Staub, Dunst, Kameraoptik"""
import bpy,os
from mats import N,h,H
from PIL import Image
_m={}
def mittel(t):
    if t not in _m: i=Image.open(f'{H}/tex/ph/{t}_diff_2k.jpg').convert('RGB').resize((64,64)); d=[((v/255+.055)/1.055)**2.4 for p in i.getdata() for v in p]; _m[t]=sum(d)/len(d)
    return _m[t]
def scan(s,t,sz): return s.tex(t,'diff',sz),s.bw(s.tex(t,'disp',sz)),s.bw(s.tex(t,'rough',sz))
def mal(s,c,k): return s.mix(1,c,(k[0],k[1],k[2],1) if isinstance(k,tuple) else (k,k,k,1),'MULTIPLY')
def ab(s,f,a,b): return s.n('ShaderNodeMath',{0:s.math('DIVIDE',s.math('SUBTRACT',a,f),a-b),1:1.},operation='MINIMUM',use_clamp=True).outputs[0]  # 0 bei a, 1 bei b<a
def kante(s,r=.012): return s.n('ShaderNodeBevel',{'Radius':r},samples=3).outputs[0]
def abrieb(s,bv):
    g=s.n('ShaderNodeNewGeometry').outputs['Normal']; d=s.n('ShaderNodeVectorMath',{0:bv,1:g},operation='DOT_PRODUCT').outputs[1]; return ab(s,d,.995,.9)
def schmutz(s,c,g,st=.6,unten=.85):
    z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]
    f=s.noise(s.map(g,(3.2,3.2,.11)),1.,7,.68); c=s.mix(s.math('MULTIPLY',s.ramp(f,.5,.78),.55*st),c,h('#5e5346'))
    f=s.noise(s.map(g,(9,9,.2)),1.,5,.6); c=s.mix(s.math('MULTIPLY',s.ramp(f,.58,.74),.35*st),c,h('#2f2921'))
    lo=s.math('MAXIMUM',s.math('SUBTRACT',1,s.math('DIVIDE',z,1.5)),0); lo=s.math('MULTIPLY',lo,s.math('ADD',.35,s.noise(g,3.1,7,.7))); c=s.mix(s.math('MINIMUM',lo,unten),c,h('#8a7a64'))
    ao=s.n('ShaderNodeAmbientOcclusion',{'Distance':.3},samples=3).outputs[1]; return s.mix(s.math('MULTIPLY',ab(s,ao,.8,.25),.55*st),c,h('#2e261e'))
HEIL=0. # 0 = Gheit El-Enab, 1 = gepflegtere Gegend: weniger abgeplatzter Putz
def putz(name,k=1.,bruch=1.,dirt=1.):
    s=N(name); g=s.geo(); c0=s.n('ShaderNodeObjectInfo').outputs['Color']; t='yellow_plaster'
    d,hd,ro=scan(s,t,2.6); a=1.3*k/mittel(t); farbe=s.mix(.45-.37*HEIL,mal(s,s.mix(1,c0,s.bw(d),'MULTIPLY'),a),mal(s,s.mix(1,c0,d,'MULTIPLY'),a))
    d2,h2,r2=scan(s,'damaged_plaster',2.9); alt=s.mix(.45+.3*HEIL,mal(s,d2,.36/mittel('damaged_plaster')),mal(s,s.mix(1,c0,d2,'MULTIPLY'),.9/mittel('damaged_plaster')))
    d3,h3,r3=scan(s,'rough_plaster_brick_02',2.2); roh=mal(s,d3,.27/mittel('rough_plaster_brick_02'))
    z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; tief=s.math('MULTIPLY',s.math('MAXIMUM',s.math('SUBTRACT',1,s.math('DIVIDE',z,2.6)),0),.13)
    n1=s.math('ADD',s.noise(g,.42,9,.66),s.math('MULTIPLY',s.math('SUBTRACT',hd,.5),.16)); m1=s.ramp(n1,.53+.09*HEIL,.57+.09*HEIL)
    n2=s.math('ADD',s.math('ADD',s.noise(s.map(g,(1,1,1.3)),.6,9,.62),tief),s.math('MULTIPLY',s.math('SUBTRACT',h3,.5),.12)); lo=.655-.03*bruch+.075*HEIL; m2=s.ramp(n2,lo,lo+.012) if bruch else 0
    c=s.mix(m1,farbe,alt); hh=s.math('ADD',s.math('MULTIPLY',s.bw(s.mix(m1,hd,h2)),.45),s.math('ADD',s.math('MULTIPLY',s.noise(g,.9,3),.9),s.math('MULTIPLY',s.noise(g,7,6,.6),.22))); r=s.bw(s.mix(m1,ro,r2))
    if bruch: c=s.mix(m2,c,roh); hh=s.math('SUBTRACT',hh,s.math('MULTIPLY',m2,s.math('SUBTRACT',1.05,s.math('MULTIPLY',h3,.5)))); r=s.bw(s.mix(m2,r,r3))
    c=schmutz(s,c,g,dirt); s.pbr(c,s.math('ADD',.35,s.math('MULTIPLY',r,.6)),s.n('ShaderNodeBump',{'Height':hh,'Strength':1.,'Distance':.022,'Normal':kante(s,.018)}).outputs[0])
def stein(name,ts,sz,hell,dist,dirt=1.,r=.014):
    s=N(name); g=s.geo(); d,hd,ro=scan(s,ts[0],sz); c=mal(s,d,tuple(x*hell/mittel(ts[0]) for x in(1.04,1.,.94)))
    if len(ts)>1: d2,h2,r2=scan(s,ts[1],sz*1.37); m=s.ramp(s.math('ADD',s.noise(g,.5,8,.68),s.math('MULTIPLY',s.math('SUBTRACT',h2,.5),.15)),.5,.55); c=s.mix(m,c,mal(s,d2,hell*.95/mittel(ts[1]))); hd=s.bw(s.mix(m,hd,h2)); ro=s.bw(s.mix(m,ro,r2))
    c=schmutz(s,c,g,dirt); hh=s.math('ADD',hd,s.math('MULTIPLY',s.noise(g,1.1,3),.5)); s.pbr(c,s.math('ADD',.4,s.math('MULTIPLY',ro,.55)),s.n('ShaderNodeBump',{'Height':hh,'Strength':1.,'Distance':dist,'Normal':kante(s,r)}).outputs[0])
def boden():
    s=N('gasse'); g=s.geo(); W=lambda t,k:mal(s,t,k); a,ha,ra=scan(s,'road_damaged',3.1); b,hb,rb=scan(s,'dirt_floor',2.3); e,he,re_=scan(s,'concrete_debris',2.7)
    a=W(a,tuple(.17*x/mittel('road_damaged') for x in(.99,1.,.97))); b=W(b,tuple(.25*x/mittel('dirt_floor') for x in(.98,1.,.93))); e=W(e,tuple(.25*x/mittel('concrete_debris') for x in(1.,1.,.95)))
    m=s.ramp(s.math('ADD',s.noise(g,.21,9,.7),s.math('MULTIPLY',s.math('SUBTRACT',ha,.5),-.14)),.49,.56); c=s.mix(m,a,b); hh=s.bw(s.mix(m,ha,hb)); ro=s.bw(s.mix(m,ra,rb))
    m=s.ramp(s.math('ADD',s.noise(s.map(g,(1,1,1)),.33,8,.66),s.math('MULTIPLY',he,.08)),.61,.66); c=s.mix(m,c,e); hh=s.bw(s.mix(m,hh,he)); ro=s.bw(s.mix(m,ro,re_))
    staub=s.ramp(s.noise(g,.8,10,.75),.42,.72); c=s.mix(s.math('MULTIPLY',staub,.45),c,h('#8f8371')); oel=s.ramp(s.noise(g,.62,5,.6),.66,.73); c=s.mix(s.math('MULTIPLY',oel,.6),c,h('#1b1713'))
    ao=s.n('ShaderNodeAmbientOcclusion',{'Distance':.35},samples=3).outputs[1]; c=s.mix(s.math('MULTIPLY',ab(s,ao,.85,.35),.6),c,h('#2a221a'))
    z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; na=ab(s,z,-.03,-.05); c=s.mix(na,c,W(c,.5)); r=s.bw(s.mix(na,s.math('ADD',.55,s.math('MULTIPLY',ro,.42)),(.16,.16,.16,1))); s.pbr(c,r,s.n('ShaderNodeBump',{'Height':hh,'Strength':1.,'Distance':.03}).outputs[0])
def altern(m,staub=.3,kant=.006,ab=.5):
    """vorhandenes Material altern lassen: runde Kante, Abrieb, Staub auf allem, was nach oben zeigt, Farbunterschied je Stueck"""
    P=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
    if not P: return
    p=P[0]; s=N.__new__(N); s.m=m; s.t=m.node_tree; g=s.geo(); bc=p.inputs['Base Color']; c=bc.links[0].from_socket if bc.links else tuple(bc.default_value)
    rnd=s.n('ShaderNodeObjectInfo').outputs['Random']; hs=s.n('ShaderNodeHueSaturation',{'Hue':.5,'Saturation':.86,'Value':s.math('ADD',.78,s.math('MULTIPLY',rnd,.34)),'Color':c}).outputs[0]; c=hs; rr=p.inputs['Roughness']; ro=rr.links[0].from_socket if rr.links else rr.default_value
    ni=p.inputs['Normal']; bv=None
    if kant:
        bv=kante(s,kant); f=ni.links[0].from_node if ni.links else None
        if f is None: s.t.links.new(bv,ni)
        elif f.type=='BUMP' and not f.inputs['Normal'].links: s.t.links.new(bv,f.inputs['Normal'])
        if ab: c=s.mix(s.math('MULTIPLY',s.math('MULTIPLY',abrieb(s,bv),s.ramp(s.noise(g,14,6,.7),.4,.6)),ab),c,h('#8d8478'))
    up=s.n('ShaderNodeSeparateXYZ',{0:s.n('ShaderNodeNewGeometry').outputs['Normal']}).outputs[2]; d=s.math('MULTIPLY',s.ramp(up,.15,.95),s.math('ADD',.45,s.noise(g,5,6,.7))); fl=s.math('MULTIPLY',s.ramp(s.noise(g,2.3,9,.72),.45,.75),.45); d=s.math('MINIMUM',s.math('MULTIPLY',s.math('ADD',d,fl),staub),.9); c=s.mix(d,c,h('#a39178')); s.t.links.new(c,bc); s.t.links.new(s.bw(s.mix(d,ro if hasattr(ro,'links') else (ro,)*3+(1,),(.92,.92,.92,1))),rr)
def rost():
    s=N('roller'); g=s.geo(); a,ha,ra=scan(s,'painted_metal_shutter',2.); rn=s.n('ShaderNodeObjectInfo').outputs['Random']; f=s.ramp(rn,0,1,h('#6f7f86'),h('#8b8f86')); r_=s.n('ShaderNodeValToRGB',{'Fac':rn}); e=r_.color_ramp; e.interpolation='CONSTANT'; e.elements[0].color=h('#7c8488'); e.elements[1].position=.75; e.elements[1].color=h('#3f5f58'); q=e.elements.new(.45); q.color=h('#5a7288')
    k=s.ramp(s.math('ADD',s.noise(s.map(g,(2.2,2.2,.6)),1.3,10,.74),0),.52,.62); t=s.mix(s.noise(g,23,6,.7),h('#6a3b1f'),h('#3c2115')); c=s.mix(k,s.mix(.5,r_.outputs[0],mal(s,a,.32/mittel('painted_metal_shutter'))),t); c=schmutz(s,c,g,.8); s.pbr(c,s.bw(s.mix(k,(.42,.42,.42,1),(.9,.9,.9,1))),s.n('ShaderNodeBump',{'Height':s.noise(g,3,6),'Strength':.5,'Distance':.01,'Normal':kante(s,.006)}).outputs[0],.35)
def materialien():
    putz('plaster'); putz('trim',1.1,0,.8); stein('concrete',('rough_concrete','dirty_concrete'),2.4,.42,.014); stein('ziegel',('red_brick_03',),1.15,.22,.012); stein('ziegel2',('red_bricks_04',),1.2,.23,.012); stein('stone',('dirty_concrete',),2.,.3,.01); stein('roof',('dirty_concrete',),3.,.3,.01,.4); boden(); rost()
    aus=('glass','glas','folie','vitrine','lamp','birne','pfuetze','kabel','wimpel','skin','room','plaster','trim','concrete','ziegel','stone','roof','gasse','roller','farwall','sea','headlight','taillight','leaf','chrome','perle','oel','falafel','brot','cloth','curtain')
    for m in bpy.data.materials:
        if m.name.startswith(aus) or not m.node_tree: continue
        if m.name.startswith(('sign_0','sign_1','name_','tt_','taxi_txt')): altern(m,.28,0,0)
        elif m.name.startswith('paint'): altern(m,.24,.004,.25)
        elif m.name.startswith('canvas'): altern(m,.32,.01,0)
        elif not m.name.startswith('wand_'): altern(m,.15 if m.name.startswith(('schirm','awning')) else .36)
def kamera(sc,dunst=.2,weit=150.):
    """Dunst nach Entfernung, Ueberstrahlung, leichte Linsenfehler (im Compositor, vor der Tonkurve)"""
    vl=sc.view_layers[0]; vl.use_pass_mist=True; sc.world.mist_settings.start=6; sc.world.mist_settings.depth=weit; sc.world.mist_settings.falloff='LINEAR'
    t=bpy.data.node_groups.new('Kamera','CompositorNodeTree'); t.interface.new_socket('Image',in_out='OUTPUT',socket_type='NodeSocketColor'); sc.compositing_node_group=t; sc.render.use_compositing=True; sc.render.compositor_device='CPU'
    rl=t.nodes.new('CompositorNodeRLayers'); out=t.nodes.new('NodeGroupOutput'); mu=t.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=dunst; t.links.new(rl.outputs['Mist'],mu.inputs[0])
    mx=t.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; I=[i for i in mx.inputs if i.type=='RGBA']; t.links.new(mu.outputs[0],mx.inputs[0]); t.links.new(rl.outputs['Image'],I[0]); I[1].default_value=(.8,.77,.7,1); c=[o for o in mx.outputs if o.type=='RGBA'][0]
    gl=t.nodes.new('CompositorNodeGlare'); setz(gl,Type='Bloom',Quality='Medium',Threshold=1.4,Strength=.16,Size=.6); t.links.new(c,gl.inputs[0]); ld=t.nodes.new('CompositorNodeLensdist'); setz(ld,Distortion=.012,Dispersion=.006,Fit=True); t.links.new(gl.outputs[0],ld.inputs[0]); t.links.new(ld.outputs[0],out.inputs[0])
def setz(n,**k):
    for a,v in k.items():
        try: n.inputs[a].default_value=v
        except Exception as e: print('Knoten',n.bl_idname,a,e,[i.name for i in n.inputs])
def film(datei,koern=.011,vig=.16):
    import numpy as np
    a=np.asarray(Image.open(datei).convert('RGB')).astype('f4')/255; H_,W_=a.shape[:2]; koern*=min(1.6,W_/1200); r=np.random.default_rng(3); g=r.normal(0,1,(H_,W_)).astype('f4'); g=(g+np.roll(g,1,0)+np.roll(g,1,1))/1.73; l=a.mean(2); a=a+(g*koern*(1-.6*l))[...,None]; y,x=np.mgrid[-1:1:H_*1j,-1:1:W_*1j]; a=a*(1-vig*np.clip((x*x+y*y)/2,0,1)**1.4)[...,None]; Image.fromarray((np.clip(a,0,1)*255+.5).astype('u1')).save(datei)
