#!/usr/bin/env python3
"""Рецепты /recepty/, калькулятор /kalkulyator/, навыки /umeniya/, магия /magiya/, офлайн-страница и страница 404."""
import json, os, re, sys
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import NAME, ROOT, V, e, page, plural, write  # noqa: E402
import items as IT  # noqa: E402

HOME = ('Главная', '/')
TOOLS = ('Инструменты', '/tools/')
GROUPS = [('weapon', 'Оружие, стрелы и щиты'), ('armor', 'Доспехи, мантии и украшения'), ('repair', 'Починка снаряжения'), ('goods', 'Изделия на продажу')]


SORT_JS = """<script>
(function () {
  var box = document.getElementById('rsort'); if (!box) return;
  var q = box.querySelector('[name=q]'), sk = box.querySelector('[name=skill]'), so = box.querySelector('[name=sort]'), cnt = document.getElementById('rcount');
  var secs = [].slice.call(document.querySelectorAll('.rsec'));
  var KEYS = { lvl: ['lvl', 1], name: ['name', 1], res: ['res', 1], lvld: ['lvl', -1] };
  function val(tr, k) { var v = tr.dataset[k]; return k === 'lvl' ? +v : v; }
  function cmp(k, dir) { return function (a, b) { var x = val(a, k), y = val(b, k); var r = typeof x === 'number' ? x - y : x.localeCompare(y, 'ru'); return r * dir || a.dataset.name.localeCompare(b.dataset.name, 'ru'); }; }
  function norm(t) { return t.toLowerCase().replace(/ё/g, 'е'); }
  function go() {
    var k = KEYS[so.value] || KEYS.lvl, text = norm(q.value.trim()), s = sk.value, shown = 0;
    secs.forEach(function (sec) {
      var tb = sec.querySelector('tbody'), rows = [].slice.call(tb.rows), vis = 0;
      rows.sort(cmp(k[0], k[1])).forEach(function (tr) {
        var ok = (!s || tr.dataset.skill === s) && (!text || tr.dataset.text.indexOf(text) >= 0);
        tr.hidden = !ok; if (ok) vis++; tb.appendChild(tr);
      });
      sec.hidden = !vis; sec.querySelector('h2 small').textContent = vis; shown += vis;
      sec.querySelectorAll('th[data-k]').forEach(function (th) { th.setAttribute('aria-sort', th.dataset.k === so.value || (th.dataset.k === 'lvl' && so.value === 'lvld') ? (k[1] > 0 ? 'ascending' : 'descending') : 'none'); });
    });
    cnt.textContent = shown ? 'Показано: ' + shown : 'Ничего не нашлось — попробуйте другое название или навык';
    try { var u = new URL(location.href); ['q', 'skill', 'sort'].forEach(function (n) { var v = n === 'q' ? q.value.trim() : n === 'skill' ? s : so.value; if (v && !(n === 'sort' && v === 'lvl')) u.searchParams.set(n, v); else u.searchParams.delete(n); }); history.replaceState(null, '', u); } catch (e) {}
  }
  document.querySelectorAll('.rsec th[data-k]').forEach(function (th) {
    th.tabIndex = 0;
    function click() { var k = th.dataset.k; so.value = k === 'lvl' && so.value === 'lvl' ? 'lvld' : k; go(); }
    th.addEventListener('click', click); th.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); click(); } });
  });
  var P = new URLSearchParams(location.search);
  if (P.get('q')) q.value = P.get('q'); if (P.get('skill')) sk.value = P.get('skill'); if (P.get('sort')) so.value = P.get('sort');
  q.addEventListener('input', go); sk.addEventListener('change', go); so.addEventListener('change', go);
  box.hidden = false; go();
})();
</script>"""

