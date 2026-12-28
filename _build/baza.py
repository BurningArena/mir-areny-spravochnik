#!/usr/bin/env python3
"""База знаний: содержание /baza/, разделы вещей и статьи /baza/<адрес>/, жители /npc/, задания /zadaniya/, вопросы /voprosy/.

Числа берутся из игры: _build/data/baza.json и assets/*.json, руками их не правят.
Тексты правят здесь:
  _build/baza/<адрес>.md    статьи. Вверху title, lead и find (слова для поиска), после «---» текст.
                            [[вещь]] ставит ссылку со значком, {{npc:Имя|слово}} — ссылку на жителя, {{ranks}} и другие — таблицу из игры.
  _build/data/faq.json      вопросы и ответы: g — тема, q — вопрос, a — ответ, links — ссылки, tags — слова для поиска.
"""
import json, os, re, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import GAME_HOST, NAME, PLAY, ROOT, V, e, page, plural, write  # noqa: E402
import items as IT  # noqa: E402

num, cap, norm = IT.num, IT.cap, IT.norm
HERE = os.path.join(ROOT, '_build')
B = json.load(open(os.path.join(HERE, 'data/baza.json'), encoding='utf-8'))
FAQ = json.load(open(os.path.join(HERE, 'data/faq.json'), encoding='utf-8'))
LORE, KINDS, NPCS = B['lore'], B['kinds'], B['npcs']
HOME, HUB = ('Главная', '/'), ('База знаний', '/baza/')
MOB = {m[1]: m for m in IT.D['m']}
REP = '<p class="rep"><button type="button" class="lnk" data-report>Нашли ошибку или знаете больше? Сообщите нам</button></p>'
nb = lambda s: re.sub(r'(?<=\d) (?=\d{3}|Au|Pt)', '&nbsp;', s)      # число не рвётся на две строки
dec = lambda v: ('%g' % v).replace('.', ',')

# ---------- разделы вещей: вид из игры -> адрес, название, слово для одного предмета, вступление ----------
SECTIONS = [
    ('sword', 'mechi', 'Мечи', 'Меч', 'Оружие воина для ближнего боя. Чем больше «+N», тем сильнее удар. Простые клинки продают торговцы, сильные куют игроки.'),
    ('bow', 'luki', 'Луки', 'Лук', 'Оружие лучника. Лук занимает правую руку, стрелы надеваются вместо щита. Чем сильнее лук, тем лучшие стрелы он держит.'),
    ('arrow', 'strely', 'Стрелы', 'Стрелы', 'Тратятся по одной за выстрел. Каждый вид подходит к лукам от своей ступени и лучше. Кристальные стрелы бывают с прибавкой к навыку.'),
    ('staff', 'posohi', 'Посохи', 'Посох', 'Оружие мага. С хорошим посохом заклинания чаще попадают, особенно по целям с защитой от магии.'),
    ('helmet', 'shlemy', 'Шлемы', 'Шлем', 'Защищают голову воина и лучника. Каждая единица брони уменьшает урон от ударов.'),
    ('body', 'dospehi', 'Куртки и доспехи', 'Доспех', 'Главная часть брони. Куртки шьёт Портной из кожи, доспехи куёт Кузнец.'),
    ('pants', 'shtany', 'Штаны', 'Штаны', 'Защита для ног. Делает их Портной, для крепких нужны ещё и слитки.'),
    ('boots', 'obuv', 'Сапоги и ботинки', 'Обувь', 'Обувь тоже добавляет брони, поэтому не оставляйте это место пустым.'),
    ('cloak', 'plaschi', 'Плащи и накидки', 'Плащ', 'Плащ надевают поверх доспеха, он прибавляет броню. Маги вместо плаща носят мантию.'),
    ('robe', 'mantii', 'Мантии', 'Мантия', 'Одежда мага: усиливает заклинания. Шьёт её Портной, простые продают торговцы.'),
    ('shield', 'schity', 'Щиты', 'Щит', 'Щит держат в левой руке. Лучнику он мешает: на этом месте у него стрелы.'),
    ('ring', 'koltsa', 'Кольца', 'Кольцо', 'Добавляют ману или здоровье. Простые продают торговцы, остальные делает Кузнец.'),
    ('amulet', 'amulety', 'Амулеты', 'Амулет', 'Защищают от заклинаний: с сильным амулетом чужая магия чаще проходит мимо.'),
    ('belt', 'poyasa', 'Пояса', 'Пояс', 'Ослабляют чужие заклинания: урон меньше, чары короче.'),
    ('bag', 'kotomki', 'Котомки', 'Котомка', 'Котомка прибавляет места к пяти карманам, которые есть у каждого.'),
    ('strike', 'silovye-udary', 'Силовые удары', 'Силовой удар', 'Усиливают один удар мечом или выстрел из лука. Выбирайте тот, что подходит к «+N» вашего оружия.'),
    ('aura', 'aury', 'Ауры', 'Аура', 'Припас мага с посохом: с аурой любое заклинание читается быстрее, даже лечение и проклятия. На каждое уходит одна аура. Выбирайте ту, что подходит к «+N» посоха.'),
    ('food', 'eda', 'Еда', 'Еда', 'Лечит сразу, даже в бою. Есть можно раз в 5 секунд.'),
    ('drink', 'napitki', 'Напитки', 'Напиток', 'Возвращают ману сразу, даже в бою. Пить можно раз в 5 секунд, время общее с едой.'),
    ('potion', 'zelya', 'Настойки, шампанское и зелья', 'Зелье', 'Дают прибавку на время. Настойка поднимает один навык, шампанское случайный, зелья ускоряют опыт или бег.'),
    ('teleport', 'svitki-teleporta', 'Свитки телепорта', 'Свиток телепорта', 'Переносят героя в другой город, замок или дикие земли.'),
    ('lower', 'svitki-umensheniya', 'Свитки уменьшения', 'Свиток уменьшения', 'Понижают лишний навык, чтобы освободить место в «Башне». Для каждого навыка свиток свой.'),
    ('wood', 'brevna', 'Брёвна', 'Брёвна', 'Их рубят топором, а Плотник пилит из них доски.'),
    ('board', 'doski', 'Доски', 'Доска', 'Из досок делают щиты, луки, стрелы, посохи и мебель.'),
    ('ore', 'ruda', 'Руда и уголь', 'Руда', 'Их добывают киркой в рудниках. Плавильщик делает из них слитки.'),
    ('ingot', 'slitki', 'Слитки', 'Слиток', 'Из слитков куют мечи и доспехи, ими же чинят снаряжение.'),
    ('hide', 'shkury', 'Шкуры', 'Шкура', 'Падают со зверей и гоблинов. Кожевник делает из них кожу.'),
    ('leather', 'kozha', 'Кожа', 'Кожа', 'Из неё Портной шьёт одежду, обувь, плащи и пояса.'),
    ('bone', 'kosti-i-kogti', 'Кости и когти', 'Трофей', 'Падают с монстров и идут на оружие, украшения и доспехи.'),
    ('rest', 'prochee-syre', 'Кристаллы, нитки и монеты', 'Ресурс', 'То, без чего ремесло не идёт, и две монеты Арены.'),
    ('axe', 'topory', 'Топоры', 'Топор', 'Ими рубят деревья. Для твёрдого дерева нужен топор получше. Прочность тратится с каждым деревом.'),
    ('pick', 'kirki', 'Кирки', 'Кирка', 'Ими добывают руду, для каждой руды кирка своя. Прочность тратится с каждым рудником.'),
    ('saw', 'pily', 'Пилы', 'Пила', 'Превращают брёвна в доски у деревообрабатывающего станка. Для каждого дерева пила своя.'),
    ('form', 'tigli', 'Тигли', 'Тигель', 'Выплавляют слитки из руды у наковальни. Для каждого металла тигель свой.'),
    ('scraper', 'skrebki', 'Скребки', 'Скребок', 'Делают из шкур кожу у кожевенного станка. Для каждой шкуры скребок свой.'),
    ('hand', 'molot-igla-rubanok', 'Молот, игла и рубанок', 'Инструмент', 'Без них не сработает ни один рецепт: молот нужен Кузнецу, игла Портному, рубанок Плотнику.'),
]
GOODS = [('gmetal', 'Из металла'), ('gwood', 'Из дерева'), ('gskin', 'Из кожи и ткани'), ('gother', 'Подарки')]
SEC = {s[0]: s for s in SECTIONS}
SEC['art'] = ('art', 'artefakty', 'Артефакты', 'Свиток', '')
SEC['recipe'] = ('recipe', '', 'Рецепты', 'Рецепт', '')
sec_url = lambda k: '/baza/izdeliya/' if k.startswith('g') and k in dict(GOODS) else '/recepty/' if k == 'recipe' else '/baza/%s/' % SEC[k][1]
sec_name = lambda k: 'Изделия на продажу' if k in dict(GOODS) else SEC[k][2]


