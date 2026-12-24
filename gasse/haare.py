"""Echte einzelne Haare (Kopfhaar, Bart, Augenbrauen) als Haarkurven und Haut mit Poren. Alles wird auf der Ruhefigur gesaet und mit der Haltung bewegt."""
import math,numpy as np
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def rausch(P,f,seed=0):
    r=np.random.default_rng(seed); o=np.zeros(len(P))
    for k in range(5): d=r.normal(size=3); d/=np.linalg.norm(d); o+=np.sin(P@d*f*(1+k*.45)+r.uniform(0,6.28))
    return o/2.6
def saat(V,F,n,maske,rng):
    """n Punkte flaechengleich auf Dreiecke, gewichtet mit maske(Punkte)"""
    T=[]; 
    for f,_ in F: T.append((f[0],f[1],f[2])); len(f)>3 and T.append((f[0],f[2],f[3]))
    T=np.array(T); A,B,C=V[T[:,0]],V[T[:,1]],V[T[:,2]]; ar=np.linalg.norm(np.cross(B-A,C-A),axis=1)/2; m=np.maximum.reduce([maske((A+B+C)/3),maske(A),maske(B),maske(C)])>0; T=T[m]; ar=ar[m]
    k=rng.choice(len(T),size=n*9,p=ar/ar.sum()); u,v=rng.random(n*9),rng.random(n*9); s=u+v>1; u[s],v[s]=1-u[s],1-v[s]; w=np.c_[1-u-v,u,v]; P=(V[T[k]]*w[:,:,None]).sum(1); ok=rng.random(n*9)<maske(P); i=np.nonzero(ok)[0][:n]; return T[k][i],w[i],P[i]
def straehnen(Vr,Vp,F,E,art,rng,nr,np_):
    """Vr Ruhe, Vp Haltung, E Augenmitte. Rueckgabe: Punkte (n,k,3) in Figurkoordinaten, Dicke"""
    r=lambda P:P-E
    def mk(P):
        q=r(P); x,y,z=np.abs(q[:,0]),q[:,1],q[:,2]; ohr=(x>.70)&(y<.22)&(z>-1.32)&(z<-.70)
        yh=np.interp(-z,[-.4,.1,.32,.5,.64,.74,.86,1.0,1.2,1.45,2.2],art.get('linie',[.74,.70,.52,.30,.02,-.28,-.05,.16,-.30,-.72,-.80])); g=ss(y-yh+.05*rausch(P,14,3)+.03*rausch(P,40,4),-.03,.10); return np.where(ohr,0,g)
    def bart(P):
        q=r(P); x,y,z=np.abs(q[:,0]),q[:,1],q[:,2]; mund=((x/.27)**2+((y+.70)/.085)**2)<1
        wange=ss(-y,np.interp(x,[0,.25,.45,.7],[.45,.50,.60,.42]),np.interp(x,[0,.25,.45,.7],[.50,.58,.75,.62])); unten=ss(y,-1.42,-1.18); g=wange*unten*(z>-.95)*(x<.80); g*=.55+.45*np.clip(rausch(P,9,8)+.6,0,1); return np.where(mund,0,g)
    def braue(P):
        q=r(P); x,y,z=np.abs(q[:,0]),q[:,1],q[:,2]; t=np.clip((x-.115)/.44,0,1); m=.175+.095*np.sin(t*2.2)-.035*t; b=.040*(1-.65*t**2); return ((x>.115)&(x<.56)&(z>-.45))*np.exp(-((y-m)/b)**2*1.1)*np.clip((.56-x)/.10,0,1)*np.clip((x-.10)/.06,0,1)
    out=[]
    def kaemm(n,maske,laenge,richt,dick,K=7,curl=0.,kf=9.,klump=0,auf=.35):
        T,w,P0=saat(Vr,F,n,maske,rng); p=(Vp[T]*w[:,:,None]).sum(1); N=(np_[T]*w[:,:,None]).sum(1); N/=np.linalg.norm(N,axis=1,keepdims=True); R0=r(P0); L=laenge(R0)*rng.uniform(.65,1.12,len(p)); D=richt(R0,N); D=D-N*(D*N).sum(1,keepdims=True)*.85; D/=np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-6); D+=rng.normal(size=D.shape)*.16
        S=np.cross(N,D); t=np.linspace(0,1,K); q=np.zeros((len(p),K,3)); ph=rng.uniform(0,6.28,len(p)); 
        if klump: c=(np.floor(R0*klump)@np.array([1.,57.,113.])); ph=(np.sin(c*12.9898)*43758.5453%1)*6.28+rng.normal(size=len(p))*.35
        for k,a in enumerate(t): q[:,k]=p-N*.012+N*(L*a*auf*(1.6-.9*a))[:,None]+D*(L*a**1.25*.85)[:,None]+(S*np.cos(ph+a*kf)[:,None]+N*np.sin(ph+a*kf)[:,None])*(curl*a**.7*np.minimum(L,.5)/.4)[:,None]
        out.append((q,np.outer(np.full(len(p),dick),1-.75*t**2)))
    if art.get('kopf'):
        ob,se,cu=art['oben'],art['seite'],art.get('locke',.02); la=lambda R:se+(ob-se)*ss(R[:,1],art.get('fade',.35),art.get('fade',.35)+.42); f=np.array(art.get('kamm',(0,.25,1.)))
        def ri(R,N): d=np.tile(f,(len(R),1)); d[:,0]+=np.sign(R[:,0])*.25*(np.abs(R[:,0])>.3); u=1-ss(R[:,1],.2,.7); return d*(1-u)[:,None]+np.array([0,-1.,-.45])*u[:,None]+np.c_[rausch(R,7,1),rausch(R,7,2),rausch(R,7,5)]*.45
        kaemm(art['kopf'],mk,la,ri,art.get('dick',.0042),8,cu,art.get('kf',9.),art.get('klump',14),art.get('auf',.5))
    if art.get('bart'): kaemm(art['bart'],bart,lambda R:np.full(len(R),art.get('bartl',.022)),lambda R,N:np.c_[R[:,0]*.2,np.full(len(R),-1.),np.full(len(R),.1)],.0030,4,art.get('bartk',0.),6,0,.55)
    if art.get('braue',1): kaemm(art.get('braue',2600),braue,lambda R:art.get('brl',.085)+.02*np.abs(R[:,0]),lambda R,N:np.c_[np.sign(R[:,0])*1.,.55-1.3*np.clip((np.abs(R[:,0])-.15)/.4,0,1),np.zeros(len(R))],art.get('brd',.0042),6,0,0,0,.62)
    return out