SORT_CSS = ('<style>.rsec th[data-k]{cursor:pointer;user-select:none;white-space:nowrap}.rsec th[data-k]:hover{color:var(--ink)}'
            '.rsec th[data-k]::after{content:" ↕";opacity:.35}.rsec th[aria-sort=ascending]::after{content:" ↑";opacity:1;color:var(--red2)}'
            '.rsec th[aria-sort=descending]::after{content:" ↓";opacity:1;color:var(--red2)}#rcount{margin:-4px 0 18px}</style>')


def recipes_page():
    rec = IT.RECIPES
    skills = sorted({r['skill'] for r in rec.values()})
    secs = []
    for gk, gt in GROUPS:
        ns = sorted((n for n in rec if rec[n]['group'] == gk), key=lambda n: (rec[n]['level'], n.lower()))
        rows = []
        for n in ns:
            r = rec[n]
            res = r['result'] if gk != 'repair' else IT.bare(n)
            got = (IT.item_link(res, True) if gk != 'repair' else e(IT.cap(res))) + (' × %s' % IT.num(r['count']) if r['count'] > 1 else '')
            text = IT.norm(' '.join([n, res, r['skill']] + [x[0] for x in r['ingredients']]))
            src = []
            if n in IT.DROPS:
                c = len(IT.DROPS[n])
                src.append("<a href='/items/%s/'>%d %s</a>" % (IT.ITEM_SLUG[n], c, plural(c, 'монстр', 'монстра', 'монстров')))
            if IT.prices(n):
                src.append('торговцы, ' + e(' / '.join(IT.prices(n))))
            rows.append('<tr data-name="%s" data-res="%s" data-skill="%s" data-lvl="%d" data-text="%s">' % (e(IT.bare(n).lower()), e(res.lower()), e(r['skill']), r['level'], e(text))
                        + "<td data-l='Получается'>%s<br><a class='calc-l' href='/items/%s/'>рецепт</a> · <a class='calc-l' href='/kalkulyator/?i=%s'>посчитать сырьё</a></td><td data-l='Навык'><span class='nl'>%s&nbsp;·&nbsp;%d</span></td>"
                          "<td data-l='Состав'>%s<br><small class='muted'>%s; %s</small></td><td data-l='Где взять'>%s</td></tr>" % (
                              got, IT.ITEM_SLUG[n], quote(n), IT.skill_link(r['skill']), r['level'], IT.ingr_html(r), e(', '.join(r['tools'])), e(re.sub(r'\s*\(.*\)', '', r['station'])), '<br>'.join(src) or '—'))
        secs.append("<section class='rsec' id='%s'><h2>%s <small class='muted'>%d</small></h2><div class='scroll'><table class='stack'><thead><tr>"
                    "<th data-k='res'>Получается</th><th data-k='lvl'>Навык</th><th>Состав</th><th>Рецепт у кого</th></tr></thead><tbody>%s</tbody></table></div></section>" % (gk, gt, len(ns), ''.join(rows)))
    bar = ('<div class="tbar" id="rsort" hidden>'
           '<label class="fld grow"><span>Поиск</span><input type="search" name="q" placeholder="Предмет или ингредиент" autocomplete="off"></label>'
           '<label class="fld"><span>Навык</span><select name="skill"><option value="">Все</option>%s</select></label>'
           '<label class="fld"><span>Сортировка</span><select name="sort">'
           '<option value="lvl">Сначала простые</option><option value="lvld">Сначала сложные</option><option value="res">По названию</option></select></label></div>'
           '<p class="muted" id="rcount" aria-live="polite"></p>') % ''.join('<option>%s</option>' % e(x) for x in skills)
    total = len(rec)
    lead = ('%d %s: что получается, из чего, каким навыком и где взять сам рецепт. Отфильтруйте по навыку или найдите нужный ингредиент.' % (total, plural(total, 'рецепт', 'рецепта', 'рецептов')))
    body = '<header class="phead"><span class="eyebrow">Ремёсла</span><h1>Рецепты</h1><p class="lead">%s</p></header>\n%s%s\n%s\n%s' % (e(lead), SORT_CSS, bar, ''.join(secs), SORT_JS)
    return page('/recepty/', 'Рецепты игры «%s» — что из чего делается и где взять рецепт' % NAME,
                'Все %d рецептов игры «%s»: мечи, луки, посохи, доспехи, мантии, украшения, стрелы и починка. Состав, навык и с кого падает рецепт.' % (total, NAME),
                [HOME, TOOLS, ('Рецепты', '/recepty/')], body)