def section_of(n):
    """Раздел вещи: (адрес, название)."""
    k = KINDS[n]
    return sec_url(k), sec_name(k)


# ---------- таблица раздела ----------
def prop(n, k):
    return PROPS[n]['p'].get(k, '')


PROPS = IT.PROPS
first_int = lambda s: int(re.sub(r'\D', '', str(s)) or 0)


def text_of(n):
    """Свойства вещи без того, что уже стоит в отдельных столбцах."""
    t = [cap(x.strip(' .')) for x in re.split(r';\s*|(?<=[а-я])\.\s+', PROPS[n].get('t') or '') if x.strip(' .')]
    skip = re.compile(r'^(Стрелы|Посох|Лук|Базовый урон|Для луков|Надеваются в левую|Восстанавливает \d+ маны)')
    return '; '.join(x for x in t if not skip.match(x))


def bows_of(n):
    m = re.search(r'Для луков от (\+\d+)', PROPS[n].get('t') or '')
    return 'от ' + m.group(1) if m else 'любые' if KINDS[n] == 'arrow' else ''


def use_of(n, what):
    u = (IT.RES.get(norm(n)) or {}).get('use')
    if not u: return ''
    if what == 'in': return ', '.join('%s × %s' % (IT.item_link(a), q) for a, q in u['input'])
    if what == 'out': return '%s × %s' % (IT.item_link(u['output'][0]), u['output'][1])
    return '%s %d' % (u['skill'], u['level'])


def craft_of(n):
    rk = IT.BY_RESULT.get(norm(n))
    if rk: return '%s %d' % (IT.RECIPES[rk]['skill'], IT.RECIPES[rk]['level'])
    r = IT.RES.get(norm(n)) or {}
    return r.get('skill') or ''


# столбец: (заголовок, числовой, функция -> готовая разметка)
COLS = {
    'lvl': ('С уровня', 1, lambda n: e(prop(n, 'Надевается с уровня'))),
    'plus': ('«+N»', 1, lambda n: e(prop(n, 'Сила вещи'))),
    'dur': ('Прочность', 1, lambda n: e(prop(n, 'Прочность'))),
    'txt': ('Свойства', 0, lambda n: e(text_of(n))),
    'dmg': ('Урон', 1, lambda n: e(prop(n, 'Урон стрелы'))),
    'bows': ('К каким лукам', 0, lambda n: bows_of(n)),
    'room': ('Мест', 1, lambda n: '+%d' % first_int(prop(n, 'Вместимость'))),
    'total': ('Всего с карманами', 1, lambda n: str(5 + first_int(prop(n, 'Вместимость')))),
    'for': ('Для оружия', 0, lambda n: e(prop(n, 'Для оружия'))),
    'hp': ('Здоровье', 1, lambda n: e(prop(n, 'Восстанавливает здоровья'))),
    'mp': ('Мана', 1, lambda n: str(B['mana'].get(n, ''))),
    'act': ('Действие', 0, lambda n: e(prop(n, 'Действие') or text_of(n))),
    'buy': ('Цена', 1, lambda n: nb(e(' / '.join(IT.prices(n))))),
    'sell': ('Продать', 1, lambda n: num(PROPS[n]['s']) + ' Au' if PROPS[n].get('s') else ''),
    'craft': ('Навык', 0, lambda n: e(craft_of(n))),
    'uin': ('Тратит', 0, lambda n: use_of(n, 'in')),
    'uout': ('Даёт', 0, lambda n: use_of(n, 'out')),
    'usk': ('Навык', 0, lambda n: e(use_of(n, 'skill'))),
    'where': ('Где взять', 0, lambda n: nb(e(IT.ways_short(n)))),
}
GEAR = ('lvl', 'plus', 'dur', 'txt', 'where')
PLAN = {'arrow': ('dmg', 'bows', 'lvl', 'txt', 'where'), 'bag': ('room', 'total', 'sell', 'where'), 'strike': ('for', 'buy'), 'aura': ('for', 'buy'),
        'food': ('hp', 'buy', 'where'), 'drink': ('mp', 'buy'), 'potion': ('act', 'buy'), 'teleport': ('buy',), 'lower': ('buy',),
        'wood': ('sell', 'where'), 'ore': ('sell', 'where'), 'board': ('craft', 'sell', 'where'), 'ingot': ('craft', 'sell', 'where'), 'hide': ('sell', 'where'), 'leather': ('craft', 'sell', 'where'),
        'bone': ('sell', 'where'), 'rest': ('sell', 'where'), 'axe': ('dur', 'buy', 'where'), 'pick': ('dur', 'buy', 'where'),
        'saw': ('uin', 'uout', 'usk', 'dur', 'where'), 'form': ('uin', 'uout', 'usk', 'dur', 'where'), 'scraper': ('uin', 'uout', 'usk', 'dur', 'where'),
        'hand': ('dur', 'buy', 'where')}


def order(n):
    k = KINDS[n]
    u = (IT.RES.get(norm(n)) or {}).get('use')
    if u: return (u['level'], n)
    if k in ('strike', 'aura'): return (first_int(re.sub(r'\D+.*$', '', prop(n, 'Для оружия').lstrip('от до+')) or 0) if prop(n, 'Для оружия').startswith('от') else 0, n)
    if k in ('food', 'drink'): return (first_int(prop(n, 'Восстанавливает здоровья')) or B['mana'].get(n, 0), n)
    if k == 'arrow': return (first_int(prop(n, 'Урон стрелы')), len(n), n)
    if k == 'bag': return (first_int(prop(n, 'Вместимость')), n)
    if k in ('axe', 'pick', 'hand', 'wood', 'ore', 'board', 'ingot', 'hide', 'leather', 'bone', 'rest'): return (PROPS[n].get('s') or 0, n)
    return (first_int(prop(n, 'Надевается с уровня')), first_int(prop(n, 'Сила вещи')), PROPS[n].get('s') or 0, n)