def kurven(name,teile,mat,vers):
    import bpy
    q=np.concatenate([a.reshape(-1,3) for a,_ in teile]); rd=np.concatenate([b.ravel() for _,b in teile]); g=[a.shape[1] for a,_ in teile for _ in range(len(a))]; hc=bpy.data.hair_curves.new(name); hc.add_curves(g); P=np.c_[q[:,2],q[:,0],q[:,1]]*.1+np.array(vers); hc.position_data.foreach_set('vector',P.astype('f').ravel()); a=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',(rd*.1).astype('f')); hc.materials.append(mat); return hc
def haarmat(n,farbe=(.012,.008,.006),grau=0.):
    import bpy
    if n in bpy.data.materials: return bpy.data.materials[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); p=t.nodes.new('ShaderNodeBsdfHairPrincipled'); p.parametrization='COLOR'; p.inputs['Color'].default_value=(*farbe,1); p.inputs['Roughness'].default_value=.32; p.inputs['Radial Roughness'].default_value=.45; p.inputs['Random Roughness'].default_value=.3
    if grau: i=t.nodes.new('ShaderNodeHairInfo'); r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT'; r.color_ramp.elements[0].color=(.62,.60,.57,1); r.color_ramp.elements[1].color=(*farbe,1); r.color_ramp.elements[1].position=grau; t.links.new(i.outputs['Random'],r.inputs[0]); t.links.new(r.outputs[0],p.inputs['Color'])
    t.links.new(p.outputs[0],o.inputs[0]); return m
def haut(n,dif,tint):
    from mats import N,h; import bpy
    if n in bpy.data.materials: return bpy.data.materials[n]
    s=N(n); uv=s.n('ShaderNodeUVMap').outputs[0]; o=s.n('ShaderNodeTexCoord').outputs['Object']; t=s.n('ShaderNodeTexImage',{'Vector':uv},image=bpy.data.images.load(dif,check_existing=True)); c=s.mix(1,t.outputs[0],tint,'MULTIPLY'); fl=s.noise(o,22,6,.6); c=s.mix(s.math('MULTIPLY',s.ramp(fl,.35,.75),.28),c,s.mix(1,c,h('#d8a890'),'MULTIPLY')); c=s.mix(s.math('MULTIPLY',s.ramp(s.noise(o,240,3,.6),.62,.72),.18),c,s.mix(1,c,h('#9a6a52'),'MULTIPLY'))
    po=s.n('ShaderNodeTexVoronoi',{'Vector':o,'Scale':950.}).outputs[0]; fa=s.noise(o,420,3,.6); b1=s.n('ShaderNodeBump',{'Height':s.math('ADD',s.math('MULTIPLY',po,.6),s.math('MULTIPLY',fa,.8)),'Strength':.55,'Distance':.0009}).outputs[0]; ro=s.math('ADD',.36,s.math('MULTIPLY',s.noise(o,45,5,.65),.26)); p=s.pbr(c,ro,b1); p.subsurface_method='RANDOM_WALK_SKIN'; p.inputs['Subsurface Weight'].default_value=1.; p.inputs['Subsurface Radius'].default_value=(1.,.45,.27); p.inputs['Subsurface Scale'].default_value=.0026; p.inputs['Subsurface IOR'].default_value=1.4; p.inputs['Specular IOR Level'].default_value=.45; return s.m
STIL={
 'kurz':dict(kopf=34000,oben=.34,seite=.075,locke=.035,kf=7.,klump=16,auf=.75,kamm=(.15,.5,.9),bart=16000,bartl=.028),
 'locken':dict(kopf=36000,oben=.42,seite=.10,locke=.075,kf=13.,klump=20,auf=.95,kamm=(0,.8,.5),bart=20000,bartl=.040),
 'alt':dict(kopf=17000,oben=.16,seite=.12,locke=.01,klump=0,auf=.4,linie=[1.02,.98,.90,.62,.10,-.28,-.05,.16,-.30,-.72,-.80],bart=16000,bartl=.05,bartk=.01),
 'junge':dict(bart=0,kopf=34000,oben=.22,seite=.11,locke=.02,klump=14,auf=.6),
 'frau':dict(braue=1500,brl=.055)}