# ---------- навыки ----------
KILL = 'Растёт за убитых монстров.'
SKILLS = [
    ('Боевые навыки', [
        ('vit', 'Живучесть', 'Запас здоровья.', KILL, 'Нужна всем: воину, лучнику и магу.'),
        ('str', 'Сила', 'Урон в ближнем бою. Очень большая Сила с артефактами пробивает уворот и блок других игроков.', KILL + ' Ещё растёт, когда рубишь лес и добываешь руду.', 'Главный навык воина. На выстрелы не влияет.'),
        ('dex', 'Ловкость', 'Критические удары и уворот.', KILL + ' За убитых магией не растёт.', 'Увернуться труднее от врага с высокой Атакой. В бою с игроком помогает и против стрел, а очень высокая ещё и пробивает чужой уворот и блок.'),
        ('atk', 'Атака', 'Точность в ближнем бою: мешает врагу увернуться и заблокировать удар.', KILL, 'На силу удара не влияет, только на попадание.'),
        ('def', 'Защита', 'Шанс заблокировать удар.', KILL, 'Блокировать труднее врага с высокой Атакой.'),
        ('bow', 'Стрельба', 'Точность и урон выстрелов из лука. Высокая Стрельба пробивает уворот других игроков и защиту их вещей от стрел.', 'Растёт за монстров, убитых из лука.', 'Нужны лук и подходящие стрелы, они надеваются вместо щита.'),
    ]),
    ('Магия', [
        ('int', 'Интеллект', 'От него зависит, попадёт ли заклинание по цели. Ещё он увеличивает запас маны и быстрее её восстанавливает.', 'Растёт за монстров, убитых заклинаниями.', 'Шанс попасть повышает и посох. Против сильных амулетов нужны и Интеллект, и хороший посох.'),
        ('nat', 'Магия стихий', 'Вода, огонь, воздух и земля: урон, защита и ослабление врага.', 'Растёт за монстров, убитых заклинаниями.', "<a href='/magiya/#nat'>Заклинания стихий</a>"),
        ('light', 'Магия света', 'Лечение, мана и усиление себя и союзников.', 'Растёт за монстров, убитых заклинаниями.', "<a href='/magiya/#light'>Заклинания света</a>"),
        ('chaos', 'Магия хаоса', 'Проклятия и урон: ослабляет врага.', 'Растёт за монстров, убитых заклинаниями.', "<a href='/magiya/#chaos'>Заклинания хаоса</a>"),
    ]),
    ('Добыча и ремёсла', [
        ('lumb', 'Рубка леса', 'Какие деревья можно рубить. Инструмент — топор.', 'Растёт, когда рубишь деревья.', 'Кедр — с нуля, сосна — с 6, бук — с 11, дуб — с 16, ясень — с 21.'),
        ('min', 'Горные работы', 'В каких рудниках можно добывать руду. Инструмент — кирка для своей руды.', 'Растёт, когда добываешь руду.', 'Медь — с нуля, олово — с 6, железо — с 11, уголь — с 16, титан — с 21, кристаллы — с 22.'),
        ('refin', 'Плавильщик', 'Какие слитки можно выплавить. Инструмент — тигель, место — наковальня.', 'Растёт с каждой плавкой.', 'Медь — с нуля, бронза — с 5, железо — с 10, сталь — с 15, титан — с 20.'),
        ('bs', 'Кузнец', 'Мечи, доспехи, шлемы, амулеты и кольца. Инструмент — молот, место — наковальня.', 'Растёт с каждой сделанной вещью.', ''),
        ('carp', 'Плотник', 'Доски, щиты, луки, стрелы и посохи. Инструменты — пила и рубанок, место — деревообрабатывающий станок.', 'Растёт с каждой доской и вещью.', 'Кедровые доски — с нуля, сосна — с 4, бук — с 8, дуб — с 12, ясень — с 18.'),
        ('tan', 'Кожевник', 'Какую кожу можно выделать из шкур. Инструмент — скребок, место — кожевенный станок, для всех кож, кроме крысиной, нужно ещё дубильное вещество.', 'Растёт с каждой выделанной кожей.', 'Крысиная — с нуля, волчья — с 5, медвежья — с 10, гоблинская — с 13.'),
        ('tai', 'Портной', 'Одежда, обувь, плащи, мантии и пояса. Инструмент — игла, место — кожевенный станок.', 'Растёт с каждой сшитой вещью.', ''),
    ]),
    ('Торговля', [
        ('disc', 'Скидка', 'Снижает цены торговцев.', 'Растёт от покупок у торговцев.', 'Действует только на золото, цены в платине у всех одинаковые.'),
        ('over', 'Наценка', 'Торговцы платят за вещи больше.', 'Растёт от продаж торговцам.', 'На сделки с игроками и на Брокера не влияет.'),
    ]),
]
SKILL_RECIPES = {'bs': 'Кузнец', 'carp': 'Плотник', 'tai': 'Портной'}


