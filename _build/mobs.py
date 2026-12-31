#!/usr/bin/env python3
"""Страницы монстров, локаций, редкой добычи и раздел «Инструменты». Данные: assets/db.json."""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import NAME, SITE, e, page, plural, write  # noqa: E402
import items as IT  # noqa: E402

D = IT.D
num, pct, cap = IT.num, IT.pct, IT.cap
SPAWNS = {}
for _sl, _x, _y, _c in json.load(open(os.path.join(IT.ROOT, 'assets/spawns.json'), encoding='utf-8')):
    SPAWNS[_sl] = SPAWNS.get(_sl, 0) + _c
HOME = ('Главная', '/')
REP = '<p class="rep"><button type="button" class="lnk" data-report>Нашли ошибку или знаете больше? Сообщите нам</button></p>'
AGR = ' <span class="agr">агр.</span>'
mobs_w = lambda n: '%d %s' % (n, plural(n, 'вид монстров', 'вида монстров', 'видов монстров'))
trees_w = lambda n: '%s %s' % (num(n), plural(n, 'дерево', 'дерева', 'деревьев'))
mines_w = lambda n: '%d %s' % (n, plural(n, 'рудник', 'рудника', 'рудников'))


# ---------- монстры ----------
def mobs_index():
    tr = ''.join("<tr><td data-l='Монстр'>%s%s</td><td class='n' data-l='Уровень'>%d</td><td class='n' data-l='HP'>%s</td><td class='n' data-l='Опыт'>%s</td><td data-l='Где'>%s</td></tr>" % (
        IT.mob_link(m), AGR if m[3] else '', m[2], num(m[4]), num(m[5]), e(', '.join(l[0] for l in m[6][:2]))) for m in D['m'])
    lo, hi = D['m'][0], D['m'][-1]
    body = ('<header class="phead"><span class="eyebrow">Бестиарий</span><h1>Все монстры</h1><p class="lead">%s, от мышей у городских ворот до стражниц %d уровня. '
            'Нажмите на монстра, чтобы увидеть добычу и места обитания, или откройте <a href="/baza/monstry/">таблицу с боевыми качествами</a>. Пометка «агр.» значит, что он нападает первым.</p></header>\n'
            '<div class="scroll"><table class="stack"><thead><tr><th>Монстр</th><th class=\'n\'>Ур.</th><th class=\'n\'>HP</th><th class=\'n\'>Опыт</th><th>Где обитает</th></tr></thead><tbody>%s</tbody></table></div>') % (
        cap(mobs_w(len(D['m']))), hi[2], tr)
    return page('/mobs/', 'Все монстры игры «%s» — бестиарий: уровни, здоровье, опыт' % NAME,
                'Бестиарий игры «%s»: %s с уровнем, здоровьем, опытом, местами обитания и добычей.' % (NAME, mobs_w(len(D['m']))), [HOME, ('Монстры', '/mobs/')], body)