def table(ns, cols):
    ns = sorted(ns, key=order)
    use = [COLS[c] for c in cols if any(COLS[c][2](n) for n in ns)]
    head = ''.join("<th%s>%s</th>" % (" class='n'" if c[1] else '', c[0]) for c in use)
    tr = []
    for n in ns:
        d = (LORE.get(n) or [''])[0]
        td = ''.join("<td%s data-l='%s'>%s</td>" % (" class='n'" if c[1] else '', c[0], c[2](n) or '—') for c in use)
        tr.append("<tr><td data-l='Название'>%s%s</td>%s</tr>" % (IT.item_link(n, True), "<span class='d'>%s</span>" % e(d) if d else '', td))
    return "<div class='scroll'><table class='stack kb'><thead><tr><th>Название</th>%s</tr></thead><tbody>%s</tbody></table></div>" % (head, ''.join(tr))


def shell(path, title, lead, body, eyebrow='База знаний', ptitle=None, desc=None, crumbs=(), rep=True):
    b = '<header class="phead"><span class="eyebrow">%s</span><h1>%s</h1><p class="lead">%s</p></header>\n%s\n%s' % (eyebrow, title, lead, body, REP if rep else '')
    desc = desc or re.sub(r'<[^>]+>', '', lead)
    return page(path, ptitle or '%s — база знаний игры «%s»' % (re.sub(r'<[^>]+>', '', title), NAME), desc, [HOME, HUB, *crumbs] + ([(re.sub(r'<[^>]+>', '', title), path)] if path != HUB[1] else []), b)


def of_kind(*ks):
    return [n for n in IT.ALL if KINDS[n] in ks]


def section_page(s):
    k, sl, title, _, intro = s
    ns = of_kind(k)
    cols = PLAN.get(k, GEAR)
    note = ''
    if k in ('sword', 'bow', 'staff', 'helmet', 'body', 'pants', 'boots', 'cloak', 'shield', 'robe'):
        note = '<p class="muted small">«+N» — сила вещи: урон у оружия, броня у одежды. Рецепты и состав есть на странице каждой вещи.</p>'
    if k in ('hide', 'bone', 'wood', 'ore', 'ingot', 'board', 'leather'):
        note = '<p class="muted small">«Продать» — цена торговца без навыка «Наценка». Игроки у <a href="/baza/broker/">Брокера</a> обычно платят больше.</p>'
    same = next((g for g in HUBS if any(u == '/baza/%s/' % sl for u, _ in g[1])), None)
    chips = '<section><h2>Рядом в базе</h2><div class="chips">%s</div></section>' % ''.join('<a href="%s">%s</a>' % (u, e(t)) for u, t in same[1] if u != '/baza/%s/' % sl) if same else ''
    return shell('/baza/%s/' % sl, e(title), e(intro), '<section>%s%s</section>%s' % (table(ns, cols), note, chips), eyebrow=e(same[0]) if same else 'База знаний',
                 desc='%s в игре «%s»: %d шт. в одной таблице. %s' % (title, NAME, len(ns), intro))


def goods_page():
    out = ''.join('<section id="%s"><h2>%s <small class="muted">%d</small></h2>%s</section>' % (k, t, len(of_kind(k)), table(of_kind(k), ('craft', 'sell', 'where'))) for k, t in GOODS)
    return shell('/baza/izdeliya/', 'Изделия на продажу', 'Подковы, сундуки, рубахи и другие вещи, которые нельзя носить, зато их покупают торговцы. Так ремесленники зарабатывают золото.', out, eyebrow='Ремесло')


# ---------- статьи ----------
def inline(s):
    s = e(s).replace('{{game}}', GAME_HOST)
    s = re.sub(r'\[\[([^\]|]+)(?:\|([^\]]+))?\]\]', lambda m: (lambda a, t: a if not t else re.sub(r'>[^<>]*</a>$', '>' + t + '</a>', a))(known(m.group(1)), m.group(2)), s)
    s = re.sub(r'\{\{npc:([^}|]+)(?:\|([^}]+))?\}\}', lambda m: npc_link(m.group(1), m.group(2)), s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', r'<a href="\2">\1</a>', s)
    return re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)


def known(n):
    assert norm(n) in IT.LOW, 'в статье названа вещь, которой нет: ' + n
    return IT.item_link(n)


def simple_table(head, rows, right=(), stack=None):
    th = ''.join('<th%s>%s</th>' % (' class="n"' if i in right else '', h) for i, h in enumerate(head))
    tr = ''.join('<tr>%s</tr>' % ''.join("<td%s data-l='%s'>%s</td>" % (' class="n"' if i in right else '', e(re.sub(r'<[^>]+>', '', head[i])), c) for i, c in enumerate(r)) for r in rows)
    return "<div class='scroll'><table class='%s'><thead><tr>%s</tr></thead><tbody>%s</tbody></table></div>" % ('nostack' if stack is False else 'stack' if len(head) > 2 else 'two', th, tr)


def pt(v):
    return ('%g' % (v / 100)).replace('.', ',') + ' Pt'


def t_ranks():
    N = B['ranks']['names']
    F = ['Орден порядка', 'Братство крови', 'Доминион леса']
    return simple_table(['Душ'] + F + ['Группа до'], [[num(s[0])] + [e(N[f][i]) for f in F] + ['%d человек' % s[1]] for i, s in enumerate(B['ranks']['steps'])], (0,))


def t_exp():
    return "<div class='exp'>%s</div>" % simple_table(['Уровень', 'Бой и магия', 'Дерево и руда', 'Ремёсла'], [['%d → %d' % (r[0], r[0] + 1)] + [num(x) for x in r[1:]] for r in B['exp']], (1, 2, 3), stack=False)


def t_clan():
    p = B['clan']['price']
    price = lambda k: ' + '.join(x for x in (pt(p[k]['pt']), num(p[k]['au']) + ' Au' if p[k]['au'] else '') if x)
    return simple_table(['Что', 'Цена'], [['Основать клан, %d мест' % B['clan']['places'], price('create')], ['Ещё одно место', price('place')], ['Сменить название', price('rename')], ['Передать клан другому', price('lead')]])


def t_holiday():
    return simple_table(['Вещь', 'Снежинок'], [[cap(e(re.sub(r'\s*\((праздник|подарок)\)', '', n))) + (' × %d' % c if c > 1 else ''), str(p)] for n, c, p in B['holiday']], (1,))


def t_teleports():
    rows = []
    for n in sorted(of_kind('teleport')):
        rows.append([IT.item_link(n, True), e(' / '.join(IT.prices(n)))])
    return simple_table(['Свиток', 'Цена'], rows, (1,))


def t_castles():
    out = []
    for l in [x for x in IT.D['l'] if x[2] == 'Замок']:
        ms = sorted((m for m in IT.D['m'] if any(x[1] == l[1] for x in m[6])), key=lambda m: m[2])
        out.append([IT.loc_link(l), ', '.join(npc_link(n) for n, v in NPCS.items() if any(IT.loc_at(*a)[0][1] == l[1] for a in v['at'])) or '—',
                    ', '.join("%s <span class='muted'>%d ур.</span>" % (IT.mob_link(m), m[2]) for m in ms[:6]) + (' и другие' if len(ms) > 6 else '')])
    return simple_table(['Замок', 'Кто живёт', 'Монстры рядом'], out)


