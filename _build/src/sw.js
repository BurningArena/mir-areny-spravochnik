/* Service worker справочника: работа без сети.
   Страницы — сначала сеть, при её отсутствии — сохранённая копия.
   Стили, скрипты, данные, шрифты и картинки — из кэша с фоновым обновлением.
   После установки в фоне сохраняются страницы из sitemap.xml, кроме страниц отдельных предметов (их сотни),
   чтобы справочник открывался без интернета.
   VERSION сборка ставит сама по содержимому сайта: любое изменение доходит до всех без ручного сброса.
   Всё, что берётся из сети, проверяется на сервере (no-cache): иначе браузер ещё 10 минут отдаёт старую страницу. */
var VERSION = 'mir-{{BUILD}}';
var PAGES = VERSION + '-pages', ASSETS = VERSION + '-assets';
var CORE = ['/', '/offline/', '/baza/', '/npc/', '/zadaniya/', '/voprosy/', '/mobs/', '/items/', '/locations/', '/tools/', '/news/', '/map/',
  '/gde-dobyt/', '/kogo-bit/', '/sravnenie/', '/remesla/', '/redkaya-dobycha/', '/recepty/', '/umeniya/', '/magiya/', '/kalkulyator/'];
var CORE_ASSETS = ['/assets/site.css?v={{V_css}}', '/assets/tools.js?v={{V_tools}}', '/assets/calc.js?v={{V_calc}}', '/assets/fonts.css', '/assets/fonts-map.css', '/assets/db.json?v={{V_data}}', '/assets/item_ids.json?v={{V_data}}', '/assets/spells.json?v={{V_data}}', '/assets/poisk.json?v={{V_data}}',
  '/favicon.svg', '/favicon.png', '/icons/icon-192.png'];

function fresh(u) { return new Request(u, { cache: 'reload' }); }

self.addEventListener('install', function (e) {
  e.waitUntil(Promise.all([
    caches.open(PAGES).then(function (c) { return c.addAll(CORE.map(fresh)); }),
    caches.open(ASSETS).then(function (c) { return c.addAll(CORE_ASSETS.map(fresh)); })
  ]).then(function () { return self.skipWaiting(); }));
});

self.addEventListener('activate', function (e) {
  var legacy = false;
  e.waitUntil(caches.keys().then(function (keys) {
    legacy = keys.some(function (k) { return /^(a2d-|mir-v\d+-)/.test(k); });
    return Promise.all(keys.filter(function (k) { return k.indexOf(VERSION) !== 0; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }).then(function () { if (legacy) return reopen(); }).then(warm));
});

/* Прежние версии сайта сами обновляться не умели: открытые у посетителя страницы один раз перезагружаем */
function reopen() {
  return self.clients.matchAll({ type: 'window' }).then(function (list) {
    list.forEach(function (c) { if (c.navigate) c.navigate(c.url).catch(function () {}); });
  });
}

/* фоновое сохранение всех страниц справочника по sitemap.xml */
function warm() {
  return fetch('/sitemap.xml', { cache: 'no-store' }).then(function (r) { return r.text(); }).then(function (xml) {
    var urls = (xml.match(/<loc>[^<]+<\/loc>/g) || []).map(function (s) { return new URL(s.slice(5, -6)).pathname; })
      .filter(function (u) { return !/^\/items\/./.test(u); });
    return caches.open(PAGES).then(function (c) {
      var i = 0;
      function next() {
        if (i >= urls.length) return Promise.resolve();
        var batch = urls.slice(i, i += 6);
        return Promise.all(batch.map(function (u) {
          return c.match(u).then(function (hit) { return hit || fetch(fresh(u)).then(function (r) { if (r.ok) return c.put(u, r); }); }).catch(function () {});
        })).then(next);
      }
      return next();
    });
  }).catch(function () {});
}

function isAsset(url) {
  return /^\/(assets|icons|img\/mobs)\//.test(url.pathname) || /\.(css|js|json|woff2|png|svg|jpg|webp)$/.test(url.pathname);
}

self.addEventListener('fetch', function (e) {
  var req = e.request;
  if (req.method !== 'GET') return;
  var url = new URL(req.url);
  if (url.origin !== location.origin) return;           // форум, Метрика и прочие сайты — без вмешательства
  if (url.pathname === '/sw.js' || url.pathname.indexOf('/img/og/') === 0) return;

  if (req.mode === 'navigate') {
    var key = url.pathname;                              // без ?source=pwa и прочих параметров
    e.respondWith(fetch(req.url, { cache: 'no-cache', credentials: 'same-origin' }).then(function (r) {
      if (r.redirected) return Response.redirect(r.url, 302);   // /news -> /news/
      if (r.ok) { var copy = r.clone(); caches.open(PAGES).then(function (c) { c.put(key, copy); }); }
      return r;
    }).catch(function () {
      return caches.match(key, { ignoreSearch: true }).then(function (hit) { return hit || caches.match('/offline/'); });
    }));
    return;
  }

  if (url.pathname === '/news.json') {                    // новости — сначала сеть
    e.respondWith(fetch(req).then(function (r) {
      if (r.ok) { var copy = r.clone(); caches.open(ASSETS).then(function (c) { c.put('/news.json', copy); }); }
      return r;
    }).catch(function () { return caches.match('/news.json').then(function (hit) { return hit || Response.error(); }); }));
    return;
  }

  if (isAsset(url)) {
    e.respondWith(caches.open(ASSETS).then(function (c) {
      return c.match(req).then(function (hit) {
        var net = fetch(req, { cache: 'no-cache' }).then(function (r) { if (r.ok) c.put(req, r.clone()); return r; }).catch(function () { return hit || Response.error(); });
        return hit || net;
      });
    }));
  }
});