# Умения воина: имя, навык, уровень, мана и перезарядка — из игры (data/abilities.json), текст — здесь
ABIL = json.load(open(os.path.join(ROOT, '_build/data/abilities.json'), encoding='utf-8'))
ABIL_TEXT = {
    'wind': 'Сразу восстанавливает немного здоровья.',
    'steel': 'На 15 секунд заметно снижает урон, который ты получаешь.',
    'power': 'Следующий удар или выстрел бьёт намного сильнее. Если промахнёшься, умение потратится.',
    'stone': 'Бросок камня в цель на расстоянии. Наносит небольшой урон и снимает с цели «Уворот».',
    'crit': 'Повышает шанс, что следующий удар будет критическим.',
    'poison': 'Яд держится на оружии до минуты. Первый критический удар отравляет цель, и она какое-то время теряет здоровье.',
    'aim': 'Помогает попасть по врагу, который уворачивается и блокирует. Действует до первого попадания.',
    'dodge': 'Следующий удар врага пройдёт мимо.',
}


def warrior():
    names = {a: n for _, rows in SKILLS for a, n, *_ in rows}
    order = [a for a, *_ in SKILLS[0][1]]
    rows = sorted(ABIL.items(), key=lambda x: (order.index(x[1]['skill'].lower()), x[1]['lvl']))
    tr = ''.join("<tr id='%s'><td data-l='Умение'><img class=\"ico\" src=\"/img/abil/%s.png\" width=\"36\" height=\"36\" alt=\"\" loading=\"lazy\"><b>%s</b></td><td data-l='Открывается'><a href='#%s'>%s</a> с %d уровня</td><td class='n' data-l='Мана'>%s</td><td class='n' data-l='Перезарядка'>%s</td><td data-l='Действие'>%s</td></tr>" % (
        k, k, e(a['name']), a['skill'].lower(), names[a['skill'].lower()], a['lvl'], ('от %d' if k == 'wind' else '%d') % a['mp'], '%d с' % a['cd'] if a['cd'] else '—', e(ABIL_TEXT[k])) for k, a in rows)
    return ("<section id='umeniya-voina'><h2>Умения воина</h2><p>Открываются сами, когда боевой навык дорастает до нужного уровня. В игре они лежат в окне «Способности» (кнопка в меню или клавиша K), оттуда умение ставят на панель.</p>"
            "<div class='scroll'><table class='stack'><thead><tr><th>Умение</th><th>Навык и уровень</th><th class='n'>Мана</th><th class='n'>Перезарядка</th><th>Что делает</th></tr></thead><tbody>%s</tbody></table></div></section>") % tr


