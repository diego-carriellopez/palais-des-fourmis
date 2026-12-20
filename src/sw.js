/* Service worker du Palais des fourmis : le jeu marche hors ligne une fois ouvert une première fois.
   Stratégie « réseau d'abord » : en ligne, on prend toujours la dernière version servie par le Pi (et on garde en
   cache la coquille du jeu) ; hors ligne, ou si le Pi ne répond pas en 4 s, on sert la copie du cache.
   VERSION est le hash du contenu, injecté par tools/build.py : chaque build change ce fichier, le navigateur
   installe le nouveau service worker et l'ancien cache est effacé. */
const VERSION = '__VERSION__';
const CACHE = 'palais-' + VERSION;
const CORE = ['./', 'index.html', 'manifest.webmanifest', 'manette.html',
              'icons/icon-192.png', 'icons/icon-512.png', 'icons/icon-maskable-512.png'];
const TIMEOUT_MS = 4000;

self.addEventListener('install', e => {
  e.waitUntil(caches.open(CACHE)
    .then(c => c.addAll(CORE.map(u => new Request(u, {cache: 'reload'}))))
    .then(() => self.skipWaiting()));
});

self.addEventListener('activate', e => {
  e.waitUntil(caches.keys()
    .then(keys => Promise.all(keys.filter(k => k.startsWith('palais-') && k !== CACHE).map(k => caches.delete(k))))
    .then(() => self.clients.claim()));
});

function fromNetwork(req) {
  return new Promise((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('timeout')), TIMEOUT_MS);
    fetch(req, {cache: 'no-store'}).then(r => { clearTimeout(t); resolve(r); }, err => { clearTimeout(t); reject(err); });
  });
}

/* Seule la coquille du jeu va dans le cache : la racine, index.html, le manifest, les icônes et manette.html.
   Les pages d'aide (aide/, grosses images) ne sont jamais gardées. */
function cacheable(url) {
  const base = new URL('./', self.location).pathname;
  if (!url.pathname.startsWith(base)) return false;
  const p = url.pathname.slice(base.length);
  return p === '' || p === 'index.html' || p === 'manifest.webmanifest' || p === 'manette.html' || p.startsWith('icons/');
}
/* la racine de l'appli : seules ces navigations retombent sur index.html hors ligne */
function isRoot(url) {
  const base = new URL('./', self.location).pathname;
  return url.pathname === base || url.pathname === base + 'index.html';
}
const OFFLINE = () => new Response('<!DOCTYPE html><meta charset="utf-8"><meta name="viewport" content="width=device-width">' +
  '<title>Hors ligne</title><p style="font:20px sans-serif;margin:2em">Hors ligne : cette page n\'est pas disponible sans réseau.</p>',
  {status: 503, headers: {'Content-Type': 'text/html; charset=utf-8'}});

self.addEventListener('fetch', e => {
  const req = e.request;
  const url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== self.location.origin) return;
  e.respondWith(fromNetwork(req).then(res => {
    if (res.ok && res.type === 'basic' && cacheable(url)) {
      const copy = res.clone();
      e.waitUntil(caches.open(CACHE).then(c => c.put(req, copy)));
    }
    return res;
  }).catch(() => caches.match(req, {ignoreSearch: true})
    .then(hit => hit || (req.mode === 'navigate' && isRoot(url) ? caches.match('index.html') : undefined))
    .then(hit => hit || (req.mode === 'navigate' ? OFFLINE()
      : new Response('Hors ligne', {status: 503, headers: {'Content-Type': 'text/plain; charset=utf-8'}})))));
});
