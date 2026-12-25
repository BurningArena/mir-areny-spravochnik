#!/usr/bin/env python3
"""Страницы новостей из news.json: /news/, /news/<дата>-<заголовок>/ и RSS /news/rss.xml.

Запускается вместе со всеми страницами:  python3 _build/build.py
Адрес новости = дата + первые 6 слов заголовка латиницей. Так же его считает главная (index.html).
Если рядом есть шрифты (_build/fonts), заодно рисуется картинка-превью для соцсетей.
"""
import datetime, email.utils, html, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import FORUM, NAME, PLAY, ROOT, SITE, V, e, page, write  # noqa: E402
import items as IT  # noqa: E402

NEWS = json.load(open(os.path.join(ROOT, 'news.json'), encoding='utf-8'))
NEWS.sort(key=lambda n: n['date'], reverse=True)  # стабильная сортировка: порядок в файле внутри дня сохраняется
MONTHS = ['января', 'февраля', 'марта', 'апреля', 'мая', 'июня', 'июля', 'августа', 'сентября', 'октября', 'ноября', 'декабря']

OG = None  # модуль картинок-превью, его подставляет build.py


def nslug(n):
    return n['date'] + '-' + '-'.join(IT.slug(n['title']).split('-')[:6])


def rudate(d):
    y, m, dd = map(int, d.split('-'))
    return '%d %s %d' % (dd, MONTHS[m - 1], y)


def forum_link(n):
    u = n.get('forum') or ''
    return u if FORUM and u.startswith(FORUM + '/') else ''


def picture(n, cls):
    # необязательная картинка новости: "img" — путь от корня сайта (3:2), "alt" — что на ней
    if not (n.get('img') or '').startswith('/'):
        return ''
    return '<img class="%s" src="%s" alt="%s" width="1080" height="720">' % (cls, e(n['img']), e(n.get('alt', '')))


def sections(n):
    # большая новость по разделам: "sections": [{"h", "text", "items", "shots"}]; всё, кроме "h", необязательно
    return ''.join('<h2>%s</h2>%s%s%s' % (
        e(x['h']), ''.join('<p>%s</p>' % e(t) for t in ([x['text']] if x.get('text') else [])),
        '<ul class="nlist">%s</ul>' % ''.join('<li>%s</li>' % e(i) for i in x['items']) if x.get('items') else '',
        shots(x)) for x in n.get('sections') or [])


def shots(n):
    # необязательные снимки на странице новости: "shots": [{"img", "alt", "text", "w", "h"}]
    out = ''.join('<figure><a href="%s"><img src="%s" alt="%s" width="%d" height="%d" loading="lazy"></a>%s</figure>' % (
        e(x['img']), e(x['img']), e(x.get('alt') or x.get('text', '')), x['w'], x['h'],
        '<figcaption>%s</figcaption>' % e(x['text']) if x.get('text') else '') for x in n.get('shots') or [])
    return '<div class="nshots">%s</div>' % out if out else ''


def post_card(n):
    p = '/news/%s/' % nslug(n)
    return ('<article class="post">' + picture(n, 'npic') + '<span class="k">%s</span><time datetime="%s">%s</time><h3><a href="%s">%s</a></h3>%s</article>' % (
        e(n.get('tag', '')), e(n['date']), rudate(n['date']), p, e(n['title']), ('<p>%s</p>' % e(n['text'])) if n.get('text') else ''))


RSS_LINK = '<link rel="alternate" type="application/rss+xml" title="Новости игры «%s»" href="/news/rss.xml">' % NAME


def with_rss(s):
    css = '<link rel="stylesheet" href="/assets/site.css?v=%d">' % V['css']
    return s.replace(css, css + '\n' + RSS_LINK, 1)


