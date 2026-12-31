"""Общие настройки сайта. Адрес, название и ссылки меняются только здесь.

После правки запустите из корня репозитория:  python3 _build/build.py
Он перепишет все страницы, sitemap.xml, robots.txt, CNAME, манифест и картинки-превью.
"""
import html, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

HOST = 'arena2d-fans.ru'                     # адрес этого сайта
SITE = 'https://' + HOST
NAME = 'Мир Арены'                           # название игры
FULL = 'Мир Арены — справочник игрока'       # название сайта
GAME = 'https://mirareny.ru'                 # сайт игры
PLAY = GAME + '/login#reg'                   # куда ведут кнопки «Играть»
HOME = GAME + '/home'                        # куда ведёт кнопка «Сайт игры»
FORUM = 'https://forum.arena2d-fans.ru'      # пустая строка — убрать форум из меню и новостей
FORUM_FEED = False                           # показывать на главной свежие темы форума
REPORT = 'https://vk.me/join/NVCnqEC6NfPI6hRzASA8z0_OZMQvgGF81BE='   # чат, куда уходят сообщения об ошибках
GAME3D = 'https://mirareny.ru/3d/'   # адрес 3D-игры для кнопок «Играть» в разделе /3d/; пусто — кнопок нет
METRIKA = 115014270
V = {'css': 23, 'tools': 28, 'calc': 4, 'data': 23, 'd3': 1}   # номера версий файлов: увеличьте, если правили сам файл

GAME_HOST = GAME.split('//')[1]

LOGO = '<a class="logo" href="/">Мир <span>Арены</span> <small class="fan">справочник</small></a>'
MENU = [('/baza/', 'База знаний'), ('/mobs/', 'Монстры'), ('/items/', 'Предметы'), ('/map/', 'Карта'), ('/magiya/', 'Магия'),
        ('/tools/', 'Инструменты'), ('/3d/', '3D')] + ([(FORUM + '/', 'Форум')] if FORUM else []) + [('/news/', 'Новости')]
SEARCH = ('<button class="sbtn" type="button" data-search aria-label="Поиск по сайту"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">'
          '<circle cx="11" cy="11" r="7" fill="none" stroke="currentColor" stroke-width="2.4"/><path d="M16.5 16.5 21 21" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg></button>')


def links(m):
    return ''.join('<a href="%s">%s</a>' % x for x in m)


GAMESITE = '<a class="btn gsite" href="%s" aria-label="Сайт игры">Сайт<span>&nbsp;игры</span></a>' % HOME
HEADER = ('<header class="top"><div class="bar">\n  %s\n  <nav class="nav">%s</nav>\n  %s\n  %s\n  <a class="btn hot" href="%s">Играть</a>\n</div></header>\n'
          % (LOGO, links(MENU), SEARCH, GAMESITE, PLAY))
ABOUT = ('Справочник игроков браузерной игры «%s». Данные взяты из самой игры. Сайт игры — <a href="%s/">%s</a>. '
         'Справочник использует Яндекс Метрику для подсчёта посещений.' % (NAME, GAME, GAME_HOST))
FOOT = '<footer class="foot"><div class="wrap fw">\n  <span>%s</span>\n  <nav>%s</nav>\n</div></footer>\n' % (ABOUT, links([('/', 'Главная')] + MENU))
METRIKA_JS = ("""<script>(function(m,e,t,r,i,k,a){m[i]=m[i]||function(){(m[i].a=m[i].a||[]).push(arguments)};m[i].l=1*new Date();for(var j=0;j<document.scripts.length;j++){if(document.scripts[j].src===r){return;}}k=e.createElement(t),a=e.getElementsByTagName(t)[0],k.async=1,k.src=r,a.parentNode.insertBefore(k,a)})(window,document,'script','https://mc.yandex.ru/metrika/tag.js','ym');ym(%d,'init',{webvisor:false,clickmap:false,trackLinks:true,accurateTrackBounce:true});
document.addEventListener('click',function(e){var a=e.target.closest('a[href]');if(a&&a.getAttribute('href').indexOf('%s')===0&&a.getAttribute('href').indexOf('/home')<0){try{ym(%d,'reachGoal','play_click',{place:'подстраница'})}catch(_){}}});</script>\n"""
              % (METRIKA, GAME, METRIKA))
