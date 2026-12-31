#!/usr/bin/env python3
"""Собирает весь сайт. Запуск из корня репозитория:  python3 _build/build.py [--no-og]

--no-og — не перерисовывать картинки-превью (быстрее, пока правишь тексты).
Адрес сайта, название и ссылки — в _build/config.py.
"""
import os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import ROOT  # noqa: E402
import items, mobs, baza, news, pages, home, d3  # noqa: E402

if '--no-og' in sys.argv:
    news.OG = None
else:
    import og
    news.OG = og
    og.build()
keep = items.build()
for d in os.listdir(os.path.join(ROOT, 'items')):       # страницы предметов, которых больше нет
    if d not in keep:
        shutil.rmtree(os.path.join(ROOT, 'items', d))
mobs.build()
pages.build()
baza.build()
news.build()
d3.build()
home.build()
print('страниц в карте сайта:', home.sitemap())
home.worker()
