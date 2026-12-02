# -*- coding: utf-8 -*-
"""Контент-обновление сайта Гранд Отель под новые материалы (ветка content-refresh-2026-12-02).
Группы: (1) меню подушек + эко-карточка/бельё, (2) правила приказа №17 + прейскурант ущерба,
(3) рум-сервис ресторана. Стиль — существующий фирменный (brand.css + grand-premium.css).
Идемпотентно: повторный запуск не дублирует вставки. Только RU (EN не запрошен)."""
import os, re, shutil, json

REPO = os.path.expanduser("~/grandhotelpolotsk")
GUEST = os.path.expanduser("~/grandhotel-guestbook")
RSJSON = os.path.expanduser("~/grandhotel-room-service/data/room_service_menu.json")

def read(p):
    with open(p, encoding="utf-8") as f: return f.read()
def write(p, s):
    with open(p, "w", encoding="utf-8") as f: f.write(s)

# ---------- 1. сквозные правки: меню «Услуги» + подвал «Документы» ----------
NAV_OLD = '<li><a href="restaurant.html">Ресторан «Гранд Паб»</a></li>'
NAV_NEW = NAV_OLD + '\n                                            <li><a href="pillow-menu.html">Меню подушек</a></li>'
FOOT_OLD = '<a href="docs/rules.pdf" target="_blank" rel="noopener">Правила проживания и бронирования</a><br>'
FOOT_NEW = (FOOT_OLD
            + '\n                        <a href="rules.html">Правила проживания (кратко)</a><br>'
            + '\n                        <a href="docs/price-damage.pdf" target="_blank" rel="noopener">Прейскурант возмещения ущерба</a><br>')
# новый юридический адрес (оферта/NDA уже обновлены; правим только подвал сайта)
LEGAL_OLD = 'Юридический адрес: Республика Беларусь, Витебская область, г. Новополоцк, ул. Молодёжная, д. 209А, каб. 2'
LEGAL_NEW = 'Юридический адрес: Республика Беларусь, Витебская область, г. Полоцк, пр-т Ф. Скорины, д. 3'
nav_n = foot_n = legal_n = 0
for fn in sorted(os.listdir(REPO)):
    if not fn.endswith(".html"): continue
    p = os.path.join(REPO, fn); h = read(p); orig = h
    if 'pillow-menu.html">Меню подушек' not in h and NAV_OLD in h:
        h = h.replace(NAV_OLD, NAV_NEW, 1); nav_n += 1
    if 'docs/price-damage.pdf' not in h and FOOT_OLD in h:
        h = h.replace(FOOT_OLD, FOOT_NEW, 1); foot_n += 1
    if LEGAL_OLD in h:
        h = h.replace(LEGAL_OLD, LEGAL_NEW); legal_n += 1
    if h != orig: write(p, h)
print(f"[1] nav updated on {nav_n} pages, footer on {foot_n} pages, legal address on {legal_n} pages")

# ---------- 2. прейскурант ущерба в docs/ (rules.pdf уже редакция приказа №17) ----------
shutil.copy(os.path.join(GUEST, "price-damage.pdf"), os.path.join(REPO, "docs", "price-damage.pdf"))
print("[2] docs/price-damage.pdf copied")

# ---------- 3. шаблон новой страницы (каркас facilities.html) ----------
TPL = read(os.path.join(REPO, "facilities.html"))
TOP = '<div id="top"></div>'; CLOSE = '<!-- content close -->'
def make_page(title, desc, img, h1, lead, crumb, body):
    i = TPL.index(TOP) + len(TOP); j = TPL.index(CLOSE)
    prefix, suffix = TPL[:i], TPL[j:]
    prefix = re.sub(r'<title>.*?</title>', lambda m: f'<title>{title}</title>', prefix, count=1, flags=re.S)
    for pat, val in [(r'(<meta name="description" content=").*?(">)', desc),
                     (r'(<meta property="og:title" content=").*?(">)', title),
                     (r'(<meta property="og:description" content=").*?(">)', desc)]:
        prefix = re.sub(pat, lambda m, v=val: m.group(1) + v + m.group(2), prefix, count=1, flags=re.S)
    sub = f'''
            <section id="subheader" class="relative jarallax text-light">
                <img src="{img}" class="jarallax-img" alt="">
                <div class="container relative z-index-1000">
                    <div class="row justify-content-center">
                        <div class="col-lg-8 text-center">
                            <h1>{h1}</h1>
                            <p class="mt-3 lead">{lead}</p>
                            <ul class="crumb">
                                <li><a href="index.html">Главная</a></li>
                                <li class="active">{crumb}</li>
                            </ul>
                        </div>
                    </div>
                </div>
                <div class="de-overlay"></div>
            </section>
'''
    return prefix + sub + body + '\n        </div>\n        ' + suffix

