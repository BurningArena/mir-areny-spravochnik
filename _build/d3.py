#!/usr/bin/env python3
"""Раздел 3D: /3d/ и его инструменты. Данные assets/3d/*.json сняты с 3D-игры, к данным 2D отношения не имеют.

Сами инструменты рисует assets/3d.js; здесь заголовки, описания и списки, которые видны и без JavaScript.
"""
import json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import FOOT, GAME3D, HEADER, MENU, METRIKA_JS, ROOT, V, e, links, page, plural, write  # noqa: E402

D = json.load(open(os.path.join(ROOT, 'assets/3d/data.json'), encoding='utf-8'))
IT, MOBS, SPELLS, REC = D['items'], D['mobs'], D['spells'], D['rec']
num = lambda n: '{:,}'.format(n).replace(',', ' ')
N = lambda n, *w: '%s %s' % (num(n), plural(n, *w))
POINTS = sum(m['c'] for m in MOBS)

TOOLS = [
    ('veshchi', '/3d/veshchi/', 'Вещи', 'Вещи и цены', 'Вещи в 3D-версии «Мира Арены»: где взять и сколько стоят',
     'Поиск по всем вещам 3D-версии: свойства, цены в лавках, с кого падают и как сделать самому.', 'Нажмите на вещь: покажем, кто её продаёт, с кого она падает и из чего делается. Цены указаны без навыка «Скидка».'),
    ('lavki', '/3d/lavki/', 'Лавки', 'Лавки по городам', 'Лавки 3D-версии «Мира Арены»: кто что продаёт',
     'Товары и цены каждого торговца 3D-версии по городам, с местом на карте.', 'Выберите город и торговца. Цены указаны без навыка «Скидка».'),
    ('moby', '/3d/moby/', 'Кого бить', 'Кого бить на моём уровне', 'Монстры 3D-версии «Мира Арены»: кого бить на моём уровне',
     'Подбор монстров под уровень героя в 3D-версии: опыт, здоровье, места и добыча с шансами.', 'Поставьте свой уровень. Нажмите на монстра, чтобы увидеть добычу и места.'),
    ('karta', '/3d/karta/', 'Карта', 'Карта мира 3D', 'Карта 3D-версии «Мира Арены»: монстры, торговцы, деревья и рудники',
     'Интерактивная карта 3D-мира: места всех монстров, торговцев, деревьев, рудников и станков.', 'Выберите, что показать. Карту можно двигать, а масштаб менять колёсиком или двумя пальцами.'),
    ('magiya', '/3d/magiya/', 'Умения', 'Умения и магия', 'Умения и заклинания 3D-версии «Мира Арены»',
     'Все приёмы боя и заклинания 3D-версии: действие, мана, чтение, перезарядка и нужный навык.', 'Поставьте уровень навыка, чтобы увидеть только то, что уже открыто.'),
    ('primerka', '/3d/primerka/', 'Примерочная', 'Примерочная', 'Примерочная 3D-версии «Мира Арены»: соберите комплект и узнайте цену',
     'Соберите комплект вещей и артефактов для 3D-версии: сумма свойств и цена в лавках.', 'Соберите комплект под свой уровень: сразу видно, что он даёт и сколько стоит. Готовый набор можно отправить другу ссылкой.'),
    ('remeslo', '/3d/remeslo/', 'Ремесло', 'Ремесло: сколько нужно сырья', 'Калькулятор ремесла 3D-версии «Мира Арены»',
     'Калькулятор ремесла 3D-версии: сырьё, инструменты, навыки и порядок работы для каждой вещи.', 'Выберите вещь и количество: посчитаем всё сырьё, начиная с руды, брёвен и шкур.'),
]
MENU3 = [(t[1], t[2]) for t in TOOLS] + [('/', 'Справочник 2D')]
PLAY3 = '<a class="btn hot" href="%s">Играть в 3D</a>' % GAME3D if GAME3D else ''


