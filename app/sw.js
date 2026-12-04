const CACHE = 'getfit-v41';
const FILES = ['./', 'index.html', 'son.js', 'poupee.js', ...['icones', 'cadre', 'fente', 'slot', 'tag', 'ruban', 'b_argile', 'b_or', 'b_vert', 'b_bleu', 'b_parchemin', 'b_pierre', 'b_rouge', 'carte_btn', 'boutique_btn', 'quetes_btn'].map(n => `assets/ui/gui/${n}.png`), 'route.js', 'assets/route/route.png', 'assets/route/route.json', ...['dos', 'face', 'profil', 'icones'].map(n => `assets/heros/${n}.png`), 'assets/heros/heros.json', 'assets/heros/persos.png', 'assets/ile/fontaine.png', 'assets/ile/animalerie.png', 'assets/ile/trophees.png', 'assets/ile/villageois.png', 'assets/ile/vie.png', 'assets/ile/vent.png', ...['temple', 'bibliotheque', 'colisee', 'forge', 'stade', 'agora', 'fontaine', 'animalerie', 'trophees'].map(n => `assets/ile/ruine_${n}.png`), ...['bibliotheque', 'colisee', 'forge', 'stade', 'agora', 'fontaine', 'animalerie', 'trophees', 'terrain3'].map(n => `assets/ile/chemin_${n}.png`), 'assets/heros/animaux.png', 'manifest.webmanifest', 'assets/icons/app-192.png', 'assets/icons/app-512.png',
  'assets/scenes/village.png', 'assets/scenes/saga_base.png', 'assets/scenes/saga_nodes.json', 'assets/scenes/combat_base.png',
  'assets/sprites/hero_attack.png', 'assets/sprites/harpy_fly.png', 'assets/sprites/harpy_attack.png',
  ...['coeur', 'lune', 'pas', 'haltere', 'flamme', 'batterie', 'chrono', 'forge', 'stade', 'agora', 'temple', 'nuage1', 'nuage2', 'nuage3', 'portail_sheet'].map(n => `assets/ui/${n}.png`),
  ...['glaive', 'bouclier', 'casque', 'armure', 'cape', 'amulette'].map(n => `assets/icons/ic_${n}.png`),
  ...['colonne', 'statue', 'fontaine'].map(n => `assets/deco/${n}.png`), 'assets/sprites/hero_sheet.png',
  'assets/sprites/ennemis/sheets.json',
  ...['agora', 'bibliotheque', 'chantier', 'colisee', 'd_colonne', 'd_fontaine', 'd_statue', 'forge1', 'forge2', 'forge3', 'heros', 'ile', 'portail', 'stade', 'temple', 'v_buisson_10', 'v_buisson_11', 'v_buisson_8', 'v_buisson_9', 'v_cypres_10', 'v_cypres_11', 'v_cypres_8', 'v_cypres_9', 'v_olivier_10', 'v_olivier_11', 'v_olivier_8', 'v_olivier_9', 'v_pin_10', 'v_pin_11', 'v_pin_8', 'v_pin_9', 'v_rocher_10', 'v_rocher_11', 'v_rocher_12', 'v_rocher_8', 'v_rocher_9', 'v_rochers_10', 'v_rochers_12', 'v_rochers_8'].map(n => `assets/ile/${n}.png`), 'assets/sprites/ennemis/mimic.png', 'assets/sprites/ennemis/mimic_ouvert.png',
  ...['arcadie.json', 'col_0.png', 'col_1.png', 'col_2.png', 'col_3.png', 'drapeau.png', 'ennemis.json', 'harpie_normal.png', 'ile_arcadie.png', 'portail.png', 'v_buisson_10.png', 'v_buisson_11.png', 'v_buisson_8.png', 'v_buisson_9.png', 'v_cypres_10.png', 'v_cypres_11.png', 'v_cypres_8.png', 'v_cypres_9.png', 'v_olivier_10.png', 'v_olivier_11.png', 'v_olivier_8.png', 'v_olivier_9.png', 'v_pin_10.png', 'v_pin_11.png', 'v_pin_8.png', 'v_pin_9.png', 'v_rocher_10.png', 'v_rocher_11.png', 'v_rocher_12.png', 'v_rocher_8.png', 'v_rocher_9.png', 'v_rochers_10.png', 'v_rochers_12.png', 'v_rochers_8.png'].map(n => `assets/regions/${n}`),
  ...['satyre', 'sanglier', 'lion', 'cyclope', 'talos', 'minotaure', 'meduse', 'cerbere'].flatMap(m => ['normal', 'veteran', 'corrompu', 'champion', 'shiny'].map(v => `assets/sprites/ennemis/${m}_${v}.png`))];
self.addEventListener('install', e => { self.skipWaiting(); e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))); });
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k)))).then(() => self.clients.claim())));
// Réseau d'abord (en revalidant le cache HTTP) ; le cache ne sert que hors ligne.
self.addEventListener('fetch', e => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(fetch(e.request, { cache: 'no-cache' }).then(r => {
    if (r.ok) { const copie = r.clone(); e.waitUntil(caches.open(CACHE).then(c => c.put(e.request, copie))); }
    return r;
  }).catch(() => caches.match(e.request).then(r => r || (e.request.mode === 'navigate' ? caches.match('./') : Response.error()))));
});