CTA = '''
            <section class="jarallax relative overflow-hidden text-light section-dark">
                <img src="images/gallery/8.jpg" class="jarallax-img" alt="">
                <div class="container relative z-2">
                    <div class="row">
                        <div class="col-lg-8 offset-lg-2 text-center">
                            <h2 class="wow fadeInUp mb-3">Забронируйте напрямую — получите лучшие цены</h2>
                            <p class="wow fadeInUp mb-4">Бронирование на сайте или по телефону: без комиссий посредников, актуальные тарифы и специальные условия для гостей.</p>
                            <a href="reservation.html" class="btn-main mb-2 me-2">Забронировать онлайн</a>
                            <a href="tel:+375214491880" class="btn-line mb-2"><i class="icofont-phone me-2"></i>+375 (214) 49-18-80</a>
                        </div>
                    </div>
                </div>
            </section>
'''

def insert_before_cta(html, section, marker):
    if marker in html: return html  # idempotent
    k = html.find('Забронируйте')
    if k == -1:
        s = html.index(CLOSE)
        return html[:s] + section + '\n        ' + html[s:]
    s = html.rfind('<section', 0, k)
    return html[:s] + section + '\n\n            ' + html[s:]

# ---------- 4. рум-сервис в restaurant.html ----------
rs = json.load(open(RSJSON, encoding="utf-8"))
cols = ""
for g in rs["groups"]:
    items = ""
    for it in g["items"]:
        items += (f'<div class="gh-menu-item"><span class="gh-menu-name">{it["name"]}</span>'
                  f'<span class="gh-menu-dots"></span><span class="gh-menu-price id-color">{it["price"]} BYN</span></div>'
                  f'<p class="gh-menu-desc">{it["desc"]}. {it["weight"]}.</p>')
    cols += f'<div class="col-lg-6 wow fadeInUp"><h3 class="fs-20 mb-3 id-color">{g["section"]}</h3>{items}</div>'
RS_SECTION = f'''            <section id="room-service" class="bg-light lines-deco">
                <div class="container">
                    <div class="row g-4">
                        <div class="col-lg-8 offset-lg-2 text-center">
                            <div class="subtitle id-color wow fadeInUp mb-3">Рум-сервис</div>
                            <h2 class="wow fadeInUp">Меню в номер</h2>
                            <p class="wow fadeInUp mt-3">Избранные блюда «Гранд Паба» доставим прямо в номер. Часы рум-сервиса: <strong>{rs["hours"]}</strong>. Ночное меню — по запросу у администратора (внутренний <strong>5001</strong>). Заказ по телефону ресепшн <a href="tel:+375214491880">+375 (214) 49-18-80</a>.</p>
                        </div>
                    </div>
                    <div class="row g-5 mt-2">
{cols}
                    </div>
                    <div class="row mt-4">
                        <div class="col-lg-8 offset-lg-2 text-center">
                            <p class="fs-14 mb-0 wow fadeInUp">Цены указаны в белорусских рублях (BYN). Полное меню ресторана — <a href="restaurant.html">«Гранд Паб»</a>.</p>
                        </div>
                    </div>
                </div>
            </section>
'''
p = os.path.join(REPO, "restaurant.html"); h = read(p)
h2 = insert_before_cta(h, RS_SECTION, 'id="room-service"')
if h2 != h: write(p, h2); print("[4] restaurant.html: room-service section added")
else: print("[4] restaurant.html: room-service already present")

