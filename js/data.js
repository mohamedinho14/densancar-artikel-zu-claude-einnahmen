// Karte laden: Kacheln, Straßennetz, Orte. x = Osten, z = Süden, Meter.
export const T = 320;
export const CLS = ['motorway','trunk','primary','secondary','tertiary','residential','unclassified','living_street','service','unknown','pedestrian','footway','path','steps','track','tram','rail'];
export const map = { tiles: new Map(), edges: [], names: [], nodes: [], poi: [], grid: new Map(), by: {} };
const CELL = 64;
export const key = (a, b) => a * 4096 + b;
const b64 = s => { const b = atob(s), n = b.length, u = new Uint8Array(n); for (let i = 0; i < n; i++) u[i] = b.charCodeAt(i); return u; };

async function get(url, onBytes) {
  const r = await fetch(url); if (!r.ok) throw new Error(url + ' ' + r.status);
  if (!r.body) return r.json();
  const rd = r.body.getReader(), parts = [];
  for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); onBytes(value.length); }
  return JSON.parse(await new Blob(parts).text());
}
export async function load(progress) {
  const total = 5400e3; let got = 0; const on = n => { got += n; progress(Math.min(1, got / total), got); };
  const [city, roads, poi] = await Promise.all([get('data/city.json', on), get('data/roads.json', on), get('data/poi.json', on)]);
  for (const t of city) map.tiles.set(key(t.x + 100, t.z + 100), t);
  map.poi = poi; for (const p of poi) (map.by[p.t] ||= []).push(p);
  map.names = roads.filter(r => r.n).map(r => r.n);
  decodeEdges(b64(roads.find(r => r.edges).edges));
}
function decodeEdges(u8) {
  const dv = new DataView(u8.buffer), N = u8.length, nodeIx = new Map(); let o = 0;
  const node = (x, z) => { const k = (x * 4 + 40000) * 100000 + (z * 4 + 40000); let i = nodeIx.get(k); if (i === undefined) { i = map.nodes.length; nodeIx.set(k, i); map.nodes.push({ x, z, e: [] }); } return i; };
  while (o < N) {
    const n = dv.getUint8(o), c = dv.getUint8(o + 1), f = dv.getUint8(o + 2), w = dv.getUint8(o + 3) / 10, nm = dv.getUint16(o + 4, true); o += 6;
    const p = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++, o += 2) p[i] = dv.getInt16(o, true) / 4;
    const e = { i: map.edges.length, c, ow: f & 3, br: !!(f & 4), w, n: nm, p, len: 0, a: 0, b: 0 };
    for (let i = 2; i < p.length; i += 2) e.len += Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]);
    if (e.len < .3) continue;
    e.a = node(p[0], p[1]); e.b = node(p[n * 2 - 2], p[n * 2 - 1]);
    map.nodes[e.a].e.push(e); map.nodes[e.b].e.push(e); map.edges.push(e);
    const seen = new Set();
    for (let i = 2; i < p.length; i += 2) {
      const L = Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]), m = Math.ceil(L / 24) || 1;
      for (let j = 0; j <= m; j++) { const x = p[i - 2] + (p[i] - p[i - 2]) * j / m, z = p[i - 1] + (p[i + 1] - p[i - 1]) * j / m, k = cell(x, z); if (!seen.has(k)) { seen.add(k); let g = map.grid.get(k); if (!g) map.grid.set(k, g = []); g.push(e); } }
    }
  }
}
const cell = (x, z) => (Math.floor(x / CELL) + 500) * 1000 + Math.floor(z / CELL) + 500;
export function edgesNear(x, z, r, out = new Set()) {
  const a = Math.floor((x - r) / CELL), b = Math.floor((x + r) / CELL), c = Math.floor((z - r) / CELL), d = Math.floor((z + r) / CELL);
  for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const g = map.grid.get((i + 500) * 1000 + j + 500); if (g) for (const e of g) out.add(e); }
  return out;
}
export const drivable = e => e.c <= 9, walkable = e => e.c >= 2 && e.c <= 13;
// Punkt auf Kante bei Bogenlänge s
export function at(e, s, o = {}) {
  const p = e.p; s = Math.max(0, Math.min(e.len, s));
  for (let i = 2; i < p.length; i += 2) {
    const dx = p[i] - p[i - 2], dz = p[i + 1] - p[i - 1], L = Math.hypot(dx, dz) || 1e-6;
    if (s <= L || i === p.length - 2) { const t = Math.min(1, s / L); o.x = p[i - 2] + dx * t; o.z = p[i - 1] + dz * t; o.dx = dx / L; o.dz = dz / L; return o; }
    s -= L;
  }
  return o;
}
export function nearest(x, z, r = 60, ok = drivable) {
  let best = null, bd = r * r;
  for (const e of edgesNear(x, z, r)) {
    if (!ok(e)) continue; let acc = 0; const p = e.p;
    for (let i = 2; i < p.length; i += 2) {
      const ax = p[i - 2], az = p[i - 1], dx = p[i] - ax, dz = p[i + 1] - az, L2 = dx * dx + dz * dz || 1e-6, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2));
      const qx = ax + dx * t, qz = az + dz * t, d = (x - qx) ** 2 + (z - qz) ** 2, L = Math.sqrt(L2);
      if (d < bd) { bd = d; best = { e, s: acc + t * L, x: qx, z: qz, dx: dx / L, dz: dz / L, d }; }
      acc += L;
    }
  }
  if (best) best.d = Math.sqrt(best.d); return best;
}
export function onRoad(x, z, pad = 0) { const n = nearest(x, z, 14, e => e.c <= 15); return !!n && n.d < n.e.w / 2 + pad; }
// A* über das Straßennetz -> Punktliste
const SPEED = [28, 24, 18, 14, 12, 8, 9, 6, 5, 6];
export function route(x0, z0, x1, z1, limit = 60000) {
  const A = nearest(x0, z0, 250), B = nearest(x1, z1, 250); if (!A || !B) return [[x0, z0], [x1, z1]];
  if (A.e === B.e) return [[A.x, A.z], [B.x, B.z]];
  const N = map.nodes, g = new Map(), from = new Map(), heap = [];
  const push = (f, n) => { let i = heap.length; heap.push([f, n]); while (i) { const p = (i - 1) >> 1; if (heap[p][0] <= f) break; heap[i] = heap[p]; i = p; } heap[i] = [f, n]; };
  const pop = () => { const r = heap[0], l = heap.pop(); if (heap.length) { let i = 0; for (;;) { let c = 2 * i + 1; if (c >= heap.length) break; if (c + 1 < heap.length && heap[c + 1][0] < heap[c][0]) c++; if (heap[c][0] >= l[0]) break; heap[i] = heap[c]; i = c; } heap[i] = l; } return r; };
  const h = n => Math.hypot(N[n].x - B.x, N[n].z - B.z) / 26;
  const st = (n, c) => { if (c < (g.get(n) ?? 1e9)) { g.set(n, c); from.set(n, null); push(c + h(n), n); } };
  if (A.e.ow !== 2) st(A.e.b, (A.e.len - A.s) / SPEED[A.e.c]); if (A.e.ow !== 1) st(A.e.a, A.s / SPEED[A.e.c]);
  const goal = new Map(); if (B.e.ow !== 2) goal.set(B.e.a, B.s); if (B.e.ow !== 1) goal.set(B.e.b, B.e.len - B.s);
  let end = -1, it = 0; const done = new Set();
  while (heap.length && it++ < limit) {
    const n = pop()[1]; if (done.has(n)) continue; done.add(n); if (goal.has(n)) { end = n; break; }
    const gn = g.get(n);
    for (const e of N[n].e) { if (e.c > 9) continue; const fwd = e.a === n; if (fwd ? e.ow === 2 : e.ow === 1) continue; const m = fwd ? e.b : e.a, c = gn + e.len / SPEED[e.c]; if (c < (g.get(m) ?? 1e9)) { g.set(m, c); from.set(m, [n, e, fwd]); push(c + h(m), m); } }
  }
  if (end < 0) return [[x0, z0], [x1, z1]];
  const out = [[B.x, B.z], [N[end].x, N[end].z]];
  for (let c = from.get(end); c; c = from.get(c[0])) { const p = c[1].p; if (c[2]) for (let i = p.length - 4; i >= 0; i -= 2) out.push([p[i], p[i + 1]]); else for (let i = 2; i < p.length; i += 2) out.push([p[i], p[i + 1]]); }
  out.push([A.x, A.z]); return out.reverse();
}
// Kachel dekodieren (Gebäude, Landflächen, Nutzflächen) – einmalig
function polys(u8, withKind) {
  const dv = new DataView(u8.buffer), out = []; let o = 0;
  while (o < u8.length) {
    let k = 0; if (withKind) { k = dv.getUint16(o, true); o += 2; }
    const nr = dv.getUint16(o, true); o += 2; const rings = [];
    for (let r = 0; r < nr; r++) { const n = dv.getUint16(o, true); o += 2; const p = new Float32Array(n * 2); for (let i = 0; i < n * 2; i++, o += 2) p[i] = dv.getInt16(o, true) / 50; rings.push(p); }
    out.push({ k, rings });
  }
  return out;
}
export function decodeTile(t) {
  if (t.dec) return t; t.dec = true; t.ox = (t.x + .5) * T; t.oz = (t.z + .5) * T;
  t.land = t.g ? polys(b64(t.g), false) : null; t.areas = t.a ? polys(b64(t.a), true) : []; t.bld = [];
  if (t.b) {
    const u = b64(t.b), dv = new DataView(u.buffer); let o = 0;
    while (o < u.length) {
      const n = u[o], k = u[o + 1], f = u[o + 2], s = u[o + 3]; o += 4; const p = new Float32Array(n * 2); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9;
      for (let i = 0; i < n; i++, o += 4) { const x = dv.getInt16(o, true) / 50 + t.ox, z = dv.getInt16(o + 2, true) / 50 + t.oz; p[i * 2] = x; p[i * 2 + 1] = z; x0 = Math.min(x0, x); x1 = Math.max(x1, x); z0 = Math.min(z0, z); z1 = Math.max(z1, z); }
      t.bld.push({ p, k, f, s, x0, x1, z0, z1, h: k === 2 ? f * 4 + 2 : k === 3 ? 9 : 4 + (f - 1) * 3 });
    }
  }
  t.g = t.a = t.b = null; return t;
}
export const tileAt = (x, z) => { const t = map.tiles.get(key(Math.floor(x / T) + 100, Math.floor(z / T) + 100)); return t ? decodeTile(t) : null; };
export function inPoly(p, x, z) { let c = false; for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) if ((p[i + 1] > z) !== (p[j + 1] > z) && x < (p[j] - p[i]) * (z - p[i + 1]) / (p[j + 1] - p[i + 1]) + p[i]) c = !c; return c; }
export function isLand(x, z) {
  const t = tileAt(x, z); if (!t) return false; if (!t.land) return !!t.l; const lx = x - t.ox, lz = z - t.oz;
  for (const g of t.land) if (inPoly(g.rings[0], lx, lz)) { let hole = false; for (let i = 1; i < g.rings.length; i++) if (inPoly(g.rings[i], lx, lz)) hole = true; if (!hole) return true; }
  return false;
}
export const isWater = (x, z) => !isLand(x, z) && !onRoad(x, z, 1.5);
let hc = null, hx = 1e9, hz = 1e9;
export function district(x, z) { if (Math.hypot(x - hx, z - hz) < 60) return hc; hx = x; hz = z; let bd = 1e18; for (const h of map.by.hood) { const d = (h.x - x) ** 2 + (h.z - z) ** 2; if (d < bd) { bd = d; hc = h; } } return hc; }
export const rnd = s => { let a = s >>> 0; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