BLOCKS = {'ranks': t_ranks, 'exp': t_exp, 'clan': t_clan, 'holiday': t_holiday, 'teleports': t_teleports, 'castles': t_castles}


def markdown(src):
    out, para, lst, tab = [], [], [], []

    def flush():
        if para: out.append('<p>%s</p>' % inline(' '.join(para))); para.clear()
        if lst: out.append('<ul class="nlist">%s</ul>' % ''.join('<li>%s</li>' % inline(x) for x in lst)); lst.clear()
        if tab:
            rows = [[inline(c.strip()) for c in re.split(r'(?<!\\)\|(?![^\[]*\]\])', r.strip().strip('|'))] for r in tab if not re.match(r'^\|[\s|:-]+\|$', r)]
            out.append(simple_table(rows[0], rows[1:])); tab.clear()
    for ln in src.split('\n'):
        s = ln.strip()
        b = re.match(r'^\{\{(\w+)\}\}$', s)
        if not s: flush()
        elif b: flush(); out.append(BLOCKS[b.group(1)]())
        elif s.startswith('## '): flush(); out.append('<h2 id="%s">%s</h2>' % (IT.slug(s[3:]), e(s[3:])))
        elif s.startswith('- '):
            if para or tab: flush()
            lst.append(s[2:])
        elif s.startswith('|'):
            if para or lst: flush()
            tab.append(s)
        else:
            if lst or tab: flush()
            para.append(s)
    flush()
    return '\n'.join(out)


def load(sl):
    head, body = open(os.path.join(HERE, 'baza', sl + '.md'), encoding='utf-8').read().split('\n---\n', 1)
    return {**dict(re.split(r':\s*', x, maxsplit=1) for x in head.strip().split('\n')), 'body': body, 'slug': sl, 'url': '/baza/%s/' % sl}


ART = {f[:-3]: load(f[:-3]) for f in sorted(os.listdir(os.path.join(HERE, 'baza'))) if f.endswith('.md')}


def article(a):
    g = next((g for g in HUBS if any(u == a['url'] for u, _ in g[1])), None)
    toc = re.findall(r'^## (.+)$', a['body'], re.M)
    nav = '<nav class="chips toc" aria-label="На странице">%s</nav>' % ''.join('<a href="#%s">%s</a>' % (IT.slug(t), e(t)) for t in toc) if len(toc) > 2 else ''
    more = '<section><h2>Рядом в базе</h2><div class="chips">%s</div></section>' % ''.join('<a href="%s">%s</a>' % (u, e(t)) for u, t in g[1] if u != a['url']) if g else ''
    return shell(a['url'], e(a['title']), e(a['lead']), '%s<article class="kbt">%s</article>%s' % (nav, markdown(a['body']), more), eyebrow=e(g[0]) if g else 'База знаний',
                 desc='%s: %s Игра «%s».' % (a['title'], a['lead'], NAME))


# ---------- жители ----------
ABOUT = {
    'Белый Маг': ('Встречает новичков и даёт первые задания', 'С Белого Мага начинается путь каждого героя. Он ведёт обучение, коротко рассказывает об игре и сообщает новости. Кто уже опытен, может заглянуть к нему за справкой.'),
    'Торговец': ('Продаёт всё для начала и покупает добычу', 'Универсальный магазин: котомки, простое оружие и одежда, стрелы, еда, инструменты. Здесь же удобно продать всю добычу разом. У Торговца меняют ресурсы на сертификаты и обратно.'),
    'Рыночный торговец': ('Универсальный магазин вдали от центра', 'Тот же набор товаров, что у городского Торговца, только стоит он ближе к охотничьим землям.'),
    'Хранитель': ('Прописка, свитки телепорта и еда в дорогу', 'У Хранителя прописываются: после гибели герой возрождается рядом с ним. Он продаёт свитки телепорта, еду и напитки.'),
    'Хранитель Замка Моран': ('Прописка у замка и свитки телепорта', 'Хранитель замка в краю гоблинов. Здесь можно прописаться и возрождаться рядом с местом охоты.'),
    'Хранитель Замка Нулу Кадар': ('Прописка у замка и свитки телепорта', 'Хранитель замка на востоке. Продаёт свитки и еду, прописывает у замка.'),
    'Хранитель Замка Нор Лаед': ('Прописка у замка и свитки телепорта', 'Хранитель замка на севере, где бродят призраки. Даёт новичкам задание о призраках.'),
    'Тренер навыков': ('Открывает ступени «Башни»', 'Когда навык доходит до 5, 10, 15 и следующих ступеней, он останавливается. Тренер открывает дорогу дальше, если в «Башне» есть место. Он же расскажет о каждом навыке.'),
    'Официантка': ('Еда, напитки, настойки и силовые удары', 'В таверне собираются перед охотой: здесь продают еду и напитки, настойки для навыков, шампанское, силовые удары и ауры.'),
    'Официантка Артегона': ('Таверна у Рынка', 'Продаёт то же, что и в городских тавернах: еду, напитки, настойки, силовые удары и ауры.'),
    'Премиум торговец': ('Шампанское, зелья и шкатулки за платину', 'Продаёт зелье опыта, зелье скорости, шампанское и музыкальные шкатулки. Всё это стоит платину.'),
    'Столяр': ('Всё для дерева: топоры, пилы, рецепты', 'Рядом со Столяром стоит деревообрабатывающий станок. Продаёт топоры, пилы, рубанки, рецепты стрел и мебели, покупает брёвна и доски.'),
    'Кожемяка': ('Всё для кожи: скребки, иглы, нитки', 'Рядом с Кожемякой стоит кожевенный станок. Продаёт скребки, иглы, нитки, дубильное вещество и рецепты одежды, покупает шкуры и кожу.'),
    'Кузнец': ('Всё для металла: кирки, тигли, молоты', 'Рядом с Кузнецом стоит наковальня. Продаёт кирки, тигли, молоты и рецепты изделий, покупает руду и слитки.'),
    'Обменник': ('Меняет золото на платину и обратно', 'Продаёт платиновые монеты за золото и даёт золото за платину. Курс один для всех, навыки «Скидка» и «Наценка» на него не действуют.'),
    'Торговец оружием': ('Мечи, луки, посохи и стрелы', 'Оружие для первых уровней и все виды стрел. Сильное оружие делают игроки, его ищут у Брокера.'),
    'Оружейник Вольха': ('Оружейная лавка за городом', 'Продаёт то же, что и городские Торговцы оружием: мечи, луки, посохи и стрелы.'),
    'Торговец броней': ('Броня, мантии и украшения', 'Шлемы, куртки, штаны, обувь, плащи, щиты, мантии, пояса, амулеты и кольца. Простые вещи за золото, кольца от 5 до 9 уровня за платину.'),
    'Бронник Переплут': ('Лавка брони со своей историей', 'Продаёт то же, что и городские Торговцы броней: доспехи, мантии и украшения.'),
    'Торговец свитками': ('Телепорты, артефакты и свитки уменьшения', 'Свитки телепорта, артефактности и уменьшения навыков, а ещё первые рецепты.'),
    'Брокер': ('Рынок игроков', 'Сидит в банке. Через него игроки продают вещи друг другу и оставляют заказы на покупку: рынок общий для всех городов.'),
    'Писарь': ('Кланы, клеймо, внешность и имя', 'Основывает кланы, ставит клеймо на вещи, меняет внешность, имя и фракцию.'),
    'Привратник Замка Моран': ('Встречает у ворот замка', 'Стоит у ворот и рассказывает о замке.'),
    'Привратник Замка Нулу Кадар': ('Встречает у ворот замка', 'Стоит у ворот и рассказывает о замке.'),
    'Привратник Замка Нор Лаед': ('Встречает у ворот замка', 'Стоит у ворот и рассказывает о замке.'),
    'Кристалл Замка': ('Холодный камень в глубине замка', 'Не житель, но с ним можно поговорить: прикоснуться и рассмотреть грани. Такой Кристалл стоит в каждом из четырёх замков.'),
}
NPC_MORE = {'Брокер': 'broker', 'Писарь': 'pisar', 'Обменник': 'dengi', 'Торговец свитками': 'artefakty', 'Белый Маг': 'nachalo', 'Кузнец': 'remeslo', 'Столяр': 'remeslo', 'Кожемяка': 'remeslo',
            'Хранитель': 'smert', 'Кристалл Замка': 'zamki'}
