#!/usr/bin/env python3
"""Страницы предметов: /items/ и /items/<slug>/.

Данные: assets/db.json (добыча), recipes.json (рецепты), resources.json (сырьё, инструменты, лавки), props.json (свойства и разделы).
Запуск вместе со всеми страницами:  python3 _build/build.py
"""
import json, os, re, sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import ROOT, SITE, NAME, V, e, page, plural, write  # noqa: E402

A = lambda n: json.load(open(os.path.join(ROOT, 'assets', n), encoding='utf-8'))
D = A('db.json')
RECIPES = {k: v for k, v in A('recipes.json').items() if not k.startswith('_')}
RAW = {k: v for k, v in A('resources.json').items() if not k.startswith('_')}
PROPS = A('props.json')
ICON_IDS = A('item_ids.json')

TR = dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя',
              ['a', 'b', 'v', 'g', 'd', 'e', 'e', 'zh', 'z', 'i', 'y', 'k', 'l', 'm', 'n', 'o', 'p', 'r', 's', 't', 'u', 'f', 'h', 'ts', 'ch', 'sh', 'sch', '', 'y', '', 'e', 'yu', 'ya']))


def slug(s):
    s = ''.join(TR.get(c, c) for c in s.lower())
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')


def cap(s):
    return s[:1].upper() + s[1:]


def pct(v):
    if v is None:
        return 'для задания'
    return ('%g' % v).replace('.', ',') + '%'


def num(n):
    return '{:,}'.format(n).replace(',', ' ')


def one_in(v):
    if not v:
        return ''
    k = round(100 / v)
    return '1 из ' + num(k) if k > 1 else ''


def norm(x):
    return x.lower().replace('ё', 'е').strip()


# раздел: (код, название раздела, слово над заголовком страницы)
CATS = [
    ('sword', 'Мечи', 'Оружие воина'), ('bow', 'Луки', 'Оружие лучника'), ('arrow', 'Стрелы', 'Стрелы'), ('staff', 'Посохи', 'Оружие мага'),
    ('robe', 'Мантии', 'Одежда мага'), ('armor', 'Доспехи и одежда', 'Снаряжение'), ('shield', 'Щиты', 'Щит'), ('jewel', 'Амулеты, кольца и пояса', 'Украшение'),
    ('power', 'Силовые удары и ауры', 'Расходник для боя'), ('food', 'Еда, напитки и зелья', 'Еда и зелья'), ('scroll', 'Свитки и телепорты', 'Свиток'), ('bag', 'Котомки', 'Котомка'),
    ('tool', 'Инструменты', 'Инструмент'), ('res', 'Ресурсы и трофеи', 'Ресурс'), ('goods', 'Изделия на продажу', 'Изделие'), ('recipe', 'Рецепты', 'Рецепт'),
]
CAT = {c[0]: c for c in CATS}
WEAR = ('sword', 'bow', 'staff', 'robe', 'armor', 'shield', 'jewel', 'arrow')


def cat(n):
    return CAT[PROPS[n]['c']]


# ---------- сбор данных ----------
ALL = list(PROPS)
LOW = {norm(n): n for n in ALL}
ITEM_SLUG = {n: slug(n) for n in ALL}
SLUG_NAME = {v: k for k, v in ITEM_SLUG.items()}
assert len(SLUG_NAME) == len(ITEM_SLUG), 'совпали адреса предметов'
DROPS = {}
for _m in D['m']:
    for _it in _m[7]:
        DROPS.setdefault(_it[0], []).append((_m, _it))
BY_RESULT, USED_IN, TOOL_IN = {}, {}, {}
for _k, _r in RECIPES.items():
    if _r['group'] != 'repair':
        BY_RESULT.setdefault(norm(_r['result']), _k)
    for _a, _q in _r['ingredients']:
        USED_IN.setdefault(norm(_a), []).append((_k, _q))
    for _t in _r['tools']:
        TOOL_IN.setdefault(norm(_t), []).append((_k, None))
