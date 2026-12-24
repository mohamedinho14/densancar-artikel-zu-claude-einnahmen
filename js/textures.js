// Alle Texturen werden zur Laufzeit gemalt – keine fremden Bilddateien.
import * as THREE from 'three';
import { rnd } from './data.js';
export const F = { plaster: 0, brick: 1, modern: 2, classic: 3, glass: 4, industry: 5, mosque: 6, old: 7, public: 8, roof: 9, plain: 10, shop: 11 };
export const G = { dust: 0, grass: 1, sand: 2, pitch: 3, paver: 4, cemetery: 5, farm: 6, dirt: 7, concrete: 8, pool: 9, asphalt: 10, walk: 11, paint: 12, yellow: 13, rail: 14, curb: 15 };
const cv = (w, h = w) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c.getContext('2d', { willReadFrequently: true }); };
function noise(c, w, h, amt, R, step = 1) { const d = c.getImageData(0, 0, w, h), a = d.data; for (let y = 0; y < h; y += step) for (let x = 0; x < w; x += step) { const n = (R() - .5) * amt; for (let j = 0; j < step; j++) for (let i = 0; i < step; i++) { const k = ((y + j) * w + x + i) * 4; a[k] += n; a[k + 1] += n; a[k + 2] += n; } } c.putImageData(d, 0, 0); }
function blotch(c, S, n, col, R, r0, r1) { for (let i = 0; i < n; i++) { const x = R() * S, y = R() * S, r = r0 + R() * (r1 - r0); for (const ox of [-S, 0, S]) for (const oy of [-S, 0, S]) { if (x + ox + r < 0 || x + ox - r > S || y + oy + r < 0 || y + oy - r > S) continue; const g = c.createRadialGradient(x + ox, y + oy, 0, x + ox, y + oy, r); g.addColorStop(0, col); g.addColorStop(1, 'rgba(0,0,0,0)'); c.fillStyle = g; c.fillRect(x + ox - r, y + oy - r, r * 2, r * 2); } } }
function arrayTex(layers, S, aniso) {
  const data = new Uint8Array(S * S * 4 * layers.length);
  layers.forEach(([c, m], i) => { const a = c.getImageData(0, 0, S, S).data, b = m && m.getImageData(0, 0, S, S).data, o = S * S * 4 * i;
    for (let y = 0; y < S; y++) for (let x = 0; x < S; x++) { const s = (y * S + x) * 4, d = o + ((S - 1 - y) * S + x) * 4; data[d] = a[s]; data[d + 1] = a[s + 1]; data[d + 2] = a[s + 2]; data[d + 3] = b ? b[s] : 0; } });
  const t = new THREE.DataArrayTexture(data, S, S, layers.length); t.format = THREE.RGBAFormat; t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; return t;
}
export const SHOPS = ['مخبز البحر', 'صيدلية النور', 'كشري الإسكندراني', 'قهوة الفنار', 'سوبر ماركت', 'عصائر الصيف', 'فطاطري', 'حلواني كليوباترا', 'سمك طازة', 'موبايلات', 'مكتبة', 'ملابس', 'حلاق', 'فول وفلافل', 'أحذية', 'خضار وفاكهة', 'كهرباء', 'ميكانيكي', 'ترزي', 'عطارة', 'مشويات', 'أدوات منزلية', 'كافيه الكورنيش', 'مفروشات', 'نظارات', 'ألعاب', 'زهور', 'ذهب ومجوهرات', 'تصوير', 'مطعم المينا', 'جزارة', 'أسماك أبو علي', 'بقالة', 'ساعات', 'سفريات', 'قطع غيار', 'دهانات', 'ستائر', 'آيس كريم', 'مكواة', 'شاورما', 'بن وقهوة', 'أقمشة', 'سباكة', 'لحوم', 'عيش بلدي', 'حلويات شرقية', 'هدايا'];
function facades(S) {
  const L = [], q = S / 4, R = rnd(77), u = q / 128;
  const mk = base => { const c = cv(S), m = cv(S); c.fillStyle = base; c.fillRect(0, 0, S, S); m.fillStyle = '#000'; m.fillRect(0, 0, S, S); L.push([c, m]); return [c, m]; };
  const each = f => { for (let j = 0; j < 4; j++) for (let i = 0; i < 4; i++) f(i * q, j * q, i, j); };
  const box = (c, x, y, w, h, col) => { c.fillStyle = col; c.fillRect(x * u, y * u, w * u, h * u); };
  function win(c, m, X, Y, x, y, w, h, o = {}) {
    x += X / u; y += Y / u; box(c, x - 3, y - 3, w + 6, h + 6, o.frame || 'rgba(255,255,255,.75)'); box(c, x - 3, y + h + 3, w + 6, 3, 'rgba(0,0,0,.28)');
    const g = c.createLinearGradient(0, y * u, 0, (y + h) * u); g.addColorStop(0, '#5b7484'); g.addColorStop(.5, '#2b3a45'); g.addColorStop(1, '#1b252d'); c.fillStyle = g; c.fillRect(x * u, y * u, w * u, h * u);
    if (R() < .5) box(c, x + 2, y + 2, w * .4, h - 4, ['rgba(230,215,190,.55)', 'rgba(190,120,100,.45)', 'rgba(150,170,150,.45)'][R() * 3 | 0]);
    box(c, x + w / 2 - 1, y, 2, h, o.frame || '#ddd'); box(m, x, y, w, h, '#fff');
    if (o.shut) { const sw = w * .52; for (const s of [x - sw - 2, x + w + 2]) { box(c, s, y - 2, sw, h + 4, o.shut); for (let k = 0; k < h; k += 5) box(c, s + 2, y + k, sw - 4, 1.5, 'rgba(0,0,0,.35)'); } }
  }
  const ac = (c, X, Y, x, y) => { x += X / u; y += Y / u; box(c, x, y, 22, 14, '#d8d8d2'); box(c, x + 2, y + 2, 12, 10, '#8a8d8c'); box(c, x, y + 14, 22, 2, 'rgba(0,0,0,.35)'); box(c, x + 18, y + 16, 1.5, 20, 'rgba(60,40,30,.25)'); };
  const rail = (c, X, Y, x, y, w, h, col = '#3b3f3f') => { x += X / u; y += Y / u; box(c, x, y, w, 2, col); box(c, x, y + h - 2, w, 2, col); for (let k = 0; k <= w; k += 5) box(c, x + k, y, 1.2, h, col); };
  const stain = (c, n = 22) => { for (let i = 0; i < n; i++) { const x = R() * S, y = R() * S, h = (30 + R() * 120) * u, g = c.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, 'rgba(70,55,40,.22)'); g.addColorStop(1, 'rgba(70,55,40,0)'); c.fillStyle = g; c.fillRect(x, y, (2 + R() * 9) * u, h); } };
  const floorline = (c, col = 'rgba(0,0,0,.16)') => { for (let j = 0; j < 4; j++) box(c, 0, j * 128, 512, 3, col); };
  let c, m;
  // Putz mit Balkonen und Fensterläden
  [c, m] = mk('#e9e1d0'); stain(c); floorline(c); each((X, Y, i, j) => { if (i % 2) { win(c, m, X, Y, 30, 22, 68, 100, { frame: '#cfc7b4' }); box(c, X / u + 8, Y / u + 84, 112, 44, '#d9cfba'); box(c, X / u + 8, Y / u + 84, 112, 3, '#fff'); for (let k = 0; k < 7; k++) box(c, X / u + 16 + k * 15, Y / u + 92, 6, 30, 'rgba(90,75,55,.35)'); if (R() < .5) for (let k = 0; k < 5; k++) box(c, X / u + 14 + k * 20, Y / u + 90, 15, 22 + R() * 10, ['#c65b4a', '#f2f2ee', '#4a78a8', '#e0b548', '#5d8c6b'][R() * 5 | 0]); } else { win(c, m, X, Y, 46, 34, 36, 58, { shut: ['#4d6b57', '#6b4c34', '#54707e'][R() * 3 | 0] }); if (R() < .45) ac(c, X, Y, 90, 100); } });
  // Ziegel mit Betonrahmen (typisch unverputzt)
  [c, m] = mk('#a9674a'); for (let y = 0; y < 512; y += 7) { box(c, 0, y, 512, 1.3, 'rgba(225,205,180,.4)'); for (let x = (y / 7 % 2) * 8; x < 512; x += 16) box(c, x, y, 1.3, 7, 'rgba(225,205,180,.4)'); } for (let i = 0; i < 90; i++) box(c, R() * 512, (R() * 73 | 0) * 7, 16, 7, `rgba(${R() < .5 ? '70,30,20' : '230,160,120'},.18)`); for (let k = 0; k < 4; k++) { box(c, 0, k * 128, 512, 13, '#b5aea2'); box(c, k * 128, 0, 11, 512, '#aca599'); } stain(c, 14); each((X, Y, i) => { if (i === 2) { win(c, m, X, Y, 28, 24, 80, 98, { frame: '#8c8579' }); rail(c, X, Y, 18, 84, 100, 42); } else if (R() < .8) { win(c, m, X, Y, 44, 40, 42, 48, { frame: '#d9d5cb' }); if (R() < .35) ac(c, X, Y, 92, 52); } else box(c, X / u + 44, Y / u + 40, 42, 48, '#8e5a43'); });
  // Moderner Wohnblock mit Balkonbändern
  [c, m] = mk('#f1ede4'); stain(c, 12); each((X, Y, i) => { win(c, m, X, Y, 12, 26, 104, 74, { frame: '#9aa3a6' }); box(c, X / u, Y / u + 92, 128, 36, i % 2 ? '#e4dccb' : '#d3dde0'); box(c, X / u, Y / u + 92, 128, 3, 'rgba(255,255,255,.9)'); box(c, X / u, Y / u, 128, 14, 'rgba(0,0,0,.24)'); if (i % 4 === 3) box(c, X / u + 120, Y / u, 8, 128, '#c9bfae'); if (R() < .4) ac(c, X, Y, 14 + R() * 70, 74); });
  // Klassizistisch (Innenstadt um 1900)
  [c, m] = mk('#efe6d2'); each((X, Y) => { const x = X / u, y = Y / u; box(c, x, y, 128, 9, '#fbf5e6'); box(c, x, y + 9, 128, 3, 'rgba(0,0,0,.25)'); for (let k = 0; k < 128; k += 9) box(c, x + k, y + 4, 5, 5, 'rgba(120,100,70,.35)'); win(c, m, X, Y, 44, 40, 40, 68, { frame: '#fffaf0', shut: '#5e7a6a' }); c.fillStyle = '#fbf5e6'; c.beginPath(); c.ellipse((x + 64) * u, (y + 38) * u, 27 * u, 15 * u, 0, Math.PI, 0); c.fill(); c.fillStyle = '#2f3e48'; c.beginPath(); c.ellipse((x + 64) * u, (y + 38) * u, 20 * u, 10 * u, 0, Math.PI, 0); c.fill(); rail(c, X, Y, 26, 92, 76, 30, '#2e3433'); box(c, x + 22, y + 121, 84, 5, '#fbf5e6'); box(c, x, y, 7, 128, 'rgba(255,250,235,.8)'); }); stain(c, 16);
  // Glasfassade
  [c, m] = mk('#7fa3b5'); each((X, Y) => { const x = X / u, y = Y / u; for (let k = 0; k < 2; k++) { const t = R() * 40 | 0; const g = c.createLinearGradient(0, Y, 0, Y + q); g.addColorStop(0, `rgb(${120 + t},${165 + t},${190 + t})`); g.addColorStop(1, `rgb(${50 + t},${85 + t},${108 + t})`); c.fillStyle = g; c.fillRect((x + k * 64) * u, Y, 64 * u, q); box(m, x + k * 64 + 4, y + 16, 56, 96, '#fff'); box(c, x + k * 64, y, 4, 128, '#dfe6e8'); } box(c, x, y, 128, 14, '#e9edee'); });
  // Lager und Fabrik
  [c, m] = mk('#c3c2b6'); for (let x = 0; x < 512; x += 10) { box(c, x, 0, 4, 512, 'rgba(0,0,0,.12)'); box(c, x + 5, 0, 2, 512, 'rgba(255,255,255,.2)'); } stain(c, 40); each((X, Y, i, j) => { if (j % 2 === 0) win(c, m, X, Y, 14, 24, 100, 30, { frame: '#77796f' }); });
  // Moschee: gestreifter Stein und Spitzbögen
  [c, m] = mk('#eadfc4'); for (let y = 0; y < 512; y += 32) box(c, 0, y, 512, 16, '#d8bf94'); for (let y = 0; y < 512; y += 16) for (let x = (y / 16 % 2) * 20; x < 512; x += 40) box(c, x, y, 1, 16, 'rgba(110,80,40,.3)'); each((X, Y, i, j) => { const x = X + 40 * u, w = 48 * u, y = Y + 34 * u, h = 82 * u; for (const [k, e, col] of [[c, 7, '#fbf3dc'], [c, 0, '#31505a'], [m, 0, '#fff']]) { k.fillStyle = col; k.beginPath(); k.moveTo(x - e * u, y + h); k.lineTo(x - e * u, y + 20 * u); k.quadraticCurveTo(x - e * u, y - 4 * u, x + w / 2, y - (14 + e) * u); k.quadraticCurveTo(x + w + e * u, y - 4 * u, x + w + e * u, y + 20 * u); k.lineTo(x + w + e * u, y + h); k.fill(); } c.strokeStyle = '#e4d3a4'; c.lineWidth = 1.6 * u; for (let k = 0; k < 5; k++) { c.beginPath(); c.moveTo(x + k * w / 4, y); c.lineTo(x + k * w / 4, y + h); c.stroke(); c.beginPath(); c.moveTo(x, y + k * h / 5 + 8); c.lineTo(x + w, y + k * h / 5 + 8); c.stroke(); } box(c, X / u, Y / u, 128, 5, '#c9a86a'); });
  // Altbau, abgeblättert
  [c, m] = mk('#d9c6a5'); blotch(c, S, 26, 'rgba(150,105,75,.55)', R, 12 * u, 46 * u); blotch(c, S, 14, 'rgba(245,240,225,.6)', R, 10 * u, 34 * u); floorline(c, 'rgba(90,70,50,.4)'); each((X, Y, i) => { win(c, m, X, Y, 44, 36, 40, 66, { frame: '#a08f74', shut: ['#58503f', '#4b6a66', '#7a5a3a'][R() * 3 | 0] }); if (i % 2) { rail(c, X, Y, 14, 86, 100, 36); box(c, X / u + 12, Y / u + 122, 104, 6, '#9b8b70'); if (R() < .8) for (let k = 0; k < 6; k++) box(c, X / u + 16 + k * 16, Y / u + 90, 13, 20 + R() * 16, ['#e8e6df', '#b8443a', '#33628f', '#e6c25a', '#7d5a8c', '#4f8a5d'][R() * 6 | 0]); } else if (R() < .5) ac(c, X, Y, 92, 98); }); stain(c, 34);
  // Schule, Klinik, Amt
  [c, m] = mk('#e7dcc6'); floorline(c, 'rgba(130,60,40,.55)'); each((X, Y) => { win(c, m, X, Y, 10, 34, 50, 56, { frame: '#fff' }); win(c, m, X, Y, 68, 34, 50, 56, { frame: '#fff' }); box(c, X / u, Y / u + 100, 128, 14, '#c5815c'); }); stain(c, 10);
  // Dach
  [c, m] = mk('#b9ab95'); blotch(c, S, 40, 'rgba(80,65,50,.25)', R, 14 * u, 70 * u); blotch(c, S, 30, 'rgba(235,225,205,.35)', R, 10 * u, 60 * u); for (let i = 0; i < 9; i++) box(c, R() * 480, R() * 480, 8 + R() * 60, 4 + R() * 24, `rgba(${R() < .5 ? '110,80,60' : '220,215,205'},.5)`);
  mk('#ffffff');
  // Läden: 3 Ebenen à 16 Fronten
  const sc = ['#b3261e', '#0f6b4f', '#15508c', '#d98a13', '#5b2a6e', '#0e7c86', '#8c3b12', '#222a2e', '#c2185b', '#2e7d32'];
  for (let l = 0; l < 3; l++) { [c, m] = mk('#cfc6b4'); each((X, Y, i, j) => { const x = X / u, y = Y / u, id = l * 16 + j * 4 + i, col = sc[(id * 7 + l) % sc.length], closed = R() < .16;
    box(c, x, y, 128, 128, ['#d6ccb8', '#bfb6a6', '#e2d8c4'][id % 3]); box(c, x + 4, y + 38, 120, 90, '#20262a');
    if (closed) { box(c, x + 6, y + 40, 116, 88, ['#6f8791', '#7f8d6e', '#8f7a62'][id % 3]); for (let k = 0; k < 88; k += 6) box(c, x + 6, y + 40 + k, 116, 2, 'rgba(0,0,0,.25)'); }
    else { const g = c.createLinearGradient(0, (y + 40) * u, 0, (y + 128) * u); g.addColorStop(0, '#f4d9a0'); g.addColorStop(1, '#8a6a44'); c.fillStyle = g; c.fillRect((x + 7) * u, (y + 41) * u, 114 * u, 87 * u); box(m, x + 7, y + 41, 114, 87, '#b0b0b0'); for (let r = 0; r < 3; r++) for (let k = 0; k < 11; k++) box(c, x + 10 + k * 8, y + 54 + r * 22, 6.4, 7 + R() * 9, `hsl(${R() * 360},${45 + R() * 30}%,${40 + R() * 25}%)`); for (let r = 0; r < 3; r++) box(c, x + 8, y + 70 + r * 22, 90, 2.5, '#5a4630'); box(c, x + 98, y + 44, 22, 84, 'rgba(40,30,25,.85)'); box(c, x + 6, y + 40, 2, 88, '#9a9a94'); }
    box(c, x + 2, y + 6, 124, 32, col); box(m, x + 2, y + 6, 124, 32, '#fff'); c.save(); c.direction = 'rtl'; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillStyle = id % 4 === 0 ? '#ffe27a' : '#fff'; let fs = 24; const tx = SHOPS[id]; do { c.font = `${fs * u}px Lalezar, Cairo, sans-serif`; fs -= 1; } while (c.measureText(tx).width > 114 * u && fs > 9); c.fillText(tx, (x + 64) * u, (y + 23) * u); c.restore();
    if (id % 3 === 0) for (let k = 0; k < 10; k++) box(c, x + 2 + k * 12.4, y + 38, 12.4, 12, k % 2 ? '#f5f1e6' : col); }); }
  for (const i of [0, 1, 2, 3, 5, 6, 7, 8, 9]) noise(L[i][0], S, S, 13, R);
  return L;
}
function grounds() {
  const S = 256, L = [], R = rnd(5), mk = b => { const c = cv(S); c.fillStyle = b; c.fillRect(0, 0, S, S); L.push([c, null]); return c; };
  let c = mk('#d0bd9b'); blotch(c, S, 30, 'rgba(95,80,62,.1)', R, 20, 70); blotch(c, S, 22, 'rgba(235,222,198,.2)', R, 16, 60); for (let i = 0; i < 60; i++) { c.fillStyle = `rgba(70,58,45,${R() * .35})`; c.fillRect(R() * S, R() * S, 1 + R() * 3, 1 + R() * 3); } noise(c, S, S, 24, R);
  c = mk('#6f8f45'); blotch(c, S, 40, 'rgba(150,160,80,.4)', R, 8, 40); blotch(c, S, 30, 'rgba(45,80,30,.4)', R, 8, 36); noise(c, S, S, 46, R);
  c = mk('#e6d0a0'); blotch(c, S, 30, 'rgba(190,155,105,.3)', R, 10, 44); noise(c, S, S, 20, R);
  c = mk('#4e9a4e'); for (let i = 0; i < 4; i++) { c.fillStyle = i % 2 ? '#58a656' : '#489148'; c.fillRect(i * 64, 0, 64, S); } noise(c, S, S, 20, R);
  c = mk('#c5b9a4'); for (let y = 0; y < S; y += 32) for (let x = 0; x < S; x += 32) { c.fillStyle = `rgba(${R() < .5 ? '120,95,70' : '245,235,215'},${R() * .22})`; c.fillRect(x + 1, y + 1, 30, 30); c.strokeStyle = 'rgba(80,65,50,.4)'; c.strokeRect(x + .5, y + .5, 32, 32); } noise(c, S, S, 16, R);
  c = mk('#bfa77f'); blotch(c, S, 26, 'rgba(120,95,60,.3)', R, 10, 40); for (let i = 0; i < 14; i++) { c.fillStyle = '#ddd2b8'; c.fillRect(R() * 230, R() * 240, 18, 8); } noise(c, S, S, 24, R);
  c = mk('#7f9a4a'); for (let y = 0; y < S; y += 16) { c.fillStyle = 'rgba(95,70,40,.55)'; c.fillRect(0, y, S, 5); } blotch(c, S, 20, 'rgba(60,90,30,.35)', R, 14, 50); noise(c, S, S, 34, R);
  c = mk('#b0946c'); blotch(c, S, 40, 'rgba(90,65,40,.35)', R, 8, 50); noise(c, S, S, 34, R);
  c = mk('#aaa598'); for (let i = 0; i < S; i += 64) { c.fillStyle = 'rgba(60,55,48,.35)'; c.fillRect(i, 0, 2, S); c.fillRect(0, i, S, 2); } blotch(c, S, 26, 'rgba(60,50,40,.28)', R, 10, 50); noise(c, S, S, 18, R);
  c = mk('#3fb4cf'); for (let i = 0; i < S; i += 16) { c.fillStyle = 'rgba(255,255,255,.2)'; c.fillRect(i, 0, 1, S); c.fillRect(0, i, S, 1); }
  c = mk('#6f6b65'); blotch(c, S, 30, 'rgba(30,28,26,.3)', R, 10, 50); blotch(c, S, 18, 'rgba(140,130,112,.22)', R, 8, 40); noise(c, S, S, 34, R); c.strokeStyle = 'rgba(25,24,22,.5)'; for (let i = 0; i < 6; i++) { c.beginPath(); let x = R() * S, y = R() * S; c.moveTo(x, y); for (let k = 0; k < 6; k++) c.lineTo(x += (R() - .5) * 44, y += (R() - .5) * 44); c.stroke(); }
  c = mk('#c9bfae'); for (let y = 0; y < 8; y++) for (let x = 0; x < 8; x++) { c.fillStyle = (x + y) % 2 ? '#bd8d72' : '#cfc7b6'; c.fillRect(x * 32 + 1, y * 32 + 1, 30, 30); c.fillStyle = 'rgba(0,0,0,.06)'; if (R() < .4) c.fillRect(x * 32, y * 32, 32, 32); } noise(c, S, S, 18, R); blotch(c, S, 12, 'rgba(60,45,35,.25)', R, 10, 40);
  c = mk('#e8e4da'); noise(c, S, S, 60, R, 2); c = mk('#e0b13c'); noise(c, S, S, 50, R, 2);
  c = mk('#8a8378'); c.fillStyle = '#6e675d'; for (let i = 0; i < 4; i++) c.fillRect(0, i * 64 + 6, S, 14); c.fillStyle = '#d5d8da'; c.fillRect(50, 0, 9, S); c.fillRect(197, 0, 9, S); c.fillStyle = '#4c4945'; c.fillRect(59, 0, 5, S); c.fillRect(192, 0, 5, S);
  c = mk('#efece2'); c.fillStyle = '#26282a'; c.fillRect(0, 0, S, 128); noise(c, S, S, 26, R);
  return L;
}
export function buildTextures(q, maxAniso) { const S = q.low ? 512 : 1024; return { fac: arrayTex(facades(S), S, Math.min(maxAniso, q.low ? 4 : 8)), gnd: arrayTex(grounds(), 256, Math.min(maxAniso, 8)) }; }
export function glowTex(inner = 'rgba(255,255,255,1)') { const c = cv(128), g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, inner); g.addColorStop(.35, 'rgba(255,255,255,.35)'); g.addColorStop(1, 'rgba(255,255,255,0)'); c.fillStyle = g; c.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c.canvas); t.colorSpace = THREE.SRGBColorSpace; return t; }
export function signTex(txt, bg, fg, w = 512, h = 128, font = 'Lalezar') { const c = cv(w, h); c.fillStyle = bg; c.fillRect(0, 0, w, h); c.fillStyle = fg; c.textAlign = 'center'; c.textBaseline = 'middle'; let fs = h * .72; do { c.font = `${fs}px ${font}, Cairo, sans-serif`; fs -= 2; } while (c.measureText(txt).width > w * .92); c.fillText(txt, w / 2, h * .54); const t = new THREE.CanvasTexture(c.canvas); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t; }
