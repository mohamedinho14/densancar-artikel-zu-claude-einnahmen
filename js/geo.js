// Kleiner 3D-Baukasten: alles im Spiel wird aus diesen Formen gebaut.
import * as THREE from 'three';
import { toCreasedNormals } from 'three/addons/utils/BufferGeometryUtils.js';
export const K = { plain: 0, paint: 1, head: 2, tail: 3, red: 4, blue: 5, glass: 6, glow: 7, chrome: 8 };
const C = new THREE.Color(), V = new THREE.Vector3(), E0 = new THREE.Euler();
export class Geo {
  constructor() { this.p = []; this.c = []; this.k = []; this.m = new THREE.Matrix4(); this.kind = 0; }
  at(x = 0, y = 0, z = 0, ry = 0, rx = 0, rz = 0, s = 1) { this.m.makeRotationFromEuler(E0.set(rx, ry, rz, 'YXZ')).scale(V.set(s, s, s)).setPosition(x, y, z); return this; }
  col(c, kind = 0) { C.set(c); this.cr = C.r; this.cg = C.g; this.cb = C.b; this.kind = kind; return this; }
  v(x, y, z) { V.set(x, y, z).applyMatrix4(this.m); this.p.push(V.x, V.y, V.z); this.c.push(this.cr, this.cg, this.cb); this.k.push(this.kind); }
  tri(a, b, c) { this.v(...a); this.v(...b); this.v(...c); return this; }
  quad(a, b, c, d) { return this.tri(a, b, c).tri(a, c, d); }
  box(x, y, z, w, h, d, tx = 1, tz = tx) { // Mittelpunkt unten; tx/tz = Verjüngung oben
    const a = w / 2, b = d / 2, A = a * tx, B = b * tz, t = y + h;
    const p = [[x - a, y, z - b], [x + a, y, z - b], [x + a, y, z + b], [x - a, y, z + b], [x - A, t, z - B], [x + A, t, z - B], [x + A, t, z + B], [x - A, t, z + B]];
    return this.quad(p[4], p[7], p[6], p[5]).quad(p[0], p[1], p[2], p[3]).quad(p[3], p[2], p[6], p[7]).quad(p[1], p[0], p[4], p[5]).quad(p[2], p[1], p[5], p[6]).quad(p[0], p[3], p[7], p[4]);
  }
  cyl(x, y, z, r0, r1, h, n = 10, cap = true) {
    for (let i = 0; i < n; i++) { const a = i / n * 6.28318, b = (i + 1) / n * 6.28318, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
      const A = [x + ca * r0, y, z + sa * r0], B = [x + cb * r0, y, z + sb * r0], D = [x + ca * r1, y + h, z + sa * r1], E = [x + cb * r1, y + h, z + sb * r1];
      if (r1 > 0) this.quad(B, A, D, E); else this.tri(B, A, D);
      if (cap && r1 > 0) this.tri([x, y + h, z], E, D); if (cap && r0 > 0) this.tri([x, y, z], A, B); }
    return this;
  }
  lathe(x, y, z, prof, n = 14) { for (let j = 0; j < prof.length - 1; j++) this.cyl(x, y + prof[j][1], z, prof[j][0], prof[j + 1][0], prof[j + 1][1] - prof[j][1], n, false); return this; }
  ball(x, y, z, rx, ry = rx, rz = rx, n = 10, m = 7, t0 = 0, t1 = Math.PI) {
    const P = (i, j) => { const a = i / n * 6.28318, t = t0 + (t1 - t0) * j / m; return [x + Math.sin(t) * Math.cos(a) * rx, y + Math.cos(t) * ry, z + Math.sin(t) * Math.sin(a) * rz]; };
    for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = P(i, j), b = P(i + 1, j), c = P(i + 1, j + 1), d = P(i, j + 1); if (j > 0 || t0 > 0) this.tri(a, b, c); if (j < m - 1 || t1 < Math.PI) this.tri(a, c, d); }
    return this;
  }
  tube(a, b, r0, r1 = r0, n = 6) { const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]), L = d.length(), old = this.m.clone(), q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.normalize()); this.m.multiply(new THREE.Matrix4().compose(new THREE.Vector3(...a), q, new THREE.Vector3(1, 1, 1))); this.cyl(0, 0, 0, r0, r1, L, n); this.m.copy(old); return this; }
  // Ringe (gleich viele Punkte) verbinden, f(i,j) kann Farbe wählen
  loft(rings, { caps = true, closed = true, f } = {}) {
    const n = rings[0].length, m = closed ? n : n - 1;
    for (let j = 0; j < rings.length - 1; j++) for (let i = 0; i < m; i++) { if (f && f(i, j) === false) continue; const a = rings[j][i], b = rings[j][(i + 1) % n], c = rings[j + 1][(i + 1) % n], d = rings[j + 1][i]; this.quad(a, b, c, d); }
    if (caps && closed) for (const [r, s] of [[rings[0], 1], [rings[rings.length - 1], 0]]) { const c = [0, 1, 2].map(k => r.reduce((q, p) => q + p[k], 0) / n); for (let i = 0; i < n; i++) s ? this.tri(c, r[(i + 1) % n], r[i]) : this.tri(c, r[i], r[(i + 1) % n]); }
    return this;
  }
  build(crease = .6) {
    let g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(this.p, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(this.c, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(this.k, 1));
    g = toCreasedNormals(g, crease); g.computeBoundingSphere(); return g;
  }
}
export const U = { night: { value: 0 }, time: { value: 0 }, wet: { value: 0 } };
// Ein Material für Fahrzeuge, Requisiten und Wahrzeichen
export function kitMaterial(opt = {}) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: .75, metalness: 0, ...opt });
  m.onBeforeCompile = s => {
    s.uniforms.uNight = U.night; s.uniforms.uTime = U.time;
    s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>
attribute float aK; varying float vK; varying vec4 vS;
#ifdef USE_INSTANCING
attribute vec4 aS;
#endif`).replace('#include <color_vertex>', `
vColor = vec4(1.0); vColor.rgb *= color.rgb;
#ifdef USE_INSTANCING_COLOR
 if (aK > .5 && aK < 1.5) vColor.rgb *= instanceColor.rgb;
#endif
vK = aK; vS = vec4(0.);
#ifdef USE_INSTANCING
vS = aS;
#endif`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>
varying float vK; varying vec4 vS; uniform float uNight, uTime;`)
      .replace('#include <color_fragment>', `float kk=floor(vK+.5); diffuseColor.rgb*=vColor.rgb; diffuseColor.rgb*=1.-vS.w*.85;`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor=roughness; if(kk==1.) roughnessFactor=.32; if(kk==6.) roughnessFactor=.08; if(kk==8.) roughnessFactor=.2;`)
      .replace('#include <metalnessmap_fragment>', `float metalnessFactor=metalness; if(kk==1.) metalnessFactor=.25; if(kk==8.) metalnessFactor=.9;`)
      .replace('#include <emissivemap_fragment>', `
if(kk==2.) totalEmissiveRadiance+=vec3(1.,.93,.75)*vS.x*3.;
if(kk==3.) totalEmissiveRadiance+=vec3(1.,.06,.03)*(vS.x*.7+vS.y*2.6);
if(kk==4.) totalEmissiveRadiance+=vec3(1.,.05,.05)*vS.z*6.*step(.5,fract(uTime*2.4));
if(kk==5.) totalEmissiveRadiance+=vec3(.08,.25,1.)*vS.z*6.*step(.5,fract(uTime*2.4+.5));
if(kk==7.) totalEmissiveRadiance+=diffuseColor.rgb*(.05+uNight*2.2);`);
  };
  return m;
}
// Instanz-Pool: beliebig viele Kopien mit einem Zeichenaufruf
const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), S = new THREE.Vector3(), P = new THREE.Vector3(), EU = new THREE.Euler(0, 0, 0, 'YXZ');
export class Pool {
  constructor(scene, geo, mat, cap, { shadow = true, color = false } = {}) {
    geo = geo.clone(); this.st = new THREE.InstancedBufferAttribute(new Float32Array(cap * 4), 4); geo.setAttribute('aS', this.st);
    this.mesh = new THREE.InstancedMesh(geo, mat, cap); this.mesh.castShadow = shadow; this.mesh.receiveShadow = true; this.mesh.frustumCulled = false; this.cap = cap; this.n = 0; this.mesh.count = 0; this.mesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    if (color) this.mesh.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3).fill(1), 3); scene.add(this.mesh);
  }
  reset(n = 0) { this.n = n; }
  add(x, y, z, ry = 0, s = 1, rx = 0, rz = 0, col = null, st = null) {
    if (this.n >= this.cap) return -1; const i = this.n++; M.compose(P.set(x, y, z), Q.setFromEuler(EU.set(rx, ry, rz)), S.set(s, s, s)); M.toArray(this.mesh.instanceMatrix.array, i * 16);
    if (col && this.mesh.instanceColor) { const a = this.mesh.instanceColor.array; a[i * 3] = col.r; a[i * 3 + 1] = col.g; a[i * 3 + 2] = col.b; }
    const a = this.st.array; if (st) { a[i * 4] = st[0]; a[i * 4 + 1] = st[1]; a[i * 4 + 2] = st[2]; a[i * 4 + 3] = st[3]; } else a[i * 4] = a[i * 4 + 1] = a[i * 4 + 2] = a[i * 4 + 3] = 0; return i;
  }
  flush() { this.mesh.count = this.n; this.mesh.visible = this.n > 0; this.mesh.instanceMatrix.needsUpdate = true; this.st.needsUpdate = true; if (this.mesh.instanceColor) this.mesh.instanceColor.needsUpdate = true; }
}