RES = {norm(k): v for k, v in RAW.items()}
GOES_INTO, TOOL_FOR = {}, {}
for _k, _v in RAW.items():
    for _f in _v.get('from') or []:
        GOES_INTO.setdefault(norm(_f), []).append(_k)
    for _t in _v.get('tools') or []:
        TOOL_FOR.setdefault(norm(_t), []).append(_k)
SKILL_ANCHOR = {'Кузнец': 'bs', 'Плотник': 'carp', 'Портной': 'tai', 'Кожевник': 'tan', 'Плавильщик': 'refin', 'Горные работы': 'min', 'Рубка леса': 'lumb'}
ICONS_THERE = set(os.listdir(os.path.join(ROOT, 'img/icons')))
# ---------- мелкие куски разметки ----------
def ico(n, cls='ico s'):
    i = ICON_IDS.get(n)
    return '<img class="%s" src="/img/icons/%d.png" width="36" height="36" alt="" loading="lazy">' % (cls, i) if i and '%d.png' % i in ICONS_THERE else ''


def mob_ico(sl, cls='ico s'):
    return '<img class="%s" src="/img/mobs/ico/%s.webp?v=%d" width="36" height="36" alt="" loading="lazy">' % (cls, sl, V['data'])


def mob_link(m):
    return "<a href='/mobs/%s/'>%s%s</a>" % (m[1], mob_ico(m[1]), e(m[0]))


def loc_link(l):
    return "<a href='/locations/%s/'>%s</a>" % (l[1], e(l[0]))


def item_link(n, c=False):
    n = LOW.get(norm(n), n)
    t = e(cap(n) if c else n)
    return "<a href='/items/%s/'>%s%s</a>" % (ITEM_SLUG[n], ico(n), t) if n in ITEM_SLUG else t


def ingr_html(r):
    return ', '.join('%s × %s' % (item_link(a), num(b)) for a, b in r['ingredients'])


def skill_link(sk):
    a = SKILL_ANCHOR.get(sk)
    return ("<a href='/umeniya/#%s'>%s</a>" % (a, e(sk))) if a else e(sk)


def names_html(ns, q=False):
    return ', '.join("<a href='/gde-dobyt/?q=%s'>%s</a>" % (quote(x), e(x)) if q and norm(x) not in LOW else item_link(x) for x in ns)


def bare(rk):
    """Название рецепта без слова «рецепт»."""
    t = re.sub(r'^рецепт:\s*', '', rk, flags=re.I)
    return 'починка ' + t[8:] if t.lower().startswith('починки ') else t


def sort_rows(rows):
    return sorted(rows, key=lambda x: (-(x[1][2] or 0), x[0][2]))


def best(rows):
    r = [x for x in rows if x[1][2] is not None]
    return max(r, key=lambda x: (x[1][2], -x[0][2])) if r else None


def loc_at(x, y):
    def dist(l):
        dx, dy = max(l[3] - x, 0, x - l[5]), max(l[4] - y, 0, y - l[6])
        return (dx * dx + dy * dy, (l[5] - l[3]) * (l[6] - l[4]))
    l = min(D['l'], key=dist)
    return l, dist(l)[0] == 0


def prices(n):
    return sorted({z[3] for z in (RES.get(norm(n)) or {}).get('shops') or [] if z[3]}, key=lambda s: (len(s), s))


def calc_btn(rk):
    return "<p><a class='btn' href='/kalkulyator/?i=%s'>Посчитать сырьё в калькуляторе</a></p>" % quote(rk)


# ---------- блоки страницы предмета ----------
def b_props(n):
    x = PROPS[n]
    rows = [(k, v) for k, v in x['p'].items()]
    if x.get('s'):
        rows.append(('Продать торговцу', num(x['s']) + ' Au'))
    txt = [cap(t.strip(' .')) + '.' for t in re.split(r';\s*', x.get('t') or '') if t.strip(' .')]
    if not rows and not txt:
        return ''
    li = ''.join('<div><span>%s</span><b>%s</b></div>' % (e(k), e(v)) for k, v in rows)
    return '<section><h2>Свойства</h2>%s%s</section>' % (
        ('<div class="props">%s</div>' % li) if li else '', ('<ul class="nlist">%s</ul>' % ''.join('<li>%s</li>' % e(t) for t in txt)) if txt else '')