NPC_SLUG = {n: IT.slug(n) for n in NPCS}
_miss = set(NPCS) - set(ABOUT)
assert not _miss, 'в игре появились жители без описания в _build/baza.py: ' + ', '.join(sorted(_miss))
NGOODS = {}
for _n, _v in IT.RAW.items():
    for _s in _v.get('shops') or []:
        NGOODS.setdefault(_s[0], {}).setdefault(_n, {}).setdefault(_s[3], set()).add((_s[1], _s[2]))


def face(n, cls='face'):
    i = NPCS[n]['img']
    return '<img class="%s" src="/img/npc/%s.webp" width="65" height="87" alt="" loading="lazy">' % (cls, i) if i else ''


def npc_link(n, t=None):
    assert n in NPC_SLUG, 'в статье назван житель, которого нет: ' + n
    return '<a href="/npc/%s/">%s</a>' % (NPC_SLUG[n], e(t or n))


def places(n):
    """Где стоит житель: [(локация, внутри ли она, [координаты])]."""
    by = {}
    for x, y in NPCS[n]['at']:
        l, inside = IT.loc_at(x, y)
        by.setdefault((l[0], l[1], inside), []).append((x, y))
    return sorted(by.items())


def xy(x, y):
    return '<a href="/map/#xy=%d,%d">%d,&nbsp;%d</a>' % (x, y, x, y)


def npc_page(n):
    v, (short, about) = NPCS[n], ABOUT[n]
    g = NGOODS.get(n) or {}
    pl = simple_table(['Место', 'Координаты'], [[('' if ins else 'рядом: ') + IT.loc_link((ln, ls)), ', '.join(xy(*a) for a in pts)] for (ln, ls, ins), pts in places(n)])
    body = ['<div class="who">%s<div><p>%s</p>%s%s</div></div>' % (
        face(n), e(about), '<blockquote>%s</blockquote>' % e(v['self']) if v['self'] else '',
        '<p><a class="btn" href="/baza/%s/">%s</a></p>' % (NPC_MORE[n], e('Подробнее: ' + ART[NPC_MORE[n]]['title'])) if n in NPC_MORE else '')]
    body.append('<section><h2>Где найти</h2>%s</section>' % pl)
    q = [x for x in QUESTS + STORY if n in {keeper(x['from']), keeper(x['to'])} | {g.get('npc') for v in x['goals'].values() for g in v}]
    if q: body.append('<section><h2>Задания</h2><div class="chips">%s</div></section>' % ''.join('<a href="%s">%s</a>' % (x['url'], e(x['title'])) for x in q))
    if g:
        secs, by = [], {}
        for it in g: by.setdefault(sec_name(KINDS[it]), []).append(it)
        for t, ns in sorted(by.items(), key=lambda z: SECT_ORDER.index(z[0])):
            rows = [[IT.item_link(it, True), ' / '.join(e(p) for p in sorted(g[it], key=lambda s: (len(s), s)))] for it in sorted(ns, key=order)]
            secs.append('<section><h3>%s</h3>%s</section>' % (e(t), simple_table(['Товар', 'Цена'], rows, (1,))))
        back = next((PROPS[i]['back'] for i in g if PROPS.get(i, {}).get('back')), 0)
        if back:
            body.append('<h2>Курс</h2>' + simple_table(['Обмен', 'Цена'], [['Купить 1 Pt', ' / '.join(e(p) for p in g['платиновые монеты'])], ['Сдать 1 Pt', num(back) + ' Au']], (1,)))
        else:
            body.append('<h2>Что продаёт</h2><p class="muted">Цены без навыка «Скидка».%s</p><div class="shop">%s</div>' % (
            ' Свитки артефактности продаются за платину, цены в <a href="/baza/artefakty/">статье об артефактах</a>.' if v['role'] == 'Торговец свитками' else '', ''.join(secs)))
    return shell('/npc/%s/' % NPC_SLUG[n], e(n), e(short) + '.', '\n'.join(body), eyebrow='Жители Арены', crumbs=[('Жители', '/npc/')],
                 ptitle='%s — где найти%s | %s' % (n, ' и что продаёт' if g else '', NAME), desc='%s в игре «%s». %s Координаты%s.' % (n, NAME, about, ', товары и цены' if g else ''))


SECT_ORDER = [s[2] for s in SECTIONS] + ['Артефакты', 'Изделия на продажу', 'Рецепты']


def npc_index():
    cards = ''.join('<a class="ncard" href="/npc/%s/">%s<span><b>%s</b><small>%s</small><i>%s</i></span></a>' % (
        NPC_SLUG[n], face(n), e(n), e(ABOUT[n][0]), '%d %s' % (len(v['at']), plural(len(v['at']), 'место', 'места', 'мест'))) for n, v in sorted(NPCS.items(), key=lambda z: (-len(z[1]['at']), z[0])))
    town = []
    for l in sorted(IT.D['l'], key=lambda l: (['Город', 'Замок', 'Локация'].index(l[2]), l[0])):
        here = residents(l)
        if here: town.append([IT.loc_link(l), ', '.join(npc_link(n) + (' × %d' % len(a) if len(a) > 1 else '') for n, a in here)])
    return shell('/npc/', 'Жители Арены', 'Торговцы, мастера, хранители и другие: кто чем помогает, что продаёт и где стоит.',
                 '<div class="ncards">%s</div><section><h2>Кто есть в каждом месте</h2>%s</section>' % (cards, simple_table(['Место', 'Жители'], town)), rep=False,
                 ptitle='Жители и торговцы игры «%s» — где найти и что продают' % NAME)


def residents(l):
    """Жители локации: [(имя, [координаты])]."""
    out = []
    for n, v in NPCS.items():
        a = [p for p in v['at'] if IT.loc_at(*p)[0][1] == l[1]]
        if a: out.append((n, a))
    return sorted(out)


# ---------- задания ----------
QUESTS, STORY, CHAPTERS = B['quests'], B.get('story') or [], B.get('chapters') or []      # обучение и сюжет после него
for _l in (QUESTS, STORY):
    for _i, _q in enumerate(_l): _q['url'], _q['i'] = '/zadaniya/%s/' % IT.slug(_q['title']), _i + 1
assert len({q['url'] for q in QUESTS + STORY}) == len(QUESTS + STORY)
STORY_NAME = 'Кристаллы Арены'
STORY_ABOUT = ('Кристаллы замков гаснут: кто-то крадёт их свет.', 'След вора ведёт к гоблинам, големам и ящерам.', 'Осколки надо отбить и вернуть на место.')      # по главам
WAY = {'STR': 'Воин', 'BOW': 'Лучник', 'INT': 'Маг'}