def mob_page(m):
    import baza as KB
    name, sl, lvl, agr, hp, exp, locs, loot = m
    total = SPAWNS.get(sl, 0)
    where = ', '.join(l[0] for l in locs[:3]) + (' и ещё в %d' % (len(locs) - 3) if len(locs) > 3 else '')
    lead = '%s монстр %d уровня — %s. Живёт в локациях: %s. Всего на карте %d.' % (
        'Агрессивный' if agr else 'Мирный', lvl, 'нападает первым' if agr else 'первым не нападает', where, total)
    if loot:
        rows = sorted(loot, key=lambda x: (x[0] != 'золотые монеты', -(x[2] or 0), x[0]))
        tr = ''.join("<tr><td>%s</td><td class='n'>%s</td><td class='n'>%s</td></tr>" % (IT.item_link(x[0]), e(x[1]), pct(x[2])) for x in rows)
        lt = "<table><thead><tr><th>Предмет</th><th class='n'>Кол-во</th><th class='n'>Шанс</th></tr></thead><tbody>%s</tbody></table>" % tr
    else:
        lt = '<p class="muted">С него ничего не падает, только опыт.</p>'
    ll = ''.join("<li>%s <span class='muted'>— %d шт.</span></li>" % (IT.loc_link(l), l[2]) for l in locs)
    near = sorted((x for x in D['m'] if x is not m), key=lambda x: (abs(x[2] - lvl), x[2]))[:6]
    body = ('<article class="mob">\n<header class="phead"><span class="eyebrow">Бестиарий</span><h1>%s%s</h1>\n<p class="lead">%s</p></header>\n'
            '<div class="stats">\n  <div><span>Уровень</span><b>%d</b></div>\n  <div><span>Здоровье</span><b>%s</b></div>\n  <div><span>Опыт</span><b>%s</b></div>\n'
            '  <div><span>Поведение</span><b%s>%s</b></div>\n</div>\n%s\n<div class="cols">\n<section><h2>Добыча</h2>%s</section>\n'
            "<section><h2>Где обитает</h2><ul class='list'>%s</ul><p><a class=\"btn\" href=\"/map/#mob=%s\">Показать на карте</a> <a class=\"btn\" href=\"/sravnenie/?m=%s\">Сравнить</a></p></section>\n</div>\n%s\n"
            '<section><h2>Монстры похожего уровня</h2><div class="chips">%s</div></section>\n</article>') % (
        IT.mob_ico(sl, 'ico big'), e(name), e(lead), lvl, num(hp), num(exp), ' class="agr"' if agr else '', 'Агрессивный' if agr else 'Мирный', KB.mob_block(sl), lt, ll, sl, sl, REP,
        ''.join("<a href='/mobs/%s/'>%s%s <i>%d ур.</i></a>" % (x[1], IT.mob_ico(x[1]), e(x[0]), x[2]) for x in near))
    top = [x[0] for x in sorted(loot, key=lambda x: (not x[0].startswith('рецепт'), x[2] or 0)) if x[0] != 'золотые монеты'][:4]
    desc = '%s в игре «%s»: %d уровень, %s HP, %s. Где обитает: %s.%s' % (name, NAME, lvl, num(hp), 'агрессивный' if agr else 'мирный', ', '.join(l[0] for l in locs[:3]),
                                                                      ' Добыча: %s.' % ', '.join(top) if top else '')
    path = '/mobs/%s/' % sl
    return path, page(path, '%s — монстр %d уровня: здоровье, добыча, где найти | %s' % (name, lvl, NAME), desc, [HOME, ('Монстры', '/mobs/'), (name, path)], body,
                      SITE + '/img/og/mobs/%s.jpg' % sl)


# ---------- локации ----------
def loc_info(l):
    ms = sorted(((m, x[2]) for m in D['m'] for x in m[6] if x[1] == l[1]), key=lambda z: z[0][2])
    res = {k: [(r[0], r[2], x[2]) for r in D['r'] if r[1] == k for x in r[3] if x[1] == l[1]] for k in ('Дерево', 'Рудник')}
    return ms, res['Дерево'], res['Рудник']


def locs_index():
    secs = ''
    for kind, title in [('Город', 'Города'), ('Замок', 'Замки'), ('Локация', 'Локации')]:
        ls = sorted((l for l in D['l'] if l[2] == kind), key=lambda l: l[0])
        cards = ''
        for l in ls:
            ms, tr, mi = loc_info(l)
            bits = ([mobs_w(len(ms))] if ms else ['без монстров']) + ([trees_w(sum(x[2] for x in tr))] if tr else []) + ([mines_w(sum(x[2] for x in mi))] if mi else [])
            cards += "<a class='lcard' href='/locations/%s/'><b>%s</b><span>%s</span></a>" % (l[1], e(l[0]), ' · '.join(bits))
        secs += "<section><h2>%s</h2><div class='cards'>%s</div></section>" % (title, cards)
    n = len(D['l'])
    body = ('<header class="phead"><span class="eyebrow">Карта мира</span><h1>Города, замки и локации</h1><p class="lead">%d %s на карте. В каждом — список монстров, деревьев и рудников.</p></header>%s') % (
        n, plural(n, 'место', 'места', 'мест'), secs)
    return page('/locations/', 'Локации игры «%s» — города, замки и земли: монстры и ресурсы' % NAME,
                'Все города, замки и локации игры «%s»: какие монстры там живут, где растут деревья и есть рудники.' % NAME, [HOME, ('Локации', '/locations/')], body)