def shell(path, title, desc, crumbs, body, p):
    """Обычная страница справочника, но с меню раздела и без кнопок 2D-игры."""
    s = page(path, title, desc, crumbs, '\0', head_extra='<link rel="stylesheet" href="/assets/3d.css?v=%d">\n' % V['d3'])
    top = s[:s.index('\0')]
    nav = ''.join('<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == path else '', n) for u, n in MENU3)
    head = ('<header class="top"><div class="bar">\n  <a class="logo" href="/3d/">Мир <span>Арены</span> <small class="fan">3D</small></a>\n  <nav class="nav" aria-label="Раздел 3D">%s</nav>\n  %s\n</div></header>\n' % (nav, PLAY3))
    assert HEADER in top
    top = top.replace(HEADER, head).replace('<body>', '<body class="d3" data-p="%s" data-v="%d">' % (p, V['d3']))
    # site.css кончается раньше 3d.css: общий стиль должен идти первым
    own = '<link rel="stylesheet" href="/assets/3d.css?v=%d">\n' % V['d3']
    css = '<link rel="stylesheet" href="/assets/site.css?v=%d">\n' % V['css']
    top = top.replace(own, '').replace(css, css + own)
    foot = FOOT.replace(links(MENU), links([('/3d/', 'Раздел 3D')] + MENU3))
    return top + body + '\n</main>\n' + foot + METRIKA_JS + '<script src="/assets/3d.js?v=%d" defer></script>\n</body></html>\n' % V['d3']


def static(p):
    """Список для поисковиков и тех, у кого не работает JavaScript: инструмент ставит себя на его место."""
    if p in ('veshchi', 'primerka'):
        l = ['%s%s' % (o['n'], ', с %d уровня' % o['l'] if o.get('l') and not o.get('k') else '') for o in IT.values() if o['c'] != 'recipe']
    elif p == 'moby' or p == 'karta':
        l = ['%s, %d уровень: %s' % (m['n'], max(0, m['l']), ' · '.join(x[0] for x in m['p'][:3])) for m in MOBS]
    elif p == 'lavki':
        l = sorted({'%s: %s' % (n[4], n[0]) for n in D['npcs'] if n[1]})
    elif p == 'magiya':
        l = ['%s: %s' % (s['n'], s['d']) for s in SPELLS]
    else:
        l = sorted({IT[str(r['o'][0])]['n'] for r in REC.values() if r.get('o')})
    return '<ul class="lst">%s</ul>' % ''.join('<li>%s</li>' % e(x) for x in l)


def hub():
    face = lambda *f: '<span class="rd">%s</span>' % ''.join('<img class="lic" src="/img/3d/lico/%s.webp" alt="" width="42" height="52" loading="lazy">' % x for x in f)
    zn = lambda l: '<span class="rd">%s</span>' % ''.join('<span class="zn" style="background-position:%dpx %dpx"></span>' % (-(i % 32) * 36, -(i // 32) * 36) for i in l)
    ic = lambda *n: zn([next(o['i'] for o in IT.values() if o['n'] == x) for x in n])
    sp = lambda *n: zn([next(s['i'] for s in SPELLS if s['n'] == x) for x in n])
    art = {'veshchi': ic('Меч воина', 'Щит Малкольма', 'Алмазный посох', 'Великий лук'), 'lavki': ic('Хлеб', 'Гигантская котомка', 'Камень возврата'), 'moby': face('wolf', 'goblin', 'bear', 'golem'),
           'karta': '', 'magiya': sp('Огненный шар', 'Ураган', 'Силовой удар', 'Уворот'), 'primerka': ic('Черный шлем', 'Броня стража', 'Плащ стража', 'Сапоги стража'), 'remeslo': ic('Медная руда', 'Слиток меди', 'Молот')}
    txt = {'veshchi': N(len(IT), 'вещь', 'вещи', 'вещей') + ': свойства, цены и откуда они берутся.', 'lavki': 'Что продаёт каждый торговец и почём.', 'moby': N(len(MOBS), 'вид', 'вида', 'видов') + ' монстров под ваш уровень.',
           'karta': N(POINTS, 'монстр', 'монстра', 'монстров') + ', торговцы, деревья и рудники на своих местах.', 'magiya': N(len(SPELLS), 'умение', 'умения', 'умений') + ': действие, мана и перезарядка.',
           'primerka': 'Соберите комплект и узнайте, что он даёт и сколько стоит.', 'remeslo': N(sum(1 for r in REC.values()), 'рецепт', 'рецепта', 'рецептов') + ' и расчёт сырья до последнего бревна.'}
    b = ('<div class="phead"><h1>Мир Арены 3D</h1><p class="lead">Инструменты для 3D-версии. Вещи, цены, монстры и магия здесь свои, не такие, как в 2D.</p></div>\n'
         '<div class="nai"><input id="nai" type="search" aria-label="Поиск по разделу 3D" placeholder="Найти вещь, монстра, умение или торговца" autocomplete="off"><ul id="nair" hidden></ul></div>\n<div class="ins">%s</div>\n'
         % ''.join('<a href="%s" class="i-%s"><b>%s</b><span class="t">%s</span>%s</a>' % (t[1], t[0], t[2], txt[t[0]], art[t[0]]) for t in TOOLS))
    write('/3d/', shell('/3d/', 'Мир Арены 3D: вещи, монстры, карта и калькуляторы', 'Инструменты для 3D-версии «Мира Арены»: вещи и цены, лавки, монстры, карта мира, умения, примерочная и ремесло.', [('Главная', '/'), ('3D', '/3d/')], b, 'hub'))


def build():
    hub()
    for p, u, short, h1, title, desc, lead in TOOLS:
        b = '<div class="phead"><h1>%s</h1><p class="lead">%s</p></div>\n<div id="app">%s</div>' % (h1, lead, static(p))
        write(u, shell(u, title, desc, [('Главная', '/'), ('3D', '/3d/'), (short, u)], b, p))
