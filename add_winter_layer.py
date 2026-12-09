# -*- coding: utf-8 -*-
"""Подключение зимнего сезонного слоя «Новый год 2027» (grand-winter.css/js)
ко всем страницам с главным меню. Идемпотентно: повторный запуск не дублирует.
Слой активен 1 декабря — 10 января (гейт в js/grand-winter.js); после праздников
достаточно убрать две строки подключения (или сам сезон пройдёт — слой погаснет)."""
import os

REPO = os.path.expanduser("~/grandhotelpolotsk")
CSS_ANCHOR = '<link href="css/grand-mobile.css?v=20261203" rel="stylesheet" type="text/css">'
CSS_NEW = CSS_ANCHOR + '\n    <link href="css/grand-winter.css?v=20261209" rel="stylesheet" type="text/css">'
JS_ANCHOR = '<script src="js/grand-mobile.js?v=20261203"></script>'
JS_NEW = '<script src="js/grand-winter.js?v=20261209"></script>\n' + JS_ANCHOR

n = 0
for fn in sorted(os.listdir(REPO)):
    if not fn.endswith(".html"):
        continue
    p = os.path.join(REPO, fn)
    with open(p, encoding="utf-8") as f:
        h = f.read()
    if "grand-winter" in h:
        continue
    if CSS_ANCHOR not in h or JS_ANCHOR not in h:
        print(f"[skip] {fn}: нет якорей grand-mobile")
        continue
    h = h.replace(CSS_ANCHOR, CSS_NEW, 1).replace(JS_ANCHOR, JS_NEW, 1)
    with open(p, "w", encoding="utf-8") as f:
        f.write(h)
    n += 1
print(f"[ok] зимний слой подключён на {n} страницах")