def loc_page(l):
    import baza as KB
    folk = KB.residents(l)
    live = '<section><h2>Жители</h2>%s</section>' % KB.simple_table(['Кто', 'Координаты', 'Чем поможет'], [[KB.npc_link(n), ', '.join(KB.xy(*p) for p in at), e(KB.ABOUT[n][0])] for n, at in folk]) if folk else ''
    ms, tr, mi = loc_info(l)
    nt, nm = sum(x[2] for x in tr), sum(x[2] for x in mi)
    bits = []
    if ms:
        a, b = ms[0][0][2], ms[-1][0][2]
        bits.append('монстры %s уровня (%s)' % (str(a) if a == b else '%d–%d' % (a, b), ', '.join(m[0] for m, _ in ms[:3])))
    if nt:
        bits.append(trees_w(nt))
    if nm:
        bits.append(mines_w(nm))
    lead = cap('; '.join(bits)) + '.' if bits else 'Мирное место без монстров, деревьев и рудников.'
    rt = lambda t, rows: "<section><h2>%s</h2><table><thead><tr><th>%s</th><th class='n'>Навык</th><th class='n'>Шт.</th></tr></thead><tbody>%s</tbody></table></section>" % (
        t, 'Дерево' if t == 'Деревья' else 'Рудник', ''.join("<tr><td><a href='/gde-dobyt/?q=%s'>%s</a></td><td class='n'>%d</td><td class='n'>%d</td></tr>" % (IT.quote(a), e(cap(a)), b, c) for a, b, c in sorted(rows, key=lambda z: z[1]))) if rows else ''
    mt = ("<section><h2>Монстры</h2><table><thead><tr><th>Монстр</th><th class='n'>Ур.</th><th class='n'>HP</th><th class='n'>На карте</th></tr></thead><tbody>%s</tbody></table></section>" % ''.join(
        "<tr><td>%s%s</td><td class='n'>%d</td><td class='n'>%s</td><td class='n'>%d</td></tr>" % (IT.mob_link(m), AGR if m[3] else '', m[2], num(m[4]), c) for m, c in ms)) if ms else ''
    two = rt('Деревья', tr) + rt('Рудники', mi)
    body = ('<article class="loc">\n<header class="phead"><span class="eyebrow">%s</span><h1>%s</h1>\n<p class="lead">%s</p></header>\n<div class="stats">\n'
            '  <div><span>Тип</span><b>%s</b></div>\n  <div><span>Видов монстров</span><b>%d</b></div>\n  <div><span>Деревьев</span><b>%s</b></div>\n  <div><span>Рудников</span><b>%d</b></div>\n</div>\n%s\n%s\n'
            '<section><h2>На карте</h2><p>Координаты: от %d, %d до %d, %d — так же, как на мини-карте в игре. Монстры, деревья и рудники за границами отнесены к ближайшей локации.</p>'
            '<p><a class="btn hot" href="/map/#b=%d,%d,%d,%d">Показать локацию на карте</a></p></section>\n%s\n</article>') % (
        l[2], e(l[0]), e(lead), l[2], len(ms), num(nt), nm, live + mt, ('<div class="cols">%s</div>' % two) if tr and mi else two, *l[3:7], *l[3:7], REP)
    path = '/locations/%s/' % l[1]
    return path, page(path, '%s — %s: монстры, деревья, рудники | %s' % (l[0], l[2].lower(), NAME), '%s, %s в игре «%s». %s Координаты и карта.' % (l[0], l[2].lower(), NAME, lead),
                      [HOME, ('Локации', '/locations/'), (l[0], path)], body, SITE + '/img/og/locations/%s.jpg' % l[1])