def news_page(i, n):
    p = '/news/%s/' % nslug(n)
    items = ''.join('<li>%s</li>' % e(x) for x in n.get('items') or [])
    fl = forum_link(n)
    others = [x for x in NEWS if x is not n][:4]
    body = ('<article class="mob newsp">\n<header class="phead"><span class="eyebrow">%s</span><h1>%s</h1>\n'
            '<p class="muted"><time datetime="%s">%s</time></p></header>\n%s%s%s%s%s\n</article>\n'
            '<section><h2>Другие новости</h2><div class="news">%s</div><p><a class="btn" href="/news/">Все новости</a></p></section>') % (
        e(n.get('tag', 'Новости')), e(n['title']), e(n['date']), rudate(n['date']), picture(n, 'nbig'),
        (('<p class="lead">%s</p>' % e(n['text'])) if n.get('text') else '') + (('<p>%s</p>' % e(n['thanks'])) if n.get('thanks') else ''),
        ('<ul class="nlist">%s</ul>' % items) if items else '', shots(n) + sections(n) + (('<p>%s</p>' % e(n['end'])) if n.get('end') else ''),
        ('<p class="btns">%s%s</p>' % (('<a class="btn hot" href="%s">%s</a> ' % (e(n['link']), e(n.get('linktext') or 'Открыть раздел'))) if (n.get('link') or '').startswith(('/', PLAY)) else '',
                                        ('<a class="btn%s" href="%s">Обсудить на форуме</a>' % ('' if n.get('link') else ' hot', e(fl))) if fl else '')) if fl or n.get('link') else '',
        ''.join(post_card(x) for x in others))
    desc = n.get('text') or n['title']
    if n.get('items'):
        desc = (desc.rstrip(':') + ': ' + '; '.join(n['items'][:4])).strip()
    desc = desc[:240]
    img = None
    pic = os.path.join(ROOT, 'img/og/news/%s.jpg' % nslug(n))
    if OG is not None:
        OG.card(n.get('tag') or 'Новости', n['title'], n.get('text') or '', [('Дата', rudate(n['date']))], None, pic)
    if os.path.exists(pic):
        img = SITE + '/img/og/news/%s.jpg' % nslug(n)
    return p, with_rss(page(p, '%s — новости игры «%s»' % (n['title'], NAME), desc,
                               [('Главная', '/'), ('Новости', '/news/'), (n['title'], p)], body, img))


def index_page():
    body = ('<header class="phead"><span class="eyebrow">Новости</span><h1>Что нового</h1>'
            '<p class="lead">Обновления и события игры. Подпишитесь на <a href="/news/rss.xml">RSS</a>, чтобы не пропускать.</p></header>\n'
            '<div class="news">%s</div>') % ''.join(post_card(n) for n in NEWS)
    return with_rss(page('/news/', 'Новости игры «%s» — обновления и события' % NAME,
                            'Все новости игры «%s»: обновления, события и изменения баланса.' % NAME,
                            [('Главная', '/'), ('Новости', '/news/')], body))


def rss():
    out = []
    for n in NEWS:
        p = SITE + '/news/%s/' % nslug(n)
        y, m, d = map(int, n['date'].split('-'))
        dt = datetime.datetime(y, m, d, 12, 0, tzinfo=datetime.timezone(datetime.timedelta(hours=5)))
        desc = html.escape(n.get('text') or '')
        if n.get('items'):
            desc += html.escape('<ul>' + ''.join('<li>%s</li>' % html.escape(x) for x in n['items']) + '</ul>')
        out.append('<item><title>%s</title><link>%s</link><guid isPermaLink="true">%s</guid><pubDate>%s</pubDate><category>%s</category><description>%s</description></item>' % (
            html.escape(n['title']), p, p, email.utils.format_datetime(dt), html.escape(n.get('tag', '')), desc))
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
            '<title>Новости игры «%s»</title><link>%s/news/</link>'
            '<atom:link href="%s/news/rss.xml" rel="self" type="application/rss+xml"/>'
            '<description>Обновления и события игры</description><language>ru</language>\n%s\n</channel></rss>\n') % (NAME, SITE, SITE, '\n'.join(out))


def build():
    # убрать страницы удалённых новостей
    want = {nslug(n) for n in NEWS}
    for base, tail in (('news', ''), ('img/og/news', '.jpg')):
        d = os.path.join(ROOT, base)
        os.makedirs(d, exist_ok=True)
        for f in os.listdir(d):
            full = os.path.join(d, f)
            if tail and f.endswith(tail) and f[:-len(tail)] not in want:
                os.remove(full)
            elif not tail and os.path.isdir(full) and f not in want:
                shutil.rmtree(full)
    write('/news/', index_page())
    for i, n in enumerate(NEWS):
        write(*news_page(i, n))
    open(os.path.join(ROOT, 'news/rss.xml'), 'w', encoding='utf-8').write(rss())