def skills_page():
    secs = []
    total = sum(len(r) for _, r in SKILLS)
    for title, rows in SKILLS:
        tr = []
        for a, name, what, grow, note in rows:
            extra = [note if note.startswith('<a') else e(note)] if note else []
            if a in SKILL_RECIPES:
                extra.append("<a href='/recepty/?skill=%s'>Рецепты навыка</a>" % quote(SKILL_RECIPES[a]))
            tr.append("<tr id='%s'><td data-l='Навык'><b>%s</b></td><td data-l='Что даёт'>%s</td><td data-l='Как растёт'>%s</td><td data-l='Важно'>%s</td></tr>" % (
                a, e(name), e(what), e(grow), '<br>'.join(extra) or '<span class="muted">—</span>'))
        secs.append("<section><h2>%s</h2><div class='scroll'><table class='stack'><thead><tr><th>Навык</th><th>Что даёт</th><th>Как растёт</th><th>Важно знать</th></tr></thead><tbody>%s</tbody></table></div></section>" % (e(title), ''.join(tr)))
    tower = ('<section id="bashnya"><h2>«Башня»: сколько навыков можно прокачать</h2>'
             '<p>Развить всё до предела нельзя. Ступени: 5 — новичок, 10 — любитель, 15 — профессионал, 20 — мастер, 25 — грандмастер, 30 — великий, 35 — именитый.</p>'
             '<ul class="nlist"><li>До 5 уровня можно поднять все навыки.</li><li>До 10 — не больше шести.</li><li>До 15 — не больше четырёх.</li>'
             '<li>До 20 — не больше двух.</li><li>До 25, 30 и 35 — только один.</li></ul>'
             '<p>Когда навык доходит до ступени, он закрывается на замок. Открыть следующую ступень помогает Тренер навыков. '
             'Если навык оказался лишним, его понижают свитком уменьшения: их продают Торговцы свитками.</p>'
             '<p><b>Совет.</b> Опыт за убитого монстра делится между открытыми боевыми навыками. Закройте на замок те, что вам не нужны, и главные пойдут быстрее.</p></section>')
    secs.insert(1, warrior())
    body = ('<header class="phead"><span class="eyebrow">Персонаж</span><h1>Навыки</h1><p class="lead">Готовых классов в игре нет: героя определяют навыки, а их %d. '
            'Здесь — что каждый даёт, как растёт и что важно знать.</p></header>\n<div class="chips" style="margin-bottom:28px">%s<a href="#umeniya-voina">Умения воина</a><a href="#bashnya">«Башня»</a></div>%s%s') % (
        total, ''.join('<a href="#%s">%s</a>' % (rows[0][0], e(t)) for t, rows in SKILLS), ''.join(secs), tower)
    return page('/umeniya/', 'Навыки игры «%s» — боевые, магия, ремёсла, торговля и «Башня»' % NAME,
                'Все %d навыков игры «%s»: что дают Сила, Ловкость, Стрельба, Интеллект, школы магии, ремёсла и торговля, как их качать и как устроена «Башня».' % (total, NAME),
                [HOME, TOOLS, ('Навыки', '/umeniya/')], body)


# ---------- магия ----------
SPELLS = json.load(open(os.path.join(ROOT, 'assets/spells.json'), encoding='utf-8'))
SCHOOLS = [('water', 'Вода', 'nat'), ('fire', 'Огонь', ''), ('air', 'Воздух', ''), ('earth', 'Земля', ''), ('light', 'Свет', 'light'), ('chaos', 'Хаос', 'chaos')]
TARGET = {0: 'на себя', 1: 'на врага', 2: 'на врага-игрока', 3: 'на себя или союзника', 4: 'на себя и союзников рядом', 5: 'на врага и всех рядом с ним'}


