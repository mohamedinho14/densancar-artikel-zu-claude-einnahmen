// Gemeinsames Licht fuer alle Materialien: vorgerechnete Lichtsonden (Cycles), Bodenlicht, zwei Sonnenschatten (fest + beweglich), Dunst.
import * as THREE from 'three';
// Rauschen und Pfuetzen, auch fuer die Spiegelung in wetter.js
export const RAU=`
uniform float uWe,uRe;
float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float rau(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y); }
float fbm(vec2 p){ return rau(p)*.5+rau(p*2.03+7.)*.25+rau(p*4.1+3.)*.125+rau(p*8.3)*.0625; }
float pfuetze(vec2 p){ float v=rau(p*.23+3.)*.60+rau(p*.71+9.)*.28+rau(p*2.9)*.12,t=mix(.86,.50,uWe); return smoothstep(t,t+.07,v)*step(.01,uWe); }
`;
export const U={uWe:{value:0},uRe:{value:0},uSs:{value:0},uBz:{value:0},uDi:{value:1},uLf:{value:new THREE.Color(1,1,1)},uL:{value:null},uLs:{value:new THREE.Vector4()},uLn:{value:new THREE.Vector3()},uSch:{value:0},uB:{value:null},uBr:{value:new THREE.Vector4()},uBk:{value:3},uAO:{value:null},uAOr:{value:new THREE.Vector4(0,0,64,0)},uA:{value:null},uN:{value:null},uPb:{value:null},uGr:{value:[8,6,3.8,4,12,6,12,6.8]},uT:{value:0},uEnv:{value:.55},uPx:{value:.001},uE2:{value:null},uEs:{value:new THREE.Vector2()},uEm:{value:0},uNa:{value:0},uGl:{value:0},uRa:{value:null},uRr:{value:new THREE.Vector4(0,0,1,1)},uSt:{value:new THREE.Vector2(0,1)},uDu:{value:new THREE.Color().setRGB(.8,.77,.7)}};
const alt=THREE.ShaderChunk.lights_fragment_begin,i0=alt.indexOf('#if ( NUM_DIR_LIGHTS > 0 )'),i1=alt.indexOf('#if ( NUM_RECT_AREA_LIGHTS > 0 )');
THREE.ShaderChunk.lights_fragment_begin=alt.slice(0,i0)+`
#if ( NUM_DIR_LIGHTS > 0 ) && defined( RE_Direct )
	{ DirectionalLight d=directionalLights[0]; getDirectionalLightInfo(d,directLight);
	#if defined( USE_SHADOWMAP ) && NUM_DIR_LIGHT_SHADOWS > 1
	if(receiveShadow){ DirectionalLightShadow q=directionalLightShadows[0]; float s=getShadow(directionalShadowMap[0],q.shadowMapSize,q.shadowIntensity,q.shadowBias,q.shadowRadius,vDirectionalShadowCoord[0]);
	q=directionalLightShadows[1]; vec3 c=vDirectionalShadowCoord[1].xyz/vDirectionalShadowCoord[1].w; if(s>0.&&c.x>0.&&c.x<1.&&c.y>0.&&c.y<1.) s*=getShadow(directionalShadowMap[1],q.shadowMapSize,q.shadowIntensity,q.shadowBias,q.shadowRadius,vDirectionalShadowCoord[1]); directLight.color*=s; }
	#endif
	RE_Direct(directLight,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight); }
#endif
`+alt.slice(i1);
const PARS=`
uniform highp sampler3D uL; uniform float uSch; uniform vec4 uLs; uniform vec3 uLn; uniform sampler2D uB; uniform vec4 uBr; uniform float uBk; uniform sampler2D uAO; uniform vec4 uAOr; uniform float uT; uniform float uEnv; uniform float uNa,uGl; uniform vec3 uDu,uLf; uniform float uSs,uDi;
varying vec3 vWP; varying vec3 vWN; float gAO=1.; float gBoden=0.; uniform sampler2D uE2; uniform vec2 uEs; uniform float uEm; vec3 gN=vec3(0.,0.,1.);
vec3 sonde(vec3 p,vec3 n){ float k=min(log(max(p.z-.3,0.)/4.+1.)/.2375,uLn.z-1.); vec2 uv=((vec2(p.x+uSch*p.y,p.y)-uLs.xy)/uLs.z+.5)/uLn.xy; vec3 q=n*n; float d=6.*uLn.z; k+=.5;
 return uLf*(q.x*texture(uL,vec3(uv,((n.x>0.?0.:1.)*uLn.z+k)/d)).rgb+q.y*texture(uL,vec3(uv,((n.y>0.?2.:3.)*uLn.z+k)/d)).rgb+q.z*texture(uL,vec3(uv,((n.z>0.?4.:5.)*uLn.z+k)/d)).rgb); }
${RAU}
vec3 lin(vec3 c){ return pow(c,vec3(2.2)); }
`;
const INDIREKT=`
#if defined( RE_IndirectDiffuse )
 { vec3 n=normalize((vec4(geometryNormal,0.)*viewMatrix).xyz); vec3 li=sonde(vWP+n*.9,n);
  if(gBoden>0.){ vec2 q=(vec2(vWP.x+uSch*vWP.y,vWP.y)-uBr.xy)/uBr.zw; if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){ vec3 b=texture2D(uB,q).rgb; li=mix(li,b*b*uBk*uLf,gBoden); } }
  vec2 a=(vWP.xy-uAOr.xy)/uAOr.z+.5; if(a.x>0.&&a.x<1.&&a.y>0.&&a.y<1.) li*=mix(1.,texture2D(uAO,a).r,clamp(1.-(vWP.z-.12)*1.6,0.,1.)*clamp(n.z*2.+.4,0.,1.));
  iblIrradiance+=li*gAO*PI; }
#endif
#if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
 if(gSp>0.){ vec3 v=normalize(vWP-cameraPosition),n=normalize(gN); n.xy+=(vec2(rau(vWP.xy*.9+vWP.z*.7),rau(vWP.xy*.9+vWP.z*.7+31.))-.5)*.016; n=normalize(n); vec3 r=reflect(v,n); vec2 q=vec2(-uSt.y,uSt.x); float a=dot(r.xy,q),h=vWP.z-2.2;
  // Schnitt mit der Hausreihe gegenueber (15 m), gesehen vom Aufnahmepunkt in der Strassenmitte
  float t=min(15./max(abs(a),.04),90.); vec3 p=vec3(q*sign(a)*7.5+uSt*dot(r.xy,uSt)*t,h+r.z*t),p2=p; float ls=dot(vWP.xy,uSt); p.xy+=uSt*clamp(ls-uEs.x,-18.,18.); p2.xy+=uSt*clamp(ls-uEs.y,-18.,18.); if(abs(dot(n.xy,q))<.8) p=p2=r*40.+vec3(0.,0.,h); float hi=smoothstep(.25,.7,r.z); p=normalize(mix(p,r*length(p),hi)); p2=normalize(mix(p2,r*length(p2),hi));
  vec3 e=textureCubeUV(envMap,envMapRotation*p,.03).rgb; if(uEm>0.) e=mix(e,textureCubeUV(uE2,envMapRotation*p2,.03).rgb,uEm); float c=clamp(-dot(v,n),0.,1.),f=gSp+(1.-gSp)*pow(1.-c,5.); float o=clamp(dot(sonde(vWP+n*.9,n),vec3(.33))/uEnv,.35,1.2); totalSpiegel=e*f*(1.-.5*uNa)*mix(o,1.,smoothstep(0.,.5,r.z)); }
 else { vec3 r=reflect(-geometryViewDir,geometryNormal); r=normalize((vec4(r,0.)*viewMatrix).xyz); vec3 l=sonde(vWP+gN*.9,normalize(r+gN*.3)); float o=clamp(dot(l,vec3(.33))/uEnv,.12,1.3)*gAO;
  radiance+=getIBLRadiance(geometryViewDir,geometryNormal,material.roughness)*o*gS; }
#endif
`;
const DUNST=`{ outgoingLight+=totalSpiegel/max(diffuseColor.a,.3); if(!(dot(abs(outgoingLight),vec3(1.))<1e5)) outgoingLight=gC*.3; outgoingLight=clamp(outgoingLight,0.,40.); float d=length(vViewPosition); float f=min(.92,(.2*clamp((d-6.)/150.,0.,1.)+.35*clamp((d-160.)/260.,0.,1.))*uDi); outgoingLight=mix(outgoingLight,uDu,f); }
#include <opaque_fragment>`;
// art: welt | teil | auto | figur | haar | laub | glas
const OBE={uBe:{value:Array.from({length:6},()=>new THREE.Vector4(0,0,0,0))},uBn:{value:Array.from({length:6},()=>new THREE.Vector2())}}; // ohne Beulen
export function mach(art,{map=null,nor=null,orm=null,side=THREE.FrontSide,glas=0,extra={}}={}){
  const m=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.85,metalness:0,side,vertexColors:false}); const V={...U,...(art==='auto'&&!extra.uBe?OBE:{}),...extra,uMap:{value:map},uNor:{value:nor},uOrm:{value:orm}};
  if(art==='glas'){ m.transparent=true; m.depthWrite=false; m.roughness=.04; }
  m.defines={['A_'+art.toUpperCase()]:1,STANDARD:'',...(map?{HATMAP:1}:{})}; m.customProgramCacheKey=()=>art+(map?1:0)+glas; m.userData.V=V;
  m.onBeforeCompile=s=>{ Object.assign(s.uniforms,V);
    s.vertexShader=`varying vec3 vWP; varying vec3 vWN; attribute vec4 aC; varying vec4 vC; varying vec2 vU; varying float vOff; varying vec3 vIn; flat varying float vRnd;
`+({auto:`uniform vec4 uRad[4]; uniform vec2 uDreh;`,figur:`uniform sampler2D uK; attribute vec4 aJ; attribute vec4 aW; attribute vec4 aNM; varying float vM,vHo;`,haar:`uniform sampler2D uK; attribute vec4 aJ; attribute vec4 aW; attribute vec3 aT; attribute vec2 aS; uniform float uPx,uHb;`}[art]||'')+(art==='figur'||art==='haar'?`
mat4 kn(float j){ int k=int(j+.5)*3; vec4 a=texelFetch(uK,ivec2(k,0),0),b=texelFetch(uK,ivec2(k+1,0),0),c=texelFetch(uK,ivec2(k+2,0),0); return transpose(mat4(a,b,c,vec4(0,0,0,1))); }
mat4 haut(){ return kn(aJ.x)*aW.x+kn(aJ.y)*aW.y+kn(aJ.z)*aW.z+kn(aJ.w)*aW.w; }`:'')+(art==='auto'||art==='glas'?`
vec3 dreh(vec3 v,float a){ float c=cos(a),s=sin(a); return vec3(c*v.x+s*v.z,v.y,-s*v.x+c*v.z); } vec3 lenk(vec3 v,float a){ float c=cos(a),s=sin(a); return vec3(c*v.x-s*v.y,s*v.x+c*v.y,v.z); }`:'')+'\n'+s.vertexShader;
    let vb=`vU=vec2(0.); vC=vec4(aC.rgb,aC.a*255.); vIn=vec3(1.); vRnd=0.; vOff=0.;
#ifdef USE_INSTANCING_COLOR
 vIn=instanceColor; vRnd=${art==='teil'||art==='glas'?'fract(sin(dot(floor(instanceMatrix[3].xyz*20.),vec3(12.9898,78.233,37.719)))*4375.5453)':'fract(sin(float(gl_InstanceID)*12.9898)*43758.5453)'};
#endif
vU=uv;
vec3 objectNormal=normal.xyz; vec3 transformed=position.xyz;`;
    if(art==='auto') vb+=`{ int w=int(aRad+.5); if(w>0){ vec4 c=uRad[w-1]; transformed-=c.xyz; transformed=dreh(transformed,uDreh.x/max(c.w,.1)); objectNormal=dreh(objectNormal,uDreh.x/max(c.w,.1)); if(c.x>.3){ transformed=lenk(transformed,uDreh.y); objectNormal=lenk(objectNormal,uDreh.y); } transformed+=c.xyz; } else { vDe=0.; for(int i=0;i<6;i++) if(uBe[i].w>0.){ vec3 d=(transformed-uBe[i].xyz)/vec3(.6,.6,.40); float f=exp(-dot(d,d)*1.5)*uBe[i].w; vec3 p=transformed; transformed.xy+=uBn[i]*f*(.75+.55*sin(p.x*11.+p.z*19.)*sin(p.y*13.+p.z*7.)); transformed.z-=f*.18*sin(p.x*9.+p.y*8.); vDe+=f*6.; } } }`;
    if(art==='figur') vb+=`{ mat4 h=haut(); transformed=(h*vec4(position,1.)).xyz.zxy; objectNormal=normalize(mat3(h)*aNM.xyz).zxy; vM=aNM.w*127.; vHo=position.y; }`;
    if(art==='haar') vb+=`{ mat4 h=haut(); transformed=(h*vec4(position,1.)).xyz.zxy; vec3 t=normalize(mat3(h)*aT).zxy; vec3 cl=(inverse(modelMatrix)*vec4(cameraPosition,1.)).xyz; vec3 sd=normalize(cross(t,cl-transformed)); transformed+=sd*aS.x*max(aS.y*1.25*uHb,length(cl-transformed)*uPx*min(1.,aS.y*5000.)); objectNormal=normalize(cross(sd,t)); if(dot(objectNormal,cl-transformed)<0.) objectNormal=-objectNormal; objectNormal=normalize(objectNormal+vec3(0,0,.35)); vU=vec2(aS.x,0.); vWN=t; }`;
    if(art==='auto') s.vertexShader='attribute float aRad; uniform vec4 uBe[6]; uniform vec2 uBn[6]; varying float vDe;\n'+s.vertexShader; if(art==='welt') s.vertexShader='attribute float aO; uniform float uPx;\n'+s.vertexShader;
    if(art==='welt') vb+='vOff=aO; if(vC.a>247.5&&vC.a<248.5){ vec3 w=(modelMatrix*vec4(position,1.)).xyz; transformed+=normal*max(0.,length(w-cameraPosition)*uPx*1.5-.006)/length(modelMatrix[0].xyz); }';
    s.vertexShader=s.vertexShader.replace('#include <beginnormal_vertex>',vb).replace('#include <begin_vertex>','').replace('#include <worldpos_vertex>',`vec4 worldPosition=vec4(transformed,1.);
#ifdef USE_INSTANCING
 worldPosition=instanceMatrix*worldPosition; vWN=normalize(mat3(modelMatrix)*mat3(instanceMatrix)*objectNormal);
#else
 ${art==='haar'?'vWN=normalize(mat3(modelMatrix)*vWN);':'vWN=normalize(mat3(modelMatrix)*objectNormal);'}
#endif
 worldPosition=modelMatrix*worldPosition; vWP=worldPosition.xyz;`);
    s.fragmentShader=PARS+`varying vec4 vC; varying vec2 vU; varying float vOff; varying vec3 vIn; flat varying float vRnd; uniform sampler2D uMap,uNor,uOrm; ${art==='figur'?'varying float vM,vHo; uniform vec3 uHf; uniform vec4 uKl;':''} ${art==='auto'?'uniform float uBrems,uLi; varying float vDe;':''}
precision highp sampler2DArray; uniform sampler2DArray uA,uN; uniform sampler2D uPb,uRa; uniform vec4 uRr; uniform vec2 uSt; uniform float uGr[8]; float gR=.85,gM=0.,gS=1.,gSp=0.; vec3 totalSpiegel=vec3(0.); vec3 gC=vec3(1.),gE=vec3(0.);
vec3 tbn(vec3 n,vec3 t,vec3 b,vec3 q,float k){ vec2 a=(q.xy*2.-1.)*k; return normalize(t*a.x+b*a.y+n*sqrt(max(.05,1.-dot(a,a)))); }
vec3 uvn(vec3 n,vec2 uv,vec3 q,float k){ vec3 q0=dFdx(vWP),q1=dFdy(vWP); vec2 s0=dFdx(uv),s1=dFdy(uv); vec3 q1p=cross(q1,n),q0p=cross(n,q0); vec3 T=q1p*s0.x+q0p*s1.x,B=q1p*s0.y+q0p*s1.y; float d=max(dot(T,T),dot(B,B)); float s=d==0.?0.:inversesqrt(d); vec2 a=(q.xy*2.-1.)*k; return normalize(T*(a.x*s)+B*(a.y*s)+n*sqrt(max(.05,1.-dot(a,a)))); }
// Strassenschmutz: d = Abstand zum Bordstein, s = laengs/quer zur Strasse
float rand_(vec2 p){ vec2 q=(p-uRr.xy)/uRr.zw; return q.x<0.||q.y<0.||q.x>1.||q.y>1.?6.:texture2D(uRa,q).r*6.; }
void asphalt(inout vec3 a,inout vec3 q){ vec2 w=vWP.xy,s=vec2(dot(w,uSt),dot(w,vec2(-uSt.y,uSt.x))); float d=rand_(w),f=length(vWP-cameraPosition),g=fbm(w*.31),k=fbm(w*2.7+5.),h=dot(a,vec3(.3,.59,.11));
 a=mix(vec3(h)*vec3(1.02,1.,.96),a,.35)*(.21+.30*g+.12*k);
 // Flicken: rechteckig ausgeschnitten und neu geteert, mit dunkler Naht
 vec2 z=vec2(7.3,3.7),c=floor(s/z),u=s-c*z; float r=h21(c+3.1),r2=h21(c+17.7),r3=h21(c*1.7+41.3); if(r<.42){ vec2 m=z*vec2(.3+.4*r2,.35+.3*r3),b=vec2(.5+2.1*r3,.35+1.1*r2),e=abs(u-m)-b+(k-.45)*.12; float i=max(e.x,e.y); float n=1.-smoothstep(-.02,.03,i); a*=mix(1.,r3>.3?.62+.2*k:1.22,n); a*=1.-.5*(1.-smoothstep(.02,.055,abs(i+.01)))*step(i,.1); q.b=mix(q.b,.82,n*.5); q.xy=mix(q.xy,vec2(.5),n*.35); }
 // Risse
 { vec2 e=s+vec2(fbm(w*4.)-.5,fbm(w*4.+8.)-.5)*.5; float b=.006+f*.0011,m=smoothstep(.5,.62,fbm(w*.21+9.)),m2=smoothstep(.4,.55,rau(w*.33+50.));
  float l1=abs(e.y-floor(e.y/2.9+.5)*2.9+(rau(vec2(e.x*.35,floor(e.y/2.9+.5)*7.))-.5)*1.6); float l2=abs(e.x-floor(e.x/6.1+.5)*6.1+(rau(vec2(e.y*.5,floor(e.x/6.1+.5)*5.))-.5)*2.2);
  vec2 z2=e*1.9,ic=floor(z2),fc=z2-ic; float d1=9.,d2=9.; if(m>.01) for(int j=-1;j<2;j++) for(int i=-1;i<2;i++){ vec2 o=vec2(i,j),p=o+vec2(h21(ic+o),h21(ic+o+37.))-fc; float q2=length(p); if(q2<d1){ d2=d1; d1=q2; } else d2=min(d2,q2); }
  float ri=(1.-smoothstep(b*.5,b*2.2,l1))*m2+(1.-smoothstep(b*.5,b*2.2,l2))*(1.-m2)*.8+(1.-smoothstep(b,b*4.,d2-d1))*m*.7; a*=1.-min(ri,1.)*.55*clamp(1.5-f/32.,0.,1.); }
 // Reifenspuren: dunkel, glatt gefahren
 { float t=exp(-pow((d-3.05)*2.6,2.))+exp(-pow((d-4.55)*2.6,2.)); t*=.55+.6*g; a*=1.-.2*t; q.b-=.1*t; }
 // Oel und Tropfen aus Klimaanlagen
 { float o=smoothstep(.63,.7,fbm(w*1.15+31.)); a*=1.-.62*o; q.b=mix(q.b,.38,o*.8); vec2 c2=floor(w*1.4),v=fract(w*1.4)-.5-.6*(vec2(h21(c2),h21(c2+9.))-.5); float p=(1.-smoothstep(.05,.05+.13*h21(c2+4.),length(v)))*step(.66,h21(c2+2.)); a*=1.-.5*p*clamp(1.5-f/20.,0.,1.); }
 // Staub und Sand am Rand
 { float n=k*.7+g*.6,m=(1.-smoothstep(.05,1.25,d+(n-.6)*1.3)); a=mix(a,vec3(.29,.24,.175)*(.55+.75*k),m*.6); q.b=mix(q.b,.95,m); a=mix(a,vec3(.3,.262,.205),.16*smoothstep(.4,.7,g)); a*=1.-.5*(1.-smoothstep(0.,.1,d)); }
}
void gehweg(inout vec3 a,inout vec3 q){ vec2 w=vWP.xy; float g=fbm(w*.42+3.),k=fbm(w*2.3),f=length(vWP-cameraPosition),y=dot(a,vec3(.3,.59,.11)); a=mix(a,vec3(y)*vec3(1.04,.98,.9),.42)*(.62+.4*g+.14*k);
 vec2 c=floor(w/1.25),fu=abs(fract(w/1.25)-.5); float r=h21(c); a*=.95+.1*r; a*=1.-.3*smoothstep(.486,.497,max(fu.x,fu.y))*clamp(1.5-f/18.,0.,1.); float o=smoothstep(.58,.7,fbm(w*.95+13.)); a*=1.-.5*o; q.b=mix(q.b,.5,o*.5); vec2 c2=floor(w*3.1),v=fract(w*3.1)-.5-.6*(vec2(h21(c2),h21(c2+9.))-.5); a*=1.-.55*(1.-smoothstep(.05,.1,length(v)))*step(.72,h21(c2+2.))*clamp(1.4-f/14.,0.,1.); a=mix(a,vec3(.34,.285,.21)*(.7+.6*k),.42*smoothstep(.42,.68,k*.6+g*.5)); }
// Hauswand in Meeresluft: Farbton je Haus, Regenstreifen, ueberstrichene Felder, abgeplatzter Putz, nasser Sockel, Risse
void fassade(inout vec3 a,inout vec3 q,vec2 w,float off,float st){ float z=w.y,f=length(vWP-cameraPosition),h=h21(vec2(off*91.7,3.3)),h2=h21(vec2(off*57.1,8.9)),g=fbm(w*.19+off*13.),k=fbm(w*1.6+off*7.),fe=fbm(w*6.3); float y=dot(a,vec3(.3,.59,.11));
 a=mix(vec3(y),a,.78+.3*h2)*mix(vec3(.93,.97,1.),vec3(1.02,.98,.93),h)*(.72+.26*h2)*(.74+.46*g);
 // ueberstrichen
 { vec2 c=vec2(4.7,3.2),i=floor(w/c+vec2(off*5.,0.)),u=w/c+vec2(off*5.,0.)-i; float r=h21(i+off*31.),r2=h21(i+7.7); if(r<.24*st){ vec2 e=abs(u-vec2(.3+.4*r2,.45))-vec2(.16+.26*r2,.2+.22*h21(i+2.)); float n=1.-smoothstep(-.004,.012,max(e.x,e.y)+(fe-.45)*.03); a*=mix(vec3(1.),r<.12?vec3(1.13,1.12,1.1):vec3(.80,.79,.77),n*.8); } }
 // Regenstreifen: laufen von Kanten senkrecht herunter
 { float t=fract((z-.4)/3.1),s1=rau(vec2(w.x*7.+off*40.,floor((z-.4)/3.1)*3.7)),s2=rau(vec2(w.x*2.1+off*11.,z*.16)); float m=smoothstep(.55,.95,s1)*pow(t,1.7)*smoothstep(.3,.65,s2); a*=1.-.5*m*st; a*=1.-.36*st*smoothstep(.48,.78,fbm(vec2(w.x*1.5+off*3.,z*.09))); }
 // Putz abgeplatzt: grauer Zement, heller Bruchrand
 { float p=fbm(w*.62+off*21.)+.35*(fe-.45)+.13*smoothstep(3.2,.3,z),e=smoothstep(.765,.778,p)*st,rd=smoothstep(.745,.765,p)*st-e; vec3 ze=vec3(.30,.285,.26)*(.65+.8*k); a=mix(a,ze,e*.88); a*=1.+.22*rd; q.b=mix(q.b,.96,e); q.xy+=vec2(rd*.10,-rd*.10); }
 // Sockel: Naesse und Salz steigen hoch
 { float ho=.45+1.5*fbm(vec2(w.x*.55+off*9.,2.))+.3*(k-.45),n=smoothstep(ho+.05,ho-.35,z),r=smoothstep(.16,.0,abs(z-ho)); a=mix(a,a*vec3(.56,.52,.46),n*.8*st); a=mix(a,vec3(.62,.59,.53),r*.2*st); }
 // feine Risse
 if(f<45.){ vec2 e=w+vec2(fbm(w*2.2)-.5,fbm(w*2.2+8.)-.5)*.9; float l1=abs(e.x-floor(e.x/5.3+.5)*5.3+(rau(vec2(e.y*.5,floor(e.x/5.3+.5)*5.))-.5)*2.); a*=1.-.28*st*(1.-smoothstep(.003+f*.0004,.010+f*.0016,l1))*smoothstep(.45,.6,fbm(w*.4+30.))*clamp(1.4-f/32.,0.,1.); }
 a*=.9+.2*fe;
}
// Haeuser in der Ferne: Achsen mit Fenstern, Balkonen, Klimageraeten und Waesche statt einer Tapete
vec3 gNacht=vec3(0.);
float kast(vec2 u,vec2 m,vec2 h,vec2 fw){ vec2 d=(h-abs(u-m))/max(fw,vec2(.004))+.5; d=clamp(d,0.,1.); return d.x*d.y; }
void hochhaus(inout vec3 a,inout vec3 q,vec2 w,vec3 c0){
 float id=h21(floor(c0.xy*917.)+floor(c0.z*613.)),i2=h21(vec2(id*91.,3.7)),bw=2.7+1.1*i2,z=w.y-.6,fl=3.05; vec2 fw=vec2(length(vec2(dFdx(w.x),dFdy(w.x))),length(vec2(dFdx(w.y),dFdy(w.y))));
 float ix=floor(w.x/bw),iz=floor(z/fl); vec2 u=vec2(w.x-ix*bw,z-iz*fl); float hs=h21(vec2(ix*.37+id*53.,id*17.)),hw=h21(vec2(ix*1.7+id*31.,iz*2.3+id*7.)),h3=h21(vec2(iz*3.1+id*11.,ix*.9+3.)),mx=bw*.5;
 vec3 put=c0*(.92+.16*i2); a=put; a*=.94+.12*h21(vec2(ix,iz)+id*9.); float gl=0.,typ=hs<.46+.2*id?1.:hs<.88?0.:2.;
 a*=1.-.22*kast(u,vec2(mx,.06),vec2(bw,.07),fw); // Deckenkante
 if(iz<0.){ gl=kast(u,vec2(mx,1.7),vec2(bw*.42,1.3),fw); a=mix(a,hw<.5?vec3(.05):vec3(.16,.13,.10),gl); gl*=step(hw,.5); }
 else if(typ>.5&&typ<1.5){ float hb=bw*(.40+.06*id); float n=kast(u,vec2(mx,1.62),vec2(hb,1.18),fw); a=mix(a,put*.20*(.65+.5*smoothstep(2.8,.8,u.y)),n*(hw<.22?.35:1.)); // tiefe Loggia, manche verglast
  float t=kast(u,vec2(mx+(h3-.5)*.5,1.45),vec2(.62,1.02),fw); a=mix(a,vec3(.035,.04,.045),t); gl=max(t*.8,n*step(hw,.22)); if(hw<.22) a=mix(a,vec3(.07,.085,.095),n*.8);
  float br=kast(u,vec2(mx,.55),vec2(hb+.12,.48),fw); vec3 bc=id<.35?put*1.06:id<.7?mix(put,vec3(.75,.72,.66),.55):put*.8; a=mix(a,bc,br*(id>.86?.35:1.)); gl*=1.-br; a*=1.-.35*kast(u,vec2(mx,1.1),vec2(hb,.07),fw);
  if(h3>.80) a=mix(a,h21(vec2(ix*5.,iz*3.)+id)<.5?vec3(.62,.60,.58):vec3(.30,.10,.09)+.3*h21(vec2(ix,iz*7.)),kast(u,vec2(mx+(hw-.5)*.6,.95),vec2(.55,.34),fw)); }
 else if(typ<.5){ float t=kast(u,vec2(mx,1.65),vec2(.60,.68),fw); a=mix(a,put*1.1,kast(u,vec2(mx,1.65),vec2(.70,.78),fw)-t); a=mix(a,h3<.25?vec3(.17,.10,.06):vec3(.04,.05,.06),t); gl=t*step(.25,h3); a=mix(a,vec3(.6),gl*kast(u,vec2(mx,1.65),vec2(.035,.68),fw)); a*=1.-.3*kast(u,vec2(mx,2.38),vec2(.62,.05),fw); a*=1.-.28*kast(u,vec2(mx,.75),vec2(.45,.22),fw)*step(.5,hw);
  if(hw>.62){ vec2 m=vec2(mx+.98,.95); a=mix(a,vec3(.55,.54,.5),kast(u,m,vec2(.36,.26),fw)); a*=1.-.55*kast(u,m-vec2(.06,0.),vec2(.18,.19),fw); a*=1.-.3*kast(u,m-vec2(0.,.42),vec2(.36,.14),fw); } }
 else { float t=kast(u,vec2(mx,2.1),vec2(.30,.30),fw); a=mix(a,vec3(.06),t); gl=t; a=mix(a,vec3(.33,.31,.28),kast(u,vec2(mx+.55,fl*.5),vec2(.055,fl),fw)); }
 float k=fbm(w*vec2(.5,.13)+id*40.); a*=.80+.42*k; a=mix(a,vec3(.30,.28,.25),smoothstep(.60,.70,fbm(w*.33+id*20.))*.55*(1.-gl)); q=vec3(.5,.5,mix(.93,.10,gl));
 if(uNa>.5){ float an=step(h21(vec2(ix*2.9+id*3.,iz*1.3+id*77.)),iz<0.?.6:.36); vec3 f=h3<.6?vec3(1.,.62,.28):h3<.85?vec3(1.,.84,.6):vec3(.62,.82,1.); gNacht=f*an*gl*(.4+.5*hw)*.75; } }
void kachel(int l,vec3 c0,float off){ vec3 n=normalize(vWN); { vec3 fn=normalize(cross(dFdx(vWP),dFdy(vWP))); if(dot(fn,n)<0.) fn=-fn; if(dot(fn,n)<.975&&l!=4&&l!=7) n=fn; } bool bo=l==4||l==5||l==7||abs(n.z)>.75; vec3 t=bo?vec3(1.,0.,0.):normalize(vec3(-n.y,n.x,0.)),b=bo?vec3(0.,1.,0.):vec3(0.,0.,1.); vec2 uv=vec2(dot(vWP,t)+off*3.7,bo?vWP.y:vWP.z+off*1.3)/uGr[l]; vec3 a=texture(uA,vec3(uv,float(l))).rgb,q=texture(uN,vec3(uv,float(l))).rgb;
 if(l==0) a+=texture2D(uPb,uv).rgb*2.*c0; vec2 w=vec2(dot(vWP,t),bo?vWP.y:vWP.z);
 if(l==6){ if(bo) a=c0*(.62+.3*fbm(w*.7)); else { hochhaus(a,q,w,c0); } gC=a; gR=clamp(q.b,.08,1.); gSp=gR<.5?.05:0.; gN=n; return; }
 if(!bo){ float z=vWP.z,lo=max(0.,1.-z/1.6)*(.3+fbm(w*1.7)); a=mix(a,vec3(.255,.196,.127),min(lo,.75)); float st=smoothstep(.52,.72,fbm(vec2(w.x*2.6,w.y*.13)+off)); a=mix(a,a*vec3(.62,.58,.52),st*.45); if(l==0||l==1||l==6) fassade(a,q,w,off,l==6?.8:l==1?.6:1.); else a*=.86+.28*fbm(w*.22+off); q.xy=mix(vec2(.5),q.xy,1.15); }
 else if(l==4) asphalt(a,q); else if(l==7) gehweg(a,q);
 gC=a; gR=clamp(q.b,.3,1.); gN=bo&&n.z<0.?n:tbn(n,t,b,q,1.);
 if(uWe>.01){ if(bo&&n.z>.5&&vWP.z<.6){ float w=pfuetze(vWP.xy); gC*=mix(1.,.46,uWe)*(1.-.35*w); gR=mix(mix(gR,.42,uWe*.8),.06,w); gN=normalize(mix(gN,vec3(0.,0.,1.),max(w,uWe*.4))); if(uSs>.5) gS=mix(1.,.12,uWe); } else { gC*=1.-(bo?.35:.20)*uWe; gR*=1.-.3*uWe; } } }
`+s.fragmentShader;
    const F={welt:`int l=int(vC.a+.5); if(l<8){ kachel(l,lin(vC.rgb),vOff); gE=gNacht; } else { gC=lin(vC.rgb); gN=normalize(vWN); gR=.7; if(vWP.z<-.9){ float s=fbm(vWP.xy*.35),k=fbm(vWP.xy*9.); gC*=(.72+.35*s+.28*k)*mix(vec3(.5,.47,.44),vec3(1.),smoothstep(-2.25,-1.75,vWP.z+.18*s)); gR=mix(.35,.95,smoothstep(-2.2,-1.8,vWP.z)); } else if(l==251){ gC=vec3(.05,.046,.04); gR=.09; } else { vec2 w=abs(gN.z)>.7?vWP.xy:vec2(dot(vWP.xy,vec2(-gN.y,gN.x)),vWP.z*1.7); float s=fbm(w*1.9),k=fbm(w*7.3),t=clamp(1.-vWP.z/.5,0.,1.); gC*=mix(.8+.32*s,.42+.6*s+.45*k,t); gC=mix(gC,vec3(.3,.25,.185)*(.6+.8*k),t*.4*smoothstep(.35,.7,s)+t*.1); gR=.85; } } gBoden=(l==4||l==7)&&gN.z>.5&&vWP.z<.6?1.:0.;`,
     teil:`int l=int(vC.a+.5); if(l==254){ gC=vec3(.03,.035,.035); gR=.12; gSp=.075; gN=normalize(vWN); if(uNa>.5&&vRnd<(vWP.z<3.6?.78:.40)){ float w=fract(vRnd*31.7); vec3 f=w<.6?vec3(1.,.62,.28):w<.85?vec3(1.,.84,.6):vec3(.62,.82,1.); float vh=.55+.45*sin((vWP.x+vWP.y)*(9.+w*8.)+w*20.); gE=f*mix(1.,vh,step(.45,w)*step(3.6,vWP.z)*.7)*(.55+.5*fbm(vWP.xy*1.3+vWP.z))*(vWP.z<3.6?.95:.62); } } else if(l<8) kachel(l,lin(vIn),vRnd*9.); else { gC=texture2D(uMap,vU).rgb; ${glas?'if(max(gC.r,max(gC.g,gC.b))<.012) discard;':''} vec3 q=texture2D(uNor,vU).rgb; gR=clamp(q.b,.2,1.); gN=uvn(normalize(vWN)*(gl_FrontFacing?1.:-1.),vU,q,1.); gC*=.8+.35*vRnd; gE=gC*uNa*uGl; if(l==246&&vRnd<.78) gE+=gC*uNa*(fract(vRnd*31.7)<.7?vec3(1.,.80,.55):vec3(.80,.92,1.))*(.34+.22*smoothstep(0.,3.2,vWP.z)); }`,
     auto:`if(vC.a>253.5&&vC.a<254.5){ gC=vec3(.03); gR=.08; gN=normalize(vWN); } else { gC=texture2D(uMap,vU).rgb; vec3 o=texture2D(uOrm,vU).rgb; gC+=lin(vec3(o.r))*lin(vIn); gR=clamp(o.g*(1.-.5*uWe),.07,1.); gM=o.b; gN=uvn(normalize(vWN),vU,texture2D(uNor,vU).rgb,.8); if(vDe>.05){ vec3 q=normalize(cross(dFdx(vWP),dFdy(vWP))); if(dot(q,vWN)<0.) q=-q; gN=normalize(mix(gN,q,min(.85,vDe*1.3))); float k=smoothstep(.62-.5*min(1.,vDe),.95,fbm(vIn.xy+vU*vec2(150.,38.))+.35*min(1.,vDe)); gC=mix(gC,vec3(.16,.15,.14),k*.85); gR=mix(gR,.55,k); } if(vC.a>252.5&&vC.a<253.5) { float ro=step(gC.g*2.,gC.r); gE=gC*(uBrems*ro+uLi*(ro*1.6+(1.-ro)*3.)); } }`,
     figur:`gC=texture2D(uMap,vU).rgb; if(vM<.5){ vec3 k=vec3(.57735); if(vHo>uKl.w) gC=max(gC*uKl.x+cross(k,gC)*uKl.y+k*dot(k,gC)*(1.-uKl.x),0.); gC*=uKl.z; } gN=uvn(normalize(vWN)*(gl_FrontFacing?1.:-1.),vU,texture2D(uNor,vU).rgb,.9); gR=vM>1.5?.55:vM>.5?.12:.95; gS=vM>1.5?.6:vM>.5?1.:.18; if(vM>1.5){ float y=dot(gC,vec3(.3,.59,.11)); gC=mix(vec3(y),gC,.68)*vec3(.95,1.03,1.); gC=mix(gC,uHf*1.1,smoothstep(.25,.8,vC.r)*.9); }`,
     haar:`gC=uHf*(.75+.4*abs(vU.x)); gR=.6; gS=.22; gN=normalize(vWN);`,
     stoff:`gC=lin(vIn)*(gl_FrontFacing?1.:.5); gR=.55; gN=normalize(vWN)*(gl_FrontFacing?1.:-1.);`,
     laub:`vec4 q=texture2D(uMap,vU,-1.6); if(q.a<.45) discard; gC=mix(q.rgb,vec3(.26,.255,.12),.28); gR=.6; gN=normalize(vWN*(gl_FrontFacing?1.:-1.)+vec3(0.,0.,.35)); gAO=.8;`,
     glas:`gC=vec3(${glas?'.035,.04,.038':'.02,.025,.025'}); if(vC.a<250.) gC=vec3(.42,.4,.33); ${glas?'gSp=.07;':''} gR=.05; gN=normalize(vWN*(gl_FrontFacing?1.:-1.));`}[art];
    let g=s.fragmentShader.replace('#include <map_fragment>',F+' if(!(dot(gN,gN)>.01)) gN=vec3(0.,0.,1.); diffuseColor.rgb=gC;').replace('#include <roughnessmap_fragment>','float roughnessFactor=gR;').replace('#include <metalnessmap_fragment>','float metalnessFactor=gM;').replace('#include <normal_fragment_begin>',`float faceDirection=1.; ${art==='haar'?'vec3 vv=normalize(cameraPosition-vWP); gN=normalize(cross(cross(gN,vv),gN)+vec3(0.,0.,.4));':''} vec3 normal=normalize((viewMatrix*vec4(gN,0.)).xyz); vec3 nonPerturbedNormal=normal;`).replace('#include <normal_fragment_maps>','').replace('#include <emissivemap_fragment>','totalEmissiveRadiance+=gE;').replace('#include <lights_fragment_maps>',INDIREKT).replace('#include <aomap_fragment>','').replace('#include <color_fragment>','');
    if(art==='haar') g='uniform vec3 uHf;\n'+g.replace(/vec3 outgoingLight\s*=\s*totalDiffuse\s*\+\s*totalSpecular/,'vec3 outgoingLight=totalDiffuse+totalSpecular*.18');
    if(art==='figur') g=g.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 if(vM>1.5){ vec3 n=gN; vec3 s=vec3(.46,.28,.2)*gC; reflectedLight.indirectDiffuse+=s*.16*sonde(vWP,-n); }`);
    if(art==='laub') g=g.replace('#include <lights_fragment_end>',`#include <lights_fragment_end>
 { float d=clamp(dot(normalize((vec4(geometryViewDir,0.)*viewMatrix).xyz),-vec3(${SN}))*.5+.5,0.,1.); reflectedLight.indirectDiffuse+=gC*vec3(.9,1.15,.35)*d*.55*dot(sonde(vWP,vec3(0.,0.,1.)),vec3(.33)); }`);
    if(art==='glas') g=g.replace('#include <opaque_fragment>',`float fr=pow(1.-clamp(dot(normal,normalize(vViewPosition)),0.,1.),4.); diffuseColor.a=${glas?'mix(.62,.95,fr)':'mix(.34,.9,fr)'}; if(vC.a<250.) diffuseColor.a=mix(.13,.8,fr); ${glas?'{ float st=fbm(vWP.xy*3.+vWP.z*2.); outgoingLight+=vec3(.55,.47,.36)*dot(sonde(vWP+gN,gN),vec3(.33))*.16*st; }':''}
#include <opaque_fragment>`);
    if(art==='glas'&&glas) g=g.replace('outgoingLight+=vec3(.55','if(uNa>.5){ bool oben=vWP.z>3.7,an=vRnd<(oben?.40:.78); float w=fract(vRnd*31.7); vec3 f=w<.6?vec3(1.,.62,.28):w<.85?vec3(1.,.84,.6):vec3(.62,.82,1.); if(oben&&an){ diffuseColor.a=.86; outgoingLight+=f*(.30+.22*st); } else if(!oben){ diffuseColor.a=mix(.24,.8,fr); } } outgoingLight+=vec3(.55');
    s.fragmentShader=g.replace('#include <opaque_fragment>',DUNST);
  };
  return m;
}
export let SN='0.,0.,1.'; export function sonneRichtung(v){ SN=[v.x,v.y,v.z].map(x=>x.toFixed(4)).join(','); }
// Tiefenmaterial fuer Schatten (Figuren, Raeder, Laub)
export function tiefe(art,extra={}){
  const m=new THREE.MeshDepthMaterial({depthPacking:THREE.RGBADepthPacking,side:THREE.DoubleSide}); m.customProgramCacheKey=()=>'t'+art;
  m.onBeforeCompile=s=>{ Object.assign(s.uniforms,extra);
    if(art==='figur') s.vertexShader=`uniform sampler2D uK; attribute vec4 aJ; attribute vec4 aW;
mat4 kn(float j){ int k=int(j+.5)*3; vec4 a=texelFetch(uK,ivec2(k,0),0),b=texelFetch(uK,ivec2(k+1,0),0),c=texelFetch(uK,ivec2(k+2,0),0); return transpose(mat4(a,b,c,vec4(0,0,0,1))); }
`+s.vertexShader.replace('#include <begin_vertex>','mat4 h=kn(aJ.x)*aW.x+kn(aJ.y)*aW.y+kn(aJ.z)*aW.z+kn(aJ.w)*aW.w; vec3 transformed=(h*vec4(position,1.)).xyz.zxy;');
    if(art==='laub'){ s.vertexShader='varying vec2 vU;\n'+s.vertexShader.replace('#include <begin_vertex>','vec3 transformed=position; vU=uv;'); s.fragmentShader='varying vec2 vU; uniform sampler2D uMap;\n'+s.fragmentShader.replace('#include <map_fragment>','if(texture2D(uMap,vU).a<.42) discard;'); } };
  return m;
}
