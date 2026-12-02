/* ============================================================
   ГРАНД ОТЕЛЬ — мобильный слой (UI/UX)
   Самодостаточное бургер-меню (не зависит от шаблонного JS),
   аккордеон-подменю, блокировка скролла, нижний CTA.
   Подключается ПОСЛЕ designesia.js на всех страницах.
   ============================================================ */
(function () {
  'use strict';

  var header = document.querySelector('header');
  var menu = document.getElementById('mainmenu');
  if (!header || !menu) return;

  var MQ = window.matchMedia('(max-width: 992px)');
  var built = false;
  var burger = null, closeBtn = null, brand = null, bar = null;

  var OVERVIEW = { 'rooms.html': 'Все номера', 'facilities.html': 'Все услуги' };
  var page = (location.pathname.split('/').pop() || 'index.html');
  var isBookingPage = (page === 'reservation.html' || page === 'booking.html');

  function isMobile() { return MQ.matches; }

  function open() {
    if (!isMobile()) return;
    try { window.scroll({ top: 0, behavior: 'instant' }); } catch (e) { window.scrollTo(0, 0); }
    header.classList.add('gh-nav-open');
    document.body.classList.add('gh-nav-open');
    document.body.classList.remove('gh-cta-visible');
    if (burger) burger.setAttribute('aria-expanded', 'true');
  }

  function close() {
    header.classList.remove('gh-nav-open');
    document.body.classList.remove('gh-nav-open');
    var opened = menu.querySelectorAll('li.gh-sub-open');
    for (var i = 0; i < opened.length; i++) opened[i].classList.remove('gh-sub-open');
    if (burger) burger.setAttribute('aria-expanded', 'false');
    onScroll();
  }

  function toggle() {
    if (header.classList.contains('gh-nav-open')) close(); else open();
  }

  function toggleSub(li) {
    var wasOpen = li.classList.contains('gh-sub-open');
    var opened = menu.querySelectorAll('li.gh-sub-open');
    for (var i = 0; i < opened.length; i++) opened[i].classList.remove('gh-sub-open');
    if (!wasOpen) li.classList.add('gh-sub-open');
  }

  function build() {
    if (built) return;
    built = true;

    // 1. Клонируем бургер, чтобы снять шаблонный обработчик клика.
    var old = document.getElementById('menu-btn');
    if (old) {
      burger = old.cloneNode(true);
      burger.setAttribute('role', 'button');
      burger.setAttribute('tabindex', '0');
      burger.setAttribute('aria-label', 'Открыть меню');
      burger.setAttribute('aria-expanded', 'false');
      old.parentNode.replaceChild(burger, old);
      burger.addEventListener('click', function (e) { e.preventDefault(); toggle(); });
      burger.addEventListener('keydown', function (e) {
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
      });
    }

    // 2. Убираем шаблонные span-стрелки и строим свой аккордеон.
    var spans = menu.querySelectorAll('li > span');
    for (var s = 0; s < spans.length; s++) {
      if (!spans[s].id) spans[s].parentNode.removeChild(spans[s]);
    }
    var tops = menu.children;
    for (var t = 0; t < tops.length; t++) {
      var li = tops[t];
      if (li.tagName !== 'LI') continue;
      var sub = li.querySelector('ul');
      var a = li.querySelector('a');
      if (sub && a) {
        li.classList.add('gh-has-sub');
        var href = a.getAttribute('href') || '#';
        var ov = document.createElement('li');
        ov.className = 'gh-overview';
        var oa = document.createElement('a');
        oa.href = href;
        oa.textContent = OVERVIEW[href] || 'Обзор раздела';
        ov.appendChild(oa);
        sub.insertBefore(ov, sub.firstChild);
        a.setAttribute('aria-haspopup', 'true');
        a.addEventListener('click', function (e) {
          if (isMobile()) { e.preventDefault(); toggleSub(this.parentNode); }
        });
      }
    }

    // 3. Кнопка закрытия и логотип внутри раскрытой панели.
    closeBtn = document.createElement('button');
    closeBtn.className = 'gh-nav-close';
    closeBtn.type = 'button';
    closeBtn.setAttribute('aria-label', 'Закрыть меню');
    closeBtn.innerHTML = '&times;';
    closeBtn.addEventListener('click', close);
    document.body.appendChild(closeBtn);

    brand = document.createElement('div');
    brand.className = 'gh-nav-brand';
    var logo = document.querySelector('#logo img.logo-mobile') || document.querySelector('#logo img');
    if (logo) {
      var im = document.createElement('img');
      im.src = logo.getAttribute('src');
      im.alt = logo.getAttribute('alt') || '«Гранд Отель» Полоцк';
      brand.appendChild(im);
    }
    document.body.appendChild(brand);

    // 4. Закрытие по клику на любой переходящий пункт меню.
    menu.addEventListener('click', function (e) {
      var a = e.target.closest ? e.target.closest('a') : null;
      if (!a) return;
      var parentLi = a.parentNode;
      if (parentLi && parentLi.classList.contains('gh-has-sub') && parentLi.querySelector('a') === a) return;
      close();
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') close();
    });

    // 5. Нижний CTA.
    if (!isBookingPage) {
      bar = document.createElement('div');
      bar.className = 'gh-cta-bar';
      var call = document.createElement('a');
      call.className = 'gh-cta-call';
      call.href = 'tel:+375214491880';
      call.textContent = 'Позвонить';
      var book = document.createElement('a');
      book.className = 'gh-cta-book';
      book.href = 'reservation.html';
      book.textContent = 'Забронировать';
      bar.appendChild(call);
      bar.appendChild(book);
      document.body.appendChild(bar);
    }

    window.addEventListener('resize', function () {
      if (!isMobile()) close();
      onScroll();
    });
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  function onScroll() {
    if (!bar) return;
    if (isBookingPage || !isMobile() || document.body.classList.contains('gh-nav-open')) {
      document.body.classList.remove('gh-cta-visible');
      return;
    }
    var y = window.scrollY || document.documentElement.scrollTop || 0;
    if (y > 480) document.body.classList.add('gh-cta-visible');
    else document.body.classList.remove('gh-cta-visible');
  }

  function init() { build(); }

  // Запускаемся ПОСЛЕ шаблонного jQuery-ready (designesia.js).
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { setTimeout(init, 40); });
  } else {
    setTimeout(init, 40);
  }
})();