def say(d):
    """Описания заклинаний в игре написаны её старым языком, здесь — обычными словами."""
    for a, b in [(r', массовое$', ''), (r'\bскиллов\b', 'навыков'), (r'\bскиллы\b', 'навыки'), (r'\bскилла\b', 'навыка'), (r'линейку здоровья', 'здоровье'),
                 (r'\bхп\b', 'здоровья'), (r'\bмп\b', 'маны'), (r'Наносит повреждения противнику в размере (\d+) здоровья', r'Урон \1'), (r'(Урон \d+), монстрам (\d+) здоровья', r'\1, по монстрам \2'),
                 (r'здоровье на (\d+) здоровья', r'здоровье на \1'), (r'запас маны на (\d+) маны', r'ману на \1'), (r'значение здоровья и количество маны на (\d+) пунктов', r'здоровье и ману на \1'),
                 (r'значение навыка (\w+) (и магии Света )?', lambda m: 'навык %s %s' % (m.group(1), 'и Магию света ' if m.group(2) else '')), (r'значение навыков', 'навыки'), (r'значение всех боевых навыков', 'все боевые навыки'),
                 (r'значение всех магических и боевых навыков', 'все магические и боевые навыки'), (r'здоровье до ее максимального значения', 'всё здоровье'), (r'максимального значени[ея]', 'наибольшего запаса'),
                 (r'значение брони', 'броню'), (r'значение защиты', 'защиту'), (r'уровень защиты', 'защиту'), (r'удара\s*/\s*заклинания', 'удара и заклинания'), (r'удар/заклинание', 'удар и заклинание'), (r'сблокировать', 'заблокировать'),
                 (r'на 1 значение', 'на 1'), (r'Наносит повреждения противнику в размере', 'Урон в размере'), (r'Игрок кастует два случайных', 'Читает два случайных'), (r'Стихийной магии', 'стихий'), (r'время каста заклинаний противником', 'время чтения заклинаний противника'),
                 (r'значение ловкости противника', 'Ловкость противника'), (r'равный', 'в размере'), (r'количества маны', 'маны')]:
        d = re.sub(a, b, d)
    return d.strip().rstrip('.')


