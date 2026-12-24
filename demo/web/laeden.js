// Geschaefte kaufen: jeder Laden bringt jede Spielminute Geld. Orte als [Laenge s, Abstand zur Strassenmitte].
import * as THREE from 'three'; import {U} from './licht.js';
export const LISTE=[['werk',205,-5.6,3000,60],['bohne',44,5.7,4500,95],['baeck',-57,5.7,6000,130],['saft',-211,5.4,9000,210],['markt',24,5.7,14000,320],['pizza',-151,5.7,17000,400],['cafe',-163,5.7,22000,540]];
export class Laeden{
  constructor(c){ this.c=c; this.hat=new Set(); this.uhr=60; this.nah=null; if(!c.TEST) try{ for(const k of JSON.parse(localStorage.getItem('alex-laeden')||'[]')) this.hat.add(k); }catch{}
    this.L=LISTE.map(([k,s,o,preis,ein])=>{ let [x,y]=c.an(s,o); [x,y]=c.karte.frei(x,y,.9); return {k,x,y,preis,ein,z:c.karte.hoehe(x,y)}; });
    const g=new THREE.CylinderGeometry(.62,.62,1.1,28,1,true); g.rotateX(Math.PI/2); const f=new THREE.InstancedBufferAttribute(new Float32Array(this.L.length),1); g.setAttribute('aE',f); this.f=f;
    const m=new THREE.ShaderMaterial({transparent:true,depthWrite:false,side:THREE.DoubleSide,blending:THREE.AdditiveBlending,uniforms:{t:U.uT,na:U.uNa},vertexShader:'attribute float aE; varying float h,e; void main(){ e=aE; h=position.z/1.1+.5; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.); }',fragmentShader:'varying float h,e; uniform float t,na; void main(){ float a=pow(1.-h,2.2)*(.75+.25*sin(t*2.4))*(1.-.72*na); gl_FragColor=vec4(mix(vec3(.25,1.3,.45),vec3(.3,.7,1.5),e)*a*.5,a); }'});
    const o=this.o=new THREE.InstancedMesh(g,m,this.L.length); const M=new THREE.Matrix4(); this.L.forEach((l,i)=>{ o.setMatrixAt(i,M.makeTranslation(l.x,l.y,l.z+.55)); f.array[i]=this.hat.has(l.k)?1:0; }); o.frustumCulled=false; c.leb.add(o); }
  einnahmen(){ return this.L.reduce((a,l)=>a+(this.hat.has(l.k)?l.ein:0),0); }
  schritt(dt){ const c=this.c; this.nah=null; if(!c.auto()&&!c.AU().rede) for(const l of this.L) if(Math.hypot(l.x-c.pos.x,l.y-c.pos.y)<1.5) this.nah=l;
    const e=this.einnahmen(); if(e&&(this.uhr-=dt)<=0){ this.uhr=60; c.S.geld+=e; c.Ton.kasse(); c.meld(c.T('einnahme').replace('%s',e)); c.AU().sichern(); } }
  tipp(){ const l=this.nah,c=this.c; if(!l) return ''; const n=c.T('l_'+l.k); return this.hat.has(l.k)?c.T('gehoert').replace('%n',n).replace('%s',l.ein):c.T('kaufen').replace('%n',n).replace('%p',l.preis).replace('%s',l.ein); }
  // E gedrueckt: true, wenn der Tastendruck verbraucht ist
  taste(){ const l=this.nah,c=this.c; if(!l) return false; if(this.hat.has(l.k)) return false; if(c.S.geld<l.preis){ c.meld(c.T('fehlt').replace('%s',l.preis-c.S.geld)); return true; }
    c.S.geld-=l.preis; this.hat.add(l.k); this.f.array[this.L.indexOf(l)]=1; this.f.needsUpdate=true; c.Ton.sieg(); c.gross(c.T('gekauft'),c.T('l_'+l.k)+'  +'+l.ein+' '+c.T('egp')+' / min',1); if(!c.TEST) try{ localStorage.setItem('alex-laeden',JSON.stringify([...this.hat])); }catch{} c.AU().sichern(); return true; }
  neustart(){ try{ localStorage.removeItem('alex-laeden'); }catch{} }
}