def by_way(d, f):
    """Значение для всех или по классам: строка либо список «Воин: …»."""
    if not d: return ''
    if list(d) == ['']: return f(d[''])
    full = {k: d.get(k, d.get('')) for k in WAY}
    if full['STR'] == full['BOW'] and full['INT'] != full['STR']:
        return '<ul class="nlist"><li><b>Воин и лучник:</b> %s</li><li><b>Маг:</b> %s</li></ul>' % (f(full['STR']), f(full['INT']))
    return '<ul class="nlist">%s</ul>' % ''.join('<li><b>%s:</b> %s</li>' % (WAY[k], f(v)) for k, v in full.items() if v)


thing = lambda n: IT.item_link(n) if IT.norm(n) in IT.LOW else next(('<a href="%s">%s</a>' % (sec_url(k), e(n)) for w, k in (('силовые удары', 'strike'), ('ауры', 'aura')) if n.startswith(w)), e(n))      # «удары под ваше оружие» — не вещь, а слова
low1 = lambda i, s: s[:1].lower() + s[1:] if i else s      # вторая цель после «;» — со строчной
things = lambda v: ', '.join(thing(n) + (' × %s' % num(c).replace(' ', ' ') if c > 1 else '') for n, c in v)


def goals_html(gs):
    return '; '.join('%s%s%s' % (e(low1(i, g['q'])), ': %d' % g['n'] if g['n'] > 1 else '', ' (%s)' % ', '.join(IT.mob_link(MOB[m]) for m in g['mobs']) if g.get('mobs') else ' (%s)' % IT.item_link(g['item']) if g.get('item') else '') for i, g in enumerate(gs))


def keeper(n):
    """Имя из задания -> житель, у которого есть страница."""
    return max((k for k in NPC_SLUG if n == k or n.startswith(k + ' ')), key=len)      # «Кузнец Рамблерсити» -> «Кузнец»


def quest_page(q):
    who = lambda n: '<a href="/npc/%s/">%s</a>' % (NPC_SLUG[keeper(n)], e(n))
    lv, line = q.get('lv'), STORY if q.get('lv') else QUESTS
    st = [('Задание', '%d из %d' % (q['i'], len(line)))] + ([('С уровня', lv)] if lv else []) + [('Даёт', who(q['from'])), ('Сдать', who(q['to']))]
    xp = by_way(q['xp'], lambda v: num(v))
    body = ['<div class="stats%s">%s</div>' % ('' if lv else ' s3', ''.join('<div><span>%s</span><b class="t">%s</b></div>' % x for x in st))]
    if lv: body.append('<section class="lore"><h2>%s</h2><blockquote>%s</blockquote>%s</section>' % (
        'Что случилось', '<br><br>'.join(e(q['offer'].replace('**', '')).split('\n\n')), '<p>%s</p>' % e(q['road']) if q['road'] else ''))
    if q['goals'] or q['todo']: body.append('<section><h2>Что сделать</h2>%s</section>' % (lambda h: h if h.startswith('<ul') else '<p>%s.</p>' % h)(by_way(q['goals'], goals_html) or e(q['todo'])))
    if q['give']: body.append('<section><h2>Что дадут для задания</h2>%s</section>' % (lambda h: h if h.startswith('<ul') else '<p>%s.</p>' % h)(by_way(q['give'], things)))
    hint = by_way(q['hint'], e)
    if hint: body.append('<section><h2>Подсказка</h2>%s</section>' % (hint if hint.startswith('<ul') else '<p>%s</p>' % hint))
    rw = by_way(q['reward'], things)
    body.append('<section><h2>Награда</h2>%s<p>Опыт каждому открытому боевому навыку: %s</p>%s</section>' % ((rw if rw.startswith('<ul') else '<p>%s.</p>' % rw) if rw else '', xp if xp.startswith('<ul') else '<b>%s</b>.' % xp, '<p>И ещё звание «%s» над именем.</p>' % e(q['honor']) if q.get('honor') else ''))
    if q['spots']:
        ls = []
        for s in q['spots']:
            l, ins = IT.loc_at(*s); ls.append('<li>%s%s <span class="muted">—</span> %s</li>' % ('' if ins else 'рядом: ', IT.loc_link(l), xy(*s)))
        body.append('<section><h2>Где искать</h2><ul class="nlist">%s</ul></section>' % ''.join(ls))
    al, at = QUESTS + STORY, q['i'] - 1 + (len(QUESTS) if lv else 0)
    p, n = al[at - 1] if at else None, al[at + 1] if at + 1 < len(al) else None
    body.append('<div class="pn">%s%s</div>' % ('<a class="btn" href="%s">← %s</a>' % (p['url'], e(p['title'])) if p else '<span></span>', '<a class="btn" href="%s">%s →</a>' % (n['url'], e(n['title'])) if n else '<a class="btn" href="/baza/zadaniya-dnya/">Задания дня →</a>'))
    lead = ('Сюжет «%s», глава %d «%s». ' % (STORY_NAME, q['ch'], CHAPTERS[q['ch'] - 1]) if lv else 'Задание обучающей цепочки, номер %d. ' % q['i']) + 'Даёт %s, сдать: %s.' % (q['from'], q['to'])
    return shell(q['url'], e(q['title']), e(lead), '\n'.join(body), eyebrow='Задания', crumbs=[('Задания', '/zadaniya/')], ptitle='%s — задание: что сделать и какая награда | %s' % (q['title'], NAME))


def story_block():
    if not STORY: return ''
    out = ['<section id="syuzhet"><h2>Сюжет «%s»</h2><p>%d задания в трёх главах для тех, кто закончил обучение: с %d до %d уровня. Начинает <a href="/npc/belyy-mag/">Белый Маг</a>. Каждое задание открывается, когда ваш лучший боевой навык дорастёт до нужного уровня. До этого панель заданий показывает, сколько осталось.</p>'
           '<p>Опыт получает каждый открытый боевой навык, ремёслам он не идёт. Если навык упёрся в предел «Башни», его опыт подождёт. Ещё дают золото, свитки в дорогу, пироги, удары или ауры под ваше оружие, а в конце каждой главы зелье опыта.</p></section>' % (STORY_NAME, len(STORY), STORY[0]['lv'], STORY[-1]['lv'])]
    for c, t in enumerate(CHAPTERS, 1):
        rows = []
        for q in STORY:
            if q['ch'] != c: continue
            rows.append([str(q['lv']), '<a href="%s"><b>%s</b></a>' % (q['url'], e(q['title'])), '<a href="/npc/%s/">%s</a>' % (NPC_SLUG[keeper(q['from'])], e(q['from'])),
                         '; '.join(e(low1(i, x['q'])) + (': %d' % x['n'] if x['n'] > 1 else '') for i, x in enumerate(q['goals'][''])), num(q['xp'][''])])
        out.append('<section id="glava-%d"><h2>Глава %d. %s</h2><p>%s</p>%s</section>' % (c, c, e(t), STORY_ABOUT[c - 1], simple_table(['С уровня', 'Задание', 'Кто даёт', 'Что сделать', 'Опыт'], rows, (0, 4))))
    return ''.join(out)