def magic_page():
    f = lambda x: ('%g' % x).replace('.', ',')
    secs, chips = [], []
    for code, name, anchor in SCHOOLS:
        ss = sorted((s for s in SPELLS if s['school'] == code), key=lambda s: (s['lvl'], s['name']))
        tr = ''.join("<tr id='%s'><td data-l='Заклинание'><b>%s%s</b></td><td class='n' data-l='Уровень'>%d</td><td class='n' data-l='Мана'>%d</td><td class='n' data-l='Чтение'>%s с</td><td class='n' data-l='Перезарядка'>%s</td><td data-l='На кого'>%s</td><td data-l='Действие'>%s</td></tr>" % (
            s['id'], '<img class="ico" src="/img/spells/%s.png" width="36" height="36" alt="" loading="lazy">' % s['id'] if s['icon'] else '', e(s['name']), s['lvl'], s['mp'], f(s['cast']), f(s['cd']) + ' с' if s['cd'] else '—',
            TARGET[s['to']], e(say(s['desc']))) for s in ss)
        chips.append("<a href='#%s'>%s <i>%d</i></a>" % (code, name, len(ss)))
        secs.append("%s<section id='%s'><h2>%s <small class='muted'>%d</small></h2><div class='scroll'><table class='stack'><thead><tr><th>Заклинание</th><th class='n'>Уровень</th><th class='n'>Мана</th><th class='n'>Чтение</th><th class='n'>Перезарядка</th><th>На кого</th><th>Действие</th></tr></thead><tbody>%s</tbody></table></div></section>" % (
            '<span id="%s"></span>' % anchor if anchor and anchor != code else '', code, name, len(ss), tr))
    how = ('<section><h2>Как колдовать</h2><ul class="nlist"><li>Нужен уровень навыка школы: вода, огонь, воздух и земля — это «Магия стихий», ещё есть «Магия света» и «Магия хаоса».</li>'
           '<li>Попадёт ли заклинание, решают Интеллект и посох. Промахнуться можно и по монстру своего уровня. Урон, лечение и длительность усиливает <a href="/items/#robe">мантия</a>.</li><li>Чем выше навык школы, тем больше урон и тем дольше держатся усиления и проклятия этой школы.</li>'
           '<li>Мана тратится, когда заклинание дочитано. Шаг в сторону прерывает чтение, мана при этом остаётся.</li>'
           '<li>По игрокам заклинания с уроном читаются и остывают быстрее и стоят меньше маны, а их урон снижает «поглощение» на вещах цели. Оно же настолько же укорачивает вражеские чары на игроке.</li>'
           '<li>Числа в описаниях — основа, в бою урон бывает другим.</li></ul></section>')
    body = ('<header class="phead"><span class="eyebrow">Маг</span><h1>Заклинания</h1><p class="lead">%d %s: урон, лечение, усиление и проклятия. С какого уровня открываются, сколько стоят маны и что делают.</p></header>\n'
            '<div class="chips" style="margin-bottom:28px">%s</div>%s%s<p><a class="btn" href="/items/#staff">Посохи</a> <a class="btn" href="/items/#robe">Мантии</a> <a class="btn" href="/umeniya/#int">Навыки мага</a></p>') % (
        len(SPELLS), plural(len(SPELLS), 'заклинание', 'заклинания', 'заклинаний'), ''.join(chips), how, ''.join(secs))
    return page('/magiya/', 'Магия в игре «%s» — все заклинания стихий, света и хаоса' % NAME,
                'Все %d заклинаний игры «%s»: вода, огонь, воздух, земля, свет и хаос. Уровень, мана, время чтения, перезарядка и действие.' % (len(SPELLS), NAME),
                [HOME, TOOLS, ('Магия', '/magiya/')], body)


# ---------- служебные страницы ----------
CARDS = ('<div class="cards tcards">'
         "<a class='lcard' href='/mobs/'><b>Монстры</b><span>Все монстры с добычей и местами обитания.</span></a>"
         "<a class='lcard' href='/items/'><b>Предметы</b><span>Где взять, сколько стоит и из чего делается.</span></a>"
         "<a class='lcard' href='/locations/'><b>Локации</b><span>Монстры, деревья и рудники.</span></a>"
         "<a class='lcard' href='/magiya/'><b>Магия</b><span>Все заклинания по школам.</span></a>"
         "<a class='lcard' href='/kalkulyator/'><b>Калькулятор крафта</b><span>Сколько сырья нужно на вещь.</span></a>"
         "<a class='lcard' href='/kogo-bit/'><b>Кого бить</b><span>Монстры для прокачки на твоём уровне.</span></a>"
         "<a class='lcard' href='/map/'><b>Карта мира</b><span>Деревья, рудники и монстры на карте.</span></a>"
         "<a class='lcard' href='/tools/'><b>Все инструменты</b><span>Поиск добычи, сравнение, редкие вещи.</span></a></div>")
NOINDEX = '<meta name="robots" content="noindex">\n'


def service_page(path, crumb, eyebrow, h1, lead):
    body = '<header class="phead"><span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p></header>%s' % (eyebrow, h1, lead, CARDS)
    return page(path, '%s | %s' % (h1, NAME), '%s Справочник игры «%s».' % (lead, NAME), [HOME, (crumb, path)], body, head_extra=NOINDEX)