FOOTER = ('\n<section class="cta wrap"><div><h2>Попробуй сам</h2><p>«%s» — бесплатная онлайн-игра прямо в браузере, на компьютере и телефоне.</p></div>'
          '<a class="btn hot" href="%s">Играть бесплатно</a></section>\n%s%s<script src="/assets/tools.js?v=%d" defer></script>\n</body></html>\n'
          % (NAME, PLAY, FOOT, METRIKA_JS, V['tools']))


def e(s):
    return html.escape(str(s), quote=True)


def page(path, title, desc, crumbs, body, og_image=None, head_extra=''):
    url = SITE + path
    img = og_image or SITE + '/og.jpg'
    ld = {"@context": "https://schema.org", "@type": "BreadcrumbList",
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (n, u) in enumerate(crumbs)]}
    head = ('<!DOCTYPE html>\n<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
            '<title>%s</title>\n<meta name="description" content="%s">\n<link rel="canonical" href="%s">\n%s'
            '<meta property="og:type" content="website"><meta property="og:site_name" content="%s">\n'
            '<meta property="og:title" content="%s"><meta property="og:description" content="%s">\n'
            '<meta property="og:url" content="%s"><meta property="og:image" content="%s"><meta name="twitter:card" content="summary_large_image">\n'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml"><link rel="icon" href="/favicon.png" type="image/png"><link rel="apple-touch-icon" href="/apple-touch-icon.png"><link rel="manifest" href="/manifest.webmanifest"><meta name="theme-color" content="#0d1a17">\n'
            '<link href="/assets/fonts.css" rel="stylesheet">\n<link rel="stylesheet" href="/assets/site.css?v=%d">\n'
            '<script type="application/ld+json">%s</script>\n</head><body>\n') % (
        e(title), e(desc), url, head_extra, e(FULL), e(title), e(desc), url, img, V['css'], json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'))
    cr = ' <span>›</span> '.join(('<a href="%s">%s</a>' % (u, e(n))) if i < len(crumbs) - 1 else '<span aria-current="page">%s</span>' % e(n)
                                 for i, (n, u) in enumerate(crumbs))
    return head + HEADER + '<main class="wrap">\n<nav class="crumbs" aria-label="Навигация">' + cr + '</nav>\n' + body + '\n</main>' + FOOTER


def write(path, s):
    full = os.path.join(ROOT, path.strip('/'), 'index.html')
    os.makedirs(os.path.dirname(full), exist_ok=True)
    open(full, 'w', encoding='utf-8').write(s)


def fill(s):
    """Подставляет настройки в шаблоны из _build/src: {{SITE}}, {{PLAY}} и т. д."""
    d = {'SITE': SITE, 'HOST': HOST, 'NAME': NAME, 'FULL': FULL, 'GAME': GAME, 'GAME_HOST': GAME_HOST, 'PLAY': PLAY, 'FORUM': FORUM, 'ABOUT': ABOUT,
         'LOGO': LOGO, 'MENU': links(MENU), 'SEARCH': SEARCH, 'GAMESITE': GAMESITE, 'HOME': HOME, 'METRIKA': METRIKA, 'REPORT': REPORT, **{'V_' + k: v for k, v in V.items()}}
    s = re.sub(r'\{\{(\w+)\}\}', lambda m: str(d[m.group(1)]) if m.group(1) in d else m.group(0), s)
    left = re.findall(r'\{\{\w+\}\}', s)
    assert not left, 'нет значения для ' + ', '.join(left)
    return s


def plural(n, one, few, many):
    n = abs(n)
    if n % 10 == 1 and n % 100 != 11:
        return one
    if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14:
        return few
    return many