def quests_index():
    rows = []
    for q in QUESTS:
        g = [{'q': 'Взять и надеть выбранное оружие', 'n': 0}] if q['i'] == 3 else q['goals'].get('') or q['goals'].get('STR') or []
        rows.append([str(q['i']), '<a href="%s"><b>%s</b></a>' % (q['url'], e(q['title'])), '<a href="/npc/%s/">%s</a>' % (NPC_SLUG[keeper(q['from'])], e(q['from'])),
                     '; '.join(e(low1(i, x['q'])) + (': %d' % x['n'] if x['n'] > 1 else '') for i, x in enumerate(g)) or e(q['todo'])])
    toc = '<nav class="chips toc" aria-label="На странице"><a href="#obuchenie">Обучение</a>%s</nav>' % ''.join('<a href="#glava-%d">Глава %d. %s</a>' % (i, i, e(t)) for i, t in enumerate(CHAPTERS, 1)) if STORY else ''
    body = toc + ('<section id="obuchenie"><h2>Обучение</h2><p>%d заданий идут одно за другим и доводят примерно до 10 уровня. Начинает цепочку <a href="/npc/belyy-mag/">Белый Маг</a> в Городе Белого камня. Цели одинаковы для всех, а оружие и припасы дают по вашему выбору: воину, лучнику или магу.</p>%s</section>'
            '%s<section><h2>Каждый день и по праздникам</h2><div class="cards"><a class="lcard" href="/baza/zadaniya-dnya/"><b>Задания дня</b><span>Три новых задания каждый день и подарок за вход.</span></a>'
            '<a class="lcard" href="/baza/novyy-god/"><b>Новый год</b><span>Снеговики, снежинки и четыре задания Деда Мороза.</span></a>'
            '<a class="lcard" href="/baza/druzya/"><b>Приглашения друзей</b><span>Подарки вам и другу за каждую его ступень.</span></a></div></section>') % (
        len(QUESTS), simple_table(['№', 'Задание', 'Кто даёт', 'Что сделать'], rows), story_block())
    return shell('/zadaniya/', 'Задания', 'Обучение, сюжет «%s», ежедневные и праздничные задания: цели, награды и подсказки.' % STORY_NAME if STORY else 'Обучающая цепочка с целями и наградами, ежедневные и праздничные задания.', body, ptitle='Задания игры «%s» — цели, награды и подсказки' % NAME)


# ---------- вопросы ----------
def faq_page():
    ans = lambda f: e(f['a'])
    gs = list(dict.fromkeys(f['g'] for f in FAQ))
    links = lambda f: ' '.join('<a href="%s">%s</a>' % (e(u.replace('{{PLAY}}', PLAY)), e(t)) for t, u in f.get('links') or [])
    body = '<nav class="chips toc" aria-label="Темы">%s</nav>' % ''.join('<a href="#%s">%s</a>' % (IT.slug(g), e(g)) for g in gs)
    for g in gs:
        body += '<section id="%s"><h2>%s</h2>%s</section>' % (IT.slug(g), e(g), ''.join(
            '<details class="q" id="%s"><summary>%s</summary><p>%s</p><p class="ql">%s</p></details>' % (IT.slug(f['q'])[:60], e(f['q']), ans(f), links(f)) for f in FAQ if f['g'] == g))
    ld = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': f['q'], 'acceptedAnswer': {'@type': 'Answer', 'text': f['a']}} for f in FAQ]}
    body += '<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace('</', '<\\/')
    body += '<script>(function(){function o(){var d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.tagName==="DETAILS")d.open=true}o();addEventListener("hashchange",o)})()</script>'
    return shell('/voprosy/', 'Вопросы и ответы', 'Коротко о том, что спрашивают чаще всего. Нажмите на вопрос, чтобы открыть ответ.', body, ptitle='Вопросы и ответы об игре «%s»' % NAME)


# ---------- сводная таблица монстров ----------
RANGES = [(0, 5), (6, 10), (11, 15), (16, 20), (21, 25), (26, 30), (31, 99)]


def gold(s):
    a = B['mobs'][s]['au']
    return '—' if not a else str(a[0]) if a[0] == a[1] else '%d–%d' % tuple(a)


def mobs_table():
    head = ['Монстр', 'Ур.', 'Здоровье', 'Опыт', 'Золото', 'Броня', 'От магии']
    label = lambda a, b: 'от %d' % a if b == 99 else '%d–%d' % (a, b)
    out = ['<nav class="chips toc" aria-label="Уровни">%s</nav>' % ''.join('<a href="#u%d">%s ур.</a>' % (a, label(a, b)) for a, b in RANGES)]
    for a, b in RANGES:
        ms = [m for m in IT.D['m'] if a <= m[2] <= b]
        rows = []
        for m in ms:
            s = B['mobs'][m[1]]
            rows.append([IT.mob_link(m) + (' <span class="agr">агр.</span>' if m[3] else ''), str(m[2]), num(m[4]), num(m[5]), gold(m[1])] + [s[k] for k in ('armor', 'magic')])
        out.append('<section id="u%d"><h2>Уровни %s</h2>%s</section>' % (a, label(a, b), simple_table(head, rows, range(1, 5), stack=False)))
    out.append('<section class="muted small"><p>Крепкая броня уменьшает урон от ударов и стрел, сильная защита от магии мешает магам. «Агр.» значит, что монстр нападает первым.</p></section>')
    return shell('/baza/monstry/', 'Все монстры в одной таблице', 'Здоровье, опыт, золото и защита всех монстров по уровням. Добыча и места есть на странице каждого.', ''.join(out), eyebrow='Мир Арены',
                 ptitle='Характеристики монстров игры «%s» — таблица по уровням' % NAME)


MOB_TIPS = {'bow': 'Ловко уходит от стрел, если лучник слабее его.', 'dex': 'Ловкий: часто бьёт критически.', 'def': 'Умеет закрываться от ударов, если воин слабее его.'}


def mob_block(s):
    """Боевые качества для страницы монстра."""
    x = B['mobs'][s]
    rows = [('Броня', x['armor']), ('Защита от магии', x['magic']), ('Критические удары', 'бывают' if x['crit'] else 'нет')]
    if x['au']: rows.append(('Золото', gold(s) + ' Au'))
    li = ''.join('<div><span>%s</span><b>%s</b></div>' % r for r in rows)
    tips = [MOB_TIPS[k] for k in x['tips']]
    return '<section><h2>Боевые качества</h2><div class="props">%s</div>%s<p class="small"><a href="/baza/monstry/">Сравнить всех монстров в одной таблице</a></p></section>' % (
        li, '<ul class="nlist">%s</ul>' % ''.join('<li>%s</li>' % t for t in tips) if tips else '')


