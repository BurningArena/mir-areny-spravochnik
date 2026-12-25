#!/usr/bin/env python3
"""Картинки-превью для соцсетей 1200×630: общая og.jpg, монстры, локации и новости.

Нужны Pillow, cairocffi и шрифты из _build/fonts. Запускается вместе со всеми страницами:  python3 _build/build.py
"""
import os, sys
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import HOST, NAME, ROOT, plural  # noqa: E402
import items as IT  # noqa: E402

FONTS = os.path.join(ROOT, '_build/fonts')
W, H = 1200, 630
BG = (13, 26, 23)
INK = (238, 246, 244)
MUTED = (159, 184, 178)
RED = (255, 90, 69)
RED2 = (255, 123, 82)

D = IT.D


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


F_TITLE = lambda s: font('manrope-all-800-normal.ttf', s)
F_TEXT = lambda s: font('manrope-all-600-normal.ttf', s)
F_PIX = lambda s: font('press-start-2p-all-400-normal.ttf', s)

# ---------- фон: ночной город с затемнением слева (рисуется один раз) ----------
def make_bg():
    src = Image.open(os.path.join(ROOT, 'img/night.webp')).convert('RGB')
    sc = max(W / src.width, H / src.height)
    src = src.resize((round(src.width * sc), round(src.height * sc)), Image.LANCZOS)
    x0 = (src.width - W) // 2; y0 = (src.height - H) // 2
    src = src.crop((x0, y0, x0 + W, y0 + H))
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, W, 0)
    r, gg, b = [v / 255 for v in BG]
    g.add_color_stop_rgba(0, r, gg, b, .97)
    g.add_color_stop_rgba(.55, r, gg, b, .86)
    g.add_color_stop_rgba(1, r, gg, b, .45)
    c.set_source(g); c.paint()
    ov = Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1)
    base = src.convert('RGBA')
    base.alpha_composite(ov)
    return base


BASE = make_bg()
SPR = {k: Image.open(os.path.join(ROOT, 'img/mobs/%s.png' % k)).convert('RGBA') for k in ['bear', 'goblin', 'golem', 'wolf']}


def sprite_for(name):
    n = name.lower()
    for key, k in [('медвед', 'bear'), ('гоблин', 'goblin'), ('голем', 'golem'), ('волк', 'wolf'), ('волчон', 'wolf'), ('вожак волков', 'wolf')]:
        if key in n:
            return SPR[k]
    return None