# ---------- редкая добыча ----------
def rare():
    rows = [(IT.best(v), n, v) for n, v in IT.DROPS.items()]
    rows = [x for x in rows if x[0] and x[0][1][2] < 1]
    secs = ''
    for title, lo, hi, op in [('Легендарная редкость', 0, .005, 1), ('Очень редко', .005, .01, 1), ('Редко', .01, .05, 1), ('Нечасто', .05, .1, 0), ('Чуть чаще', .1, .999, 0)]:
        rs = sorted((x for x in rows if lo < x[0][1][2] <= hi), key=lambda x: (x[0][1][2], x[1].lower()))
        if not rs:
            continue
        tr = ''
        for b, n, v in rs:
            ms = IT.sort_rows(v)
            tr += "<tr><td data-l='Предмет'>%s</td><td class='n' data-l='Шанс'>%s</td><td class='n' data-l='Примерно'>%s</td><td data-l='С кого'>%s</td></tr>" % (
                IT.item_link(n), pct(b[1][2]), IT.one_in(b[1][2]), ', '.join("%s <span class='muted'>%d ур.</span>" % (IT.mob_link(m), m[2]) for m, _ in ms[:3]) + (" <span class='muted'>и ещё %d</span>" % (len(ms) - 3) if len(ms) > 3 else ''))
        h = "<h2>%s <small class='muted'>%s · %d %s</small></h2>" % (title, 'шанс до ' + pct(hi) if hi < .9 else 'шанс меньше 1%', len(rs), plural(len(rs), 'предмет', 'предмета', 'предметов'))
        t = "<div class='scroll'><table class='stack'><thead><tr><th>Предмет</th><th class='n'>Шанс</th><th class='n'>Примерно</th><th>С кого падает</th></tr></thead><tbody>%s</tbody></table></div>" % tr
        secs += "<section class='rare'>%s</section>" % (h + t if op else '<details><summary>%s</summary>%s</details>' % (h, t))
    body = ('<header class="phead"><span class="eyebrow">Для охотников за удачей</span><h1>Самая редкая добыча</h1><p class="lead">Предметы, которые падают реже чем в одном случае из ста. '
            '«Примерно» — сколько монстров в среднем нужно победить, чтобы выпал один.</p></header>\n%s<p class="muted small">У разных монстров шанс бывает разным, в таблице указан лучший. Вся добыча есть на странице каждого монстра.</p>') % secs
    return page('/redkaya-dobycha/', 'Самая редкая добыча в игре «%s» — шансы и с кого падает' % NAME,
                'Самые редкие предметы игры «%s»: %d %s с шансом меньше 1%%, с каких монстров падают и скольких нужно победить.' % (NAME, len(rows), plural(len(rows), 'предмет', 'предмета', 'предметов')),
                [HOME, ('Инструменты', '/tools/'), ('Редкая добыча', '/redkaya-dobycha/')], body)


# ---------- инструменты ----------
TOOLS = [
    ('/baza/', 'База знаний', 'Правила игры, все вещи по разделам, жители, задания и ответы на вопросы.'),
    ('/items/', 'Все предметы', 'Оружие, доспехи, рецепты, инструменты и ресурсы: где взять и сколько стоит.'),
    ('/umeniya/', 'Навыки', 'Что даёт каждый из 19 навыков, как его качать и как устроена «Башня».'),
    ('/magiya/', 'Магия', 'Все 80 заклинаний: уровень, мана, время чтения и действие.'),
    ('/kalkulyator/', 'Калькулятор крафта', 'Весь путь от руды, брёвен и шкур до готовой вещи: сколько сырья, инструменты, навыки.'),
    ('/recepty/', 'Рецепты', 'Все рецепты: что получается, состав и где взять.'),
    ('/gde-dobyt/', 'Где добыть?', 'С каких монстров падает предмет и где растут нужные деревья и рудники.'),
    ('/kogo-bit/', 'Кого бить на моём уровне', 'Монстры для прокачки, отсортированные по опыту за единицу здоровья.'),
    ('/remesla/', 'Рубка и руда', 'Какие деревья и рудники доступны с твоим навыком и где их искать.'),
    ('/sravnenie/', 'Сравнение монстров', 'До трёх монстров рядом: здоровье, опыт, места и добыча.'),
    ('/redkaya-dobycha/', 'Самая редкая добыча', 'Предметы с шансом меньше 1% и монстры, с которых они падают.'),
    ('/3d/', 'Инструменты для 3D', 'Вещи и цены, лавки, монстры, карта, умения, примерочная и ремесло 3D-версии.'),
    ('/map/', 'Карта ресурсов и монстров', 'Интерактивная карта мира со всеми монстрами, деревьями и рудниками.'),
]