def b_recipe(rk, own):
    """Состав рецепта: own — страница самого рецепта, иначе страница изделия."""
    r = RECIPES[rk]
    li = ['<li>Из чего: %s.</li>' % ingr_html(r)]
    if own:
        res = LOW.get(norm(r['result']))
        li.insert(0, '<li>Получается: %s%s.</li>' % (item_link(res) if res else e(bare(rk)), ' — %s шт. за раз' % num(r['count']) if r['count'] > 1 else ''))
    else:
        li.insert(0, '<li>Нужен %s%s.</li>' % (item_link(rk), ' — за раз выходит %s шт.' % num(r['count']) if r['count'] > 1 else ''))
    li.append('<li>Навык: %s%s.</li>' % (skill_link(r['skill']), ' — от %d уровня' % r['level'] if r['level'] else ' — с нуля'))
    if r['tools']:
        li.append('<li>Инструмент: %s.</li>' % ', '.join(item_link(t) for t in r['tools']))
    li.append('<li>Где: %s.</li>' % e(r['station']))
    if r['note']:
        li.append('<li>%s</li>' % e(r['note']))
    return '<section><h2>%s</h2><ul class="nlist">%s</ul>%s</section>' % ('Состав' if own else 'Как сделать', ''.join(li), calc_btn(rk))


def b_drops(n):
    rows = sort_rows(DROPS.get(n, []))
    if not rows:
        return ''
    tr = ''.join(
        "<tr><td data-l='Монстр'>%s%s</td><td class='n' data-l='Уровень'>%d</td><td class='n' data-l='HP'>%s</td>"
        "<td class='n' data-l='Шанс'><b>%s</b></td><td class='n' data-l='Кол-во'>%s</td><td data-l='Где'>%s</td></tr>" % (
            mob_link(m), ' <span class="agr">агр.</span>' if m[3] else '', m[2], num(m[4]), pct(it[2]), e(it[1]),
            ', '.join(loc_link(l) for l in m[6][:3]) + (' <span class="muted">и ещё %d</span>' % (len(m[6]) - 3) if len(m[6]) > 3 else ''))
        for m, it in rows)
    return ("<section><h2>С кого падает</h2><div class='scroll'><table class='stack'><thead><tr><th>Монстр</th><th class='n'>Ур.</th><th class='n'>HP</th>"
            "<th class='n'>Шанс</th><th class='n'>Кол-во</th><th>Где искать</th></tr></thead><tbody>%s</tbody></table></div>"
            "<p><a class='btn' href='/map/#loot=%s'>Показать на карте</a></p></section>") % (tr, quote(n))


def b_use(n):
    u = (RES.get(norm(n)) or {}).get('use')
    if not u:
        return ''
    li = ['<li>Тратит: %s.</li>' % ', '.join('%s × %s' % (item_link(a), e(q)) for a, q in u['input']),
          '<li>Даёт: %s × %s.</li>' % (item_link(u['output'][0]), e(u['output'][1])),
          '<li>Навык: %s%s.</li>' % (skill_link(u['skill']), ' — от %d уровня' % u['level'] if u['level'] else ' — с нуля'), '<li>Где: %s.</li>' % e(u['station'])]
    return ('<section><h2>Как пользоваться</h2><ul class="nlist">%s</ul><p class="muted">Инструмент лежит в котомке и срабатывает от двойного щелчка.</p></section>') % ''.join(li)