def shapes(boxes, pill):
    """Скруглённые плашки сглаженно через cairo, возвращает RGBA-слой."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    c = cairo.Context(s)

    def rr(x, y, w, h, r):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -1.5708, 0); c.arc(x + w - r, y + h - r, r, 0, 1.5708)
        c.arc(x + r, y + h - r, r, 1.5708, 3.1416); c.arc(x + r, y + r, r, 3.1416, 4.7124); c.close_path()
    for (x, y, w, h) in boxes:
        rr(x, y, w, h, 22); c.set_source_rgba(18 / 255, 36 / 255, 31 / 255, .88); c.fill_preserve()
        c.set_source_rgba(214 / 255, 238 / 255, 245 / 255, .16); c.set_line_width(1.5); c.stroke()
    x, y, w, h = pill
    rr(x, y, w, h, h / 2); c.set_source_rgb(*[v / 255 for v in RED]); c.fill()
    return Image.frombuffer('RGBA', (W, H), bytes(s.get_data()), 'raw', 'BGRA', 0, 1)


def wrap(draw, text, f, maxw):
    words, lines, cur = text.split(), [], ''
    for w in words:
        t = (cur + ' ' + w).strip()
        if draw.textlength(t, font=f) <= maxw or not cur:
            cur = t
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_title(draw, text, maxw, sizes=(88, 78, 70, 62, 56, 50, 44)):
    for sz in sizes:
        f = F_TITLE(sz)
        ls = wrap(draw, text, f, maxw)
        if len(ls) <= 2 and all(draw.textlength(l, font=f) <= maxw for l in ls):
            return f, ls, sz
    f = F_TITLE(sizes[-1])
    ls = wrap(draw, text, f, maxw)[:2]
    while draw.textlength(ls[-1] + '…', font=f) > maxw:
        ls[-1] = ls[-1][:-1]
    ls[-1] += '…'
    return f, ls, sizes[-1]


def card(eyebrow, title, sub, stats, spr, out):
    img = BASE.copy()
    d0 = ImageDraw.Draw(img)
    maxw = 700 if spr is not None else 900
    # блоки статистики
    sw = []
    fl, fv = F_TEXT(22), F_TITLE(40)
    for lab, val in stats:
        sw.append(max(d0.textlength(lab, font=fl), d0.textlength(val, font=fv)) + 52)
    sx, sy, sh = 70, 392, 104
    boxes, x = [], sx
    for wdt in sw:
        boxes.append((x, sy, wdt, sh)); x += wdt + 16
    pill_txt = HOST
    pf = F_TEXT(28)
    pw = d0.textlength(pill_txt, font=pf) + 56
    pill = (70, 538, pw, 56)
    img.alpha_composite(shapes(boxes, pill))
    if spr is not None:
        k = min(330 / spr.height, 380 / spr.width)
        sp = spr.resize((round(spr.width * k), round(spr.height * k)), Image.LANCZOS)
        img.alpha_composite(sp, (W - 90 - sp.width, (H - sp.height) // 2 + 10))
    d = ImageDraw.Draw(img)
    d.text((72, 62), eyebrow.upper(), font=F_PIX(22), fill=RED2)
    f, ls, sz = fit_title(d, title, maxw)
    y = 118
    for l in ls:
        d.text((68, y), l, font=f, fill=INK); y += int(sz * 1.12)
    if sub:
        sf = F_TEXT(28)
        sl = wrap(d, sub, sf, maxw)[:2 if len(ls) == 1 else 1]
        y += 22
        for l in sl:
            if d.textlength(l, font=sf) > maxw:
                while d.textlength(l + '…', font=sf) > maxw:
                    l = l[:-1]
                l += '…'
            d.text((70, y), l, font=sf, fill=MUTED); y += 38
    for (bx, by, bw, bh), (lab, val) in zip(boxes, stats):
        d.text((bx + 26, by + 16), lab, font=fl, fill=MUTED)
        d.text((bx + 26, by + 44), val, font=fv, fill=INK)
    d.text((pill[0] + 28, pill[1] + 10), pill_txt, font=pf, fill=(255, 255, 255))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.convert('RGB').save(out, 'JPEG', quality=84, progressive=True)


def num(n):
    return '{:,}'.format(n).replace(',', ' ')


def build():
    og = lambda *a: os.path.join(ROOT, 'img/og', *a)
    n = (len(D['m']), len(IT.RECIPES), len(D['l']))
    card(NAME, 'Справочник игрока', 'Монстры, вещи, рецепты, заклинания и карта мира',
         [('Монстров', str(n[0])), ('Рецептов', str(n[1])), ('Мест на карте', str(n[2]))], None, os.path.join(ROOT, 'og.jpg'))
    for name, sl, lvl, agr, hp, exp, locs, _ in D['m']:
        sub = ('Агрессивный' if agr else 'Мирный') + ' монстр' + (' · ' + ', '.join(l[0] for l in locs[:2]) if locs else '')
        card('Бестиарий', name, sub, [('Уровень', str(lvl)), ('Здоровье', num(hp)), ('Опыт', num(exp))], sprite_for(name), og('mobs', sl + '.jpg'))
    for l in D['l']:
        name, sl, typ = l[:3]
        mobs = [m for m in D['m'] if any(x[1] == sl for x in m[6])]
        cnt = lambda k: sum(x[2] for r in D['r'] if r[1] == k for x in r[3] if x[1] == sl)
        lv = [m[2] for m in mobs]
        lv = '—' if not lv else str(min(lv)) if min(lv) == max(lv) else '%d–%d' % (min(lv), max(lv))
        sub = ('Монстры: ' + ', '.join(m[0] for m in sorted(mobs, key=lambda m: m[2])[:3])) if mobs else 'Мирная локация без монстров'
        card(typ if typ == 'Локация' else 'Локация · ' + typ, name, sub, [('Уровни монстров', lv), ('Деревьев', num(cnt('Дерево'))), ('Рудников', num(cnt('Рудник')))], None, og('locations', sl + '.jpg'))
