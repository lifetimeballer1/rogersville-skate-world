// Rogersville Skate World - offline support (service worker, scope = site root).
//
// Network-first for every same-origin GET: an online load is always the fresh
// deploy, and each successful response is kept so the next load without a
// network has the last good copy (the page, its modules, the town data, the
// ground grid, the GLBs). There is no precache list to go stale and no
// stale-while-revalidate, so a new deploy can never be paired with old files.
// Registration is fail-soft (index.html); a failure here just leaves the plain
// network behaviour.

const CACHE = 'rsw-runtime-v1';

self.addEventListener('install', () => {
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil((async () => {
    try {
      const keys = await caches.keys();
      await Promise.all(keys.filter((k) => k.startsWith('rsw-') && k !== CACHE)
        .map((k) => caches.delete(k)));
    } catch (e) { /* cache storage unavailable: nothing to clean */ }
    try { await self.clients.claim(); } catch (e) { /* older browser */ }
  })());
});

self.addEventListener('fetch', (event) => {
  const req = event.request;
  if (req.method !== 'GET') return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin) return;
  if (url.pathname.endsWith('/sw.js')) return;

  event.respondWith((async () => {
    try {
      const res = await fetch(req);
      if (res && res.ok && res.type === 'basic') {
        const copy = res.clone();
        try {
          const cache = await caches.open(CACHE);
          await cache.put(req, copy);
        } catch (e) { /* quota or an uncacheable response: serving it is enough */ }
      }
      return res;
    } catch (err) {
      let cached = null;
      try { cached = await caches.match(req); } catch (e) { cached = null; }
      if (!cached) {
        try { cached = await caches.match(req, { ignoreSearch: true }); } catch (e) { cached = null; }
      }
      if (cached) return cached;
      if (req.mode === 'navigate') {
        try {
          const shell = (await caches.match('./index.html')) || (await caches.match('./'));
          if (shell) return shell;
        } catch (e) { /* fall through to the network error */ }
      }
      throw err;
    }
  })());
});