# ---------- калькулятор крафта ----------
def calc_data():
    def link(n):
        nm = IT.LOW.get(IT.norm(n))
        return '/items/%s/' % IT.ITEM_SLUG[nm] if nm else ''

    def icon(n):
        i = IT.ICON_IDS.get(IT.LOW.get(IT.norm(n)))
        return i if i and '%d.png' % i in IT.ICONS_THERE else 0

    R = []
    for k, r in IT.RECIPES.items():
        name = IT.cap(IT.bare(k)) if r['group'] == 'repair' else r['result']
        R.append({'n': name, 'k': k, 'g': r['group'], 'u': '' if r['group'] == 'repair' else link(name), 'ru': link(k), 'sk': r['skill'], 'lv': r['level'],
                  'in': r['ingredients'], 'to': r['tools'], 'st': r['station'], 'no': r['note'], 'c': r['count'], 'x': r['exp'], 'us': r['uses']})
    order = [g for g, _ in GROUPS]
    R.sort(key=lambda x: (order.index(x['g']), x['n'].lower()))
    P = {}
    for tool, v in IT.RAW.items():
        u = v.get('use')
        if u:
            P.setdefault(u['output'][0], []).append({'t': tool, 'in': u['input'], 'q': u['output'][1], 'sk': u['skill'], 'lv': u['level'], 'imp': tool.startswith('улучш'), 'tu': link(tool), 'st': u['station'], 'x': u['exp']})
    for v in P.values():
        v.sort(key=lambda x: x['imp'])
    names = set()
    for r in R:
        names.update([n for n, _ in r['in']] + r['to'] + [r['n']])
    for o, v in P.items():
        names.add(o)
        for x in v:
            names.update([x['t']] + [n for n, _ in x['in']])
    S = {}
    for n in sorted(names):
        v = IT.RES.get(IT.norm(n)) or {}
        info = {'u': link(n), 'i': icon(n)}
        if v.get('places'):
            info.update(pl=v['places'], pt=v.get('tools') or [], ps=v.get('skill') or '')
        if v.get('shops'):
            info['b'] = [v['shops'][0][0], v['shops'][0][3]]
        if n in IT.DROPS:
            info['m'] = [[m[0], m[1], m[2], d[2]] for m, d in IT.sort_rows(IT.DROPS[n])[:3]]
        dur = (IT.PROPS.get(IT.LOW.get(IT.norm(n))) or {}).get('p', {}).get('Прочность')
        if dur:
            info['d'] = int(dur.replace(' ', ''))
        S[n] = info
    return {'R': R, 'P': P, 'S': S}


def calc_page():
    js = json.dumps(calc_data(), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    body = ('<header class="phead"><span class="eyebrow">Инструмент</span><h1>Калькулятор крафта</h1>'
            '<p class="lead">Выбери вещь и количество — покажем весь путь: какое сырьё добыть или купить, сколько переплавить, распилить и выделать, '
            'какие нужны инструменты и навыки и что получится в конце.</p></header>'
            '<div id="calc" class="calc"><noscript><p>Для калькулятора нужен JavaScript.</p></noscript></div>'
            '<script id="calc-data" type="application/json">%s</script>'
            '<script src="/assets/calc.js?v=%d" defer></script>') % (js, V['calc'])
    return page('/kalkulyator/', 'Калькулятор крафта игры «%s» — сколько руды, досок и кожи нужно' % NAME,
                'Калькулятор крафта игры «%s»: путь от руды, брёвен и шкур через слитки, доски и кожу до готовой вещи. Количество сырья, инструменты, навыки и цены.' % NAME,
                [HOME, TOOLS, ('Калькулятор крафта', '/kalkulyator/')], body)


def build():
    write('/recepty/', recipes_page())
    write('/umeniya/', skills_page())
    write('/magiya/', magic_page())
    write('/kalkulyator/', calc_page())
    write('/offline/', service_page('/offline/', 'Нет сети', 'Нет сети', 'Вы сейчас офлайн', 'Эта страница ещё не сохранена на телефоне. Справочник работает и без интернета — откройте нужный раздел.'))
    open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(
        service_page('/404.html', 'Не нашлось', 'Ошибка 404', 'Такой страницы нет', 'Возможно, она переехала. Найдите нужное через поиск или откройте раздел.'))
