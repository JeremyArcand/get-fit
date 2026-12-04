/* Poupée du héros : superpose les calques d'équipement (assets/heros/*.png) selon ce qui est porté.
   Poupee.charger() puis Poupee.planche(vue, eq) → canvas (toutes les images côte à côte)
   vue : 'dos' (route) · 'face' (onglet Héros) · 'profil' (combat) ; eq : {emplacement: [modèle, rareté]} */
const Poupee = (() => {
 let meta = null, pret = null; const img = {}, cache = new Map();
 function charger(base = '') {
  return pret ??= fetch(base + 'assets/heros/heros.json').then(r => r.json()).then(j => {
   meta = j;
   return Promise.all(['dos', 'face', 'profil'].map(v => new Promise(ok => { const i = new Image(); i.onload = i.onerror = () => ok(); i.src = base + `assets/heros/${v}.png`; img[v] = i })));
  }).then(() => meta).catch(e => { pret = null; meta = null; throw e; });
 }
 function cles(vue, eq) {
  const V = meta[vue], L = [];
  for (const t of V.ordre) {
   const avant = t.endsWith('+'), s = avant ? t.slice(0, -1) : t;
   let k;
   if (s === 'attaque') k = eq.arme ? `atk.${eq.arme[0]}.${eq.arme[1]}` : 'atk.poing';
   else if (s in V.rows) k = s;
   else if (eq[s]) k = `${s}.${eq[s][0]}.${eq[s][1]}` + (avant ? '.av' : '');
   if (k && k in V.rows) L.push(V.rows[k]);
  }
  return L;
 }
 function planche(vue, eq) {
  if (!meta || !img[vue] || !img[vue].naturalWidth) return null;
  const cle = vue + JSON.stringify(eq); if (cache.has(cle)) return cache.get(cle);
  const V = meta[vue], c = document.createElement('canvas'); c.width = V.w * V.n; c.height = V.h;
  const g = c.getContext('2d');
  const rowArme = vue === 'face' && eq.arme && /glaive|epee/.test(eq.arme[0]) ? V.rows[`arme.${eq.arme[0]}.${eq.arme[1]}`] : -1;
  for (const row of cles(vue, eq)) {
   if (row === rowArme) { tenue(g, img[vue], row, V); continue }
   g.drawImage(img[vue], 0, row * V.h, V.w * V.n, V.h, 0, 0, V.w * V.n, V.h);
  }
  if (cache.size > 40) cache.clear();
  cache.set(cle, c); return c;
 }
 // l'épée dessinée le long du bras est retournée : poignée dans la main, lame vers le bas (le bras reste visible)
 function tenue(g, src, row, V) {
  const t = document.createElement('canvas'); t.width = V.w; t.height = V.h; const tg = t.getContext('2d'); tg.drawImage(src, 0, row * V.h, V.w, V.h, 0, 0, V.w, V.h);
  const d = tg.getImageData(0, 0, V.w, V.h).data; let x0 = V.w, x1 = -1, y0 = V.h, y1 = -1;
  for (let y = 0; y < V.h; y++) for (let x = 0; x < V.w; x++) if (d[(y * V.w + x) * 4 + 3]) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) }
  if (x1 < 0) return;
  for (let f = 0; f < V.n; f++) { g.save(); g.translate(0, 38 + (y1 - y0 + 1)); g.scale(1, -1); g.drawImage(src, f * V.w + x0, row * V.h + y0, x1 - x0 + 1, y1 - y0 + 1, f * V.w + x0 - 1, 0, x1 - x0 + 1, y1 - y0 + 1); g.restore() }
 }
 const PEAU = [[246, 196, 146], [222, 158, 108], [184, 118, 76], [136, 80, 52]], CONT = [30, 20, 18];
 const egal = (d, i, c) => d[i] === c[0] && d[i + 1] === c[1] && d[i + 2] === c[2];
 const estPeau = (d, i) => d[i + 3] > 200 && PEAU.some(c => egal(d, i, c));
 // agrandissement ×2 façon pixel art (EPX) : les diagonales sont lissées sans flou
 function epx(c) {
  const W = c.width, H = c.height, s = c.getContext('2d').getImageData(0, 0, W, H).data, o = document.createElement('canvas'); o.width = W * 2; o.height = H * 2;
  const og = o.getContext('2d'), od = og.createImageData(W * 2, H * 2), q = od.data;
  const k = (x, y) => x < 0 || y < 0 || x >= W || y >= H ? -1 : (s[(y * W + x) * 4] << 24 | s[(y * W + x) * 4 + 1] << 16 | s[(y * W + x) * 4 + 2] << 8 | s[(y * W + x) * 4 + 3]) >>> 0;
  const put = (x, y, sx, sy) => { const i = (y * W * 2 + x) * 4, j = (sy * W + sx) * 4; q[i] = s[j]; q[i + 1] = s[j + 1]; q[i + 2] = s[j + 2]; q[i + 3] = s[j + 3] };
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
   const P = k(x, y), A = k(x, y - 1), B = k(x + 1, y), C = k(x - 1, y), D = k(x, y + 1);
   put(2 * x, 2 * y, ...(C === A && C !== D && A !== B ? [x, y - 1] : [x, y]));
   put(2 * x + 1, 2 * y, ...(A === B && A !== C && B !== D ? [x + 1, y] : [x, y]));
   put(2 * x, 2 * y + 1, ...(D === C && D !== B && C !== A ? [x - 1, y] : [x, y]));
   put(2 * x + 1, 2 * y + 1, ...(B === D && B !== A && D !== C ? [x, y + 1] : [x, y]));
  }
  og.putImageData(od, 0, 0); return o;
 }
 // visage redessiné à ×2 : sourcils, yeux (blanc, iris, reflet), nez, bouche. mode : 'cligne' | 'fatigue'
 function visage(d, W, ox, oy, mode) {
  // on ne dessine que sur la peau visible (pas sur un casque qui couvre le visage)
  const nu = (x, y) => { const i = ((y + oy) * W + x + ox) * 4; return x + ox >= 0 && x + ox < W && (estPeau(d, i) || d[i + 3] > 200 && d[i] + d[i + 1] + d[i + 2] < 200 && d[i] > d[i + 2] + 10 && y >= 32 && y <= 36) };
  let peau = 0; for (let y = 36; y < 46; y++) for (let x = 44; x < 58; x++) if (nu(x, y)) peau++;
  if (peau < 60) return;
  const px = (x, y, c) => { if (!nu(x, y)) return; x += ox; y += oy; const i = (y * W + x) * 4; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2] };
  const [HI, BA, SH, DP] = PEAU, SOUR = [66, 40, 26], BL = [250, 246, 236], IR = [52, 34, 24], L1 = [158, 74, 62], L2 = [206, 120, 98];
  for (let y = 32; y < 48; y++) for (let x = 38; x < 64; x++) { const i = ((y + oy) * W + x + ox) * 4; if (x + ox >= 0 && x + ox < W && estPeau(d, i)) px(x, y, x >= 59 ? SH : x <= 41 && y < 40 ? HI : BA) }
  for (const [a, b] of [[43, 48], [54, 59]]) for (let x = a; x < b; x++) { px(x, 31, SOUR); if (x > a && x < b - 1) px(x, 30, SOUR) }
  if (mode === 'cligne') { for (const [a, b] of [[44, 48], [54, 58]]) for (let x = a; x < b; x++) px(x, 35, CONT) }
  else for (const [a, b, ix] of [[44, 48, 44], [54, 58, 54]]) {
   for (let x = a; x < b; x++) { px(x, 33, CONT); px(x, 34, BL); px(x, 35, BL) }
   for (const y of [34, 35]) { px(ix, y, IR); px(ix + 1, y, IR) } px(ix + 1, 34, [255, 255, 255]);
   if (mode === 'fatigue') for (let x = a; x < b; x++) { px(x, 34, SH); px(x, 37, SH) }
  }
  for (let y = 36; y < 41; y++) px(51, y, SH); for (let y = 36; y < 39; y++) px(50, y, HI);
  px(49, 41, SH); px(50, 41, DP); px(51, 41, DP); px(52, 41, SH);
  for (let x = 47; x < 54; x++) px(x, 44, L1); for (let x = 48; x < 53; x++) px(x, 45, L2); px(46, 43, SH); px(54, 43, SH);
 }
 // ombrage : bords éclairés en haut à gauche, assombris en bas à droite ; mine du jour (fatigué : terne ; reposé : chaud)
 function ombre(d, W, H, mine) {
  const s = new Uint8ClampedArray(d), plein = (x, y) => x >= 0 && y >= 0 && x < W && y < H && s[(y * W + x) * 4 + 3] > 200 && s[(y * W + x) * 4] + s[(y * W + x) * 4 + 1] + s[(y * W + x) * 4 + 2] >= 130;
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
   const i = (y * W + x) * 4; if (!plein(x, y)) continue;
   if (!plein(x - 1, y) || !plein(x, y - 1)) for (let c = 0; c < 3; c++) d[i + c] = s[i + c] + (255 - s[i + c]) * .28;
   else if (!plein(x + 1, y) || !plein(x, y + 1)) for (let c = 0; c < 3; c++) d[i + c] = s[i + c] * .78;
   if (mine === 'fatigue') { const l = (d[i] + d[i + 1] + d[i + 2]) / 3; d[i] = d[i] * .8 + l * .2 - 6; d[i + 1] = d[i + 1] * .8 + l * .2 - 6; d[i + 2] = d[i + 2] * .8 + l * .2 }
   else if (mine === 'repose') { d[i] += 10; d[i + 1] += 6 }
  }
 }
 const TETE = { face: [[0, 0]], profil: [[13, 0]] };
 // planche haute définition (×2) : vue 'face' ou 'profil' ; o.cligne, o.mine ('fatigue' | 'repose')
 function hd(c, vue, o = {}) {
  const V = meta[vue], W = c.width * 2, H = c.height * 2, g = epx(c), gg = g.getContext('2d'), id = gg.getImageData(0, 0, W, H), d = id.data;
  if (TETE[vue]) for (let f = 0; f < Math.round(c.width / V.w); f++) {
   // la tête est repérée sur la ligne 24 (×2) de chaque image : son centre place le visage
   let a = -1, b = -1; const fx0 = f * V.w * 2, fx1 = fx0 + V.w * 2;
   for (let x = fx0; x < fx1; x++) if (d[(24 * W + x) * 4 + 3] > 200) { if (a < 0) a = x; b = x }
   if (a < 0 || b - a < 20) continue;
   visage(d, W, Math.round((a + b) / 2 - 49), 0, o.cligne ? 'cligne' : o.mine === 'fatigue' ? 'fatigue' : null);
  }
  ombre(d, W, H, o.mine); gg.putImageData(id, 0, 0); return g;
 }
 const cacheHD = new Map();
 function urlHD(c, vue, o = {}) {
  if (!c) return ''; const k = vue + (o.cligne ? 'c' : '') + (o.mine || ''); let m = cacheHD.get(c); if (!m) { m = {}; if (cacheHD.size > 30) cacheHD.clear(); cacheHD.set(c, m) }
  return m[k] ??= hd(c, vue, o).toDataURL();
 }
 const urls = new Map();
 function url(vue, eq) {
  const c = planche(vue, eq); if (!c) return '';
  if (!urls.has(c)) urls.set(c, c.toDataURL()); return urls.get(c);
 }
 return { charger, planche, url, urlHD, get pret() { return !!meta }, get meta() { return meta } };
})();
