import bpy, os
H=os.path.dirname(os.path.abspath(__file__))
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.get(name) or bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.out=s.n('ShaderNodeOutputMaterial')
    def n(s,ty,inp=None,**kw):
        x=s.t.nodes.new(ty)
        for k,v in kw.items(): setattr(x,k,v)
        for k,v in (inp or {}).items():
            if hasattr(v,'links'): s.t.links.new(v,x.inputs[k])
            else: x.inputs[k].default_value=v
        return x
    def geo(s): return s.n('ShaderNodeNewGeometry').outputs['Position']
    def map(s,v,sc): return s.n('ShaderNodeMapping',{'Vector':v,'Scale':sc}).outputs[0]
    def noise(s,v,sc,det=5,ro=.6): return s.n('ShaderNodeTexNoise',{'Vector':v,'Scale':sc,'Detail':det,'Roughness':ro}).outputs[0]
    def ramp(s,f,a,b,ca=(0,0,0,1),cb=(1,1,1,1)):
        r=s.n('ShaderNodeValToRGB',{'Fac':f}); e=r.color_ramp.elements; e[0].position=a;e[1].position=b;e[0].color=ca;e[1].color=cb; return r.outputs[0]
    def mix(s,f,a,b,mode='MIX'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=mode); I=[i for i in x.inputs if i.type=='RGBA']
        for i,v in((x.inputs[0],f),(I[0],a),(I[1],b)):
            if hasattr(v,'links'): s.t.links.new(v,i)
            else: i.default_value=v
        return [o for o in x.outputs if o.type=='RGBA'][0]
    def math(s,op,a,b=0): return s.n('ShaderNodeMath',{0:a,1:b},operation=op).outputs[0]
    def bump(s,h,st,d=.01): return s.n('ShaderNodeBump',{'Height':h,'Strength':st,'Distance':d}).outputs[0]
    def pbr(s,col,ro=.8,nrm=None,me=0,**k):
        d={'Base Color':col,'Roughness':ro,'Metallic':me}; d.update(k)
        if nrm is not None: d['Normal']=nrm
        p=s.n('ShaderNodeBsdfPrincipled',d); s.t.links.new(p.outputs[0],s.out.inputs[0]); return p
    def tex(s,name,ch,size,v=None,box_=True,cs=None):
        if ch=='rough' and not os.path.exists(f'{H}/tex/ph/{name}_rough_2k.jpg'): return s.n('ShaderNodeSeparateColor',{0:s.tex(name,'arm',size,v,box_,cs)}).outputs[1]
        im=bpy.data.images.load(f'{H}/tex/ph/{name}_{ch}_2k.jpg',check_existing=True); im.colorspace_settings.name=cs or ('sRGB' if ch=='diff' else 'Non-Color')
        v=s.n('ShaderNodeMapping',{'Vector':v or s.geo(),'Scale':(1/size,)*3}).outputs[0]; k=dict(projection='BOX',projection_blend=.15) if box_ else {}; return s.n('ShaderNodeTexImage',{'Vector':v},image=im,**k).outputs[0]
    def bw(s,c): return s.n('ShaderNodeRGBToBW',{0:c}).outputs[0]
    def nrm(s,name,size,st=1.,v=None): return s.n('ShaderNodeNormalMap',{'Color':s.tex(name,'nor_gl',size,v,False),'Strength':st}).outputs[0]
def h(c,a=1): 
    c=c.lstrip('#'); v=[int(c[i:i+2],16)/255 for i in(0,2,4)]; return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v)+(a,)
def wallmat(name,k=1.,smooth=.0,dirt=1.):
    s=N(name); g=s.geo(); c0=s.n('ShaderNodeObjectInfo').outputs['Color']; W=lambda c,v:s.mix(1,c,v,'MULTIPLY')
    peel=s.tex('white_rough_plaster','diff',2.6); fine=s.tex('plastered_wall_02','diff',2.4); old=s.tex('worn_plaster_wall','diff',4.2)
    base=W(c0,s.mix(1,fine,(1.55*k,1.6*k,1.7*k,1),'MULTIPLY')); pl=s.mix(s.ramp(s.bw(peel),.38,.55),s.mix(1,peel,(1.1,1.02,.92,1),'MULTIPLY'),W(c0,s.mix(1,peel,(1.25*k,1.25*k,1.25*k,1),'MULTIPLY')))
    big=s.noise(g,.23,6,.62); m1=s.math('MULTIPLY',s.ramp(big,.5,.6),.95 if dirt>=1 else .45); c=s.mix(m1,base,pl); m2=s.math('MULTIPLY',s.ramp(s.noise(s.map(g,(1,1,.7)),.31,5),.6,.66),.8*dirt); c=s.mix(m2,c,s.mix(.35,s.mix(1,old,(1.5,1.4,1.25,1),'MULTIPLY'),c0))
    st=s.noise(s.map(g,(2.6,2.6,.13)),1.,6,.65); c=s.mix(s.math('MULTIPLY',s.ramp(st,.48,.8),.6*dirt),c,h('#4d4236'))
    z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; lo=s.math('SUBTRACT',1,s.math('DIVIDE',z,2.4)); lo=s.math('MULTIPLY',s.math('MAXIMUM',lo,0),s.noise(g,2.2)); c=s.mix(lo,c,h('#443a30'))
    ao=s.n('ShaderNodeAmbientOcclusion',{'Distance':.35},samples=4).outputs[1]; c=s.mix(s.math('MULTIPLY',s.ramp(ao,.85,.3),.5*dirt),c,h('#3a3027'))
    hgt=s.math('ADD',s.math('MULTIPLY',s.bw(peel),s.math('ADD',m1,.12)),s.math('MULTIPLY',s.bw(fine),.4)); s.pbr(c,.9,s.bump(hgt,.55,.012))
