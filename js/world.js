// Stadt streamen: Boden, Straßen, Häuser, Meer, Himmel, Straßenmöbel, Kollision
import * as THREE from 'three';
import { map, key, T, decodeTile, tileAt, inPoly, isLand, onRoad, at, rnd, CLS } from './data.js';
import { buildTextures, glowTex, F, G } from './textures.js';
import { Geo, K, U, Pool, kitMaterial } from './geo.js';
const lin = c => { const k = new THREE.Color(c); return [k.r * 255 | 0, k.g * 255 | 0, k.b * 255 | 0]; };
const TINT = ['#fff3dc', '#f3dfbd', '#e9c9a0', '#f7ead6', '#ffffff', '#e2d3c0', '#f0d2b4', '#dfe4e2', '#f6e3a8', '#d9c0ae', '#eadbd2', '#cfd9d2'].map(lin), WHITE = [255, 255, 255];
const GS = [16, 10, 10, 20, 4, 16, 16, 16, 20, 4, 10, 4, 4, 4, 4, 4];
const AREA = [0, G.grass, G.sand, G.pitch, G.paver, G.cemetery, G.farm, G.dirt, G.concrete, G.pool];
class GB {
  constructor() { this.p = []; this.n = []; this.u = []; this.m = []; this.c = []; this.i = []; this.k = 0; }
  v(x, y, z, nx, ny, nz, u, v, l, seed, c, f = 0) { this.p.push(x, y, z); this.n.push(nx * 127, ny * 127, nz * 127, 0); this.u.push(u, v); this.m.push(l, seed, f, 0); this.c.push(c[0], c[1], c[2], 255); return this.k++; }
  wall(x0, z0, x1, z1, y0, y1, nx, nz, u0, u1, v0, v1, l, s, c, f) { const a = this.v(x0, y0, z0, nx, 0, nz, u0, v0, l, s, c, f); this.v(x1, y0, z1, nx, 0, nz, u1, v0, l, s, c, f); this.v(x1, y1, z1, nx, 0, nz, u1, v1, l, s, c, f); this.v(x0, y1, z0, nx, 0, nz, u0, v1, l, s, c, f); this.i.push(a, a + 2, a + 1, a, a + 3, a + 2); }
  // Quader, achsenparallel zu Richtung (dx,dz)
  block(cx, cz, dx, dz, hw, hd, y0, y1, l, s, c, us = 4, top = l) { const q = [[-hw, -hd], [hw, -hd], [hw, hd], [-hw, hd]].map(([a, b]) => [cx + dx * a - dz * b, cz + dz * a + dx * b]); for (let i = 0; i < 4; i++) { const A = q[i], B = q[(i + 1) % 4], ex = B[0] - A[0], ez = B[1] - A[1], L = Math.hypot(ex, ez) || 1; this.wall(A[0], A[1], B[0], B[1], y0, y1, ez / L, -ex / L, L / us, 0, 0, (y1 - y0) / us, l, s, c); } const a = this.k; for (const [x, z] of q) this.v(x, y1, z, 0, 1, 0, x / 8, z / 8, top, s, c); this.i.push(a, a + 2, a + 1, a, a + 3, a + 2); return q; }
  flat(rings, y, l, sc, ox = 0, oz = 0, c = WHITE, s = 0) {
    const V = r => { const o = []; for (let i = 0; i < r.length; i += 2) o.push(new THREE.Vector2(r[i], r[i + 1])); return o; }, con = V(rings[0]), ho = rings.slice(1).map(V); if (con.length < 3) return;
    const f = THREE.ShapeUtils.triangulateShape(con, ho), all = con.concat(...ho), b = this.k; for (const q of all) this.v(q.x + ox, y, q.y + oz, 0, 1, 0, q.x / sc, q.y / sc, l, s, c);
    for (const [i, j, k] of f) { const A = all[i], B = all[j], D = all[k], a = (B.x - A.x) * (D.y - A.y) - (B.y - A.y) * (D.x - A.x); a > 0 ? this.i.push(b + i, b + k, b + j) : this.i.push(b + i, b + j, b + k); }
  }
  geo() { const g = new THREE.BufferGeometry(); if (!this.k) return null; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(this.n), 4, true)); g.setAttribute('aUv', new THREE.BufferAttribute(new Float32Array(this.u), 2)); g.setAttribute('aMeta', new THREE.BufferAttribute(new Uint8Array(this.m), 4)); g.setAttribute('aCol', new THREE.BufferAttribute(new Uint8Array(this.c), 4, true)); g.setIndex(new THREE.BufferAttribute(this.k > 65535 ? new Uint32Array(this.i) : new Uint16Array(this.i), 1)); g.computeBoundingSphere(); return g; }
}
function arrMat(tex, ground) {
  const m = new THREE.MeshLambertMaterial({ side: THREE.FrontSide });
  m.onBeforeCompile = s => {
    s.uniforms.uArr = { value: tex }; s.uniforms.uNight = U.night; s.uniforms.uWet = U.wet;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec2 aUv;attribute vec4 aMeta;attribute vec4 aCol;varying vec2 vU;varying vec3 vC;varying vec3 vM;varying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvU=aUv;vC=aCol.rgb;vM=aMeta.xyz;vW=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
precision highp sampler2DArray; uniform sampler2DArray uArr; uniform float uNight,uWet; varying vec2 vU; varying vec3 vC; varying vec3 vM; varying vec3 vW;
float h1(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}`)
      .replace('#include <map_fragment>', `float ly=floor(vM.x+.5); vec4 tx=texture(uArr,vec3(vU,ly)); diffuseColor.rgb*=tx.rgb*vC;` + (ground ? `float mv=vn(vW.xz*.035)*.6+vn(vW.xz*.21)*.4; diffuseColor.rgb*=.80+.36*mv; if(ly>9.5&&ly<10.5) diffuseColor.rgb*=1.-.35*uWet;` : `diffuseColor.rgb*=mix(.72,1.,smoothstep(0.,7.,vW.y));`))
      .replace('#include <emissivemap_fragment>', ground ? '' : `
if(tx.a>.02){ float shop=step(10.5,ly); vec2 cl=floor(vU*4.); float r=h1(cl+vM.y*1.73+floor(vM.y*.37)); float on=mix(step(1.-.42*uNight,r),1.,shop); vec3 warm=mix(vec3(1.,.72,.38),vec3(.75,.9,1.),step(.86,fract(r*7.3))); totalEmissiveRadiance+=tx.a*on*uNight*mix(warm*(.35+.65*fract(r*13.)),tx.rgb*1.15,shop); }`);
  };
  m.customProgramCacheKey = () => 'arr' + ground;
  if (ground) { m.depthFunc = THREE.AlwaysDepth; }
  return m;
}
const WALK = c => c <= 4 ? 2.2 : c <= 7 ? 1.2 : 0;
export class World {
  constructor(scene, renderer, q) {
    this.scene = scene; this.q = q; this.tex = buildTextures(q, renderer.capabilities.getMaxAnisotropy());
    this.mF = arrMat(this.tex.fac, false); this.mG = arrMat(this.tex.gnd, true); this.mS = arrMat(this.tex.gnd, false); this.mS.side = THREE.DoubleSide; this.kit = kitMaterial();
    this.near = new Map(); this.far = new Map(); this.jobs = []; this.extra = []; this.cx = 1e9; this.dirty = false; this.solids = new Map(); this.broken = new Set();
    this.te = new Map(); for (const e of map.edges) { const m = at(e, e.len / 2, {}), k = key(Math.floor(m.x / T) + 100, Math.floor(m.z / T) + 100); (this.te.get(k) || (this.te.set(k, []), this.te.get(k))).push(e); }
    this.initProps(); this.initSky(); this.initSea();
  }
  // ---------- Streaming
  update(x, z, dt, all) {
    const cx = Math.floor(x / T), cz = Math.floor(z / T), fx = x / T - cx - .5, fz = z / T - cz - .5, sig = cx * 1000 + cz * 10 + (fx > 0 ? 1 : 0) + (fz > 0 ? 2 : 0);
    if (sig !== this.sig) { this.sig = sig; this.plan(x, z); }
    let n = all ? 1e9 : 1; const t0 = performance.now();
    while (this.jobs.length && n-- > 0) { const j = this.jobs.shift(); j.f(); if (all && performance.now() - t0 > all) break; }
    if (this.dirty && !this.jobs.some(j => j.near)) { this.dirty = false; this.fillProps(); }
    this.sky.position.set(x, 0, z); this.sea.position.set(Math.round(x / 50) * 50, -1.7, Math.round(z / 50) * 50);
  }
  plan(x, z) {
    const { rn, rf } = this.q, I = Math.ceil(rf) + 1, want = new Map(), wantF = new Map(), cx = Math.floor(x / T), cz = Math.floor(z / T); this.jobs = [];
    for (let i = -I; i <= I; i++) for (let j = -I; j <= I; j++) { const ax = (cx + i + .5) * T - x, az = (cz + j + .5) * T - z, d = Math.hypot(ax, az), k = key(cx + i + 100, cz + j + 100); if (!map.tiles.has(k)) continue; if (d < rn * T) want.set(k, d); else if (d < rf * T) wantF.set(k, d); }
    for (const [k, o] of this.near) if (!want.has(k)) { if (wantF.has(k) && !this.far.has(k)) this.makeFar(k); this.drop(o); this.near.delete(k); this.dirty = true; }
    for (const [k, o] of this.far) if (!wantF.has(k) && !want.has(k)) { this.drop(o); this.far.delete(k); }
    for (const [k, d] of want) if (!this.near.has(k)) this.jobs.push({ near: 1, d, f: () => { this.makeNear(k); const o = this.far.get(k); if (o) { this.drop(o); this.far.delete(k); } this.dirty = true; } }); else this.detail(k, d);
    for (const [k, d] of wantF) if (!this.far.has(k)) this.jobs.push({ d, f: () => this.makeFar(k) });
    this.jobs.sort((a, b) => a.d - b.d);
  }
  drop(o) { for (const m of o.m) { this.scene.remove(m); m.geometry.dispose(); } }
  detail(k, d) { const o = this.near.get(k), w = d < this.q.rd * T; if (w && !o.det) { o.det = true; this.jobs.push({ d: d + 200, f: () => { if (this.near.get(k) !== o) return; const g = this.balconies(o.t).geo(); if (g) { const m = new THREE.Mesh(g, this.mF); m.castShadow = !this.q.low; m.receiveShadow = true; this.put(o, m); } } }); } }
  put(o, m) { m.matrixAutoUpdate = false; m.updateMatrix(); this.scene.add(m); o.m.push(m); }
  makeNear(k) {
    const t = decodeTile(map.tiles.get(k)), o = { t, m: [], det: false }; this.near.set(k, o); this.addSolids(t, k);
    this.ground(o, t, k, true); const b = new GB(); for (const h of t.bld) this.house(b, h); this.parapet(b, t); const g = b.geo(); if (g) { const m = new THREE.Mesh(g, this.mF); m.castShadow = m.receiveShadow = true; this.put(o, m); }
    o.props = this.tileProps(t, k); this.index(t); const d = Math.hypot(t.ox - this.px, t.oz - this.pz); this.detail(k, d || 0);
  }
  makeFar(k) {
    const t = decodeTile(map.tiles.get(k)), o = { t, m: [] }; this.far.set(k, o); this.ground(o, t, k, false); const b = new GB();
    for (const h of t.bld) { const p = h.p; let bl = 0, dx = 1, dz = 0; for (let i = 0, j = p.length - 2; i < p.length; j = i, i += 2) { const ex = p[i] - p[j], ez = p[i + 1] - p[j + 1], L = ex * ex + ez * ez; if (L > bl) { bl = L; const q = Math.sqrt(L); dx = ex / q; dz = ez / q; } }
      let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (let i = 0; i < p.length; i += 2) { const a = p[i] * dx + p[i + 1] * dz, c = -p[i] * dz + p[i + 1] * dx; a0 = Math.min(a0, a); a1 = Math.max(a1, a); b0 = Math.min(b0, c); b1 = Math.max(b1, c); }
      if ((a1 - a0) * (b1 - b0) < 60 && h.h < 9) continue; const am = (a0 + a1) / 2, bm = (b0 + b1) / 2, st = this.style(h); b.block(am * dx - bm * dz, am * dz + bm * dx, dx, dz, (a1 - a0) / 2 * .97, (b1 - b0) / 2 * .97, 0, h.h, st.l, h.s, st.c, 12.8, F.roof); }
    const g = b.geo(); if (g) this.put(o, new THREE.Mesh(g, this.mF));
  }
  style(h) { const s = h.s, c = TINT[(s * 7) % TINT.length], k = h.k; if (k === 2) return { l: F.industry, c }; if (k === 3) return { l: F.mosque, c: WHITE }; if (k === 4) return { l: F.classic, c: TINT[3] }; if (k === 5) return { l: s % 3 ? F.modern : F.glass, c: WHITE }; if (k === 6) return { l: F.public, c }; if (k === 1) return { l: s % 2 ? F.brick : F.old, c }; const cx = h.x0, old = cx < -3300 && h.z0 > 1400 && h.z0 < 5200; const r = s % 16; if (old) return { l: r < 6 ? F.classic : r < 11 ? F.old : r < 14 ? F.plaster : F.brick, c }; return { l: r < 5 ? F.plaster : r < 9 ? F.modern : r < 12 ? F.brick : r < 14 ? F.old : r < 15 ? F.public : F.modern, c }; }
  // ---------- Haus
  house(b, h) {
    const p = h.p, n = p.length, st = this.style(h), s = h.s, H = h.h, shop = h.k === 0 || h.k === 5, g0 = shop ? 4 : 0; let per = s % 4;
    for (let i = 0; i < n; i += 2) {
      const j = (i + 2) % n, x0 = p[i], z0 = p[i + 1], x1 = p[j], z1 = p[j + 1], ex = x1 - x0, ez = z1 - z0, L = Math.hypot(ex, ez); if (L < .05) continue; const nx = ez / L, nz = -ex / L, bays = Math.max(L < 1.6 ? 0 : 1, Math.round(L / 3.3));
      if (bays === 0 && H > g0) { b.wall(x0, z0, x1, z1, g0, H, nx, nz, .02, .0, 0, 1, F.plain, s, st.c); }
      else if (H > g0) { const fl = h.k === 2 ? (H / 4) : h.k === 3 ? 2 : Math.max(1, Math.round((H - g0) / 3)); b.wall(x0, z0, x1, z1, g0, H, nx, nz, (bays + per) / 4, per / 4, 0, fl / 4, st.l, s, st.c); }
      if (shop) { const sb = Math.round(L / 4); if (sb < 1) b.wall(x0, z0, x1, z1, 0, 4, nx, nz, .02, 0, 0, 1, F.plain, s, st.c); else { const l = F.shop + s % 3, row = (s >> 2) % 4; b.wall(x0, z0, x1, z1, 0, 4, nx, nz, (sb + per) / 4, per / 4, row / 4 + .004, (row + 1) / 4 - .004, l, s, WHITE); } }
      per = (per + bays) % 4;
      if (H > 5 && h.k !== 3) { const ph = .9, tx = -nx * .22, tz = -nz * .22; b.wall(x0, z0, x1, z1, H, H + ph, nx, nz, L / 8, 0, 0, .1, F.plain, s, st.c); b.wall(x1 + tx, z1 + tz, x0 + tx, z0 + tz, H, H + ph, -nx, -nz, L / 8, 0, 0, .1, F.plain, s, st.c); }
    }
    b.flat([p], H, F.roof, 16, 0, 0, st.c, s);
    const cx = (h.x0 + h.x1) / 2, cz = (h.z0 + h.z1) / 2, ex = p[2] - p[0], ez = p[3] - p[1], L = Math.hypot(ex, ez) || 1, dx = ex / L, dz = ez / L, w = Math.min(h.x1 - h.x0, h.z1 - h.z0);
    if (h.k === 3) return this.mosque(b, h, cx, cz, dx, dz, w);
    if (H > 9 && w > 7 && inPoly(p, cx, cz)) { b.block(cx, cz, dx, dz, 1.8, 2.3, H, H + 2.7, F.plain, s, st.c, 4, F.roof); const r = rnd(s * 991 + (cx | 0)); for (let i = 0; i < 3; i++) { const x = cx + (r() - .5) * w * .7, z = cz + (r() - .5) * w * .7; if (!inPoly(p, x, z)) continue; if (r() < .55) b.block(x, z, dx, dz, .6, .6, H, H + 1.5, F.plain, s, r() < .5 ? [40, 90, 160] : [200, 200, 195]); else b.block(x, z, dz, -dx, .55, .08, H + .5, H + 1.6, F.plain, s, [190, 190, 185]); } }
  }
  mosque(b, h, cx, cz, dx, dz, w) {
    const H = h.h, c = [214, 180, 118], cr = [232, 212, 165], r = Math.min(6, w * .3), N = 14; const ring = (y0, r0, y1, r1, x, z, n, l, cc) => { for (let i = 0; i < n; i++) { const a = i / n * 6.2832, d = (i + 1) / n * 6.2832, x0 = x + Math.cos(a) * r0, z0 = z + Math.sin(a) * r0, x1 = x + Math.cos(d) * r0, z1 = z + Math.sin(d) * r0, X0 = x + Math.cos(a) * r1, Z0 = z + Math.sin(a) * r1, X1 = x + Math.cos(d) * r1, Z1 = z + Math.sin(d) * r1, sl = (r0 - r1) / ((y1 - y0) || 1), nl = Math.hypot(1, sl), N = q => [Math.cos(q) / nl, sl / nl, Math.sin(q) / nl]; const A = N(a), D = N(d), k = b.v(x0, y0, z0, ...A, 0, 0, l, h.s, cc); b.v(x1, y0, z1, ...D, .25, 0, l, h.s, cc); b.v(X1, y1, Z1, ...D, .25, .25, l, h.s, cc); b.v(X0, y1, Z0, ...A, 0, .25, l, h.s, cc); b.i.push(k, k + 2, k + 1, k, k + 3, k + 2); } };
    if (inPoly(h.p, cx, cz)) { ring(H, r, H + 2, r, cx, cz, N, F.mosque, WHITE); for (let j = 0; j < 6; j++) { const a = j / 6 * 1.5708, d = (j + 1) / 6 * 1.5708; ring(H + 2 + Math.sin(a) * r * 1.15, Math.cos(a) * r, H + 2 + Math.sin(d) * r * 1.15, Math.cos(d) * r + .001, cx, cz, N, F.plain, cr); } ring(H + 2 + r * 1.15, .12, H + 4.4 + r * 1.15, .05, cx, cz, 5, F.plain, c); }
    let x = h.p[0], z = h.p[1]; x += (cx - x) * .12; z += (cz - z) * .12; const m = 20 + h.s % 14; ring(0, 1.5, m * .55, 1.35, x, z, 8, F.mosque, WHITE); ring(m * .55, 2.2, m * .55 + 1, 2.2, x, z, 8, F.plain, cr); ring(m * .55 - .8, 1.35, m * .55, 2.2, x, z, 8, F.plain, cr); ring(m * .55, 1.1, m * .85, 1, x, z, 8, F.mosque, WHITE); ring(m * .85 - .5, 1, m * .85, 1.6, x, z, 8, F.plain, cr); ring(m * .85, 1.6, m * .85 + .8, 1.6, x, z, 8, F.plain, cr); ring(m * .85, .7, m * .95, .7, x, z, 8, F.plain, cr); ring(m * .95, .9, m * 1.08, .05, x, z, 8, F.plain, c);
  }
  balconies(t) {
    const b = new GB(); for (const h of t.bld) { if (h.k !== 0 && h.k !== 5 || h.h < 8 || h.s % 8 > 5) continue; const p = h.p, n = p.length, st = this.style(h), s = h.s; if (st.l === F.glass) continue; let done = 0; const ed = []; for (let i = 0; i < n; i += 2) { const j = (i + 2) % n; ed.push([Math.hypot(p[j] - p[i], p[j + 1] - p[i + 1]), i, j]); } ed.sort((a, b) => b[0] - a[0]);
      for (const [L, i, j] of ed) { if (L < 7 || done > 1) break; const dx = (p[j] - p[i]) / L, dz = (p[j + 1] - p[i + 1]) / L, nx = dz, nz = -dx, mx = (p[i] + p[j]) / 2 + nx * 2, mz = (p[i + 1] + p[j + 1]) / 2 + nz * 2; if (this.inside(mx, mz, t)) continue; done++; const bays = Math.max(1, Math.round(L / 3.3)), bw = L / bays, step = s % 3 === 0 ? 2 : 3, fl = Math.round((h.h - 4) / 3), dep = .55 + (s % 5) * .08, solid = s % 2, c = solid ? st.c : [150, 150, 145], c2 = [205, 200, 188];
        for (let k = s % step; k < bays; k += step) { const cx = p[i] + dx * bw * (k + .5) + nx * dep, cz = p[i + 1] + dz * bw * (k + .5) + nz * dep; for (let f = 0; f < fl; f++) { const y = 4 + f * 3; b.block(cx, cz, dx, dz, bw * .46, dep, y - .06, y + .1, F.plain, s, c2); if (solid) b.block(cx + nx * dep * .92, cz + nz * dep * .92, dx, dz, bw * .46, .05, y + .1, y + 1, F.plain, s, c); else { b.block(cx + nx * dep * .92, cz + nz * dep * .92, dx, dz, bw * .46, .03, y + .92, y + 1, F.plain, s, [40, 45, 45]); b.block(cx + nx * dep * .92, cz + nz * dep * .92, dx, dz, bw * .46, .02, y + .45, y + .5, F.plain, s, [40, 45, 45]); } } } } }
    return b;
  }
  parapet(b, t) {
    if (!t.land) return; t.wall = [];
    for (const g of t.land) for (const r of g.rings) for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length, x0 = r[i], z0 = r[i + 1], x1 = r[j], z1 = r[j + 1], e = T / 2 - .3; if (Math.abs(x0) > e && Math.abs(x1) > e && x0 * x1 > 0 || Math.abs(z0) > e && Math.abs(z1) > e && z0 * z1 > 0) continue; const L = Math.hypot(x1 - x0, z1 - z0); if (L < 1) continue; const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; let k = 0; for (const a of t.areas) if ((a.k === 2 || a.k >= 6) && this.nearRing(a.rings[0], mx, mz, 6)) { k = a.k; break; } t.wall.push([x0 + t.ox, z0 + t.oz, x1 + t.ox, z1 + t.oz, k]); if (k || onRoad(mx + t.ox, mz + t.oz, 1) || onRoad(x0 + t.ox, z0 + t.oz, 1) || onRoad(x1 + t.ox, z1 + t.oz, 1)) continue; const dx = (x1 - x0) / L, dz = (z1 - z0) / L, q = b.block(mx + t.ox, mz + t.oz, dx, dz, L / 2, .22, 0, .85, F.plain, 1, [222, 214, 196], 4); t.low ||= []; t.low.push(q); }
  }
  nearRing(r, x, z, d) { if (inPoly(r, x, z)) return true; for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length, dx = r[j] - r[i], dz = r[j + 1] - r[i + 1], u = Math.max(0, Math.min(1, ((x - r[i]) * dx + (z - r[i + 1]) * dz) / (dx * dx + dz * dz || 1))); if (Math.hypot(r[i] + dx * u - x, r[i + 1] + dz * u - z) < d) return true; } return false; }
  // ---------- Boden und Straßen
  ground(o, t, k, near) {
    const b = new GB(), H = T / 2, sq = [new Float32Array([-H, -H, H, -H, H, H, -H, H])], land = t.land || (t.l ? [{ rings: sq }] : []);
    for (const g of land) b.flat(g.rings, 0, G.dust, GS[0]); for (const a of t.areas) b.flat(a.rings, 0, AREA[a.k], GS[AREA[a.k]]);
    const E = (this.te.get(k) || []).filter(e => near || e.c <= 4), ox = t.ox, oz = t.oz;
    const strip = (e, a, c, l, mode, s0 = 0, s1 = e.len) => {
      const p = e.p, n = p.length; let acc = 0, prev = -1, pv = -1; const sc = GS[l];
      const push = (i, x, z, s, nx, nz) => { const x0 = x + nx * a, z0 = z + nz * a, x1 = x + nx * c, z1 = z + nz * c, L = mode === 1; const v = b.v(x0 - ox, 0, z0 - oz, 0, 1, 0, L ? 0 : (x0 - ox) / sc, L ? s / sc : (z0 - oz) / sc, l, 0, WHITE); b.v(x1 - ox, 0, z1 - oz, 0, 1, 0, L ? 1 : (x1 - ox) / sc, L ? s / sc : (z1 - oz) / sc, l, 0, WHITE); if (pv >= 0) b.i.push(pv, v + 1, v, pv, pv + 1, v + 1); pv = v; };
      for (let i = 0; i < n; i += 2) { const L = i ? Math.hypot(p[i] - p[i - 2], p[i + 1] - p[i - 1]) : 0, s = acc + L; if (i && s0 > acc && s0 < s || i && s1 > acc && s1 < s) { const dx = (p[i] - p[i - 2]) / L, dz = (p[i + 1] - p[i - 1]) / L; for (const q of [s0, s1]) if (q > acc && q < s) push(i, p[i - 2] + dx * (q - acc), p[i - 1] + dz * (q - acc), q, -dz, dx); }
        acc = s; if (s < s0 - .001 || s > s1 + .001) continue; let ax = 0, az = 0, bx = 0, bz = 0; if (i) { ax = (p[i] - p[i - 2]) / (L || 1); az = (p[i + 1] - p[i - 1]) / (L || 1); } if (i < n - 2) { const M = Math.hypot(p[i + 2] - p[i], p[i + 3] - p[i + 1]) || 1; bx = (p[i + 2] - p[i]) / M; bz = (p[i + 3] - p[i + 1]) / M; } if (!i) { ax = bx; az = bz; } if (i === n - 2) { bx = ax; bz = az; } let mx = ax + bx, mz = az + bz, M = Math.hypot(mx, mz) || 1; mx /= M; mz /= M; const f = 1 / Math.max(.5, mx * ax + mz * az); push(i, p[i], p[i + 1], s, -mz * f, mx * f); }
    };
    const cap = (x, z, r, l) => { const c = b.v(x - ox, 0, z - oz, 0, 1, 0, (x - ox) / GS[l], (z - oz) / GS[l], l, 0, WHITE); for (let i = 0; i < 10; i++) { const a = i / 10 * 6.2832, X = x + Math.cos(a) * r - ox, Z = z + Math.sin(a) * r - oz; b.v(X, 0, Z, 0, 1, 0, X / GS[l], Z / GS[l], l, 0, WHITE); b.i.push(c, c + 1 + (i + 1) % 10, c + 1 + i); } };
    const N = map.nodes, sur = e => e.c <= 9 ? G.asphalt : e.c === 14 || e.c === 12 ? G.dirt : G.paver;
    if (near) { for (const e of E) { const w = WALK(e.c); if (w) { const r = e.w / 2 + w; strip(e, -r, r, G.walk, 0); cap(N[e.a].x, N[e.a].z, r, G.walk); cap(N[e.b].x, N[e.b].z, r, G.walk); } else if (e.c >= 10 && e.c <= 14) strip(e, -e.w / 2, e.w / 2, sur(e), 0); }
      for (const e of E) if (e.c <= 7) { const r = e.w / 2; strip(e, -r - .22, -r, G.curb, 1); strip(e, r, r + .22, G.curb, 1); cap(N[e.a].x, N[e.a].z, r + .2, G.curb); cap(N[e.b].x, N[e.b].z, r + .2, G.curb); } }
    for (const e of E) if (e.c <= 9) { strip(e, -e.w / 2, e.w / 2, G.asphalt, 0); if (near) { cap(N[e.a].x, N[e.a].z, e.w / 2, G.asphalt); cap(N[e.b].x, N[e.b].z, e.w / 2, G.asphalt); } }
    for (const e of E) if (e.c >= 15) strip(e, -1.5, 1.5, G.rail, 1);
    if (near) for (const e of E) if (e.c <= 4 && e.len > 14) {
      const ja = N[e.a].e.length > 2 ? e.w * .5 + 3 : 0, jb = N[e.b].e.length > 2 ? e.w * .5 + 3 : 0, a = ja, z = e.len - jb; if (z - a < 4) continue; const lanes = Math.max(e.ow ? 1 : 2, Math.floor(e.w / 3.2)), h = e.w / 2;
      strip(e, -h + .3, -h + .42, G.paint, 0, a, z); strip(e, h - .42, h - .3, G.paint, 0, a, z);
      if (!e.ow) { strip(e, -.2, -.08, G.yellow, 0, a, z); strip(e, .08, .2, G.yellow, 0, a, z); }
      for (let l = 1; l < lanes; l++) { const y = -h + l * e.w / lanes; if (!e.ow && Math.abs(y) < .6) continue; for (let s = a; s < z - 3; s += 9) strip(e, y - .07, y + .07, G.paint, 0, s, Math.min(z, s + 3)); }
      for (const [j, s] of [[ja, a - 2.6], [jb, z + .2]]) if (j) for (let y = -h + .5; y < h - .4; y += 1) strip(e, y, y + .5, G.paint, 0, Math.max(0, s), Math.min(e.len, s + 2.4));
    }
    const g = b.geo(); if (g) { const m = new THREE.Mesh(g, this.mG); m.position.set(ox, 0, oz); m.renderOrder = -5; m.receiveShadow = near; this.put(o, m); }
    if (t.land) { // Uferböschung
      const s = new GB(), e = T / 2 - .3; for (const g of t.land) for (const r of g.rings) for (let i = 0; i < r.length; i += 2) { const j = (i + 2) % r.length, x0 = r[i], z0 = r[i + 1], x1 = r[j], z1 = r[j + 1]; if (Math.abs(x0) > e && Math.abs(x1) > e && x0 * x1 > 0 || Math.abs(z0) > e && Math.abs(z1) > e && z0 * z1 > 0) continue; const L = Math.hypot(x1 - x0, z1 - z0); if (L < .1) continue; let nx = (z1 - z0) / L, nz = -(x1 - x0) / L; const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2; if (this.inLand(t, mx + nx * .6, mz + nz * .6)) { nx = -nx; nz = -nz; } let sand = false; for (const a of t.areas) if (a.k === 2 && this.nearRing(a.rings[0], mx, mz, 4)) sand = true; const w = sand ? 16 : 1.6, l = sand ? G.sand : G.concrete, a = s.v(x0, 0, z0, nx * .3, .95, nz * .3, x0 / 10, z0 / 10, l, 0, WHITE); s.v(x1, 0, z1, nx * .3, .95, nz * .3, x1 / 10, z1 / 10, l, 0, WHITE); s.v(x1 + nx * w, -3, z1 + nz * w, nx * .3, .95, nz * .3, (x1 + nx * w) / 10, (z1 + nz * w) / 10, l, 0, WHITE); s.v(x0 + nx * w, -3, z0 + nz * w, nx * .3, .95, nz * .3, (x0 + nx * w) / 10, (z0 + nz * w) / 10, l, 0, WHITE); s.i.push(a, a + 1, a + 2, a, a + 2, a + 3); }
      const q = s.geo(); if (q) { const m = new THREE.Mesh(q, this.mS); m.position.set(ox, 0, oz); m.renderOrder = -6; this.put(o, m); }
    }
  }
  inLand(t, x, z) { for (const g of t.land) if (inPoly(g.rings[0], x, z)) { let h = false; for (let i = 1; i < g.rings.length; i++) if (inPoly(g.rings[i], x, z)) h = true; if (!h) return true; } return false; }
  // ---------- Kollision
  addSolid(pts, h, low = false) { const p = new Float32Array(pts.flat()); let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < p.length; i += 2) { x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); z0 = Math.min(z0, p[i + 1]); z1 = Math.max(z1, p[i + 1]); } const b = { p, h, x0, x1, z0, z1, k: 9, low }; for (let i = Math.floor(x0 / T); i <= Math.floor(x1 / T); i++) for (let j = Math.floor(z0 / T); j <= Math.floor(z1 / T); j++) { const k = key(i + 100, j + 100); if (!this.solids.has(k)) this.solids.set(k, []); this.solids.get(k).push(b); } return b; }
  circle(x, z, r, h, n = 8) { const p = []; for (let i = 0; i < n; i++) p.push([x + Math.cos(i / n * 6.2832) * r, z + Math.sin(i / n * 6.2832) * r]); return this.addSolid(p, h); }
  addSolids() { }
  index(t) { if (t.gr) return; t.gr = new Map(); const add = b => { for (let i = Math.floor(b.x0 / 32); i <= Math.floor(b.x1 / 32); i++) for (let j = Math.floor(b.z0 / 32); j <= Math.floor(b.z1 / 32); j++) { const k = i * 10000 + j; let g = t.gr.get(k); if (!g) t.gr.set(k, g = []); g.push(b); } }; for (const b of t.bld) add(b); for (const b of this.solids.get(key(t.x + 100, t.z + 100)) || []) add(b); for (const q of t.low || []) { const p = new Float32Array(q.flat()); add({ p, h: .85, low: true, x0: Math.min(...q.map(a => a[0])), x1: Math.max(...q.map(a => a[0])), z0: Math.min(...q.map(a => a[1])), z1: Math.max(...q.map(a => a[1])) }); } }
  *around(x, z, r) { const seen = new Set(), a = Math.floor((x - r) / 32), b = Math.floor((x + r) / 32), c = Math.floor((z - r) / 32), d = Math.floor((z + r) / 32); for (const [, o] of this.near) { const t = o.t; if (!t.gr || Math.abs(t.ox - x) > T / 2 + r + 90 || Math.abs(t.oz - z) > T / 2 + r + 90) continue; for (let i = a; i <= b; i++) for (let j = c; j <= d; j++) { const g = t.gr.get(i * 10000 + j); if (g) for (const h of g) if (!seen.has(h) && x + r > h.x0 && x - r < h.x1 && z + r > h.z0 && z - r < h.z1) { seen.add(h); yield h; } } } }
  inside(x, z, t) { t ||= tileAt(x, z); if (!t) return null; if (t.gr) { const g = t.gr.get(Math.floor(x / 32) * 10000 + Math.floor(z / 32)); if (!g) return null; for (const h of g) if (!h.low && x > h.x0 && x < h.x1 && z > h.z0 && z < h.z1 && inPoly(h.p, x, z)) return h; return null; } for (const h of t.bld) if (x > h.x0 && x < h.x1 && z > h.z0 && z < h.z1 && inPoly(h.p, x, z)) return h; return null; }
  // Kreis aus Gebäuden schieben -> {x,z,hit,nx,nz}
  push(x, z, r, y = 0) {
    let hit = false, nx = 0, nz = 0;
    for (let it = 0; it < 3; it++) { let any = false; for (const h of this.around(x, z, r)) { if (y > h.h - .1) continue; const p = h.p, inn = inPoly(p, x, z); let bd = 1e9, bx = 0, bz = 0; for (let i = 0; i < p.length; i += 2) { const j = (i + 2) % p.length, dx = p[j] - p[i], dz = p[j + 1] - p[i + 1], u = Math.max(0, Math.min(1, ((x - p[i]) * dx + (z - p[i + 1]) * dz) / (dx * dx + dz * dz || 1e-6))), qx = p[i] + dx * u, qz = p[i + 1] + dz * u, d = (x - qx) ** 2 + (z - qz) ** 2; if (d < bd) { bd = d; bx = qx; bz = qz; } } const d = Math.sqrt(bd); if (!inn && d >= r) continue; any = hit = true; let ax = x - bx, az = z - bz, L = Math.hypot(ax, az) || 1e-4; if (inn) { ax = -ax; az = -az; } nx = ax / L; nz = az / L; x = bx + nx * (r + .001); z = bz + nz * (r + .001); } if (!any) break; }
    return { x, z, hit, nx, nz };
  }
  // Strahl gegen Gebäude: Anteil 0..1 bis zum Treffer
  ray(x0, z0, x1, z1, y0 = 1.5, y1 = y0) { let best = 1; const L = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(L / 30) || 1, dx = x1 - x0, dz = z1 - z0, seen = new Set(); for (let s = 0; s < n; s++) { const mx = x0 + dx * (s + .5) / n, mz = z0 + dz * (s + .5) / n; for (const h of this.around(mx, mz, L / n / 2 + 1)) { if (seen.has(h)) continue; seen.add(h); const p = h.p; for (let i = 0; i < p.length; i += 2) { const j = (i + 2) % p.length, ex = p[j] - p[i], ez = p[j + 1] - p[i + 1], den = dx * ez - dz * ex; if (Math.abs(den) < 1e-9) continue; const u = ((p[i] - x0) * ez - (p[i + 1] - z0) * ex) / den, v = ((p[i] - x0) * dz - (p[i + 1] - z0) * dx) / den; if (u > 0 && u < best && v >= 0 && v <= 1 && y0 + (y1 - y0) * u < h.h) best = u; } } if (best < (s + 1) / n) break; } return best; }
  // ---------- Requisiten
  initProps() {
    const s = this.scene, k = this.kit, P = this.pools = {}; const mk = (n, g, cap, o) => P[n] = new Pool(s, g, k, this.q.low ? cap >> 1 : cap, o); let g = new Geo();
    // Dattelpalme
    g.col('#8a6b48'); let px = 0; for (let i = 0; i < 6; i++) { const nx = px + .05 * i; g.tube([px, i * 1.35, 0], [nx, (i + 1) * 1.35, 0], .24 - i * .015, .22 - i * .015, 7); px = nx; } g.col('#6d5236').ball(px, 8.1, 0, .42, .5, .42, 7, 4); for (let i = 0; i < 15; i++) { const a = i / 15 * 6.283 + (i % 2) * .2, up = i % 3 === 0 ? 1.5 : i % 3 === 1 ? .7 : -.1, c = Math.cos(a), z = Math.sin(a); g.col(i % 2 ? '#5f8a3a' : '#4b7530'); const q = u => [px + c * u * 3.1, 8.3 + up * u * 1.5 - u * u * 2.1, z * u * 3.1]; for (let j = 0; j < 4; j++) { const A = q(j / 4), B = q((j + 1) / 4), w0 = [.12, .5, .46, .3, .04][j], w1 = [.12, .5, .46, .3, .04][j + 1]; const a0 = [A[0] - z * w0, A[1] - w0 * .35, A[2] + c * w0], a1 = [A[0] + z * w0, A[1] - w0 * .35, A[2] - c * w0], b0 = [B[0] - z * w1, B[1] - w1 * .35, B[2] + c * w1], b1 = [B[0] + z * w1, B[1] - w1 * .35, B[2] - c * w1]; g.quad(a0, A, B, b0).quad(A, a1, b1, B).quad(b0, B, A, a0).quad(B, b1, a1, A); } } g.col('#c07a2c').ball(px + .3, 7.6, .1, .22, .4, .22, 5, 4); mk('palm', g.build(.9), 900);
    g = new Geo(); g.col('#6d543c').cyl(0, 0, 0, .28, .18, 2.6, 7); for (const [x, y, z, r, c] of [[0, 4.2, 0, 2.1, '#4f7a37'], [1.2, 3.5, .5, 1.4, '#5c8a40'], [-1.1, 3.6, -.6, 1.5, '#466f31'], [.2, 5.2, -.5, 1.4, '#6a9748']]) g.col(c).ball(x, y, z, r, r * .8, r, 8, 6); mk('tree', g.build(.9), 900);
    // Laternen
    g = new Geo(); g.col('#2f4a44').cyl(0, 0, 0, .16, .09, .6, 8).cyl(0, .6, 0, .08, .05, 6.6, 7).tube([0, 7.1, 0], [1.5, 7.5, 0], .045); g.col('#2a3432').box(1.7, 7.4, 0, .8, .14, .3); g.col('#ffd89a', K.glow).box(1.7, 7.34, 0, .66, .06, .24); mk('lamp', g.build(), 1400);
    g = new Geo(); g.col('#5a4632').box(0, .42, 0, 1.7, .07, .45).box(0, .75, -.22, 1.7, .38, .05); g.col('#2f3634').box(-.7, 0, 0, .08, .45, .42).box(.7, 0, 0, .08, .45, .42); mk('bench', g.build(), 400);
    g = new Geo(); g.col('#d9d5c8').cyl(0, 0, 0, .04, .04, 2.2, 5); const uc = ['#d8412f', '#f4efe2']; for (let i = 0; i < 8; i++) { const a = i / 8 * 6.283, b = (i + 1) / 8 * 6.283; g.col(uc[i % 2]); const A = [Math.cos(a) * 1.4, 1.95, Math.sin(a) * 1.4], B = [Math.cos(b) * 1.4, 1.95, Math.sin(b) * 1.4], t = [0, 2.4, 0]; g.tri(t, B, A).tri(t, A, B); } g.col('#e9e2cf').box(.9, .2, .5, .5, .06, 1.5).box(.9, 0, 0, .4, .2, .06).box(.9, 0, 1.1, .4, .2, .06); mk('umbrella', g.build(), 700);
    // Kiosk
    g = new Geo(); g.col('#1f6f8b').box(0, 0, 0, 2.4, 1, 1.8); g.col('#ffdf9a', K.glow).box(0, 1, -.1, 2.2, 1.1, 1.5); g.col('#c6362b').box(0, 2.1, .2, 2.9, .16, 2.7); g.col('#f3ead2').box(0, 2.26, 0, 2.3, .4, .1); for (let i = 0; i < 9; i++) g.col(['#e2572b', '#f2c230', '#3c8f4d', '#d23a6a'][i % 4]).box(-1 + i * .25, 1, .92, .18, .26 + i % 3 * .06, .14); mk('kiosk', g.build(), 160);
    g = new Geo(); g.col('#b9b3a6'); for (let i = 0; i < 3; i++) g.at(i * .3 - .3, i * .18, i % 2 * .3, i * 1.1, .3 * i, .25 * i).box(0, 0, 0, 1.5, 1.1, 1.3); g.at(); mk('rock', g.build(.3), 3200, { shadow: false });
    // Fischerboot
    g = new Geo(); const hull = [-3.2, -2, 0, 1.8, 3, 3.9].map((x, i) => { const w = [.75, 1.05, 1.2, 1, .55, .04][i], y = [.75, .65, .6, .7, .95, 1.25][i]; return [[x, y, w], [x, .15, w * .75], [x, -.35, 0], [x, .15, -w * .75], [x, y, -w]]; }); g.col('#ffffff', K.paint).loft(hull, { closed: false, caps: false }); g.loft(hull.map(r => [...r].reverse()), { closed: false, caps: false }); g.col('#8a6238'); for (let i = 0; i < 5; i++) { const a = hull[i], b = hull[i + 1]; g.quad([a[0][0], .3, a[0][2] * .85], [b[0][0], .3, b[0][2] * .85], [b[0][0], .3, -b[0][2] * .85], [a[0][0], .3, -a[0][2] * .85]); } g.quad([-3.2, .75, .75], [-3.2, .15, .56], [-3.2, .15, -.56], [-3.2, .75, -.75]).quad([-3.2, .75, -.75], [-3.2, .15, -.56], [-3.2, .15, .56], [-3.2, .75, .75]); g.col('#f1ece0').box(-1.2, .3, 0, 1.4, 1.3, 1.3, .85); g.col('#24404e', K.glass).box(-1.2, .95, 0, 1.36, .4, 1.32, .97); g.col('#e4572e').box(-1.2, 1.6, 0, 1.5, .1, 1.4); g.col('#7a5a36').tube([1.2, .3, 0], [1.2, 3.6, 0], .05); g.col('#cf3f34').tri([1.2, 3.5, 0], [1.2, 3.1, 0], [.5, 3.3, 0]).tri([1.2, 3.5, 0], [.5, 3.3, 0], [1.2, 3.1, 0]); this.boatGeo = g.build(); mk('boat', this.boatGeo, 260, { color: true });
    g = new Geo(); g.col('#454b4d').cyl(0, 0, 0, .1, .08, 3.4, 6); g.col('#20262a').box(0, 3.3, 0, .34, 1, .3); g.col('#ff4030', K.glow).ball(0, 4.1, .16, .1, .1, .06, 6, 4); g.col('#ffb020', K.glow).ball(0, 3.8, .16, .1, .1, .06, 6, 4); g.col('#30e080', K.glow).ball(0, 3.5, .16, .1, .1, .06, 6, 4); mk('signal', g.build(), 120);
    g = new Geo(); g.col('#3f5b4c').box(0, 0, 0, 1.6, 1.1, 1, 1.12); g.col('#30463a').box(0, 1.1, 0, 1.75, .08, 1.1); g.col('#26282a').at(.7, 0, .7).box(0, 0, 0, .5, .4, .5, .7).at(-.9, 0, .7).box(0, 0, 0, .4, .3, .5, .6); mk('bin', g.at().build(), 240);
    // Lichtkegel am Boden und Glühen
    const gt = this.glow = glowTex(), q = new THREE.PlaneGeometry(1, 1); q.rotateX(-Math.PI / 2); this.poolMat = new THREE.MeshBasicMaterial({ map: gt, color: '#ffb765', transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }); P.light = new Pool(s, q, this.poolMat, this.q.low ? 500 : 1400, { shadow: false }); P.light.mesh.renderOrder = 2; P.light.mesh.receiveShadow = false;
    const hg = new THREE.PlaneGeometry(1, 1); this.haloMat = new THREE.SpriteMaterial({ map: gt }); void hg;
  }
  tileProps(t, k) {
    const o = { park: [] }, r = rnd(t.x * 7919 + t.z * 104729 + 5), add = (n, x, z, a = 0, s = 1, c = 0, y = 0) => (o[n] ||= []).push([x, z, a, s, c, y]), q = {}, d = this.q.low ? .55 : 1;
    for (const e of this.te.get(k) || []) {
      if (e.c > 9 && e.c !== 10) continue; const cor = map.names[e.n][0] === 'طريق الجيش', sw = WALK(e.c);
      if (e.c <= 4 && e.len > 12 && !(e.br && e.c > 1)) { const st = e.c <= 2 ? 30 : 36; for (let s = 9; s < e.len - 6; s += st) for (const sd of e.ow ? [1] : [1, -1]) { at(e, s + (sd < 0 ? st / 2 : 0), q); const D = e.w / 2 + .7, x = q.x - q.dz * D * sd, z = q.z + q.dx * D * sd; if (this.inside(x, z)) continue; add('lamp', x, z, Math.atan2(-q.dz, q.dx) + (sd > 0 ? Math.PI / 2 : -Math.PI / 2)); } }
      else if (e.c <= 7 && e.len > 30) for (let s = 14; s < e.len; s += 46) { at(e, s, q); const D = e.w / 2 + .5, x = q.x - q.dz * D, z = q.z + q.dx * D; if (!this.inside(x, z)) add('lamp', x, z, Math.atan2(-q.dz, q.dx) + Math.PI / 2, .85); }
      if ((cor || e.c <= 2) && e.len > 16) for (let s = 6; s < e.len - 5; s += cor ? 13 : 20) for (const sd of [1, -1]) { if (r() > d * .85) continue; at(e, s, q); const D = e.w / 2 + 1.5, x = q.x - q.dz * D * sd, z = q.z + q.dx * D * sd; if (this.inside(x, z) || onRoad(x, z, .3) || !isLand(x, z)) continue; add(cor || r() < .5 ? 'palm' : 'tree', x, z, r() * 6, .8 + r() * .35); if (cor && r() < .45) { const D2 = D + .9; add('bench', q.x - q.dz * D2 * sd, q.z + q.dx * D2 * sd, Math.atan2(-q.dz, q.dx) + (sd > 0 ? 0 : Math.PI)); } }
      if (e.c === 4 && e.len > 30 && r() < .4 * d) { at(e, e.len * .4, q); const D = e.w / 2 + 1.7, x = q.x - q.dz * D, z = q.z + q.dx * D; if (!this.inside(x, z)) add('kiosk', x, z, Math.atan2(-q.dz, q.dx) + Math.PI); }
      if (e.c >= 5 && e.c <= 6 && r() < .12) { at(e, e.len * .6, q); const D = e.w / 2 + .5, x = q.x + q.dz * D, z = q.z - q.dx * D; if (!this.inside(x, z)) add('bin', x, z, Math.atan2(-q.dz, q.dx)); }
      if (e.c >= 3 && e.c <= 6 && e.len > 24) { const sd = r() < .5 ? 1 : -1; for (let s = 9; s < e.len - 9; s += 6.2) { if (r() > .36 * d) continue; at(e, s, q); const D = e.w / 2 + .15, x = q.x - q.dz * D * sd, z = q.z + q.dx * D * sd; o.park.push({ x, z, h: Math.atan2(q.dx, q.dz) + (r() < .5 ? Math.PI : 0) + (r() - .5) * .08, m: r(), c: r() * 1e6 | 0 }); } }
    }
    const inA = (a, n, f) => { const R = a.rings[0]; let x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (let i = 0; i < R.length; i += 2) { x0 = Math.min(x0, R[i]); x1 = Math.max(x1, R[i]); z0 = Math.min(z0, R[i + 1]); z1 = Math.max(z1, R[i + 1]); } const ar = (x1 - x0) * (z1 - z0); let c = Math.min(150, ar * n * d); c = Math.floor(c) + (r() < c % 1 ? 1 : 0); for (let i = 0; i < c; i++) { const x = x0 + r() * (x1 - x0), z = z0 + r() * (z1 - z0); if (inPoly(R, x, z) && !this.inside(x + t.ox, z + t.oz) && !onRoad(x + t.ox, z + t.oz, 1)) f(x + t.ox, z + t.oz); } };
    for (const a of t.areas) { if (a.k === 1) inA(a, .006, (x, z) => add(r() < .45 ? 'palm' : 'tree', x, z, r() * 6, .7 + r() * .6)); if (a.k === 2) inA(a, .012, (x, z) => add('umbrella', x, z, r() * 6)); if (a.k === 5) inA(a, .002, (x, z) => add('tree', x, z, r() * 6, .7)); }
    for (const p of map.poi) { if (Math.abs(p.x - t.ox) > T / 2 || Math.abs(p.z - t.oz) > T / 2) continue; if (p.t === 'tree') add('tree', p.x, p.z, r() * 6, .8 + r() * .3); if (p.t === 'sig') add('signal', p.x + 3, p.z + 3, r() * 6); }
    for (const w of t.wall || []) { if (w[4] === 2) continue; const L = Math.hypot(w[2] - w[0], w[3] - w[1]); let nx = (w[3] - w[1]) / L, nz = -(w[2] - w[0]) / L; const mx = (w[0] + w[2]) / 2 - t.ox, mz = (w[1] + w[3]) / 2 - t.oz; if (this.inLand(t, mx + nx * .6, mz + nz * .6)) { nx = -nx; nz = -nz; } for (let s = r() * 2; s < L; s += 2.6 / d) { const f = s / L, u = 1.4 + r() * 2.2; add('rock', w[0] + (w[2] - w[0]) * f + nx * u, w[1] + (w[3] - w[1]) * f + nz * u, r() * 6, .8 + r() * .6, 0, -1.9 + (3 - u) * .3); } }
    // Boote im Osthafen (29.893/31.208) und an der Küste
    const hx = (29.8915 - 29.95) * 95200, hz = -(31.2075 - 31.2275) * 110870, hd = Math.hypot(t.ox - hx, t.oz - hz); if (hd < 1100 && t.land || hd < 750) for (let i = 0; i < 26 * d; i++) { const x = t.ox + (r() - .5) * T, z = t.oz + (r() - .5) * T; if (Math.hypot(x - hx, z - hz) < 1000 && !isLand(x, z) && !isLand(x + 5, z) && !isLand(x - 5, z) && !isLand(x, z + 5) && !isLand(x, z - 5)) add('boat', x, z, r() * 6, .8 + r() * .5, 1 + (r() * 6 | 0), -1.55); }
    return o;
  }
  fillProps() { const P = this.pools, BC = this.bc ||= ['#ffffff', '#2f7fb5', '#d8412f', '#2f9b6a', '#e8b530', '#f2efe6', '#5fb8c9'].map(c => new THREE.Color(c)); for (const n in P) P[n].reset(); const L = [...this.near.values()].sort((a, b) => Math.hypot(a.t.ox - this.px, a.t.oz - this.pz) - Math.hypot(b.t.ox - this.px, b.t.oz - this.pz)); this.posts = new Map(); for (const { props: o } of L) { if (!o) continue; for (const n in P) { if (!o[n] || n === 'light') continue; for (const a of o[n]) { if (this.broken.has(a)) continue; P[n].add(a[0], a[5], a[1], a[2], a[3], 0, 0, BC[a[4]]); if (n === 'lamp') P.light.add(a[0] + Math.cos(a[2]) * 1.7, .03, a[1] - Math.sin(a[2]) * 1.7, 0, 15); if (n === 'lamp' || n === 'palm' || n === 'tree' || n === 'kiosk' || n === 'signal') { const k = Math.floor(a[0] / 16) * 10000 + Math.floor(a[1] / 16); let g = this.posts.get(k); if (!g) this.posts.set(k, g = []); g.push({ x: a[0], z: a[1], r: n === 'kiosk' ? 1.3 : n === 'lamp' || n === 'signal' ? .15 : .3, soft: n === 'lamp' || n === 'signal', a, n }); } } } } for (const n in P) P[n].flush(); }
  *postsNear(x, z, r) { if (!this.posts) return; for (let i = Math.floor((x - r) / 16); i <= Math.floor((x + r) / 16); i++) for (let j = Math.floor((z - r) / 16); j <= Math.floor((z + r) / 16); j++) { const g = this.posts.get(i * 10000 + j); if (g) for (const p of g) if (!p.dead && Math.hypot(p.x - x, p.z - z) < r + p.r) yield p; } }
  breakPost(p) { p.dead = true; this.broken.add(p.a); this.dirty = true; }
  *parked(x, z, r) { for (const [, o] of this.near) if (o.props && Math.abs(o.t.ox - x) < T / 2 + r && Math.abs(o.t.oz - z) < T / 2 + r) for (const p of o.props.park) if (!p.gone && Math.abs(p.x - x) < r && Math.abs(p.z - z) < r) yield p; }
  // ---------- Himmel, Sonne, Meer
  initSky() {
    const u = this.su = { sun: { value: new THREE.Vector3(0, 1, 0) }, top: { value: new THREE.Color() }, hor: { value: new THREE.Color() }, sunC: { value: new THREE.Color() }, time: U.time, night: U.night, cloud: { value: .35 } };
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(3000, 32, 20), new THREE.ShaderMaterial({ uniforms: u, side: THREE.BackSide, depthWrite: false, depthTest: false, fog: false, vertexShader: 'varying vec3 d;void main(){d=normalize(position);gl_Position=projectionMatrix*viewMatrix*vec4(position+cameraPosition,1.);}', fragmentShader: `varying vec3 d;uniform vec3 sun,top,hor,sunC;uniform float time,night,cloud;
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n(p);p=p*2.03+7.1;a*=.5;}return s;}
void main(){vec3 v=normalize(d);float y=max(v.y,0.);vec3 c=mix(hor,top,pow(1.-pow(1.-y,3.2),.9));float s=max(dot(v,sun),0.);c+=sunC*(pow(s,6.)*.16+pow(s,60.)*.35+smoothstep(.9994,.9998,s)*8.);
if(v.y>.015){vec2 p=v.xz/(v.y+.09)*.9+time*.004;float f=smoothstep(1.-cloud-.12,1.-cloud+.32,fb(p));vec3 cc=mix(hor*.75+.06,vec3(1.)*(1.-night*.94)*.95+sunC*.25,.35+.65*fb(p*2.+3.));c=mix(c,cc,f*.75*smoothstep(.015,.16,v.y));
vec2 q=floor(vec2(atan(v.z,v.x)*220.,v.y*260.));float st=step(.9975,h(q))*h(q+3.);c+=st*night*(1.-f)*.9;}
gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); this.sky.renderOrder = -10; this.sky.frustumCulled = false; this.scene.add(this.sky);
    this.hemi = new THREE.HemisphereLight('#bcd9f2', '#b59d78', 1); this.scene.add(this.hemi); const s = this.sun = new THREE.DirectionalLight('#fff', 3); s.castShadow = true; const z = this.q.sh; s.shadow.mapSize.set(z, z); const d = this.sd = this.q.low ? 48 : 85; Object.assign(s.shadow.camera, { left: -d, right: d, top: d, bottom: -d, near: 1, far: 420 }); s.shadow.bias = -.0006; s.shadow.normalBias = .06; this.scene.add(s, s.target); this.scene.fog = new THREE.Fog('#cfe0ea', 200, this.q.rf * T * .93);
  }
  setTime(h, wx, x, z) { // h = Stunde 0..24, wx = Wetter 0 klar .. 1 Sturm
    const a = (h - 6) / 12 * Math.PI, el = Math.sin(a), day = Math.max(0, Math.min(1, (el + .08) / .3)), dusk = Math.max(0, 1 - Math.abs(el) / .32) * (el > -.25 ? 1 : 0), n = 1 - Math.max(0, Math.min(1, (el + .1) / .2)), C = (o, a, b, c) => o.set('#0b1428').lerp(new THREE.Color(a), day).lerp(new THREE.Color(b), dusk * .75).lerp(new THREE.Color(c), wx * .7 * (1 - n)); U.night.value = n; U.wet.value = Math.max(0, wx * 1.6 - .6);
    const S = this.su, sv = S.sun.value.set(Math.cos(a) * .8, el, .42).normalize(); C(S.top.value, '#2f7fd0', '#3f5f9c', '#7f8c96'); C(S.hor.value, '#c3e0ef', '#f2a765', '#a9b2b6'); if (n > 0) S.hor.value.lerp(new THREE.Color('#1a2745'), n); S.sunC.value.set('#fff1cf').lerp(new THREE.Color('#ff8f4a'), dusk).multiplyScalar(Math.max(0, Math.min(1, el * 6 + .8)) * (1 - wx * .8)); S.cloud.value = .3 + wx * .55;
    const moon = el < -.02; const L = this.sun; if (moon) sv.set(-Math.cos(a) * .6, Math.max(.35, -el), .5).normalize(); L.color.set(moon ? '#8fb0e8' : '#fff0d6'); if (!moon) L.color.lerp(new THREE.Color('#ff9a55'), dusk * .8); L.intensity = moon ? .75 : 3.3 * Math.max(.05, Math.min(1, el * 3 + .1)) * (1 - wx * .75); const ts = this.sd * 2 / this.q.sh; const fx = Math.round(x / ts / 8) * ts * 8, fz = Math.round(z / ts / 8) * ts * 8; L.target.position.set(fx, 0, fz); L.position.set(fx + sv.x * 200, Math.max(.12, sv.y) * 200, fz + sv.z * 200); if (moon) S.sun.value.set(sv.x, sv.y, sv.z);
    this.hemi.color.set('#bfdcf5').lerp(new THREE.Color('#ffc9a0'), dusk * .5).lerp(new THREE.Color('#5a78b8'), n); this.hemi.groundColor.set('#c0a47c').lerp(new THREE.Color('#2c2f3f'), n); this.hemi.intensity = 1.6 - n * .45 - wx * .2; const f = this.scene.fog; f.color.copy(S.hor.value).multiplyScalar(1 - n * .1); f.near = (1 - wx * .7) * this.q.rf * T * .22; f.far = this.q.rf * T * (.95 - wx * .35); this.poolMat.opacity = n * .5;
    const w = this.wu; w.sun.value.copy(S.sun.value); w.sky.value.copy(S.hor.value); w.top.value.copy(S.top.value); w.sunC.value.copy(moon ? new THREE.Color('#5f7fb8') : S.sunC.value); w.deep.value.set('#0d5f7c').lerp(new THREE.Color('#071420'), n).lerp(new THREE.Color('#39525a'), wx * .6 * (1 - n)); w.shal.value.set('#2fa9b4').lerp(new THREE.Color('#0c2433'), n).lerp(new THREE.Color('#5a7a7c'), wx * .6 * (1 - n)); w.fc.value.copy(f.color); w.fn.value = f.near; w.ff.value = f.far; w.amp.value = .6 + wx * 1.4;
  }
  initSea() {
    const c = () => ({ value: new THREE.Color() }), u = this.wu = { time: U.time, sun: { value: new THREE.Vector3() }, sky: c(), top: c(), sunC: c(), deep: c(), shal: c(), fc: c(), fn: { value: 1 }, ff: { value: 2 }, amp: { value: 1 } }; const g = new THREE.PlaneGeometry(9000, 9000, 1, 1); g.rotateX(-Math.PI / 2);
    this.sea = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: u, vertexShader: 'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}', fragmentShader: `varying vec3 w;uniform float time,fn,ff,amp;uniform vec3 sun,sky,top,sunC,deep,shal,fc;
vec2 h2(vec2 p){return fract(sin(vec2(dot(p,vec2(127.1,311.7)),dot(p,vec2(269.5,183.3))))*43758.5);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h2(i).x,h2(i+vec2(1,0)).x,f.x),mix(h2(i+vec2(0,1)).x,h2(i+vec2(1,1)).x,f.x),f.y);}
float H(vec2 p){float t=time;return n(p*.09+vec2(t*.22,t*.16))*1.6+n(p*.27+vec2(-t*.3,t*.42))*.7+n(p*.9+vec2(t*.6,-t*.5))*.25+n(p*2.6-vec2(t,t*.7))*.08;}
void main(){vec3 V=cameraPosition-w;float D=length(V);V/=D;float e=.35+D*.004,k=amp*min(1.,60./D+.18);vec2 p=w.xz;float a=H(p);vec3 N=normalize(vec3((a-H(p+vec2(e,0)))*k/e,1.,(a-H(p+vec2(0,e)))*k/e));float F=pow(1.-max(dot(N,V),0.),4.);F=.04+.9*F;vec3 R=reflect(-V,N);vec3 sk=mix(sky,top,clamp(R.y*1.3,0.,1.));vec3 c=mix(mix(deep,shal,clamp(a*.32+.05,0.,1.)),sk,F);float s=max(dot(R,sun),0.);c+=sunC*(pow(s,240.)*3.+pow(s,30.)*.22);float fo=smoothstep(1.72,2.1,a*(.8+amp*.25));c=mix(c,vec3(.9)*(sky*.6+.4*max(sunC.r,.15)),fo*.55*exp(-D*.004));
c=mix(c,fc,smoothstep(fn,ff,D));gl_FragColor=vec4(c,1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` })); this.sea.renderOrder = -8; this.sea.frustumCulled = false; this.scene.add(this.sea);
  }
}
export { F, G, GB, CLS };