def tools_index():
    body = ('<header class="phead"><span class="eyebrow">Для игроков</span><h1>Инструменты</h1><p class="lead">Быстрые ответы на частые вопросы в игре. Ещё есть поиск по всему сайту — кнопка с лупой вверху или клавиша «/».</p></header>'
            '<div class="cards tcards">%s</div>') % ''.join("<a class='lcard' href='%s'><b>%s</b><span>%s</span></a>" % (u, e(t), e(s)) for u, t, s in TOOLS)
    return page('/tools/', 'Инструменты для игроков «%s» — поиск добычи, прокачка, крафт' % NAME,
                'Полезные инструменты для игроков «%s»: где добыть предмет, кого бить на своём уровне, калькулятор крафта, заклинания и карта мира.' % NAME, [HOME, ('Инструменты', '/tools/')], body)


JS_TOOLS = [
    ('/gde-dobyt/', 'loot', 'Где добыть', 'Где добыть?', 'Напиши название предмета, дерева или рудника. Покажем, с каких монстров он падает, с каким шансом и где их искать.',
     'Где добыть предмет в игре «%s» — поиск по добыче и ресурсам' % NAME, 'Поиск по добыче в игре «%s»: с каких монстров падает предмет, шанс выпадения, где растут деревья и стоят рудники.' % NAME,
     'Здесь добыча всех монстров и все деревья и рудники с карты мира. Если вещи нет в списке, её делают по рецепту или продают торговцы: смотрите <a href="/items/">справочник предметов</a>.'),
    ('/kogo-bit/', 'level', 'Кого бить', 'Кого бить на моём уровне', 'Укажи свой уровень — подберём монстров рядом с ним и покажем, кто даёт больше опыта за удар.',
     'Кого бить на моём уровне — подбор монстров для прокачки | %s' % NAME, 'Подбор монстров для прокачки в игре «%s»: введи уровень и получи список монстров, отсортированный по опыту за единицу здоровья.' % NAME,
     '<b>Выгода</b> — сколько опыта даёт монстр на одну единицу его здоровья. Чем выше, тем быстрее идёт прокачка. Агрессивные монстры нападают первыми, их можно скрыть.'),
    ('/sravnenie/', 'compare', 'Сравнение', 'Сравнение монстров', 'Выбери до трёх монстров — увидишь их рядом: здоровье, опыт, где живут и что с них падает.',
     'Сравнение монстров игры «%s» — здоровье, опыт, добыча рядом' % NAME, 'Сравни двух-трёх монстров игры «%s»: уровень, здоровье, опыт, выгоду для прокачки, места обитания и добычу в одной таблице.' % NAME,
     'Ссылку на сравнение можно скопировать и отправить другу: выбранные монстры сохраняются в адресе страницы.'),
    ('/remesla/', 'craft', 'Рубка и руда', 'Рубка леса и добыча руды', 'Укажи свои навыки «Рубка леса» и «Горные работы» — покажем, что уже можно добывать, где это искать и что откроется следующим.',
     'Рубка леса и добыча руды в игре «%s» — что доступно с твоим навыком' % NAME, 'Рубка леса и добыча руды в игре «%s»: введи свой навык и узнай, какие деревья и рудники уже доступны, где их искать и что откроется дальше.' % NAME,
     'Количество — сколько деревьев или рудников этого вида стоит в локации. Инструменты для каждого дерева и рудника указаны на <a href="/map/">карте</a>.'),
]


def js_tool(t):
    path, code, crumb, h1, lead, title, desc, note = t
    body = ('<header class="phead"><span class="eyebrow">Инструмент</span><h1>%s</h1><p class="lead">%s</p></header>\n<div class="tool" data-tool="%s"><p class="muted">Загружаю данные…</p></div>\n'
            '<noscript><p>Для работы инструмента включите JavaScript. Все данные также есть в <a href="/mobs/">бестиарии</a> и <a href="/locations/">списке локаций</a>.</p></noscript>\n'
            '<section class="seo muted"><p>%s</p></section>\n%s') % (h1, lead, code, note, REP)
    return page(path, title, desc, [HOME, ('Инструменты', '/tools/'), (crumb, path)], body)


def build():
    write('/mobs/', mobs_index())
    write('/locations/', locs_index())
    for m in D['m']:
        write(*mob_page(m))
    for l in D['l']:
        write(*loc_page(l))
    write('/redkaya-dobycha/', rare())
    write('/tools/', tools_index())
    for t in JS_TOOLS:
        write(t[0], js_tool(t))
