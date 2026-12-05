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
 function planche(vue, eq, sansBras) {
  if (!meta || !img[vue] || !img[vue].naturalWidth) return null;
  const cle = vue + JSON.stringify(eq) + (sansBras ? 'sb' + sansBras : ''); if (cache.has(cle)) return cache.get(cle);
  const V = meta[vue], c = document.createElement('canvas'); c.width = V.w * V.n; c.height = V.h;
  const g = c.getContext('2d');
  const rowArme = vue === 'face' && eq.arme && /glaive|epee/.test(eq.arme[0]) ? V.rows[`arme.${eq.arme[0]}.${eq.arme[1]}`] : -1;
  for (const row of cles(vue, eq)) {
   if (row === rowArme) { tenue(g, img[vue], row, V); continue }
   if ((vue === 'face' || vue === 'profil') && (row === V.rows.brasG || row === V.rows.brasD)) { if (!(sansBras === true || sansBras === 'D' && row === V.rows.brasD || sansBras === 'G' && row === V.rows.brasG)) brasDessine(g, img[vue], row, V); continue }
   if ((vue === 'face' || vue === 'profil') && row === V.rows.corps) {   // l'épaule du torse est retirée : c'est le haut du bras redessiné qui la forme
    g.drawImage(img[vue], 0, row * V.h, V.w * V.n, V.h, 0, 0, V.w * V.n, V.h); const cx = vueCx(V);
    for (let f = 0; f < V.n; f++) { g.clearRect(f * V.w, 21, cx - 7, 11); if (vue === 'face') g.clearRect(f * V.w + cx + 7, 21, V.w - cx - 7, 11) }
    for (let f = 0; f < V.n; f++) silhouette(g, f * V.w, V, cx);
    continue }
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
 // bras redessinés (l'ancien bras était une simple barre) : épaule ronde, biceps, pli du coude, avant-bras, poing
 const FORME = [[0, 4, 6], [1, 2, 6], [2, 1, 6], [3, 1, 5], [4, 1, 5], [5, 1, 5], [6, 1, 5], [7, 1, 4], [8, 1, 4], [9, 0, 4], [10, 0, 3], [11, 0, 3], [12, -1, 3], [13, -1, 2], [14, -1, 2], [15, -2, 2], [16, -2, 2], [17, -2, 2], [18, -1, 1]];
 let brasC = null;
 function brasSprite(miroir) {
  const W = 11, H = FORME.length + 2, c = document.createElement('canvas'); c.width = W; c.height = H; const g = c.getContext('2d'), id = g.createImageData(W, H), d = id.data;
  const set = (x, y, col) => { const i = (y * W + x) * 4; d[i] = col[0]; d[i + 1] = col[1]; d[i + 2] = col[2]; d[i + 3] = 255 };
  const [HI, BA, SH] = PEAU;
  for (const [r, a, b] of FORME) { const y = r + 1, n = b - a;
   for (let x = a + 3; x <= b + 3; x++) { const t = x - (a + 3); let col = t === 0 ? HI : t === n ? SH : BA;
    if ((r === 3 || r === 4 || r === 5) && t === 1) col = HI; if ((r === 8 || r === 17) && t > 0 && t < n) col = SH; if (r >= 15 && t === 0) col = BA; if (r === 0) col = t === n ? SH : BA;
    const xx = miroir ? W - 1 - x : x; if (miroir) col = t === 0 ? BA : t === n && n > 1 ? SH : col === HI ? BA : col; set(xx, y, col) } }
  const s = new Uint8ClampedArray(d);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (!s[(y * W + x) * 4 + 3] && [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => x + a >= 0 && x + a < W && y + b >= 0 && y + b < H && s[((y + b) * W + x + a) * 4 + 3])) set(x, y, CONT);
  g.putImageData(id, 0, 0); return c;
 }
 function brasDessine(g, src, row, V) {
  brasC ??= [brasSprite(false), brasSprite(true)];
  const t = document.createElement('canvas'); t.width = V.w * V.n; t.height = V.h; const tg = t.getContext('2d'); tg.drawImage(src, 0, row * V.h, V.w * V.n, V.h, 0, 0, V.w * V.n, V.h);
  const d = tg.getImageData(0, 0, t.width, t.height).data;
  for (let f = 0; f < V.n; f++) {
   let x0 = 1e9, x1 = -1, y0 = 1e9;
   for (let y = 0; y < V.h; y++) for (let x = f * V.w; x < (f + 1) * V.w; x++) if (d[(y * t.width + x) * 4 + 3]) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y) }
   if (x1 < 0) continue;
   if (x1 - x0 > 7) { g.drawImage(t, f * V.w, 0, V.w, V.h, f * V.w, 0, V.w, V.h); continue }   // ce n'est pas une barre : on garde le dessin d'origine
   const gauche = (x0 + x1) / 2 - f * V.w < vueCx(V), b = gauche ? brasC[0] : brasC[1];
   const bx = gauche ? x0 - 4 : x1 - b.width + 4, by = y0 - 4; g.drawImage(b, bx, by);
   // raccord : le contour entre le haut du bras et le torse disparaît, puis on referme la silhouette
   const W = g.canvas.width, H = g.canvas.height, id = g.getImageData(0, 0, W, H), q = id.data, dark = i => q[i] === CONT[0] && q[i + 1] === CONT[1] && q[i + 2] === CONT[2], plein = i => q[i + 3] > 200 && !dark(i);
   const jx = gauche ? bx + b.width - 4 : bx + 3;
   for (let y = by; y < by + 8; y++) for (let x = jx - 2; x <= jx + 2; x++) { const i = (y * W + x) * 4; if (dark(i) && plein(i - 4) && plein(i + 4)) for (let c = 0; c < 4; c++) q[i + c] = q[i - 4 + c] }
   const s0 = new Uint8ClampedArray(q);
   for (let y = 18; y < by + 12; y++) for (let x = f * V.w; x < (f + 1) * V.w; x++) { const i = (y * W + x) * 4; if (s0[i + 3]) continue;
    if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, c]) => { const j = ((y + c) * W + x + a) * 4; return s0[j + 3] > 200 && !(s0[j] === CONT[0] && s0[j + 1] === CONT[1] && s0[j + 2] === CONT[2]) })) { q[i] = CONT[0]; q[i + 1] = CONT[1]; q[i + 2] = CONT[2]; q[i + 3] = 255 } }
   g.putImageData(id, 0, 0);
  }
 }
 // pose « flex » (vue de face) : armes posées, bras qui montent puis biceps contractés. 3 images : 0 = bras qui montent, 1 = flex, 2 = flex serré
 const POSES = [
  [[0, 1, -5, 6, 2.3], [-5, 6, -9, 2, 2], [-10, 0, -10, 0, 2.4], [-2.5, 3, -2.5, 3, 2]],
  [[1, 1, -7, 2, 2.3], [-8, 1, -8.5, -4, 2.1], [-8.5, -6.5, -8.5, -6.5, 2.5], [-3.5, -.2, -3.5, -.2, 2.4], [1, -.5, 1, -.5, 2.2]],
  [[1, 1.5, -7, 2, 2.2], [-8, 1, -7.5, -4, 2.1], [-7.5, -6.5, -7.5, -6.5, 2.5], [-3.5, -1.3, -3.5, -1.3, 3], [1, -.6, 1, -.6, 2.4]]];
 const capsule = (x, y, [ax, ay, bx, by, r]) => { const dx = bx - ax, dy = by - ay, L = dx * dx + dy * dy, t = L ? Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / L)) : 0, px = ax + t * dx - x, py = ay + t * dy - y; return px * px + py * py <= r * r };
 // bras du flex dessinés à la main (colonne 0 = x −11, ligne 0 = y −9 ; à droite, le bras se soude au torse)
 // H clair · B peau · S ombre · D creux · o contour (seulement là où il n'y a rien)
 const GRILLE = {
  1: ['..oooo.........', '.oHBBSo........', '.oHBBSo........', '.oBSBSo........', '..oBBSo..oooo..', '..oHBSo.oHHBBo.', '..oHBSooHHBBBSo', '..oHBDDHHBBBBSo', '..oHBBDHBBBBBBB', '..oHBBDBBBBBBBB', '..oHBBBDSSBBBBB', '..oSBBBBBBBBBBB', '...oSSSSSSSSSSB', '....ooooooooooo'],
  2: ['...oooo........', '..oHBBSo.......', '..oHBBSo.oooo..', '..oBSBSooHHBBo.', '...oBBSoHHHBBSo', '...oHBDHHHBBBSo', '...oHBDHHBBBBSo', '...oHBDHBBBBBSo', '..oHBBDBBBBBBBB', '..oHBBBDBBBBBBB', '..oHBBBBDSSBBBB', '..oSBBBBBBBBBBB', '...oSSSSSSSSSSB', '....ooooooooooo']};
 function brasGrille(g, sx, sy, miroir, G) {
  const W = g.canvas.width, H = g.canvas.height, id = g.getImageData(0, 0, W, H), d = id.data, avant = new Uint8ClampedArray(d), [HI, BA, SH, DP] = PEAU, C = { H: HI, B: BA, S: SH, D: DP };
  G.forEach((ligne, r) => [...ligne].forEach((ch, k) => { if (ch === '.') return; const x = k - (ligne.length - 3), y = r - 9, xx = miroir ? sx - x : sx + x, yy = sy + y; if (xx < 0 || yy < 0 || xx >= W || yy >= H) return;
   const i = (yy * W + xx) * 4; if (ch === 'o') { if (avant[i + 3] > 200) return; d[i] = CONT[0]; d[i + 1] = CONT[1]; d[i + 2] = CONT[2]; d[i + 3] = 255; return }
   const c = C[ch]; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255 }));
  g.putImageData(id, 0, 0);
 }
 function brasFlex(g, sx, sy, miroir, pose) {
  const W = g.canvas.width, H = g.canvas.height, id = g.getImageData(0, 0, W, H), d = id.data, avant = new Uint8ClampedArray(d), M = new Set(), P = POSES[pose];
  for (let y = -16; y <= 10; y++) for (let x = -15; x <= 4; x++) if (P.some(c => capsule(x, y, c))) M.add(x + ',' + y);
  const [HI, BA, SH, DP] = PEAU, has = (x, y) => M.has(x + ',' + y), X = x => miroir ? sx - x : sx + x;
  const set = (x, y, c) => { const xx = X(x), yy = sy + y; if (xx < 0 || yy < 0 || xx >= W || yy >= H) return; const i = (yy * W + xx) * 4; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255 };
  for (const k of M) { const [x, y] = k.split(',').map(Number), haut = !has(x, y - 1), bas = !has(x, y + 1), cg = !has(miroir ? x + 1 : x - 1, y) && !miroir || !has(x - 1, y) && miroir && false;
   let c = BA; if (haut || (!has(x - 1, y) && !miroir)) c = HI; if (bas) c = SH; if (!has(x - 1, y) && miroir) c = BA;
   if (pose && x > -7 && x < 0 && y === 2) c = SH;                        // pli sous le biceps
   if (pose && y >= -8 && y <= -6 && (x + y) % 2 === 0 && x < -6) c = SH;  // doigts du poing
   // biceps : sommet éclairé, sillon foncé qui le sépare de l'épaule et de l'avant-bras
   if (pose) { const [bx, by, , , br] = P[3], dx = x - bx, dy = y - by, dd = Math.sqrt(dx * dx + dy * dy);
    if (dd <= br) { if (dy < -br * .35 && dx > -1.5 && dx < 1.5 && !haut) c = HI; if (dd > br - 1.05 && (dx > 1.2 || dx < -1.4) && dy > -br * .6 && !haut && !bas) c = DP; if (dd > br - 1.05 && dy > .6 && !bas && dx > -2 && dx < 2) c = SH } }
   set(x, y, c) }
  for (const k of M) { const [x, y] = k.split(',').map(Number);
   for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const nx = x + a, ny = y + b; if (has(nx, ny)) continue; const xx = X(nx), yy = sy + ny; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue; const i = (yy * W + xx) * 4; if (avant[i + 3] > 200 || d[i + 3] > 200) continue; d[i] = CONT[0]; d[i + 1] = CONT[1]; d[i + 2] = CONT[2]; d[i + 3] = 255 } }
  g.putImageData(id, 0, 0);
 }
 // bras « capsules » simples (sans ombrage spécial) : P = [[ax, ay, bx, by, rayon], …]
 function brasCaps(g, sx, sy, miroir, P) {
  const W = g.canvas.width, H = g.canvas.height, id = g.getImageData(0, 0, W, H), d = id.data, avant = new Uint8ClampedArray(d), M = new Set();
  for (let y = -20; y <= 16; y++) for (let x = -16; x <= 4; x++) if (P.some(c => capsule(x, y, c))) M.add(x + ',' + y);
  const [HI, BA, SH] = PEAU, has = (x, y) => M.has(x + ',' + y), X = x => miroir ? sx - x : sx + x;
  for (const k of M) { const [x, y] = k.split(',').map(Number), xx = X(x), yy = sy + y; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue;
   const c = !has(x, y + 1) ? SH : (!has(x - 1, y) && !miroir) || !has(x, y - 1) ? HI : (!has(x + 1, y) && !miroir) || (!has(x - 1, y) && miroir) ? SH : BA, i = (yy * W + xx) * 4; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2]; d[i + 3] = 255 }
  for (const k of M) { const [x, y] = k.split(',').map(Number);
   for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { if (has(x + a, y + b)) continue; const xx = X(x + a), yy = sy + y + b; if (xx < 0 || yy < 0 || xx >= W || yy >= H) continue; const i = (yy * W + xx) * 4; if (avant[i + 3] > 200 || d[i + 3] > 200) continue; d[i] = CONT[0]; d[i + 1] = CONT[1]; d[i + 2] = CONT[2]; d[i + 3] = 255 } }
  g.putImageData(id, 0, 0);
 }
 // petit bras de flex à l'échelle du bras normal (colonne de droite = soudure à l'épaule)
 const PETIT = {
  flex: ['.ooo.......', 'oHBSo......', 'oHBSo......', 'oBSSo......', '.oBSo.ooo..', '.oHSooHHBo.', '.oHDHHBBSo.', '.oHDHBBBBBB', '.oHBDBBBBBB', '.oSBBSSBBBB', '..oSSSSSSBB', '...oooooooo'],
  serre: ['.ooo.......', 'oHBSo......', 'oHBSo.ooo..', 'oBSSooHHBo.', '.oBSoHHBSo.', '.oHDHHBBSo.', '.oHDHBBBSo.', '.oHDBBBBBBB', '.oHBDBBBBBB', '.oSBBSSBBBB', '..oSSSSSSBB', '...oooooooo']};
 // arme brandie : on reprend le dessin de l'arme (poignée en bas) et on le pose dans le poing levé
 function armeLevee(g, fx, V, eq, px, py) {
  const r = eq.arme && V.rows[`arme.${eq.arme[0]}.${eq.arme[1]}`]; if (r == null) return;
  const t = document.createElement('canvas'); t.width = V.w; t.height = V.h; const tg = t.getContext('2d'); tg.drawImage(img.face, 0, r * V.h, V.w, V.h, 0, 0, V.w, V.h);
  const d = tg.getImageData(0, 0, V.w, V.h).data; let x0 = V.w, x1 = -1, y0 = V.h, y1 = -1;
  for (let y = 0; y < V.h; y++) for (let x = 0; x < V.w; x++) if (d[(y * V.w + x) * 4 + 3]) { x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y) }
  if (x1 < 0) return; const w = x1 - x0 + 1, h = y1 - y0 + 1;
  g.drawImage(t, x0, y0, w, h, fx + Math.round(px - w / 2), Math.round(py - h + 6), w, h);
 }
 // poses de la vitrine (vue de face). Chaque pose = quelques images ; l'app les joue au hasard.
 //  flex : un seul bras se plie (armes au sol) · hanches : poings sur les hanches · brandir : il lève son arme
 const POSES_V = { flex: 3, hanches: 2, brandir: 2 };
 function pose(eq, nom) {
  if (!meta || !img.face?.naturalWidth || !POSES_V[nom]) return null;
  const e = { ...eq }; if (nom !== 'brandir') { delete e.arme; delete e.bouclier } else delete e.arme;
  const k = 'pose' + nom + JSON.stringify(eq); if (cache.has(k)) return cache.get(k);
  const V = meta.face, n = POSES_V[nom], base = planche('face', e, nom === 'hanches' ? true : 'D'), c = document.createElement('canvas'); c.width = V.w * n; c.height = V.h; const g = c.getContext('2d'), cx = vueCx(V);
  for (let f = 0; f < n; f++) { const fx = f * V.w; g.drawImage(base, 0, 0, V.w, V.h, fx, 0, V.w, V.h);
   if (nom === 'flex') { if (f === 0) brasCaps(g, fx + cx - 8, 28, false, [[0, 1, -4, 5, 1.9], [-4, 5, -6, 0, 1.7], [-6.5, -1.5, -6.5, -1.5, 2]]); else brasGrille(g, fx + cx - 7, 29, false, f === 1 ? PETIT.flex : PETIT.serre) }
   if (nom === 'hanches') { const P = f ? [[0, 0, -5, 5, 1.9], [-5, 5.5, -1.5, 10, 1.8], [-1, 10.5, -1, 10.5, 1.9]] : [[0, 0, -4, 6, 1.9], [-4, 6, -1, 10, 1.8], [-.5, 10.5, -.5, 10.5, 1.9]];
    brasCaps(g, fx + cx - 8, 28, false, P); brasCaps(g, fx + cx + 7, 28, true, P) }
   if (nom === 'brandir') { const P = f ? [[0, 0, -6, 0, 1.9], [-6, 0, -6, -6, 1.8], [-6, -7.5, -6, -7.5, 2]] : [[0, 0, -5, 4, 1.9], [-5, 4, -7, -1, 1.8], [-7, -2.5, -7, -2.5, 2]];
    brasCaps(g, fx + cx - 8, 28, false, P); armeLevee(g, fx, V, eq, cx - 8 + P[2][0], 28 + P[2][1]) }
  }
  cache.set(k, c); return c;
 }
 const flex = eq => pose(eq, 'flex');
 const vueCx = V => V.w > 60 ? 27 : 24;
 // déforme une image (une frame) ligne par ligne : facteur de largeur k(y) autour d'un centre c(y)
 function remap(g, fx, V, lignes) {
  const id = g.getImageData(fx, 0, V.w, V.h), d = id.data, s = new Uint8ClampedArray(d);
  for (const [y, parts] of lignes) {
   for (let x = 0; x < V.w; x++) { const i = (y * V.w + x) * 4; d[i + 3] = 0 }
   for (const [a, b, c, k] of parts) for (let x = a; x < b; x++) { const xi = Math.floor(c + (x + .5 - c) / k); if (xi < a || xi >= b) continue; const i = (y * V.w + x) * 4, j = (y * V.w + xi) * 4; for (let q = 0; q < 4; q++) d[i + q] = s[j + q] }
   for (let x = 0; x < V.w; x++) { const i = (y * V.w + x) * 4; if (!d[i + 3]) { let keep = true; for (const [a, b] of parts) if (x >= a && x < b) keep = false; if (keep) for (let q = 0; q < 4; q++) d[i + q] = s[i + q] } }
  }
  g.putImageData(id, fx, 0);
 }
 function silhouette(g, fx, V, cx) {
  const L = [];
  for (let y = 30; y < 42; y++) { const t = y < 36 ? (y - 30) / 6 : y < 39 ? 1 : 1 - (y - 38) / 4; L.push([y, [[0, V.w, cx, 1 - .14 * t]]]) }   // taille fine
  for (let y = 46; y < 61; y++) { const k = y < 53 ? 1 + .32 * Math.sin((y - 46) / 7 * Math.PI) : 1 + .26 * Math.sin((y - 53) / 7 * Math.PI);  // cuisses puis mollets
   L.push([y, [[0, cx, cx - 3.5, k], [cx, V.w, cx + 3.5, k]]]) }
  remap(g, fx, V, L);
 }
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
 function visage(d, W, ox, oy, mode, regard, sourire) {
  // on ne dessine que sur la peau visible (pas sur un casque qui couvre le visage)
  const nu = (x, y) => { const i = ((y + oy) * W + x + ox) * 4; return x + ox >= 0 && x + ox < W && (estPeau(d, i) || d[i + 3] > 200 && d[i] + d[i + 1] + d[i + 2] < 200 && d[i] > d[i + 2] + 10 && y >= 32 && y <= 36) };
  let peau = 0; for (let y = 36; y < 46; y++) for (let x = 44; x < 58; x++) if (nu(x, y)) peau++;
  if (peau < 60) return;
  const px = (x, y, c) => { if (!nu(x, y)) return; x += ox; y += oy; const i = (y * W + x) * 4; d[i] = c[0]; d[i + 1] = c[1]; d[i + 2] = c[2] };
  const [HI, BA, SH, DP] = PEAU, SOUR = [66, 40, 26], BL = [250, 246, 236], IR = [52, 34, 24], L1 = [158, 74, 62], L2 = [206, 120, 98];
  for (let y = 32; y < 48; y++) for (let x = 38; x < 64; x++) { const i = ((y + oy) * W + x + ox) * 4; if (x + ox >= 0 && x + ox < W && estPeau(d, i)) px(x, y, x >= 59 ? SH : x <= 41 && y < 40 ? HI : BA) }
  for (const [a, b] of [[43, 48], [54, 59]]) for (let x = a; x < b; x++) { px(x, 31, SOUR); if (x > a && x < b - 1) px(x, 30, SOUR) }
  if (mode === 'cligne') { for (const [a, b] of [[44, 48], [54, 58]]) for (let x = a; x < b; x++) px(x, 35, CONT) }
  else for (const [a, b, i0] of [[44, 48, 44], [54, 58, 54]]) { const ix = regard == null ? i0 : a + 1 + regard;
   for (let x = a; x < b; x++) { px(x, 33, CONT); px(x, 34, BL); px(x, 35, BL) }
   for (const y of [34, 35]) { px(ix, y, IR); px(ix + 1, y, IR) } px(ix + 1, 34, [255, 255, 255]);
   if (mode === 'fatigue') for (let x = a; x < b; x++) { px(x, 34, SH); px(x, 37, SH) }
  }
  for (let y = 36; y < 41; y++) px(51, y, SH); for (let y = 36; y < 39; y++) px(50, y, HI);
  px(49, 41, SH); px(50, 41, DP); px(51, 41, DP); px(52, 41, SH);
  if (sourire) { for (let x = 48; x < 53; x++) { px(x, 44, BL); px(x, 45, L1) } px(47, 44, L1); px(53, 44, L1); px(46, 43, L1); px(54, 43, L1); px(45, 42, SH); px(55, 42, SH) }
  else { for (let x = 47; x < 54; x++) px(x, 44, L1); for (let x = 48; x < 53; x++) px(x, 45, L2); px(46, 43, SH); px(54, 43, SH) }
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
   visage(d, W, Math.round((a + b) / 2 - 49), 0, o.cligne ? 'cligne' : o.mine === 'fatigue' && !o.sourire ? 'fatigue' : null, o.regard, o.sourire);
  }
  ombre(d, W, H, o.mine); gg.putImageData(id, 0, 0); return g;
 }
 const cacheHD = new Map();
 function urlHD(c, vue, o = {}) {
  if (!c) return ''; const k = vue + (o.cligne ? 'c' : '') + (o.regard ?? '') + (o.sourire ? 's' : '') + (o.mine || ''); let m = cacheHD.get(c); if (!m) { m = {}; if (cacheHD.size > 30) cacheHD.clear(); cacheHD.set(c, m) }
  return m[k] ??= hd(c, vue, o).toDataURL();
 }
 const urls = new Map();
 function url(vue, eq) {
  const c = planche(vue, eq); if (!c) return '';
  if (!urls.has(c)) urls.set(c, c.toDataURL()); return urls.get(c);
 }
 return { charger, planche, url, urlHD, flex, pose, POSES_V, get pret() { return !!meta }, get meta() { return meta } };
})();