# ---------- 5. упоминание подушек/белья в rooms.html ----------
ROOMS_SECTION = '''            <section class="bg-light lines-deco">
                <div class="container">
                    <div class="row g-4 align-items-center">
                        <div class="col-lg-6">
                            <div class="subtitle id-color wow fadeInUp mb-3">Комфорт сна</div>
                            <h2 class="wow fadeInUp" data-wow-delay=".1s">Меню подушек и забота о белье</h2>
                            <p class="wow fadeInUp" data-wow-delay=".2s">В каждом номере — премиальное бельё и «Меню подушек»: 4 подушки на выбор для идеального сна. Замена подушки бесплатно и круглосуточно, подача в течение 15 минут.</p>
                            <p class="wow fadeInUp" data-wow-delay=".3s">Смена постельного белья — каждые 2 суток, чаще — по запросу бесплатно. Положите эко-карточку на постель, и бельё не будут менять: горничная аккуратно заправит постель, сохранив её свежей. Полотенца на полке или сушилке оставляем, на полу — меняем.</p>
                            <a href="pillow-menu.html" class="btn-main mt-2 wow fadeInUp" data-wow-delay=".4s">Меню подушек</a>
                        </div>
                        <div class="col-lg-6">
                            <div class="relative wow fadeInUp" data-wow-delay=".2s">
                                <div class="shape-mask-1 jarallax">
                                    <img src="images/gallery/31.jpg" class="jarallax-img" alt="Меню подушек — Гранд Отель Полоцк">
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>
'''
p = os.path.join(REPO, "rooms.html"); h = read(p)
h2 = insert_before_cta(h, ROOMS_SECTION, 'Меню подушек и забота о белье')
if h2 != h: write(p, h2); print("[5] rooms.html: pillow/linen section added")
else: print("[5] rooms.html: already present")

# ---------- 6. блок «Меню подушек» в facilities.html ----------
FAC_BLOCK = '''                    <div class="row g-4 align-items-center">
                        <div class="col-lg-6">
                            <div class="subtitle id-color wow fadeInUp mb-3">09 · Услуги отеля</div>
                            <h2 class="wow fadeInUp" data-wow-delay=".1s">Меню подушек и бельё</h2>
                            <p class="wow fadeInUp" data-wow-delay=".2s">4 подушки на выбор для идеального сна — бесплатно и круглосуточно, подача за 15 минут. Смена белья каждые 2 суток, эко-карточка на постели сохраняет бельё свежим. Забота о комфорте и природе.</p>
                            <a href="pillow-menu.html" class="btn-main mt-2 wow fadeInUp" data-wow-delay=".3s">Подробнее</a>
                        </div>
                        <div class="col-lg-6">
                            <div class="relative wow fadeInUp" data-wow-delay=".2s">
                                <div class="shape-mask-1 jarallax">
                                    <img src="images/gallery/31.jpg" class="jarallax-img" alt="Меню подушек — Гранд Отель Полоцк">
                                </div>
                            </div>
                        </div>
                    </div>
'''
p = os.path.join(REPO, "facilities.html"); h = read(p)
if '09 · Услуги отеля' not in h:
    k = h.find('Забронируйте напрямую'); s = h.rfind('<section', 0, k)
    # вставить блок внутрь контейнера последней секции услуг: перед закрывающим </div></section> перед CTA
    end = h.rfind('</div>\n            </section>', 0, s)
    h = h[:end] + FAC_BLOCK + h[end:]
    write(p, h); print("[6] facilities.html: pillow block added")
else: print("[6] facilities.html: already present")

# ---------- 7. ссылка на прейскурант в pets.html ----------
p = os.path.join(REPO, "pets.html"); h = read(p)
OLD = 'Размер ущерба определяется по действующему прейскуранту.'
NEW = 'Размер ущерба определяется по действующему <a href="docs/price-damage.pdf" target="_blank" rel="noopener">прейскуранту возмещения ущерба</a>.'
if OLD in h:
    write(p, h.replace(OLD, NEW, 1)); print("[7] pets.html: price-list link added")
else: print("[7] pets.html: link already present or text changed")

