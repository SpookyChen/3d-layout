// Service worker for the home-screen (PWA) version of editable_copy.html.
// Network first, cache as fallback, so edits to the files show up whenever the server is
// reachable and the editor still opens offline. cabinet_layout.json is never cached (it is the
// shared auto-save file; offline the page falls back to the layout saved in the browser).
// Bump VERSION when the list below changes.
const VERSION = 'layout-pwa-v2';
const SHELL = [
  'editable_copy.html',
  'manifest.webmanifest',
  'icons/icon-180.png',
  'icons/icon-192.png',
  'icons/icon-512.png',
  'meshes/gp8_meshes.js',
  'meshes/gp8_reach.js',
  'vendor/three/build/three.module.js',
  'vendor/three/examples/jsm/controls/OrbitControls.js',
];

self.addEventListener('install', e => {
  e.waitUntil(caches.open(VERSION).then(c => c.addAll(SHELL)).then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k !== VERSION).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

self.addEventListener('fetch', e => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin || url.pathname.endsWith('/cabinet_layout.json')) return;
  e.respondWith((async () => {
    const cache = await caches.open(VERSION);
    try {
      const timeout = new Promise((_, reject) => setTimeout(() => reject(new Error('timeout')), 4000));
      // no-cache: revalidate with the server, so a new push shows up at once (GitHub Pages sends max-age=600)
      const res = await Promise.race([fetch(req, { cache: 'no-cache' }), timeout]);
      if (res.ok) cache.put(req, res.clone());
      return res;
    } catch (err) {
      const hit = await cache.match(req, { ignoreSearch: true });
      if (hit) return hit;
      throw err;
    }
  })());
});
