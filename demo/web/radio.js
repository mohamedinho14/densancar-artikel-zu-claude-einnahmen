// Autoradio: eigene, im Browser erzeugte Musik (Rhythmen Maqsum und Mahraganat, Tonleitern Hijaz und Bayati mit Vierteltoenen)
const HIJAZ=[0,1,4,5,7,8,10],BAYATI=[0,1.5,3,5,7,8,10];
const SENDER=[{name:'mahraganat',bpm:104,sk:HIJAZ,gr:50,kick:'x..x..x.x..x..x.',tak:'....x.......x..x',ha:'x.xxx.xxx.xxx.xx',bass:'x..x..x.x..x..x.',art:'square',f:2400},
 {name:'tarab',bpm:84,sk:BAYATI,gr:50,kick:'x.......x.......',tak:'..x...x.....x...',ha:'..xx..x...xx..xx',bass:'x.....x.x.......',art:'sawtooth',f:1500},
 {name:'alex',bpm:122,sk:BAYATI,gr:52,kick:'x...x...x...x...',tak:'..x..x....x..x..',ha:'..x...x...x...x.',bass:'x.x...x.x.x...x.',art:'triangle',f:3200}];
export class Radio{
  constructor(){ this.n=-1; this.an=false; }
  start(A,ziel,rausch){ if(this.A) return; this.A=A; this.r=rausch; const g=this.g=A.createGain(),f=this.f=A.createBiquadFilter(),h=A.createBiquadFilter(); g.gain.value=0; f.type='lowpass'; f.frequency.value=5200; h.type='highpass'; h.frequency.value=110; const e=A.createDelay(1),eg=A.createGain(); e.delayTime.value=.27; eg.gain.value=.24; g.connect(e); e.connect(eg).connect(e); eg.connect(f); g.connect(f).connect(h).connect(ziel); setInterval(()=>this.lauf(),90); }
  // Sender wechseln: aus, 1, 2, 3
  weiter(){ this.n=this.n>=SENDER.length-1?-1:this.n+1; this.t=0; return this.n<0?'radio_aus':'radio_'+SENDER[this.n].name; }
  im(auto){ if(auto===this.an) return; this.an=auto; if(auto&&this.n<0&&!this.war){ this.war=1; this.n=0; this.t=0; } }
  lauf(){ const A=this.A,s=SENDER[this.n]; this.g.gain.setTargetAtTime(this.an&&s?.20:0,A.currentTime,.12); if(!s||!this.an||A.state!=='running'){ this.t=0; return; } if(!this.t||this.t<A.currentTime-.3){ this.t=A.currentTime+.06; this.k=0; this.stufe=0; this.neuesMotiv(s); } const d=60/s.bpm/4; while(this.t<A.currentTime+.32){ this.schlag(s,this.k,this.t,d); this.t+=d; this.k++; } }
  neuesMotiv(s){ // zwei Takte Melodie, spaeter abgewandelt wiederholt
    const m=[]; let st=[4,2,0,5][Math.floor(Math.random()*4)]; for(let i=0;i<32;i++){ const p=i%4===0?.8:i%2===0?.55:.24; if(Math.random()<p){ st+=[-1,-1,1,1,-2,2,0][Math.floor(Math.random()*7)]; st=Math.max(-2,Math.min(8,st)); if(i>=28) st=i===28?1:0; m.push([i,st]); } } this.motiv=m; }
  ton(s,st){ const n=s.sk.length,o=Math.floor(st/n); return s.gr+12+12*o+s.sk[((st%n)+n)%n]; }
  schlag(s,k,t,d){ const i=k%16,A=this.A,T=Math.floor(k/16); if(k%128===0&&k) this.neuesMotiv(s); const voll=T%16>=2; if(s.kick[i]==='x') this.dum(t,.9); if(voll&&s.tak[i]==='x') this.tak(t,.5); if(s.ha[i]==='x') this.riq(t,i%4===0?.12:.06); if(T%4===3&&i>11) this.tak(t,.22+.08*(i-11));
    if(s.bass[i]==='x'){ const g=T%8>5?5:T%4===3?s.sk[1]:0; this.klang('sawtooth',s.gr-12+g,t,d*1.7,.34,420); }
    if(voll) for(const [p,st] of this.motiv) if(p===k%32){ const n=this.ton(s,st),nx=this.motiv.find(q=>q[0]>p),l=Math.min(6,(nx?nx[0]:32)-p)*d; this.leit(s,n,t,l); } }
  hz(n){ return 440*2**((n-69)/12); }
  klang(typ,n,t,l,v,f){ const A=this.A,o=A.createOscillator(),b=A.createBiquadFilter(),g=A.createGain(); o.type=typ; o.frequency.value=this.hz(n); b.type='lowpass'; b.frequency.setValueAtTime(f*2.4,t); b.frequency.exponentialRampToValueAtTime(f,t+l); g.gain.setValueAtTime(.0001,t); g.gain.linearRampToValueAtTime(v,t+.008); g.gain.exponentialRampToValueAtTime(.001,t+l); o.connect(b).connect(g).connect(this.g); o.start(t); o.stop(t+l+.05); }
  leit(s,n,t,l){ const A=this.A,o=A.createOscillator(),o2=A.createOscillator(),v=A.createOscillator(),vg=A.createGain(),b=A.createBiquadFilter(),g=A.createGain(),f=this.hz(n); o.type=o2.type=s.art; o.frequency.setValueAtTime(this.alt||f,t); o.frequency.exponentialRampToValueAtTime(f,t+.045); o2.frequency.setValueAtTime(f*1.006,t); this.alt=f; v.frequency.value=6.2; vg.gain.setValueAtTime(0,t); vg.gain.linearRampToValueAtTime(f*.014,t+Math.max(.12,l)); v.connect(vg); vg.connect(o.frequency); vg.connect(o2.frequency); b.type='bandpass'; b.frequency.value=s.f; b.Q.value=.6; g.gain.setValueAtTime(.0001,t); g.gain.linearRampToValueAtTime(.26,t+.02); g.gain.setValueAtTime(.24,t+l*.7); g.gain.linearRampToValueAtTime(.0001,t+l*.98); o.connect(b); o2.connect(b); b.connect(g).connect(this.g); for(const q of[o,o2,v]){ q.start(t); q.stop(t+l+.05); } }
  dum(t,v){ const A=this.A,o=A.createOscillator(),g=A.createGain(); o.frequency.setValueAtTime(150,t); o.frequency.exponentialRampToValueAtTime(52,t+.11); g.gain.setValueAtTime(v,t); g.gain.exponentialRampToValueAtTime(.001,t+.24); o.connect(g).connect(this.g); o.start(t); o.stop(t+.26); }
  ger(t,f,q,l,v){ const A=this.A,s=A.createBufferSource(),b=A.createBiquadFilter(),g=A.createGain(); s.buffer=this.r; b.type='bandpass'; b.frequency.value=f; b.Q.value=q; g.gain.setValueAtTime(v,t); g.gain.exponentialRampToValueAtTime(.001,t+l); s.connect(b).connect(g).connect(this.g); s.start(t,Math.random()); s.stop(t+l+.02); }
  tak(t,v){ this.ger(t,2100,1.4,.09,v*1.6); this.ger(t,760,3,.05,v); } riq(t,v){ this.ger(t,8200,1.5,.05,v*1.8); }
}