# ---------- 8. новые страницы ----------
PILLOW_BODY = '''
            <section class="relative lines-deco">
                <div class="container">
                    <div class="row g-4">
                        <div class="col-lg-8 offset-lg-2 text-center">
                            <div class="subtitle id-color wow fadeInUp mb-3">Комфорт сна</div>
                            <h2 class="wow fadeInUp">Выберите свою подушку</h2>
                            <p class="wow fadeInUp mt-3">В каждом номере Гранд Отеля — премиальное бельё и меню из 4 подушек на выбор. Замена подушки бесплатно и круглосуточно: сообщите пожелание администратору, и мы подадим выбранную подушку в течение 15 минут.</p>
                        </div>
                    </div>
                    <div class="row g-4 mt-2">
                        <div class="col-md-6 wow fadeInUp">
                            <div class="relative p-4 bg-light border-grey h-100">
                                <div class="subtitle id-color mb-2">01 · 53 × 32 см · высота 14 + 10</div>
                                <h3 class="fs-20 mb-2">Орто-Smart Бамбук</h3>
                                <p class="mb-0">Пена с эффектом памяти и бамбуковый трикотаж. Анатомическая поддержка шеи, естественная терморегуляция.</p>
                            </div>
                        </div>
                        <div class="col-md-6 wow fadeInUp" data-wow-delay=".1s">
                            <div class="relative p-4 bg-light border-grey h-100">
                                <div class="subtitle id-color mb-2">02 · 50 × 70 см</div>
                                <h3 class="fs-20 mb-2">Темпере Эвкалипт Премиум</h3>
                                <p class="mb-0">Натуральное эвкалиптовое волокно. Приятная прохлада, мягкость и ощущение свежести всю ночь.</p>
                            </div>
                        </div>
                        <div class="col-md-6 wow fadeInUp" data-wow-delay=".2s">
                            <div class="relative p-4 bg-light border-grey h-100">
                                <div class="subtitle id-color mb-2">03 · 50 × 70 см</div>
                                <h3 class="fs-20 mb-2">Ариозо Тенсель</h3>
                                <p class="mb-0">Чехол из тенселя с бактериостатическим свойством. Дышит, отводит влагу, подходит чувствительной коже.</p>
                            </div>
                        </div>
                        <div class="col-md-6 wow fadeInUp" data-wow-delay=".3s">
                            <div class="relative p-4 bg-light border-grey h-100">
                                <div class="subtitle id-color mb-2">04 · 50 × 70 см</div>
                                <h3 class="fs-20 mb-2">Мирта «Soleil du Lumiere»</h3>
                                <p class="mb-0">Волокно мирта и жаккардовый сатин. Невесомая, шелковистая на ощупь, деликатная поддержка.</p>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            <section class="bg-light lines-deco">
                <div class="container">
                    <div class="row g-4 align-items-center">
                        <div class="col-lg-6">
                            <div class="subtitle id-color wow fadeInUp mb-3">Забота о белье и природе</div>
                            <h2 class="wow fadeInUp" data-wow-delay=".1s">Свежее бельё — без лишних стирок</h2>
                            <p class="wow fadeInUp" data-wow-delay=".2s">Смена постельного белья производится каждые 2 суток. Чаще — по вашему запросу, бесплатно.</p>
                            <p class="wow fadeInUp" data-wow-delay=".3s"><strong>Эко-карточка.</strong> Хотите сохранить бельё свежим ещё на сутки — положите эко-карточку на постель. Горничная не будет менять бельё, а аккуратно заправит постель.</p>
                            <p class="wow fadeInUp" data-wow-delay=".4s"><strong>Полотенца.</strong> Оставленные на полке или сушилке сохраняем, брошенные на пол меняем на свежие.</p>
                            <p class="wow fadeInUp mb-0" data-wow-delay=".5s">Служба номерного фонда — внутренний <strong>5003</strong>, ресепшн — <strong>5001</strong> (круглосуточно).</p>
                        </div>
                        <div class="col-lg-6">
                            <div class="relative wow fadeInUp" data-wow-delay=".2s">
                                <div class="shape-mask-1 jarallax">
                                    <img src="images/gallery/31.jpg" class="jarallax-img" alt="Премиальное бельё и меню подушек — Гранд Отель Полоцк">
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>
'''
RULES_BODY = '''
            <section class="relative lines-deco">
                <div class="container">
                    <div class="row g-4">
                        <div class="col-lg-8 offset-lg-2 text-center">
                            <div class="subtitle id-color wow fadeInUp mb-3">Приказ №17 от 15.09.2026</div>
                            <h2 class="wow fadeInUp">Правила гостиничного обслуживания и проживания</h2>
                            <p class="wow fadeInUp mt-3">Краткая выдержка из правил, утверждённых приказом директора ООО «Форт кей» от 15.09.2026 №17. Полный текст — в PDF ниже. При заселении гость знакомится с правилами под подпись.</p>
                            <div class="mt-4 wow fadeInUp" data-wow-delay=".2s">
                                <a href="docs/rules.pdf" target="_blank" rel="noopener" class="btn-main mb-2 me-2">Полные правила (PDF)</a>
                                <a href="docs/price-damage.pdf" target="_blank" rel="noopener" class="btn-line mb-2">Прейскурант возмещения ущерба</a>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            <section class="bg-light lines-deco">
                <div class="container">
                    <div class="row">
                        <div class="col-lg-10 offset-lg-1">
                            <div class="accordion" id="stay-rules">
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-0" aria-expanded="true">Заезд и выезд</button>
                                    </h4>
                                    <div id="stay-rules-0" class="accordion-collapse collapse show" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><ul><li><strong>Заезд</strong> — с 14:00, <strong>выезд</strong> — до 12:00 (расчётный час).</li><li><strong>Ранний заезд</strong> (с 06:00 до 14:00) — 50% суточной стоимости проживания, без завтрака.</li><li><strong>Заселение с 00:00 до 06:00</strong> оплачивается как полные сутки проживания.</li><li><strong>Поздний выезд</strong> (после расчётного часа и до 23:59) — 50% суточной стоимости.</li></ul><p class="mb-0">Ранний заезд и поздний выезд предоставляются при наличии свободных номеров; уточняйте у администратора.</p></div>
                                    </div>
                                </div>
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-1" aria-expanded="false">Документы при заселении</button>
                                    </h4>
                                    <div id="stay-rules-1" class="accordion-collapse collapse" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><p>При заселении гость предъявляет документ, удостоверяющий личность (паспорт, вид на жительство и др.).</p><ul><li><strong>Несовершеннолетние до 18 лет</strong> — свидетельство о рождении или паспорт, а также документы законных представителей.</li><li>При заселении <strong>с законным представителем</strong> нотариальное согласие второго родителя не требуется.</li><li>При заселении <strong>без законных представителей</strong> необходимо нотариально удостоверенное согласие обоих родителей.</li></ul></div>
                                    </div>
                                </div>
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-2" aria-expanded="false">Размещение детей</button>
                                    </h4>
                                    <div id="stay-rules-2" class="accordion-collapse collapse" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><ul><li><strong>Дети до 3 лет</strong> — бесплатно, с предоставлением детской кроватки (при наличии).</li><li><strong>Дети от 3 до 8 лет включительно</strong> — бесплатно, без предоставления дополнительной кровати.</li><li>Дополнительная кровать предоставляется по действующим тарифам.</li></ul></div>
                                    </div>
                                </div>
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-3" aria-expanded="false">Посетители</button>
                                    </h4>
                                    <div id="stay-rules-3" class="accordion-collapse collapse" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><ul><li><strong>С 07:00 до 23:00</strong> посторонние лица допускаются в номер по приглашению проживающего гостя.</li><li><strong>С 23:00 до 07:00</strong> нахождение посторонних в номере допускается только при оформлении их проживания в установленном порядке.</li></ul></div>
                                    </div>
                                </div>
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-4" aria-expanded="false">Услуги и сохранность вещей</button>
                                    </h4>
                                    <div id="stay-rules-4" class="accordion-collapse collapse" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><ul><li>Для хранения ценностей в номере предусмотрен <strong>мини-сейф</strong>.</li><li>Забытые и оставленные вещи принимаются в <strong>камеру хранения</strong> гостиницы.</li><li><strong>Книга замечаний и предложений</strong> находится на стойке ресепшн.</li><li>Ежедневная уборка номера входит в стандарт обслуживания гостиницы 4★; персонал имеет доступ в номер для её проведения.</li></ul></div>
                                    </div>
                                </div>
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-5" aria-expanded="false">Обязанности гостя и запреты</button>
                                    </h4>
                                    <div id="stay-rules-5" class="accordion-collapse collapse" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><p>Гость обязан соблюдать правила проживания, бережно относиться к имуществу гостиницы и не нарушать покой других гостей. <strong>Запрещается:</strong></p><ul><li>Использовать личные электронагревательные приборы.</li><li>Курить вне специально предназначенных мест.</li><li>Посещать служебные и технические помещения.</li><li>Передавать отель-карту (ключ) незарегистрированным лицам.</li><li>Хранить и использовать опасные, легковоспламеняющиеся и взрывчатые вещества.</li></ul></div>
                                    </div>
                                </div>
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-6" aria-expanded="false">Проживание с животными</button>
                                    </h4>
                                    <div id="stay-rules-6" class="accordion-collapse collapse" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><p>Размещение с животными возможно <strong>только по предварительному согласованию</strong> с начальником службы безопасности и правопорядка (СБПиР), с доплатой и подписанием «Декларации о размещении в гостинице гостей с животными».</p><p class="mb-0">Владелец несёт полную материальную ответственность за ущерб, причинённый животным. Подробные условия — на странице <a href="pets.html">«Проживание с животными»</a>.</p></div>
                                    </div>
                                </div>
                                <div class="accordion-item">
                                    <h4 class="accordion-header">
                                        <button class="accordion-button collapsed" type="button" data-bs-toggle="collapse" data-bs-target="#stay-rules-7" aria-expanded="false">Ответственность и возмещение ущерба</button>
                                    </h4>
                                    <div id="stay-rules-7" class="accordion-collapse collapse" data-bs-parent="#stay-rules">
                                        <div class="accordion-body"><p>За ущерб, причинённый имуществу гостиницы, гость возмещает стоимость <strong>согласно утверждённому прейскуранту</strong>. Стороны несут ответственность в соответствии с законодательством Республики Беларусь.</p><p class="mb-0">Перечень позиций и сумм — в <a href="docs/price-damage.pdf" target="_blank" rel="noopener">прейскуранте возмещения ущерба</a> (130 позиций).</p></div>
                                    </div>
                                </div>
                            </div>
                            <p class="fs-14 mt-4 mb-0 text-center">Заселяясь, гость подтверждает согласие с правилами и даёт согласие на обработку персональных данных в объёме, необходимом для оказания услуг.</p>
                        </div>
                    </div>
                </div>
            </section>
'''

write(os.path.join(REPO, "pillow-menu.html"),
      make_page("Меню подушек — Гранд Отель Полоцк | 4 подушки на выбор",
                "Меню подушек Гранд Отеля 4★ Полоцк: 4 подушки на выбор, бесплатная замена круглосуточно, подача за 15 минут. Смена белья каждые 2 суток, эко-карточка.",
                "images/gallery/31.jpg", "Меню подушек",
                "Выберите подушку для идеального сна. Премиальное бельё и забота о комфорте — в каждом номере.",
                "Меню подушек", PILLOW_BODY + CTA))
write(os.path.join(REPO, "rules.html"),
      make_page("Правила проживания — Гранд Отель Полоцк | Приказ №17",
                "Правила гостиничного обслуживания и проживания в Гранд Отеле 4★ Полоцк (приказ №17 от 15.09.2026): заезд и выезд, документы, дети, посетители, ответственность, прейскурант ущерба.",
                "images/gallery/4.jpg", "Правила проживания",
                "Правила гостиничного обслуживания и проживания в гостинице «Гранд Отель». Утверждены приказом директора ООО «Форт кей» от 15.09.2026 №17.",
                "Правила", RULES_BODY + CTA))
print("[8] pillow-menu.html and rules.html created")
print("DONE")