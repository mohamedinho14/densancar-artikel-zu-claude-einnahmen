// node tools/ausschnitt.mjs x0 z0 x1 z1 ziel.json  (Kartenmeter, z = Sueden)
import fs from 'fs';const R=new URL('../',import.meta.url).pathname;globalThis.fetch=async u=>({ok:true,json:async()=>JSON.parse(fs.readFileSync(R+u))});
const D=await import(R+'js/data.js');await D.load(()=>{});const {map,decodeTile,T}=D;
const [x0,z0,x1,z1]=process.argv.slice(2,6).map(Number);const b=[],l=[],a=[];
for(const t of map.tiles.values()){if(Math.abs(t.x*T+T/2-(x0+x1)/2)>(x1-x0)/2+T||Math.abs(t.z*T+T/2-(z0+z1)/2)>(z1-z0)/2+T)continue;decodeTile(t);for(const h of t.bld)if(h.x1>x0&&h.x0<x1&&h.z1>z0&&h.z0<z1)b.push({p:[...h.p],k:h.k,f:h.f,s:h.s,h:h.h});
if(t.land)for(const g of t.land)l.push(g.rings.map(r=>[...r].map((v,i)=>v+(i%2?t.oz:t.ox))));else l.push([[t.ox-T/2,t.oz-T/2,t.ox+T/2,t.oz-T/2,t.ox+T/2,t.oz+T/2,t.ox-T/2,t.oz+T/2]]);for(const g of t.areas)a.push({k:g.k,r:g.rings.map(r=>[...r].map((v,i)=>v+(i%2?t.oz:t.ox)))})}
const e=map.edges.filter(e=>{for(let i=0;i<e.p.length;i+=2)if(e.p[i]>x0&&e.p[i]<x1&&e.p[i+1]>z0&&e.p[i+1]<z1)return true}).map(e=>({c:e.c,w:e.w,ow:e.ow,n:(map.names[e.n]||[]),p:[...e.p]}));
const poi=map.poi.filter(p=>p.x>x0&&p.x<x1&&p.z>z0&&p.z<z1);fs.writeFileSync(process.argv[6],JSON.stringify({b,l,a,e,poi}));console.log(b.length,l.length,a.length,e.length,poi.length)
