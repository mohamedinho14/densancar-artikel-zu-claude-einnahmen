// Linse: Tiefenunschaerfe fuer Gespraeche und Vorspann, Bewegungsunschaerfe bei schneller Fahrt (nur was weiter weg ist als das eigene Auto)
import * as THREE from 'three'; import {Pass,FullScreenQuad} from 'three/examples/jsm/postprocessing/Pass.js';
export class Linse extends Pass{
  constructor(kam,tiefe){ super(); this.k=kam; this.tiefe=tiefe; this.enabled=false; this.alt=new THREE.Matrix4(); this.jetzt=new THREE.Matrix4(); this.g=new THREE.Vector2(1,1); this.st=0; this.be=0; this.fo=3;
    this.m=new THREE.ShaderMaterial({depthTest:false,depthWrite:false,toneMapped:false,uniforms:{t:{value:null},z:{value:null},g:{value:this.g},nf:{value:new THREE.Vector2()},st:{value:0},fo:{value:3},be:{value:0},ab:{value:8},inv:{value:new THREE.Matrix4()},alt:{value:this.alt},T:{value:0}},vertexShader:'varying vec2 u; void main(){ u=uv; gl_Position=vec4(position.xy,0.,1.); }',fragmentShader:`varying vec2 u; uniform sampler2D t,z; uniform vec2 g,nf; uniform float st,fo,be,ab,T; uniform mat4 inv,alt;
float lz(vec2 q){ float d=texture2D(z,q).r; return nf.x*nf.y/(nf.y-d*(nf.y-nf.x)); } float h(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
// Zerstreuungskreis in Bildpunkten: hinter der Schaerfe weich ansteigend, davor nur wenig
float kr(float d){ float c=(d-fo)/d; return clamp(c>0.?max(0.,c-.12)*1.15:-c*.5,0.,1.)*st*g.y*.0115; }
void main(){ vec3 c=texture2D(t,u).rgb; float d=lz(u);
 if(st>.01){ float r0=kr(d),mx=st*g.y*.0115; vec3 s=min(c,vec3(24.)); float w=1.; float a0=h(gl_FragCoord.xy+T)*6.283; for(int i=1;i<=34;i++){ float f=sqrt(float(i)/34.),a=a0+float(i)*2.39996; vec2 q=u+vec2(cos(a),sin(a))*f*mx/g; float e=lz(q),k=kr(e); if(e>d+.3) k=min(k,r0); float x=smoothstep(f*mx-1.,f*mx+1.,k); vec3 b=min(texture2D(t,q).rgb,vec3(24.)); x*=1.+min(2.5,max(0.,dot(b,vec3(.33))-1.)*1.2); s+=b*x; w+=x; } c=s/w; }
 if(be>.01&&d>ab){ vec4 p=inv*vec4(vec3(u,texture2D(z,u).r)*2.-1.,1.); vec4 q=alt*vec4(p.xyz/p.w,1.); vec2 v=(u-(q.xy/q.w*.5+.5))*be; float l=length(v*g); if(q.w>0.&&l>.7){ v*=min(1.,g.y*.028/l); float j=h(gl_FragCoord.xy+T)-.5,w=1.; vec3 s=c; for(int i=-4;i<=4;i++){ if(i==0) continue; vec2 o=u+v*(float(i)+j)/8.; if(lz(o)<ab) continue; s+=texture2D(t,o).rgb; w+=1.; } c=s/w; } }
 gl_FragColor=vec4(c,1.); }`}); this.q=new FullScreenQuad(this.m); }
  setSize(w,h){ this.g.set(w,h); }
  // vor jedem Bild: schaerfe = Entfernung oder 0, tempo in m/s, dt; schnitt = Kamera gesprungen
  stell(schaerfe,tempo,abstand,dt,schnitt){ const zi=schaerfe?1:0; this.st=schnitt?zi:this.st+(zi-this.st)*Math.min(1,dt*4); if(schaerfe) this.fo=schnitt?schaerfe:this.fo+(schaerfe-this.fo)*Math.min(1,dt*6); this.be=schnitt?0:Math.min(1,Math.max(0,(tempo-6)/9))*Math.min(1.4,.5/60/Math.max(dt,.004)); this.ab=abstand; this.jetzt.multiplyMatrices(this.k.projectionMatrix,this.k.matrixWorldInverse); this.enabled=this.st>.01||this.be>.01; if(!this.enabled) this.alt.copy(this.jetzt); }
  render(R,aus,ein){ const u=this.m.uniforms,k=this.k; u.t.value=ein.texture; u.z.value=this.tiefe(); u.nf.value.set(k.near,k.far); u.st.value=this.st; u.fo.value=this.fo; u.be.value=this.be; u.ab.value=this.ab; u.T.value=(u.T.value+1.37)%17; u.inv.value.copy(this.jetzt).invert(); R.setRenderTarget(this.renderToScreen?null:aus); this.q.render(R); this.alt.copy(this.jetzt); }
}
