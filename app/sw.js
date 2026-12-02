const CACHE = 'getfit-v3';
const FILES = ['./', 'index.html', 'manifest.webmanifest', 'assets/icons/app-192.png', 'assets/icons/app-512.png',
  'assets/scenes/village.png', 'assets/scenes/saga_base.png', 'assets/scenes/saga_nodes.json', 'assets/scenes/combat_base.png',
  'assets/sprites/hero_attack.png', 'assets/sprites/harpy_fly.png', 'assets/sprites/harpy_attack.png',
  ...['coeur', 'lune', 'pas', 'haltere', 'flamme', 'batterie', 'chrono', 'forge', 'stade', 'agora', 'temple'].map(n => `assets/ui/${n}.png`)];
self.addEventListener('install', e => e.waitUntil(caches.open(CACHE).then(c => c.addAll(FILES))));
self.addEventListener('activate', e => e.waitUntil(caches.keys().then(ks => Promise.all(ks.filter(k => k !== CACHE).map(k => caches.delete(k))))));
self.addEventListener('fetch', e => e.respondWith(caches.match(e.request).then(r => r || fetch(e.request))));
