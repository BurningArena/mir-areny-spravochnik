#!/usr/bin/env python3
"""Главная, карта и служебные файлы из шаблонов _build/src: index.html, map/index.html, манифест, robots.txt, CNAME, sitemap.xml."""
import json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import FORUM, FORUM_FEED, HOST, NAME, ROOT, SITE, fill, plural, write  # noqa: E402
import items as IT  # noqa: E402
import baza as KB  # noqa: E402
import news as NW  # noqa: E402
import pages as PG  # noqa: E402

D = IT.D
SRC = lambda n: open(os.path.join(ROOT, '_build/src', n), encoding='utf-8').read()
js = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')


def put(name, text):
    open(os.path.join(ROOT, name), 'w', encoding='utf-8').write(text)


def home():
    mobs = [{'n': m[0], 'l': m[2], 'a': m[3], 'h': m[4], 'x': m[5], 'p': [l[0] for l in m[6]], 'd': m[7], 's': m[1]} for m in D['m']]
    trees = sum(x[2] for r in D['r'] if r[1] == 'Дерево' for x in r[3])
    mines = sum(x[2] for r in D['r'] if r[1] != 'Дерево' for x in r[3])
    cnt = {'MOBS': (len(mobs), 'вид монстров', 'вида монстров', 'видов монстров'), 'SPELLS': (len(PG.SPELLS), 'заклинание', 'заклинания', 'заклинаний'),
           'RECIPES': (len(IT.RECIPES), 'рецепт', 'рецепта', 'рецептов'), 'LOCS': (len(D['l']), 'место', 'места', 'мест'),
           'TREES': (trees, 'дерево', 'дерева', 'деревьев'), 'MINES': (mines, 'рудник', 'рудника', 'рудников')}
    s = SRC('index.html')
    feed = FORUM and FORUM_FEED
    s = s.replace('{{FRESH_JS}}', SRC('fresh.html') if feed else '').replace('{{FRESH}}', '''  <div class="fresh" id="fresh" hidden>
    <div class="nhead"><div><span class="eyebrow">Форум</span><h3>Свежее на форуме</h3></div><a class="disc" href="{{FORUM}}/">Все темы форума →</a></div>
    <ul id="freshList"></ul>
  </div>
''' if feed else '')
    for k, (n, *w) in cnt.items():
        s = s.replace('{{N_%s}}' % k, IT.num(n)).replace('{{W_%s}}' % k, plural(n, *w))
    s = s.replace('{{BAZA}}', KB.home_cards())
    s = fill(s.replace('{{MOBS}}', '\0m').replace('{{NEWS}}', '\0n'))
    put('index.html', s.replace('\0m', js(mobs)).replace('\0n', js(NW.NEWS[:3])))


def world_map():
    kind = {'Город': 'city', 'Замок': 'castle', 'Локация': 'location'}
    spawns = json.load(open(os.path.join(ROOT, 'assets/spawns.json'), encoding='utf-8'))
    ids = {m[1]: i + 1 for i, m in enumerate(D['m'])}
    total = {}
    for sl, _, _, c in spawns:
        total[sl] = total.get(sl, 0) + c
    mob = {'t': {ids[m[1]]: [m[0], m[2], bool(m[3]), m[4], m[5], total.get(m[1], 0)] for m in D['m']},
           's': [[ids[s[0]], *s[1:]] for s in spawns], 'd': {ids[m[1]]: m[7] for m in D['m']}, 'u': {i: sl for sl, i in ids.items()}}
    s = SRC('map.html').replace('{{MOB}}', '\0m').replace('{{LOCB}}', '\0l').replace('{{OBJ}}', '\0o').replace('{{SEL}}', '\0s')
    sel = json.load(open(os.path.join(ROOT, '_build/data/recipe-sellers.json'), encoding='utf-8'))
    s = s.replace('{{RICO}}', str(IT.ICON_IDS[sel[0][3][0][0]]))
    write('/map/', fill(s).replace('\0m', js(mob)).replace('\0s', js(sel)).replace('\0o', open(os.path.join(ROOT, '_build/data/map-objects.json'), encoding='utf-8').read()).replace('\0l', js([[l[0], kind[l[2]], *l[3:7]] for l in D['l']])))


def service():
    put('CNAME', HOST)
    put('robots.txt', 'User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % SITE)
    m = json.loads(SRC('manifest.json').replace('{{NAME}}', NAME))
    put('manifest.webmanifest', json.dumps(m, ensure_ascii=False, indent=2) + '\n')
    note = '/* Собирается из _build/src/%s — правьте там */\n'
    put('assets/tools.js', note % 'tools.js' + fill(SRC('tools.js')))


def sitemap():
    """Все страницы, кроме закрытых от поиска."""
    urls = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = sorted(d for d in dn if d[0] not in '._')
        if 'index.html' in fn:
            p = '/' + os.path.relpath(dp, ROOT).replace(os.sep, '/').strip('.') + '/'
            p = re.sub(r'/+', '/', p)
            if 'name="robots" content="noindex"' not in open(os.path.join(dp, 'index.html'), encoding='utf-8').read(3000):
                urls.append(p)
    urls.sort(key=lambda u: (u.count('/'), u))
    pr = lambda u: '1.0' if u == '/' else '0.8' if u.count('/') == 2 else '0.6'
    put('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n%s</urlset>\n' % ''.join(
        '  <url><loc>%s%s</loc><priority>%s</priority></url>\n' % (SITE, u, pr(u)) for u in urls))
    return len(urls)


def build():
    home()
    world_map()
    service()


def worker():
    """sw.js: номер версии — отпечаток всего собранного сайта, поэтому вызывается последним."""
    import hashlib
    h = hashlib.md5(SRC('sw.js').encode())
    for d, ds, fs in os.walk(ROOT):
        ds[:] = sorted(x for x in ds if not x.startswith(('.', '_')) and not (d == os.path.join(ROOT, 'img') and x == 'og'))
        for f in sorted(fs):
            if f.endswith(('.html', '.js', '.json', '.css')) and f != 'sw.js':
                h.update(open(os.path.join(d, f), 'rb').read())
    put('sw.js', '/* Собирается из _build/src/sw.js — правьте там */\n' + fill(SRC('sw.js').replace('{{BUILD}}', h.hexdigest()[:10])))