def b_chain(n):
    k = norm(n)
    r = RES.get(k) or {}
    out = []
    if r.get('how') and not r.get('use'):
        out.append('<section><h2>%s</h2><p>%s</p></section>' % ('Описание' if cat(n)[0] == 'tool' else 'Как получить', e(r['how'])))
    if r.get('from') or r.get('places'):
        src = ('Из чего: %s.' % names_html(r['from'])) if r.get('from') else ('Деревья и рудники: %s.' % names_html(r['places'], q=True))
        bits = (['Инструмент: %s.' % names_html(r['tools'])] if r.get('tools') else []) + (['Навык: %s.' % skill_link(r['skill'])] if r.get('skill') else [])
        out.append('<section><h2>%s</h2><p>%s</p>%s</section>' % ('Из чего делают' if r.get('from') else 'Где добывают', src, ('<p>%s</p>' % ' '.join(bits)) if bits else ''))
    if GOES_INTO.get(k):
        out.append('<section><h2>Идёт на</h2><p>%s.</p></section>' % names_html(GOES_INTO[k]))
    if TOOL_FOR.get(k) and not r.get('use'):
        out.append('<section><h2>Инструмент для</h2><p>%s.</p></section>' % names_html(TOOL_FOR[k]))
    return ''.join(out)


def b_shops(n):
    sh = (RES.get(norm(n)) or {}).get('shops') or []
    if not sh:
        return ''
    many = len(prices(n)) > 1
    import baza as KB
    by = {}
    for who, x, y, buy, _ in sh:
        l, inside = loc_at(x, y)
        by.setdefault((l[0], l[1], inside), []).append((who, x, y, buy))
    tr = ''.join("<tr><td data-l='Где'>%s%s</td><td data-l='Кто'>%s</td></tr>" % (
        '' if inside else 'рядом: ', loc_link((ln, ls)),
        ', '.join('%s%s <a class="muted" href="/map/#xy=%d,%d">%d, %d</a>' % (KB.npc_link(w), ' (%s)' % e(b) if many else '', x, y, x, y) for w, x, y, b in sorted(v)))
        for (ln, ls, inside), v in sorted(by.items()))
    pr = prices(n)
    if PROPS[n].get('back'):
        note = 'Обратно Обменник берёт 1 Pt за <b>%s Au</b>. Курс один для всех: навыки «Скидка» и «Наценка» на него не действуют.' % num(PROPS[n]['back'])
    elif any('Au' in p for p in pr):
        note = 'Навык «Скидка» делает её ниже.' if not any('Pt' in p for p in pr) else 'Навык «Скидка» снижает только цену в золоте.'
    else:
        note = 'Навык «Скидка» на цены в платине не действует.'
    return ("<section><h2>%s</h2><p>Цена: <b>%s</b>. %s</p><div class='scroll'><table class='stack'><thead><tr><th>Где</th><th>Торговец и его координаты</th></tr></thead>"
            "<tbody>%s</tbody></table></div></section>") % ('Где обменять' if PROPS[n].get('back') else 'Где купить', e(' / '.join(pr)), note, tr)


def b_uses(n):
    k = norm(n)
    tool = k in TOOL_IN
    uses = sorted(TOOL_IN.get(k, []) + USED_IN.get(k, []), key=lambda x: (RECIPES[x[0]]['level'], x[0].lower()))
    if not uses:
        return ''
    li = ''.join('<li>%s%s <span class="muted">(%s %d)</span></li>' % (item_link(rk), '' if q is None else ' — × %s' % num(q), e(RECIPES[rk]['skill']), RECIPES[rk]['level']) for rk, q in uses)
    ul = '<ul class="uses">%s</ul>' % li
    if len(uses) > 24:
        ul = '<details><summary class="lnk">Показать все рецепты</summary>%s</details>' % ul
    return '<section><h2>%s <small class="muted">%d</small></h2>%s</section>' % ('Нужен в рецептах' if tool else 'Нужен для крафта', len(uses), ul)


def min_level(n):
    v = PROPS[n]['p'].get('Надевается с уровня')
    if v:
        return int(v)
    if n in RECIPES:
        return RECIPES[n]['level']
    if n in DROPS:
        return min(m[2] for m, _ in DROPS[n])
    rk = BY_RESULT.get(norm(n))
    return RECIPES[rk]['level'] if rk else 0


def b_lore(n, KB):
    d, h = KB.LORE.get(n, ('', ''))
    if not d and not h:
        return ''
    return '<section class="lore"><h2>Описание</h2>%s%s</section>' % ('<p>%s</p>' % e(d) if d else '', '<blockquote>%s</blockquote>' % e(h) if h else '')


