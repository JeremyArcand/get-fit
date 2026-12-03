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
  for (const row of cles(vue, eq)) g.drawImage(img[vue], 0, row * V.h, V.w * V.n, V.h, 0, 0, V.w * V.n, V.h);
  if (cache.size > 40) cache.clear();
  cache.set(cle, c); return c;
 }
 const urls = new Map();
 function url(vue, eq) {
  const c = planche(vue, eq); if (!c) return '';
  if (!urls.has(c)) urls.set(c, c.toDataURL()); return urls.get(c);
 }
 return { charger, planche, url, get pret() { return !!meta }, get meta() { return meta } };
})();