# ---------- содержание ----------
A_ = lambda *ks: [(ART[k]['url'], ART[k]['title']) for k in ks]
S_ = lambda *ks: [(sec_url(k), SEC[k][2]) for k in ks]
HUBS = [
    ('Новичку', A_('nachalo') + [('/zadaniya/', 'Задания'), ('/voprosy/', 'Вопросы и ответы')] + A_('upravlenie', 'bezopasnost')),
    ('Герой', [('/umeniya/', 'Навыки'), ('/umeniya/#bashnya', '«Башня»'), ('/umeniya/#umeniya-voina', 'Способности воина'), ('/magiya/', 'Магия')] + A_('klassy', 'fraktsii', 'opyt', 'dushi')),
    ('Бой', A_('boy', 'smert', 'zony', 'ohota') + [('/kogo-bit/', 'Кого бить на моём уровне')]),
    ('Оружие', S_('sword', 'bow', 'arrow', 'staff')),
    ('Броня и одежда', S_('helmet', 'body', 'pants', 'boots', 'cloak', 'robe', 'shield')),
    ('Украшения и котомки', S_('ring', 'amulet', 'belt', 'bag') + A_('artefakty', 'kotomka')),
    ('Припасы', S_('strike', 'aura', 'food', 'drink', 'potion', 'teleport', 'lower')),
    ('Сырьё', S_('wood', 'board', 'ore', 'ingot', 'hide', 'leather', 'bone', 'rest')),
    ('Ремесло', A_('remeslo') + [('/recepty/', 'Рецепты'), ('/kalkulyator/', 'Калькулятор крафта'), ('/remesla/', 'Рубка и руда')] + S_('axe', 'pick', 'saw', 'form', 'scraper', 'hand') + [('/baza/izdeliya/', 'Изделия на продажу')] + A_('prochnost')),
    ('Мир Арены', [('/map/', 'Карта мира'), ('/locations/', 'Города и земли'), ('/mobs/', 'Монстры'), ('/baza/monstry/', 'Монстры в таблице'), ('/npc/', 'Жители и торговцы')] + A_('zamki', 'teleporty') + [('/redkaya-dobycha/', 'Самая редкая добыча')]),
    ('Игроки и торговля', A_('gruppa', 'klany', 'druzya', 'pochta', 'broker', 'dengi', 'pisar')),
    ('События', A_('turnir', 'sunduk', 'zadaniya-dnya', 'novyy-god', 'dvoynoy-opyt') + [('/news/', 'Новости')]),
]
ICON = {'Новичку': 'n:elder', 'Герой': 'n:town-trainer', 'Бой': 'i:меч заката', 'Оружие': 'i:громовержец', 'Броня и одежда': 'i:броня стража', 'Украшения и котомки': 'i:алмазное кольцо',
        'Припасы': 'i:силовой удар мастера', 'Сырьё': 'i:железная руда', 'Ремесло': 'i:молот', 'Мир Арены': 'm:lesnoy-goblin', 'Игроки и торговля': 'i:золотые монеты', 'События': 'i:зелье опыта +30%'}


def hub_icon(t):
    k, v = ICON[t].split(':', 1)
    if k == 'n': return '<img class="hico f" src="/img/npc/%s.webp" width="44" height="44" alt="">' % v
    if k == 'm': return IT.mob_ico(v, 'hico')
    return IT.ico(v, 'hico')


POP = [('/baza/nachalo/', 'С чего начать'), ('/kogo-bit/', 'Кого бить'), ('/umeniya/#bashnya', '«Башня»'), ('/baza/silovye-udary/', 'Силовые удары'), ('/baza/prochnost/', 'Починка'), ('/baza/klany/', 'Кланы'), ('/baza/opyt/', 'Таблица опыта')]


def hub():
    cards = ''.join('<section class="hcard"><h2>%s%s</h2><ul>%s</ul></section>' % (hub_icon(t), e(t), ''.join('<li><a href="%s">%s</a></li>' % (u, e(x)) for u, x in ls)) for t, ls in HUBS)
    n = len(IT.ALL)
    find = ('<button type="button" class="bigfind" data-search><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M16.5 16.5 21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'
            '<span>Найти вещь, монстра, жителя или ответ</span></button><div class="chips pop"><span class="muted">Часто ищут:</span>%s</div>') % ''.join('<a href="%s">%s</a>' % (u, e(t)) for u, t in POP)
    return shell('/baza/', 'База знаний', '%s %s, %d монстра, %d жителей, задания, правила и ответы на вопросы. Всё об игре в одном месте.' % (num(n), plural(n, 'предмет', 'предмета', 'предметов'), len(IT.D['m']), len(NPCS)),
                 find + '<div class="hubs">%s</div>' % cards, eyebrow='«%s»' % NAME, ptitle='База знаний игры «%s»: предметы, монстры, задания и правила' % NAME,
                 desc='База знаний игры «%s»: %d предметов с описаниями и ценами, монстры, жители, задания, навыки, магия, ремесло и ответы на частые вопросы.' % (NAME, n), rep=False)


def home_cards():
    """Краткое содержание для главной: по нескольку ссылок из каждого раздела."""
    return '<div class="kbh">%s</div>' % ''.join('<div><h3>%s%s</h3><p>%s</p></div>' % (
        hub_icon(t), e(t), ' · '.join('<a href="%s">%s</a>' % (u, e(x)) for u, x in ls[:5])) for t, ls in HUBS)


# ---------- поиск ----------
def search_index():
    """assets/poisk.json: [что это, название, адрес, слова, пояснение]."""
    r = [['Житель', n, '/npc/%s/' % NPC_SLUG[n], ABOUT[n][0], ABOUT[n][0]] for n in NPCS]
    r += [['Задание', q['title'], q['url'], 'задание квест', '%sДаёт %s' % ('С %d уровня. ' % q['lv'] if q.get('lv') else '', q['from'])] for q in QUESTS + STORY]
    r += [['Правила', a['title'], a['url'], a['find'], a['lead']] for a in ART.values()]
    r += [['Раздел', s[2], '/baza/%s/' % s[1], s[3], '%d шт. в одной таблице' % len(of_kind(s[0]))] for s in SECTIONS]
    r += [['Раздел', 'Изделия на продажу', '/baza/izdeliya/', 'товары подкова сундук заработок', ''], ['Раздел', 'Монстры в таблице', '/baza/monstry/', 'характеристики монстров мобы атака защита броня', ''],
          ['Раздел', 'База знаний', '/baza/', 'база знаний содержание справка', ''], ['Раздел', 'Задания', '/zadaniya/', 'квесты задания', ''], ['Раздел', 'Жители и торговцы', '/npc/', 'нпс npc жители торговцы магазины', ''],
          ['Раздел', 'Вопросы и ответы', '/voprosy/', 'вопрос faq помощь', '']]
    r += [['Вопрос', f['q'], '/voprosy/#' + IT.slug(f['q'])[:60], f.get('tags', ''), f['a'][:90].rsplit(' ', 1)[0] + '…' if len(f['a']) > 90 else f['a']] for f in FAQ]
    json.dump(r, open(os.path.join(ROOT, 'assets/poisk.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


def build():
    want = {'baza': {'index.html'}, 'npc': {'index.html'}, 'zadaniya': {'index.html'}}
    pages = {'/baza/': hub(), '/baza/monstry/': mobs_table(), '/baza/izdeliya/': goods_page(), '/npc/': npc_index(), '/zadaniya/': quests_index(), '/voprosy/': faq_page()}
    pages.update({'/baza/%s/' % s[1]: section_page(s) for s in SECTIONS})
    pages.update({a['url']: article(a) for a in ART.values()})
    pages.update({'/npc/%s/' % NPC_SLUG[n]: npc_page(n) for n in NPCS})
    pages.update({q['url']: quest_page(q) for q in QUESTS + STORY})
    for p, s in pages.items():
        write(p, s)
        d = p.strip('/').split('/')
        if len(d) == 2: want[d[0]].add(d[1])
    for d, keep in want.items():                      # страницы, которых больше нет
        for x in os.listdir(os.path.join(ROOT, d)):
            if x not in keep: shutil.rmtree(os.path.join(ROOT, d, x))
    search_index()
    print('база знаний: %d страниц' % len(pages))