def item_page(n):
    import baza as KB          # здесь, а не вверху: baza.py сам берёт отсюда разметку предметов
    c = cat(n)
    sec = KB.section_of(n)
    rows = sort_rows(DROPS.get(n, []))
    b = best(rows)
    rk = None if c[0] == 'recipe' else BY_RESULT.get(norm(n))
    r = RECIPES.get(n) or (RECIPES[rk] if rk else None)
    pr = prices(n)
    res = RES.get(norm(n)) or {}
    ways, stats = [], []
    if rk:
        ways.append('Делают по рецепту: %s, %s.' % (r['skill'].lower(), 'от %d уровня навыка' % r['level'] if r['level'] else 'с нуля'))
        stats.append(('Рецепт', '%s %d' % (r['skill'], r['level'])))
    if n in RECIPES:
        ways.append('Рецепт для навыка «%s», %s.' % (r['skill'], 'от %d уровня' % r['level'] if r['level'] else 'с нуля'))
        stats += [('Навык', r['skill']), ('Уровень навыка', str(r['level']))]
    if rows:
        cnt = len(rows)
        s = 'Падает с %d %s' % (cnt, plural(cnt, 'монстра', 'монстров', 'монстров'))
        if b:
            s += ', лучший шанс — %s у монстра «%s» (%d ур.)' % (pct(b[1][2]), b[0][0], b[0][2])
            if b[1][2] < 1:
                s += ', это примерно один раз из ' + one_in(b[1][2])[5:]
        ways.append(s + '.')
        stats += [('Падает с', '%d %s' % (cnt, plural(cnt, 'монстра', 'монстров', 'монстров')))] + ([('Лучший шанс', pct(b[1][2]))] if b else [])
    if pr:
        back = PROPS[n].get('back')
        ways.append('Меняет Обменник: купить 1 Pt стоит %s, за сданную 1 Pt он даёт %s Au.' % (' / '.join(pr), num(back)) if back else 'Продаётся у торговцев: %s.' % ' / '.join(pr))
        stats.append(('Купить', ' / '.join(pr)))
        if back:
            stats.append(('Сдать', num(back) + ' Au'))
    if res.get('places'):
        ways.append('Добывают навыком «%s».' % res['skill'])
        stats.append(('Навык', res['skill']))
    elif res.get('from'):
        ways.append('Делают из сырья: %s.' % ', '.join(res['from'][:2]))
        stats.append(('Навык', res['skill']))
    lv = PROPS[n]['p'].get('Надевается с уровня')
    if lv:
        stats.insert(0, ('С уровня', lv))
    if c[0] == 'goods' and rk and PROPS[n].get('s'):
        ways.append('Носить нельзя, это товар: торговцы дают %s Au, а с навыком «Наценка» больше.' % num(PROPS[n]['s']))
        stats.append(('Продать за', num(PROPS[n]['s']) + ' Au'))
    lead = ' '.join(ways) or 'Предмет игры «%s».' % NAME
    st = ''.join('<div><span>%s</span><b>%s</b></div>' % (e(a), e(v)) for a, v in stats[:4])
    lvl = min_level(n)
    same = sorted((x for x in ALL if x != n and KB.KINDS[x] == KB.KINDS[n]), key=lambda x: (abs(min_level(x) - lvl), x))[:8]
    chips = '<section><h2>Похожие предметы <small><a href="%s">весь раздел</a></small></h2><div class="chips">%s</div></section>' % (sec[0], ''.join(item_link(x) for x in same)) if same else ''
    blocks = [b_lore(n, KB), b_props(n), b_recipe(n, True) if n in RECIPES else '', b_recipe(rk, False) if rk else '', b_use(n), b_drops(n), b_chain(n), b_shops(n), b_uses(n)]
    body = ('<article class="mob">\n<header class="phead"><span class="eyebrow">%s</span><h1>%s</h1>\n<p class="lead">%s</p></header>\n%s\n%s\n'
            '<p class="rep"><button type="button" class="lnk" data-report>Нашли ошибку или знаете больше? Сообщите нам</button></p>\n%s\n</article>') % (
        "<a href='%s'>%s</a>" % (sec[0], e(sec[1])), ico(n, 'ico big') + e(cap(n)), e(lead), '<div class="stats">%s</div>' % st if st else '', '\n'.join(x for x in blocks if x), chips)
    path = '/items/%s/' % ITEM_SLUG[n]
    kind = 'состав и где взять' if c[0] == 'recipe' else 'где взять, рецепт и свойства' if rk else 'где взять и для чего нужен' if c[0] in ('res', 'tool') else 'где взять, цена и свойства'
    desc = '%s в игре «%s». %s' % (cap(n), NAME, lead)
    if len(desc) > 240:
        desc = desc[:237].rsplit(' ', 1)[0] + '…'
    return path, page(path, '%s — %s | %s' % (cap(n), kind, NAME), desc, [('Главная', '/'), ('Предметы', '/items/'), (sec[1], sec[0]), (cap(n), path)], body)