def fugen():
    wallmat('plaster_fuge',1.05,dirt=.45); s=N.__new__(N); s.m=bpy.data.materials['plaster_fuge']; s.t=s.m.node_tree; p=[n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'][0]; g=s.geo(); z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; f=s.math('LESS_THAN',s.math('FRACT',s.math('DIVIDE',z,.52)),.07); old=p.inputs['Base Color'].links[0].from_socket; nr=p.inputs['Normal'].links[0].from_node
    c=s.mix(s.math('MULTIPLY',f,.55),old,h('#4c443a')); s.t.links.new(c,p.inputs['Base Color']); hh=nr.inputs['Height'].links[0].from_socket; s.t.links.new(s.math('SUBTRACT',hh,s.math('MULTIPLY',f,1.6)),nr.inputs['Height'])
def simple(name,col,ro=.5,me=0,noise=.25,sc=6,bump=.1,**k):
    s=N(name); g=s.geo(); n=s.noise(g,sc,5); c=s.mix(s.math('MULTIPLY',n,noise*2),col,tuple(x*.45 for x in col[:3])+(1,)); return s.pbr(c,ro,s.bump(s.noise(g,sc*12,3),bump,.003),me,**k)
def glass(name,ro=.03,dirt=.1,k=1.3,add=.05):
    s=N(name); g=s.geo(); f=s.n('ShaderNodeFresnel',{'IOR':1.55}).outputs[0]; n=s.ramp(s.noise(g,1.3,5),.4,.8)
    gl=s.n('ShaderNodeBsdfGlossy',{'Roughness':ro,'Color':(.95,.97,1,1)}); tr=s.n('ShaderNodeBsdfTransparent',{'Color':(.72,.76,.75,1)}); a=s.n('ShaderNodeMixShader',{0:s.math('MINIMUM',s.math('ADD',s.math('MULTIPLY',f,k),add),1),1:tr.outputs[0],2:gl.outputs[0]}); d=s.n('ShaderNodeBsdfDiffuse',{'Color':h('#8d8576')}); m=s.n('ShaderNodeMixShader',{0:s.math('MULTIPLY',n,dirt*2),1:a.outputs[0],2:d.outputs[0]}); s.t.links.new(m.outputs[0],s.out.inputs[0])
def build():
    wallmat('plaster'); wallmat('trim',1.12,dirt=.8); wallmat('concrete',.8); fugen(); simple('green_iron',h('#1f5a43'),.4,.2); simple('cone',h('#c9502a'),.6)
    simple('stone',h('#8b8175'),.7,sc=4); simple('sidewall',h('#a89a84'),.85,sc=2,bump=.5)
    for n,c in(('green','#2f5a45'),('brown','#5b3a22'),('blue','#4a7488')): simple('shut_'+n,h(c),.62,noise=.35,sc=3)
    simple('wood_white',h('#cfc8b8'),.55); simple('wood_dark',h('#2c1a10'),.4); simple('wood_brown',h('#6a4426'),.5); simple('iron',h('#17191a'),.45,.3); simple('alu',h('#b9bcbd'),.35,.8); simple('alu_dark',h('#23211f'),.35,.6); simple('pvc',h('#d6d2c6'),.5); simple('tank',h('#2c4f7c'),.5); simple('roller',h('#7f8586'),.45,.6,noise=.4,sc=3); simple('sign_side',h('#d0d0d0'),.4)
    for i,c in enumerate(('#b9442f','#e6e0d2','#2f5f8d','#d8a63c')): simple(f'cloth{i}',h(c),.9)
    simple('awning0',h('#8f2a22'),.85); simple('awning1',h('#2f6048'),.85)
    simple('shop_back',h('#d8cbb0'),.7); simple('shop_floor',h('#a39a8c'),.25); simple('shop_ceil',h('#e0ddd4'),.8)
    s=N('room'); o=s.n('ShaderNodeObjectInfo').outputs['Random']; c=s.ramp(o,.1,.9,h('#2a221b'),h('#7a6a55')); s.pbr(c,.9)
    s=N('room_lit'); s.pbr(h('#c9a873'),.9)
    s=N('curtain'); o=s.n('ShaderNodeObjectInfo').outputs['Random']; c=s.ramp(o,.2,.8,h('#e8e0cf'),h('#b98d62')); s.pbr(c,.9)
    s=N('lamp'); s.pbr((1,1,1,1),.5,**{'Emission Color':h('#ffe8c4'),'Emission Strength':9.})
    glass('glass'); glass('glass_dirty',.08,.25)
    import signs
    for i in range(len(signs.S)):
        s=N(f'sign_{i:02}'); q=f'{H}/tex_echt/sign_{i:02}.png'; im=bpy.data.images.load(q if os.path.exists(q) else f'{H}/tex/sign_{i:02}.png',check_existing=True); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=im); s.pbr(t.outputs[0],.35,**{'Emission Color':t.outputs[0],'Emission Strength':.15})
    s=N('asphalt'); g=s.geo(); a=s.tex('asphalt_02','diff',3.); b=s.tex('asphalt_04','diff',4.04); m=s.ramp(s.noise(g,.17,7,.65),.44,.56); c=s.mix(m,s.mix(1,a,(1.0,.95,.88,1),'MULTIPLY'),s.mix(1,b,(.42,.4,.375,1),'MULTIPLY'))
    pa=s.n('ShaderNodeTexVoronoi',{'Vector':g,'Scale':.13},distance='CHEBYCHEV').outputs[1]; pv=s.n('ShaderNodeSeparateColor',{0:pa}).outputs[0]; c=s.mix(s.math('MULTIPLY',s.math('GREATER_THAN',pv,.76),.45),c,h('#232221')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,.55,3),.66,.76),.55),c,h('#191817')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,.22,9,.75),.52,.76),.4),c,h('#8a7a5e'))
    ro=s.math('ADD',.45,s.math('MULTIPLY',s.tex('asphalt_02','rough',3.),.45)); s.pbr(c,ro,s.nrm('asphalt_02',3.,1.,g))
    s=N('paint'); g=s.geo(); w=s.ramp(s.noise(g,7,8,.75),.36,.5); p=s.pbr(h('#d8d4c6'),.6); s.t.links.new(s.n('ShaderNodeMath',{0:w,1:.92},operation='MULTIPLY').outputs[0],p.inputs['Alpha'])
    def pave(name,t,size,tint,nst=1.):
        s=N(name); g=s.geo(); r=s.n('ShaderNodeMapping',{'Vector':g,'Rotation':(0,0,.33)}).outputs[0]; c=s.mix(1,s.tex(t,'diff',size,r),tint,'MULTIPLY'); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,.5,8,.72),.45,.72),.5),c,h('#5c5142')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(g,1.7,3),.68,.74),.5),c,h('#2e2923')); s.pbr(c,s.math('ADD',.35,s.math('MULTIPLY',s.tex(t,'rough',size,r),.6)),s.nrm(t,size,nst,r))
    pave('paving','concrete_pavers_02',2.4,(1.45,1.5,1.5,1)); pave('promenade','square_concrete_pavers',3.6,(1.5,1.62,1.75,1))
    simple('kerb_a',h('#d6d1c3'),.7,noise=.35,sc=3); simple('kerb_b',h('#2a2927'),.7,noise=.2,sc=3)
    s=N('seawall'); g=s.geo(); z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; t=s.tex('rough_concrete','diff',2.); u=s.tex('concrete_wall_008','diff',3.); c=s.mix(s.ramp(s.noise(g,.5,6),.4,.6),s.mix(1,t,(.72,.66,.56,1),'MULTIPLY'),s.mix(1,u,(1.1,1.0,.86,1),'MULTIPLY')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(s.map(g,(2,2,.3)),1.3,6),.5,.8),.5),c,h('#4a4133')); c=s.mix(s.ramp(s.math('ADD',s.math('MULTIPLY',z,-.5),s.math('MULTIPLY',s.noise(g,1.2),.5)),.75,1.1),c,h('#23261a')); s.pbr(c,.85,s.bump(s.math('ADD',s.bw(t),s.math('MULTIPLY',s.noise(g,3,8),.8)),.8,.03))
    s=N('grass'); g=s.geo(); c=s.mix(1,s.tex('sparse_grass','diff',2.2),(1.7,2.3,2.2,1),'MULTIPLY'); c=s.mix(s.ramp(s.noise(g,.5,7,.7),.45,.7),c,h('#7a6a48')); s.pbr(c,.95,s.bump(s.math('ADD',s.bw(s.tex('sparse_grass','diff',2.2)),s.noise(g,25,5)),1.,.05))
    s=N('leaf'); o=s.n('ShaderNodeObjectInfo').outputs['Random']; c=s.ramp(o,0,1,h('#4a5c25'),h('#6b7434')); s.pbr(c,.55,**{'Transmission Weight':.0,'Subsurface Weight':.0})
    s=N('leaf_dead'); s.pbr(h('#8a7046'),.9); s=N('trunk'); g=s.geo(); s.pbr(s.mix(s.noise(g,9,6),h('#4b3a29'),h('#8d7758')),.95,s.bump(s.noise(g,18,6),1.,.05))
    simple('lamp_metal',h('#1e2a26'),.4,.4)
    s=N('sea'); g=s.geo(); p=s.pbr(h('#0a333d'),.07,s.bump(s.noise(s.map(g,(1,1,1)),1.6,8,.62),.35,.12),IOR=1.33)
    s=N('roof'); g=s.geo(); s.pbr(s.mix(s.noise(g,.8,7),h('#8c8273'),h('#5d564b')),.95)
    for n,ro,me_ in(('paint_c',.28,.0),('paint_y',.28,0)):
        s=N(n); g=s.geo(); c=s.n('ShaderNodeObjectInfo').outputs['Color'] if n=='paint_c' else s.n('ShaderNodeRGB').outputs[0]
        if n=='paint_y': c.default_value=h('#e2a712')
        z=s.n('ShaderNodeSeparateXYZ',{0:g}).outputs[2]; d=s.math('ADD',s.math('MULTIPLY',s.ramp(s.noise(g,1.2,8,.6),.35,.8),.35),s.math('MULTIPLY',s.ramp(z,.75,.2),.8)); c=s.mix(s.math('MULTIPLY',d,.3),c,h('#a8977c')); s.pbr(c,s.math('ADD',.25,s.math('MULTIPLY',d,.35)),**{'Coat Weight':.6,'Coat Roughness':.08})
    simple('tyre',h('#161616'),.85,sc=9); simple('black',h('#0e0e0f'),.5); simple('chrome',h('#c9c9c9'),.14,1.,noise=.05); simple('interior',h('#2b2622'),.8); simple('plate',h('#e8e8e4'),.4); simple('plate_top',h('#2a6cb0'),.4); simple('taxisign',h('#f6e7a0'),.4)
    def lens(name,ca,cb,sc,em=0):
        s=N(name); g=s.n('ShaderNodeTexCoord').outputs['Object']; w=s.n('ShaderNodeTexVoronoi',{'Vector':g,'Scale':sc}).outputs[0]; r=s.ramp(w,.1,.6); s.pbr(s.mix(r,ca,cb),.12,s.bump(w,.5,.01),.55,**{'Coat Weight':1.,'Coat Roughness':.02,'Emission Color':cb,'Emission Strength':em})
    lens('headlight',h('#e8edf0'),h('#3a3f44'),13.); lens('taillight',h('#a30d0a'),h('#3a0303'),16.,.05); simple('indicator',h('#d9731a'),.12,noise=.1)
    simple('skin',h('#8a5a3c'),.6)
    glass('carglass',.02,.05,.9,.0)
    s=N('taxi_txt'); im=bpy.data.images.load(f'{H}/tex/taxi.png',check_existing=True); t=s.n('ShaderNodeTexImage',{'Vector':s.n('ShaderNodeUVMap').outputs[0]},image=im); s.pbr(t.outputs[0],.4)
    # Ferne Stadt: Fensterraster
    s=N('farwall'); g=s.geo(); nr=s.n('ShaderNodeNewGeometry').outputs['Normal']; x=s.n('ShaderNodeSeparateXYZ',{0:g}); nn=s.n('ShaderNodeSeparateXYZ',{0:nr}); u=s.math('SUBTRACT',s.math('MULTIPLY',x.outputs[0],nn.outputs[1]),s.math('MULTIPLY',x.outputs[1],nn.outputs[0])); fr=lambda v,p:s.math('FRACT',s.math('DIVIDE',v,p)); fu,fz=fr(u,3.4),fr(x.outputs[2],3.2); IN=lambda v,a,b:s.math('MULTIPLY',s.math('GREATER_THAN',v,a),s.math('LESS_THAN',v,b)); w=s.math('MULTIPLY',s.math('MULTIPLY',IN(fu,.3,.68),IN(fz,.3,.78)),s.math('LESS_THAN',nn.outputs[2],.5)); col=s.n('ShaderNodeAttribute',attribute_name='c').outputs[0]; col=s.mix(s.ramp(s.noise(g,.08,6),.3,.7),col,s.mix(1,col,(.7,.66,.6,1),'MULTIPLY')); s.pbr(s.mix(w,col,h('#2b2a27')),.85)
