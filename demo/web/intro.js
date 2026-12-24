// Vorspann: Kamerafahrten vom Meer bis zu Karims Tuktuk. Der Spieler steht solange unsichtbar am Bildort,
// damit Verkehr, Menschen, Licht und Schatten dort genauso laufen wie im Spiel. Ueberspringen: Klick, Leertaste, Tippen.
const D='alex-vorspann';
// [Dauer, Bildort (s,off), Kamera von, Kamera bis, Blick von, Blick bis, Oeffnung von, bis]  Punkte als [s, off, Hoehe]
const B=[
 {t:7.5,o:[-243,6],p:[[-318,-128,2.2],[-304,-104,4.4]],z:[[-240,-10,9],[-240,-4,9]],f:[48,45],titel:1},
 {t:5.5,o:[-243,6],p:[[-247,-13,.9],[-247,-9,1.2]],z:[[-251,40,3.4],[-251,42,3.6]],f:[40,38]},
 {t:5.5,o:[20,5.2],p:[[16,-1.6,1.5],[13,-1.6,1.5]],z:[[-4,5,2],[-4,2,2]],f:[48,46],bahn:1},
 {t:6.5,o:[88,5.2],p:[[112,1.6,8.5],[92,1.2,5.2]],z:[[60,.6,5.5],[40,.6,3.6]],f:[50,50]},
 {t:5.5,o:[118,5.2],p:[[121,2.7,1.25],[127,2.6,1.3]],z:[[146,4.4,1.5],[152,4.0,1.5]],f:[36,36]},
 {t:6,karim:1},{t:3.2,heim:1}];
const mi=(a,b,k)=>a+(b-a)*k,wei=k=>k*k*(3-2*k);
export class Intro{
  constructor(c){ this.c=c; this.i=-1; }
  static offen(){ try{ return !localStorage.getItem(D); }catch{ return false; } }
  static vergiss(){ try{ localStorage.removeItem(D); }catch{} }
  start(){ const c=this.c; this.heim=[c.pos.x,c.pos.y,c.yaw()]; this.an=true; const e=this.e=document.createElement('div'); e.id='vorspann'; e.innerHTML='<i></i><b lang="ar" dir="rtl">إسكندرية</b><span></span>'; e.lastChild.textContent=c.T('weg'); document.getElementById('spiel').append(e); document.body.classList.add('film');
    c.AU().rede={film:this,i:-1,s:{},n:{l:null,x:1e6,y:1e6}}; c.Ton.musik(1); this.naechster(); }
  naechster(){ const c=this.c; this.i++; this.t=0; const b=this.b=B[this.i]; if(!b){ this.ende(); return; } const [hx,hy,hw]=this.heim; if(b.o){ const [x,y]=c.an(...b.o); c.pos.set(x,y,0); } else { c.pos.set(hx,hy,0); c.yaw(hw); }
    if(b.bahn){ const q=c.ME()?.B[0]; if(q){ q.s=q.ks-15; q.v=7; q.war=true; q.steht=0; } } c.fuelle(); c.unter(c.T('w_karim'),c.T('v_'+this.i)); c.Ton.sprich(c.TX.ar['v_'+this.i],false,1,1.02); this.e.classList.toggle('titel',!!b.titel); this.stell(0); }
  stell(k){ const c=this.c,b=this.b,[hx,hy,w]=this.heim; let p,z,f; const lok=(v,q,h)=>[hx+Math.cos(w)*v-Math.sin(w)*q,hy+Math.sin(w)*v+Math.cos(w)*q,h];
    if(b.o){ const g=(q,j)=>{ const [x,y]=c.an(mi(q[0][0],q[1][0],k),mi(q[0][1],q[1][1],k)); return [x,y,mi(q[0][2],q[1][2],k)]; }; p=g(b.p); z=g(b.z); f=mi(b.f[0],b.f[1],k); }
    else if(b.karim){ const a=mi(.62,.25,k),r=mi(2.1,1.5,k); p=lok(Math.cos(a)*r,Math.sin(a)*r*this.seite(),1.62); z=lok(0,0,1.52); f=34; }
    else { const q=wei(k); p=lok(mi(-7,-3.4,q),mi(.5,0,q),mi(4.6,1.95,q)); z=lok(mi(6,3,q),0,mi(1.2,1.5,q)); f=mi(44,52,q); }
    this.g??={}; c.S.regie=this.g=Object.assign(k?this.g:{},{p,z,f}); }
  // auf welcher Seite von Karim ist mehr Platz (dort nicht das Tuktuk)?
  seite(){ if(this.sd) return this.sd; const c=this.c,[x,y,w]=this.heim,t=c.S.tt,q=t?-(t.x-x)*Math.sin(w)+(t.y-y)*Math.cos(w):0; return this.sd=q>0?-1:1; }
  lauf(dt){ const c=this.c,b=this.b; if(!this.an) return; this.t+=dt; const k=Math.min(1,this.t/b.t); this.stell(Math.max(k,1e-4)); c.ich().o.visible=!b.o; const letzte=this.i===B.length-1,a=Math.max(0,1-this.t/(this.i?.35:1.2)),z=letzte?0:Math.max(0,1-(b.t-this.t)/.3); this.e.firstChild.style.opacity=Math.max(a,z); if(this.t>=b.t) this.naechster(); }
  ende(){ if(!this.an) return; this.an=false; const c=this.c,[x,y,w]=this.heim; try{ localStorage.setItem(D,'1'); }catch{} c.AU().rede=null; c.S.regie=null; c.Ton.musik(null); c.Ton.still(); document.body.classList.remove('film'); this.e.remove(); c.stelle(x,y,w); c.fuelle(); c.ich().o.visible=true; c.fertig?.(); }
}