# ---------- каталог ----------
def ways_short(n):
    out = []
    rk = BY_RESULT.get(norm(n)) if n not in RECIPES else None
    if rk:
        out.append('рецепт: %s %d' % (RECIPES[rk]['skill'], RECIPES[rk]['level']))
    if n in DROPS:
        k = len(DROPS[n])
        b = best(DROPS[n])
        out.append('с %d %s%s' % (k, plural(k, 'монстра', 'монстров', 'монстров'), ', до ' + pct(b[1][2]) if b else ''))
    if prices(n):
        out.append('у торговцев: ' + ' / '.join(prices(n)))
    r = RES.get(norm(n)) or {}
    if r.get('places') or r.get('from'):
        out.append(r['skill'])
    return '; '.join(out) or '—'


def catalog():
    secs, chips = [], []
    for c in CATS:
        ns = sorted((n for n in ALL if PROPS[n]['c'] == c[0]), key=lambda n: ((min_level(n) if c[0] in WEAR + ('recipe',) else 0), n.lower()))
        lab = 'Навык' if c[0] == 'recipe' else 'С уровня'
        show = c[0] in WEAR + ('recipe',)
        tr = ''.join("<tr><td data-l='Предмет'>%s</td>%s<td data-l='Где взять'>%s</td></tr>" % (
            item_link(n, True), ("<td class='n' data-l='%s'>%s</td>" % (lab, ('%s %d' % (RECIPES[n]['skill'], RECIPES[n]['level'])) if c[0] == 'recipe' else PROPS[n]['p'].get('Надевается с уровня', '0'))) if show else '',
            e(ways_short(n))) for n in ns)
        chips.append("<a href='#%s'>%s <i>%d</i></a>" % (c[0], c[1], len(ns)))
        secs.append("<section id='%s'><h2>%s <small class='muted'>%d</small></h2><div class='scroll'><table class='stack'><thead><tr><th>Предмет</th>%s<th>Где взять</th></tr></thead><tbody>%s</tbody></table></div></section>" % (
            c[0], c[1], len(ns), "<th class='n'>%s</th>" % lab if show else '', tr))
    total = len(ALL)
    body = ('<header class="phead"><span class="eyebrow">Справочник</span><h1>Все предметы</h1><p class="lead">%d %s: оружие, доспехи, мантии, украшения, рецепты, инструменты, еда и сырьё. '
            'Нажмите на предмет, чтобы узнать, с кого он падает, из чего делается и кто его продаёт.</p></header>\n<div class="chips" style="margin-bottom:28px">%s</div>\n%s') % (
        total, plural(total, 'предмет', 'предмета', 'предметов'), ''.join(chips), ''.join(secs))
    return page('/items/', 'Все предметы игры «%s»: оружие, доспехи, рецепты, ресурсы' % NAME,
                'Справочник предметов игры «%s»: %d предметов. С каких монстров падают и с каким шансом, из чего делаются, кто продаёт и почём.' % (NAME, total),
                [('Главная', '/'), ('Предметы', '/items/')], body)


def build():
    write('/items/', catalog())
    want = {'index.html'}
    for n in ALL:
        path, s = item_page(n)
        write(path, s)
        want.add(ITEM_SLUG[n])
    return want
