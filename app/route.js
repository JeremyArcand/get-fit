/* Route d'aventure — moteur de rendu pseudo-3D en pixel art.
   Rendu dans un canvas à demi-résolution, agrandi ×2 sans lissage (pixels nets).
   Utilisation : const r = RouteAventure(conteneur, {actuelle, monstres, surEtape}) */
(function () {
'use strict';
const hex = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const TB = new Float32Array(1024); for (let i = 0; i < 1024; i++) TB[i] = Math.sin(i / 1024 * Math.PI * 2);
const fs = x => TB[(x * 162.97466 | 0) & 1023];
const pack = c => (255 << 24) | (Math.round(c[2]) << 16) | (Math.round(c[1]) << 8) | Math.round(c[0]);
const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];
const cl = (v, a, b) => v < a ? a : v > b ? b : v;
const hash = (x, y) => { let h = (x * 374761393 + y * 668265263) | 0; h = (h ^ (h >>> 13)) * 1274126177 | 0; return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => v / 16 - .47);

/* ---------- régions ---------- */
const ZONES = [
 { id: 'village', nom: 'Village', de: 1, a: 3, lvl: 1 },
 { id: 'arcadie', nom: "Forêt d'Arcadie", de: 4, a: 6, lvl: 2 },
 { id: 'parnasse', nom: 'Grottes du Parnasse', de: 7, a: 9, lvl: 6 },
 { id: 'volcan', nom: "Volcan d'Héphaïstos", de: 10, a: 12, lvl: 9 },
 { id: 'crete', nom: 'Labyrinthe de Crète', de: 13, a: 15, lvl: 13 },
 { id: 'olympe', nom: 'Mont Olympe', de: 16, a: 18, lvl: 10 },
 { id: 'enfers', nom: 'Les Enfers', de: 19, a: 20, lvl: 18 }];
const STEP = 150, sd = n => 150 + (n - 1) * STEP, NB = 20, FIN = sd(NB) + 120;
const zDebut = i => i === 0 ? -1e9 : sd(ZONES[i].de) - STEP / 2;
const zoneIdx = d => { let k = 0; for (let i = 1; i < ZONES.length; i++) if (d >= zDebut(i)) k = i; return k; };
const TUN = [zDebut(2) + 40, zDebut(3) - 30];

/* palettes : ciel (haut, milieu, horizon), lointains (2 plans), sol (2 bandes + détail), route (2 + bord), brume */
const P = {
 village: { ciel: ['#5fb0e8', '#9ed2f2', '#e6f2ee'], loin: ['#8fb87a', '#6f9e5c'], sol: ['#7cb456', '#73ab4f', '#8fc764'], route: ['#e0c48c', '#d8ba80', '#b8955e'], bord: '#f2dca8', brume: '#dcecea', soleil: 1 },
 arcadie: { ciel: ['#4f9fd6', '#8cc6e4', '#d4ecea'], loin: ['#3f7a4c', '#2f6440'], sol: ['#4f9446', '#498c41', '#5ea652'], route: ['#b89464', '#b08c5c', '#8a6a42'], bord: '#7aa050', brume: '#c6e0d8', soleil: 1 },
 parnasse: { ciel: ['#6a7c9c', '#9aa8c0', '#d0d8e2'], loin: ['#8a8fa4', '#6a6f86'], sol: ['#7d8a6c', '#768465', '#8d9a7a'], route: ['#a69c8c', '#9e9484', '#7a7062'], bord: '#c8beac', brume: '#aab2c4', tunnel: ['#3e3850', '#463f5a', '#2e2a3c'] },
 volcan: { ciel: ['#2a1416', '#6a2a22', '#e0703a'], loin: ['#3a1c1c', '#24120f'], sol: ['#4a2a26', '#42241f', '#5a342c'], route: ['#5e4e48', '#574742', '#3a2c28'], bord: '#ff7a2a', brume: '#8a3e2a', braise: 1 },
 crete: { ciel: ['#4aa8e4', '#8ccef2', '#e8f6fa'], loin: ['#3e96cc', '#2c7eb4'], sol: ['#3a94cc', '#358cc4', '#58b0e0'], route: ['#a8784a', '#9a6c40', '#6b4426'], bord: '#c49a68', brume: '#e0f2fa', eau: 1, soleil: 1 },
 olympe: { ciel: ['#8cc8f4', '#c8e6fa', '#fffaf0'], loin: ['#dfe8f4', '#c4d2e6'], sol: ['#f4f6fa', '#eaf0f8', '#ffffff'], route: ['#fffdf6', '#f4efe2', '#d8cfb8'], bord: '#e8b838', brume: '#fffaf0', nuages: 1, soleil: 1 },
 enfers: { ciel: ['#07040e', '#1c0c26', '#4a1636'], loin: ['#1a0e26', '#2c1840'], sol: ['#2a1a3c', '#251634', '#352248'], route: ['#463a54', '#40344d', '#2a2236'], bord: '#7a2cff', brume: '#2a1032', etoiles: 1 }};
for (const p of Object.values(P)) for (const k in p) if (Array.isArray(p[k])) p[k] = p[k].map(hex); else if (typeof p[k] === 'string') p[k] = hex(p[k]);
const pal = i => P[ZONES[i].id];

/* ---------- décor ---------- */
// [sprite, poids, latéral min, latéral max] ; latéral = distance au centre de la route (unités du monde)
const DECOR = {
 village: [['olivier0', 3, 40, 150], ['olivier1', 2, 40, 150], ['cypres0', 2, 36, 120], ['maison0', 1.2, 44, 110], ['maison1', 1.2, 44, 110], ['foin', 1, 40, 120], ['cloture', 1.2, 33, 60], ['buisson0', 2, 32, 140], ['puits', .4, 40, 80], ['amphores', .6, 34, 60], ['etal', .3, 38, 60], ['rocher', .7, 34, 140]],
 arcadie: [['chene0', 4, 34, 170], ['chene1', 3, 34, 170], ['chene2', 2, 40, 170], ['pin0', 2, 40, 170], ['cypres1', 2, 36, 150], ['buisson1', 3, 30, 120], ['souche', .8, 32, 80], ['champignons', 1, 30, 60], ['rocher_mousse', 1, 32, 120], ['sanctuaire', .15, 46, 70]],
 parnasse: [['sapin0', 3, 40, 160], ['sapin1', 2, 44, 160], ['rocher_gris', 2, 34, 150], ['rocher2', 1, 36, 150], ['cristal', .8, 34, 90]],
 volcan: [['roche_lave', 3, 32, 150], ['roche_lave2', 2, 38, 150], ['obsidienne', 2, 34, 140], ['cheminee', 1.2, 34, 120], ['rocher_gris', .6, 34, 140]],
 crete: [['rocher_mer', 2, 40, 170], ['colonne_brisee', 1, 40, 150], ['barque', .35, 60, 170], ['palmier0', .6, 60, 160]],
 olympe: [['nuage_sol', 3, 34, 170], ['nuage_sol2', 3, 32, 170], ['colonne', 2, 34, 110], ['statue', .7, 36, 90]],
 enfers: [['stalagmite_v', 3, 34, 160], ['stalagmite_v2', 2, 40, 160], ['brasero', 1.2, 32, 50], ['cranes', 1, 31, 80], ['feu_follet', .8, 36, 140]]};
const FIN_DETAIL = { village: ['touffe', 'fleurs'], arcadie: ['touffe', 'champignons', 'fleurs'], parnasse: ['touffe'], volcan: [], crete: [], olympe: [], enfers: [] };

function RouteAventure(hote, opts) {
 opts = Object.assign({ actuelle: 1, faites: 0, verrou: 99, monstres: [], noms: {}, stats: () => null, surEtape: () => {} }, opts || {});
 const cv = document.createElement('canvas'), g = cv.getContext('2d', { alpha: false });
 cv.style.cssText = 'display:block;image-rendering:pixelated;image-rendering:crisp-edges;touch-action:none';
 hote.append(cv);
 let W = 0, H = 0, HZ = 0, F = 0, CAMH = 40, img = null, buf = null;
 const FAR = 1400, RW = 24;
 const roadX = d => 60 * Math.sin(d / 520) + 28 * Math.sin(d / 210 + 1);

 /* ressources */
 const ART = { img: new Image(), meta: null }, HERO = new Image(), SH = { meta: null, img: {} };
 ART.img.src = opts.base + 'assets/route/route.png'; HERO.src = opts.base + 'assets/route/heros_dos.png';
 fetch(opts.base + 'assets/route/route.json').then(r => r.json()).then(j => { ART.meta = j; construireDecor(); });
 fetch(opts.base + 'assets/sprites/ennemis/sheets.json').then(r => r.json()).then(j => {
  SH.meta = j.planches; SH.meta.harpie = { cadre: [336, 336], images: [4] };
 });
 const cleM = n => opts.cle ? opts.cle(n) : (opts.monstres[n] === 'harpie' ? 'harpie' : opts.monstres[n] + '_normal');
 const imgM = k => { if (!SH.img[k]) { const i = new Image(); i.src = opts.base + (k === 'harpie' ? 'assets/sprites/harpy_fly.png' : `assets/sprites/ennemis/${k}.png`); SH.img[k] = i; } return SH.img[k]; };
 const nomM = n => opts.nomE ? opts.nomE(n) : (opts.noms[opts.monstres[n]] || '');

 /* décor déterministe */
 let OBJ = [];
 function construireDecor() {
  OBJ = []; let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let d = 30; d < FIN + FAR; d += 7) {
   const zi = zoneIdx(d), z = ZONES[zi].id, L = DECOR[z], tot = L.reduce((s, x) => s + x[1], 0);
   const dens = z === 'parnasse' && d > TUN[0] && d < TUN[1] ? 0 : z === 'crete' ? .35 : z === 'arcadie' ? .95 : .6;
   for (const cote of [-1, 1]) {
    if (rnd() < dens) { let r = rnd() * tot, k = L[0]; for (const x of L) { r -= x[1]; if (r <= 0) { k = x; break; } }
     if (ART.meta[k[0]]) OBJ.push({ d: d + rnd() * 6, lat: cote * (k[2] + rnd() * (k[3] - k[2])), k: k[0], ph: rnd() * 10 }); }
    const fins = dens ? FIN_DETAIL[z] : []; if (fins.length && rnd() < .55) OBJ.push({ d: d + rnd() * 6, lat: cote * (RW + 4 + rnd() * 10), k: fins[Math.floor(rnd() * fins.length)], ph: 0 });
   }
  }
  // décor du tunnel : torches et cristaux sur les parois
  for (let d = TUN[0] + 20; d < TUN[1]; d += 26) for (const c of [-1, 1]) OBJ.push({ d: d + (c > 0 ? 13 : 0), lat: c * (RW + 9), k: (Math.floor(d / 26) + (c > 0)) % 3 ? 'torche' : (c > 0 ? 'cristal2' : 'cristal'), ph: d * .37 + c, mur: 1 });
  // scènes : moulin et moutons au village, Charon sur le Styx
  OBJ.push({ d: sd(2) + 40, lat: -95, k: 'moulin', ph: 0 });
  for (let i = 0; i < 5; i++) OBJ.push({ d: sd(1) + 60 + i * 9, lat: 70 + (i % 2) * 14 + i * 4, k: 'mouton', ph: i * 1.7 });
  OBJ.push({ d: STYX + 4, lat: -70, k: 'charon', ph: 0, flotte: 1 });
  OBJ.sort((a, b) => a.d - b.d);
 }
 const STYX = sd(19) + 60;

 /* lointains : silhouettes précalculées par région */
 const SIL = {};
 for (const z of ZONES) {
  const a = new Float32Array(1024), b = new Float32Array(1024), id = z.id;
  for (let x = 0; x < 1024; x++) {
   const u = x / 1024 * Math.PI * 2, n = (f, p) => Math.sin(u * f + p);
   if (id === 'village') { a[x] = 16 + 8 * n(3, 1) + 4 * n(7, 2) + 2 * n(17, 0); b[x] = 7 + 4 * n(5, 3) + 2 * n(11, 1); }
   else if (id === 'arcadie') { a[x] = 22 + 6 * n(4, 0) + 3 * Math.abs(n(37, 1)) * 2 + 2 * n(61, 2); b[x] = 12 + 3 * n(6, 1) + 3 * Math.abs(n(53, 3)); }
   else if (id === 'parnasse') { a[x] = 34 + 22 * Math.abs(n(3, .4)) + 9 * Math.abs(n(9, 1)); b[x] = 14 + 9 * Math.abs(n(5, 2)) + 4 * n(13, 0); }
   else if (id === 'volcan') { const k = (x % 512) / 512 - .5; a[x] = Math.max(10, 62 - Math.abs(k) * 210) + 3 * n(23, 1); if (Math.abs(k) < .03) a[x] -= 3; b[x] = 10 + 5 * Math.abs(n(7, 2)) + 3 * n(19, 1); }
   else if (id === 'crete') { a[x] = 4 + Math.max(0, 9 * n(2, 2)) + Math.max(0, 5 * n(5, 1)); b[x] = 1.5 + .5 * n(40, 0); }
   else if (id === 'olympe') { a[x] = 44 + 26 * Math.abs(n(2, 1)) + 10 * Math.abs(n(7, 0)); b[x] = 14 + 8 * Math.abs(n(4, 2)) + 5 * n(11, 1); }
   else { a[x] = 22 + 20 * Math.abs(n(8, 0)) * Math.abs(n(3, 1)) + 6 * Math.abs(n(21, 2)); b[x] = 8 + 7 * Math.abs(n(13, 1)); }
  }
  SIL[id] = [a, b];
 }

 /* particules d'ambiance (écran) */
 const PART = Array.from({ length: 46 }, () => ({ x: Math.random(), y: Math.random(), v: .3 + Math.random() * .7, p: Math.random() * 7 }));

 let cam = Math.max(0, sd(opts.actuelle) - 62), vel = 0, cible = null, temps = 0, marche = 0, sel = opts.actuelle, drag = null, derniere = performance.now(), zoneAff = -1, ecran = [];
 const surZone = opts.surZone || (() => {});

 function taille() {
  const r = hote.getBoundingClientRect(); W = Math.max(120, Math.round(r.width / 2)); H = Math.max(160, Math.round(r.height / 2));
  cv.width = W; cv.height = H; cv.style.width = W * 2 + 'px'; cv.style.height = H * 2 + 'px';
  HZ = Math.round(H * .34); F = W * .62; CAMH = 40; img = g.createImageData(W, H); buf = new Uint32Array(img.data.buffer);
 }
 new ResizeObserver(taille).observe(hote); taille();

 /* ---------- rendu ---------- */
 function dessiner() {
  const t = temps, zc = zoneIdx(cam + 90), rx0 = roadX(cam + 20), P0 = pal(zc);
  // fondu de région pour le ciel (selon la caméra)
  let zs = zoneIdx(cam + 200), ts = 0; if (zs !== zc) { ts = cl((cam + 200 - zDebut(zs)) / 200, 0, 1); }
  const Pa = pal(zc), Pb = pal(zs);
  // ciel tramé
  for (let y = 0; y <= HZ; y++) {
   const v = y / HZ, ca = v < .55 ? mix(Pa.ciel[0], Pa.ciel[1], v / .55) : mix(Pa.ciel[1], Pa.ciel[2], (v - .55) / .45),
    cb = v < .55 ? mix(Pb.ciel[0], Pb.ciel[1], v / .55) : mix(Pb.ciel[1], Pb.ciel[2], (v - .55) / .45), c = mix(ca, cb, ts);
   const v4 = [0, 1, 2, 3].map(k => { const q = BAYER[(y & 3) * 4 + k] * 6; return pack([cl(c[0] + q, 0, 255), cl(c[1] + q, 0, 255), cl(c[2] + q, 0, 255)]); });
   for (let x = 0, r = y * W; x < W; x++) buf[r + x] = v4[x & 3];
  }
  // étoiles (Enfers) et soleil
  const Pc = ts > .5 ? Pb : Pa;
  if (Pc.etoiles) for (let k = 0; k < 70; k++) { const x = Math.floor(hash(k, 1) * W), y = Math.floor(hash(k, 2) * HZ * .8), tw = .5 + .5 * Math.sin(t * 3 + k); if (tw > .3) buf[y * W + x] = pack(mix([120, 90, 160], [255, 240, 255], tw)); }
  if (Pc.soleil) { const sx = Math.round(W * .78 - (roadX(cam + 400) - rx0) * .2), sy = Math.round(HZ * .3), r = Math.round(H * .045);
   for (let y = -r - 3; y <= r + 3; y++) for (let x = -r - 3; x <= r + 3; x++) { const dd = Math.hypot(x, y), i = (sy + y) * W + sx + x; if (sx + x < 0 || sx + x >= W || sy + y < 0) continue;
    if (dd <= r) buf[i] = pack(dd < r * .6 ? [255, 250, 220] : [255, 236, 170]); else if (dd <= r + 3 && BAYER[((sy + y) & 3) * 4 + ((sx + x) & 3)] > (dd - r) / 3 - .6) buf[i] = pack([255, 244, 200]); } }
  // nuages du ciel (dérive lente)
  const nuageCiel = (sx, sy, w, c) => { for (let k = 0; k < 3; k++) { const cx = sx + k * w * .35, cy = sy - (k === 1 ? w * .12 : 0), rx = w * (k === 1 ? .32 : .24), ry = rx * .45;
   for (let y = Math.floor(cy - ry); y <= cy + ry; y++) for (let x = Math.floor(cx - rx); x <= cx + rx; x++) { if (x < 0 || x >= W || y < 0 || y > HZ) continue; if (((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1) buf[y * W + x] = pack(y > cy + ry * .4 ? c[1] : c[0]); } } };
  if (!Pc.etoiles && zc !== 2) { const nc = zc === 3 ? [[120, 70, 60], [90, 50, 45]] : [[255, 255, 255], [222, 234, 246]];
   for (let k = 0; k < 4; k++) { const w = W * (.18 + .08 * (k % 2)), x = ((hash(k, 9) * W * 1.6 + t * (3 + k) - (roadX(cam + 400) - rx0) * .3) % (W * 1.6) + W * 1.6) % (W * 1.6) - W * .3; nuageCiel(x, HZ * (.18 + .14 * k), w, nc); } }
  // lointains (deux plans, parallaxe sur la courbe)
  const off = roadX(cam + 500) - rx0;
  const lointain = (Pz, id, alpha) => { const [A, B] = SIL[id]; for (let pl = 0; pl < 2; pl++) { const arr = pl ? B : A, col = Pz.loin[pl], colP = pack(col), o = off * (pl ? 1.6 : .8) + 500;
   for (let x = 0; x < W; x++) { const h = arr[((Math.floor((x + o) * 1024 / (W * 2.2)) % 1024) + 1024) % 1024] * H / 300; const y0 = Math.max(0, Math.round(HZ - h));
    for (let y = y0; y <= HZ; y++) { const i = y * W + x; let c = col; if (alpha === 1 && y > y0 + 4) { buf[i] = colP; continue; }
     if (id === 'olympe' && pl === 0 && y < y0 + h * .3 * H / 300) c = [250, 252, 255]; if (id === 'parnasse' && pl === 0 && y < y0 + 4) c = [240, 244, 250];
     if (id === 'volcan' && pl === 0 && y < y0 + 3 && h > 50 * H / 300) c = mix([255, 120, 40], [255, 210, 80], .5 + .5 * Math.sin(t * 4));
     if (alpha < 1) { const v = buf[i]; c = mix([v & 255, (v >> 8) & 255, (v >> 16) & 255], c, alpha); } buf[i] = pack(c); } } } };
  lointain(Pa, ZONES[zc].id, 1); if (ts > 0) lointain(Pb, ZONES[zs].id, ts);
  // sol, ligne par ligne ; au loin il se fond dans la couleur des collines
  const FOGH = mix(mix(Pa.loin[1], Pa.brume, .45), mix(Pb.loin[1], Pb.brume, .45), ts);
  for (let y = HZ + 1; y < H; y++) {
   const dz = Math.min(FAR, CAMH * F / (y - HZ)), d = cam + dz, s = F / dz, cx = W / 2 + (roadX(d) - rx0) * s, zi = zoneIdx(d), z = ZONES[zi].id;
   // fondu entre régions sur 50 unités
   let Pz = pal(zi), tb = 0; const zn = zi + 1 < ZONES.length ? zDebut(zi + 1) : 1e9; if (zn - d < 50) { tb = 1 - (zn - d) / 50; }
   const Pn = tb > 0 ? pal(zi + 1) : Pz, M = (k, j) => tb > 0 ? mix(Pz[k][j], Pn[k][j], tb) : Pz[k][j];
   const fr0 = cl((dz - 120) / (FAR - 120), 0, 1), fo = Math.min(1, Math.pow(fr0, 1.1) * .8 + Math.pow(fr0, 8) * .3), fog = mix(tb > 0 ? mix(Pz.brume, Pn.brume, tb) : Pz.brume, FOGH, Math.pow(fr0, 3)), bande = Math.floor(d / 14) & 1;
   const sol = [M('sol', 0), M('sol', 1), M('sol', 2)].map(c => pack(mix(c, fog, fo))), rt = [M('route', 0), M('route', 1), M('route', 2)].map(c => pack(mix(c, fog, fo)));
   const bord = pack(mix(tb > 0 ? mix(Pz.bord, Pn.bord, tb) : Pz.bord, fog, fo)), hw = RW * s, bw = hw + 2.6 * s, row = y * W, det = s > .55;
   const tunnel = d > TUN[0] && d < TUN[1];
   const lavR = z === 'volcan' ? pack(mix(mix([255, 110, 30], [255, 220, 90], .5 + .5 * Math.sin(t * 3 + d * .1)), fog, fo)) : 0, lavT = z === 'volcan' ? pack(mix(mix([200, 50, 15], [255, 150, 40], .5 + .5 * Math.sin(t * 2.5 + d * .05)), fog, fo)) : 0;
   const ecume = pack(mix([235, 250, 255], fog, fo)), fleur = pack(mix([240, 200, 90], fog, fo));
   for (let x = 0; x < W; x++) {
    const wx = (x - cx) / s, a = wx < 0 ? -wx : wx; let c;
    if (a < RW) { // route
     if (z === 'crete' && !tunnel) { const pl = Math.floor(d / 5); c = (d % 5) < .7 ? rt[2] : rt[pl & 1]; if (a > RW - 2) c = rt[2]; }
     else if (z === 'olympe') { c = rt[(Math.floor(d / 10) + Math.floor((wx + 30) / 10)) & 1]; if (a < .9 && bande) c = bord; }
     else if (z === 'parnasse' || z === 'enfers') { const gx = Math.floor((wx + 30) / 8), gy = Math.floor(d / 8); c = ((d % 8) < .8 || ((wx + 30) % 8) < .8) ? rt[2] : rt[(gx + gy) & 1]; }
     else if (z === 'volcan') { c = rt[bande]; const cr = fs(wx * .5 + d * .23) * fs(d * .07 + wx * .1); if (det && cr > .93) c = lavR; }
     else { c = rt[bande]; if (det && hash(Math.floor(wx * 1.4), Math.floor(d * 1.4)) > .9) c = rt[2]; }
    } else if (a < RW + 2.6) c = tunnel ? rt[2] : bord;
    else { // terrain
     if (tunnel) c = rt[2];
     else if (z === 'crete') { const w = fs(wx * .18 + d * .11 + t * 1.6) + fs(wx * .07 - d * .05 - t * 1.1); c = w > 1.55 && det ? ecume : sol[w > .6 ? 2 : bande]; if (a < RW + 6 && det) c = ecume; }
     else if (z === 'olympe') { const w = fs(wx * .06 + d * .05 + t * .4) + fs(wx * .13 - d * .04); c = sol[w > .9 ? 2 : w > -.4 ? 1 : 0]; }
     else if (z === 'volcan') { c = sol[bande]; const cr = fs(wx * .21 + d * .13) * fs(d * .045 - wx * .05); if (det && cr > .9) c = lavT; }
     else if (z === 'enfers') { c = sol[bande]; if (Math.abs(d - STYX) < 10) { c = pack(mix(mix([30, 170, 120], [70, 255, 180], .5 + .5 * fs(t * 2 + wx * .2 + d)), fog, fo * .6)); } }
     else { c = sol[bande]; if (det) { const h = hash(Math.floor(wx), Math.floor(d)); if (h > .88) c = sol[2]; else if (h < .02 && z === 'village') c = fleur; } }
    }
    buf[row + x] = c;
   }
  }
  // Styx au-dessus de la route (pont)
  g.putImageData(img, 0, 0);
  g.imageSmoothingEnabled = false;
  tunnelDessin(rx0);
  // objets triés du plus loin au plus près
  const L = []; for (const o of OBJ) if (o.d > cam + 2 && o.d < cam + FAR) L.push(o);
  for (let n = 1; n <= NB; n++) { const d = sd(n); if (d > cam + 2 && d < cam + FAR) L.push({ d, n }); }
  L.sort((a, b) => b.d - a.d); ecran = [];
  for (const o of L) {
   const dz = o.d - cam, s = F / dz, cx = W / 2 + (roadX(o.d) - rx0) * s, yg = HZ + CAMH * F / dz, fo = Math.pow(cl((dz - 120) / (FAR - 120), 0, 1), 1.1) * .88;
   g.globalAlpha = 1;
   if (o.n) { etape(o, s, cx, yg, fo); continue; }
   const m = ART.meta && ART.meta[o.k]; if (!m || !ART.img.complete) continue;
   const fr = m.f[m.f.length > 1 ? Math.floor(t * (o.k === 'moulin' ? 6 : o.k === 'mouton' ? 1.2 : 5) + o.ph) % m.f.length : 0];
   let h = m.h * s, w = h * fr[2] / fr[3], x = cx + o.lat * s - w / 2, y = yg - h;
   if (o.k === 'feu_follet') y -= (6 + 3 * Math.sin(t * 2 + o.ph)) * s;
   if (o.flotte) y += Math.sin(t * 1.5) * s;
   if (o.mur) y -= 10 * s;
   if (x > W || x + w < 0 || h < .6) continue;
   if (s < 1.6 && !o.mur) { g.fillStyle = `rgba(0,0,0,${.18 * (1 - fo)})`; g.fillRect(Math.round(x + w * .15), Math.round(yg - Math.max(1, s * .8)), Math.round(w * .8), Math.max(1, Math.round(s * 1.2))); }
   g.imageSmoothingEnabled = h < fr[3] * .7; g.globalAlpha = 1 - fo * .8;
   g.drawImage(ART.img, fr[0], fr[1], fr[2], fr[3], Math.round(x), Math.round(y), Math.max(1, Math.round(w)), Math.max(1, Math.round(h)));
   g.globalAlpha = 1;
   // lueurs
   if ((o.k === 'torche' || o.k === 'brasero' || o.k === 'cheminee' || o.k === 'feu_follet') && s > .25) {
    const gl = o.k === 'feu_follet' ? '61,255,176' : '255,170,60', r = (o.k === 'cheminee' ? 10 : 7) * s * (1 + .12 * Math.sin(t * 9 + o.ph));
    const gr = g.createRadialGradient(x + w / 2, y + h * .2, 0, x + w / 2, y + h * .2, r); gr.addColorStop(0, `rgba(${gl},.35)`); gr.addColorStop(1, `rgba(${gl},0)`);
    g.globalCompositeOperation = 'lighter'; g.fillStyle = gr; g.fillRect(x + w / 2 - r, y + h * .2 - r, r * 2, r * 2); g.globalCompositeOperation = 'source-over'; }
   if (o.k === 'cheminee' && s > .3) for (let k = 0; k < 4; k++) { const ph = (t * .5 + k / 4 + o.ph) % 1, px = x + w / 2 + Math.sin(ph * 6 + o.ph) * 3 * s, py = y - ph * 26 * s, r = (1.5 + ph * 4) * s;
    g.fillStyle = `rgba(110,95,95,${.55 * (1 - ph)})`; g.beginPath(); g.arc(px, py, r, 0, 7); g.fill(); }
  }
  g.globalAlpha = 1; g.imageSmoothingEnabled = false;
  ambiance(zc);
  heros();
 }

 function tunnelDessin(rx0) {
  if (!(cam < TUN[1] && TUN[0] < cam + FAR)) return;
  const Pz = P.parnasse, arche = d => { const dz = d - cam, s = F / dz, cx = W / 2 + (roadX(d) - rx0) * s, yg = HZ + CAMH * F / dz, ww = (RW + 12) * s, yc = yg - 58 * s; return { s, cx, yg, ww, yc }; };
  const trou = A => { g.moveTo(A.cx - A.ww, A.yg); g.lineTo(A.cx - A.ww, A.yc + A.ww * .55); g.quadraticCurveTo(A.cx - A.ww, A.yc, A.cx, A.yc); g.quadraticCurveTo(A.cx + A.ww, A.yc, A.cx + A.ww, A.yc + A.ww * .55); g.lineTo(A.cx + A.ww, A.yg); g.closePath(); };
  const dedans = cam >= TUN[0] - 4, E = dedans ? null : arche(TUN[0]);
  const mont = A => { g.moveTo(A.cx - 280 * A.s, A.yg); g.lineTo(A.cx - 170 * A.s, A.yg - 80 * A.s); g.lineTo(A.cx - 80 * A.s, A.yg - 130 * A.s); g.lineTo(A.cx + 10 * A.s, A.yg - 168 * A.s); g.lineTo(A.cx + 70 * A.s, A.yg - 140 * A.s); g.lineTo(A.cx + 140 * A.s, A.yg - 96 * A.s); g.lineTo(A.cx + 280 * A.s, A.yg); g.closePath(); };
  const rgb = c => `rgb(${c.map(Math.round).join(',')})`;
  g.save(); if (E) { g.beginPath(); mont(E); g.clip(); }
  const sl = []; for (let d = Math.max(TUN[0] + 6, cam + 4); d <= Math.min(TUN[1], cam + FAR); d += 6) sl.push(d);
  for (let k = sl.length - 1; k >= 0; k--) { const A = arche(sl[k]), fo = Math.pow(cl((sl[k] - cam - 60) / 500, 0, 1), 1) * .9;
   g.fillStyle = rgb(mix(Pz.tunnel[Math.floor(sl[k] / 12) & 1], Pz.tunnel[2], fo)); g.beginPath(); g.rect(0, 0, W, A.yg); trou(A); g.fill('evenodd');
   if ((Math.floor(sl[k] / 6) % 4) === 0) { g.strokeStyle = rgb(mix([90, 80, 110], Pz.tunnel[2], fo)); g.lineWidth = Math.max(1, A.s * .8); g.beginPath(); trou(A); g.stroke(); } }
  g.restore();
  if (E) { g.beginPath(); mont(E); trou(E); g.fillStyle = '#6f6c84'; g.fill('evenodd');
   g.save(); g.beginPath(); mont(E); g.clip();
   g.fillStyle = '#8e8ca4'; g.beginPath(); g.moveTo(E.cx + 10 * E.s, E.yg - 168 * E.s); g.lineTo(E.cx - 80 * E.s, E.yg - 130 * E.s); g.lineTo(E.cx - 170 * E.s, E.yg - 80 * E.s); g.lineTo(E.cx - 60 * E.s, E.yg - 90 * E.s); g.closePath(); g.fill();
   g.fillStyle = '#5a5870'; g.beginPath(); g.moveTo(E.cx + 10 * E.s, E.yg - 168 * E.s); g.lineTo(E.cx + 70 * E.s, E.yg - 140 * E.s); g.lineTo(E.cx + 140 * E.s, E.yg - 96 * E.s); g.lineTo(E.cx + 280 * E.s, E.yg); g.lineTo(E.cx + 60 * E.s, E.yg); g.closePath(); g.fill();
   g.fillStyle = '#ffffff'; g.beginPath(); g.moveTo(E.cx + 10 * E.s, E.yg - 168 * E.s); g.lineTo(E.cx - 14 * E.s, E.yg - 146 * E.s); g.lineTo(E.cx + 5 * E.s, E.yg - 150 * E.s); g.lineTo(E.cx + 30 * E.s, E.yg - 142 * E.s); g.lineTo(E.cx + 48 * E.s, E.yg - 152 * E.s); g.closePath(); g.fill();
   g.restore(); g.strokeStyle = '#2a2430'; g.lineWidth = Math.max(1, 2.5 * E.s); g.beginPath(); trou(E); g.stroke();
   g.strokeStyle = '#8e8ca4'; g.lineWidth = Math.max(1, 1.2 * E.s); g.beginPath(); const A = E; g.moveTo(A.cx - A.ww - 3 * A.s, A.yg); g.lineTo(A.cx - A.ww - 3 * A.s, A.yc + A.ww * .55); g.quadraticCurveTo(A.cx - A.ww - 3 * A.s, A.yc - 3 * A.s, A.cx, A.yc - 3 * A.s); g.quadraticCurveTo(A.cx + A.ww + 3 * A.s, A.yc - 3 * A.s, A.cx + A.ww + 3 * A.s, A.yc + A.ww * .55); g.stroke(); }
 }

 function etape(o, s, cx, yg, fo) {
  const n = o.n, fait = n <= opts.faites, verrou = n > opts.verrou, boss = n % 5 === 0;
  if (fait) { const h = 24 * s; g.globalAlpha = 1 - fo * .8; g.fillStyle = '#5a3a22'; g.fillRect(Math.round(cx), Math.round(yg - h), Math.max(1, Math.round(s)), Math.round(h));
   g.fillStyle = '#3fae4a'; g.beginPath(); g.moveTo(cx + s, yg - h); g.lineTo(cx + 11 * s, yg - h + 3.5 * s); g.lineTo(cx + s, yg - h + 7 * s); g.fill();
   g.fillStyle = '#e8b838'; g.beginPath(); g.arc(cx + 4.5 * s, yg - h + 3.5 * s, 1.5 * s, 0, 7); g.fill(); g.globalAlpha = 1; ecran.push({ n, x: cx, y: yg - h / 2, r: 8 * s }); return; }
  const ck = cleM(n), mo = ck === 'harpie' ? 'harpie' : ck, sh = SH.meta && SH.meta[ck], im = sh && imgM(ck);
  g.globalAlpha = (1 - fo * .8) * (verrou ? .45 : 1);
  g.fillStyle = 'rgba(0,0,0,.25)'; g.beginPath(); g.ellipse(cx, yg, 15 * s * (boss ? 1.4 : 1), 4 * s, 0, 0, 7); g.fill();
  if (n === sel && s > .2) { g.strokeStyle = n === opts.actuelle ? '#ffcf3a' : '#ffffff'; g.lineWidth = Math.max(1, s * .9); g.beginPath(); g.ellipse(cx, yg, 18 * s * (boss ? 1.4 : 1), 5.5 * s, 0, 0, 7); g.stroke(); }
  let top = yg - 30 * s, rr = 12 * s;
  if (sh && im && im.complete) { const [fw, fh] = sh.cadre, cols = Math.max(...sh.images), k = Math.floor(temps * 5.5 + n) % sh.images[0], pad = mo === 'harpie' ? 0 : 10,
   H2 = (boss ? 44 : 30) * s * fh / (fh - pad), W2 = H2 * fw / fh, sw = im.width / cols, shh = im.height / (mo === 'harpie' ? 1 : 3), yy = yg - H2 + (mo === 'harpie' ? -8 * s + Math.sin(temps * 3) * 2 * s : 2 * s);
   g.imageSmoothingEnabled = H2 < shh * .7; g.drawImage(im, k * sw, 0, sw, shh, Math.round(cx - W2 / 2), Math.round(yy), Math.max(1, Math.round(W2)), Math.max(1, Math.round(H2))); g.imageSmoothingEnabled = false;
   top = yy + H2 * .2; rr = W2 / 3; }
  if (verrou && s > .25) { g.globalAlpha = 1 - fo; g.fillStyle = '#e8b838'; g.fillRect(Math.round(cx + 9 * s), Math.round(yg - 26 * s), Math.round(5 * s), Math.round(4 * s)); g.strokeStyle = '#e8b838'; g.lineWidth = Math.max(.6, s * .7); g.beginPath(); g.arc(cx + 11.5 * s, yg - 26 * s, 1.8 * s, Math.PI, 0); g.stroke(); }
  g.globalAlpha = 1; ecran.push({ n, x: cx, y: (top + yg) / 2, r: Math.max(8, rr), top, s });
 }

 function ambiance(zi) {
  const id = ZONES[zi].id, t = temps;
  for (const p of PART) {
   let x, y, c, a = 1;
   if (id === 'volcan') { y = ((p.y - t * .05 * p.v) % 1 + 1) % 1; x = p.x + Math.sin(t * p.v + p.p) * .02; c = p.v > .7 ? '255,210,90' : '255,120,40'; a = .9 * Math.min(1, y * 3); }
   else if (id === 'arcadie') { if (p.v < .5) continue; x = p.x + Math.sin(t * .4 + p.p) * .03; y = .45 + p.y * .45 + Math.sin(t * .7 + p.p) * .02; c = '230,255,140'; a = .5 + .5 * Math.sin(t * 3 + p.p * 5); }
   else if (id === 'enfers') { if (p.v < .45) continue; x = p.x + Math.sin(t * .3 + p.p) * .04; y = .3 + p.y * .6 + Math.sin(t * .5 + p.p) * .03; c = p.v > .8 ? '200,150,255' : '61,255,176'; a = .4 + .4 * Math.sin(t * 2 + p.p * 3); }
   else if (id === 'olympe') { if (p.v < .6) continue; x = p.x; y = p.y * .7; c = '255,240,180'; a = Math.max(0, Math.sin(t * 2 + p.p * 4)); }
   else if (id === 'parnasse' && cam > TUN[0] && cam < TUN[1]) { y = ((p.y + t * .25 * p.v) % 1); x = p.x; c = '150,200,255'; a = p.v > .8 ? .7 : 0; }
   else continue;
   if (a <= 0) continue; g.fillStyle = `rgba(${c},${a})`; g.fillRect(Math.floor(x * W), Math.floor(y * H), 1, 1);
   if (id === 'volcan' && p.v > .85) g.fillRect(Math.floor(x * W), Math.floor(y * H) + 1, 1, 1);
  }
  // oiseaux (village, Crète, Olympe)
  if (id === 'village' || id === 'crete' || id === 'olympe') { const m = ART.meta && ART.meta[id === 'olympe' ? 'colombe' : 'mouette']; if (m) for (let k = 0; k < 3; k++) {
   const x = ((t * (6 + k * 2) + k * 70) % (W + 40)) - 20, y = HZ * (.25 + k * .12) + Math.sin(t * 1.5 + k) * 3, fr = m.f[Math.floor(t * 4 + k) % 2];
   g.drawImage(ART.img, fr[0], fr[1], fr[2], fr[3], Math.round(x), Math.round(y), fr[2], fr[3]); } }
 }

 function heros() {
  const src = opts.heros || HERO, rg = opts.heros ? 0 : (opts.rang ?? 0); if (!opts.heros && !HERO.complete) return; const bouge = Math.abs(vel) > .08 || drag?.m || cible != null, f = bouge ? Math.floor(marche / 6) % 4 : 0, bob = bouge ? 0 : Math.round(Math.sin(temps * 2.5) * .5);
  if (bouge && f !== heros.f && f % 2 === 0) opts.surPas?.(); heros.f = f;
  const k = H > 380 ? 2 : 1.5, x = Math.round(W / 2 - 12 * k), y = Math.round(H - 36 * k - (opts.basHeros ?? 34));
  g.fillStyle = 'rgba(0,0,0,.28)'; g.beginPath(); g.ellipse(W / 2, y + 35 * k, 9 * k, 2.5 * k, 0, 0, 7); g.fill();
  g.drawImage(src, f * 24, 36 * rg, 24, 36, x, y + bob, 24 * k, 36 * k);
 }

 /* ---------- boucle ---------- */
 function boucle(now) {
  if (!hote.isConnected || document.hidden) { derniere = now; setTimeout(() => requestAnimationFrame(boucle), 300); return; }
  const dt = Math.min(.05, (now - derniere) / 1000); derniere = now; temps += dt;
  if (!drag) {
   if (cible != null) { const dx = cible - cam; vel = dx * Math.min(1, dt * 7); if (Math.abs(dx) < .3) { cam = cible; cible = null; vel = 0; } }
   else { vel *= Math.pow(.04, dt); if (Math.abs(vel) < .02) vel = 0; }
   const av = cam; cam = cl(cam + (cible != null ? vel : vel * dt * 60), 0, FIN - 200); marche += Math.abs(cam - av);
  }
  dessiner();
  const zi = zoneIdx(cam + 90); if (zi !== zoneAff) { zoneAff = zi; surZone(ZONES[zi]); }
  etiquette();
  if (!document.hidden && hote.isConnected) requestAnimationFrame(boucle); else setTimeout(() => requestAnimationFrame(boucle), 300);
 }
 requestAnimationFrame(boucle);

 /* étiquette HTML au-dessus de l'étape choisie */
 const etq = document.createElement('div'); etq.className = 'route-etq'; hote.append(etq);
 function etiquette() {
  const o = ecran.find(e => e.n === sel);
  if (!o || sel <= opts.faites) { etq.style.opacity = 0; return; }
  const st = opts.stats(sel); etq.style.opacity = cl((o.s - .12) / .12, 0, 1); etq.style.left = o.x * 2 + 'px'; etq.style.top = (o.top ?? o.y - o.r) * 2 - 6 + 'px';
  const html = `<b>Étape ${sel}${sel % 5 === 0 ? ' · Boss' : ''}</b>${nomM(sel)}${st ? `<br>Force <i>${st.force}</i> · niv. conseillé <i>${st.conseil}</i>` : ''}`;
  if (etq._h !== html) { etq.innerHTML = html; etq._h = html; }
 }

 /* ---------- interactions ---------- */
 const vue = sd => Math.max(0, sd - 62);
 const proche = c => { let b = 1, bd = 1e9; for (let n = 1; n <= NB; n++) { const v = Math.abs(vue(sd(n)) - c); if (v < bd) { bd = v; b = n; } } return b; };
 function allerA(n, choisir) { n = cl(n, 1, NB); cible = vue(sd(n)); if (choisir !== false) { sel = n; opts.surEtape(n); } }
 hote.addEventListener('pointerdown', e => { if (e.target.closest('button,.rpanel')) return; drag = { y: e.clientY, x: e.clientX, c: cam, t: performance.now(), m: 0, hist: [] }; cible = null; vel = 0; hote.setPointerCapture(e.pointerId); });
 hote.addEventListener('pointermove', e => { if (!drag) return; const dy = drag.y - e.clientY; if (Math.abs(dy) > 5) drag.m = 1; const nc = cl(drag.c + dy * .9, 0, FIN - 200); marche += Math.abs(nc - cam); cam = nc; drag.hist.push([performance.now(), cam]); if (drag.hist.length > 6) drag.hist.shift(); });
 hote.addEventListener('pointerup', e => {
  if (!drag) return; const d = drag; drag = null;
  if (!d.m) { const r = cv.getBoundingClientRect(), x = (e.clientX - r.left) / 2, y = (e.clientY - r.top) / 2; let best = null;
   for (const o of ecran) if (Math.hypot(x - o.x, y - o.y) < Math.max(10, o.r + 4)) best = o.n;
   if (best) { sel = best; opts.surEtape(best); } return; }
  const h = d.hist, v = h.length > 1 ? (h[h.length - 1][1] - h[0][1]) / Math.max(16, h[h.length - 1][0] - h[0][0]) * 16 : 0;
  allerA(proche(cam + v * 18));
 });
 hote.addEventListener('wheel', e => { e.preventDefault(); cible = null; vel += e.deltaY * .012; clearTimeout(hote._w); hote._w = setTimeout(() => allerA(proche(cam + vel * 10)), 180); }, { passive: false });
 return {
  allerA, suivante: () => allerA(proche(cam) + 1), precedente: () => allerA(proche(cam) - 1),
  maj(o) { Object.assign(opts, o); }, set cam(v) { cam = v; cible = null; vel = 0; }, get cam() { return cam; }, get selection() { return sel; }, zones: ZONES, sd
 };
}
window.RouteAventure = RouteAventure;
})();
