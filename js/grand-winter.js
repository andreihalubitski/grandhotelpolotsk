/* ============================================================
   ГРАНД ОТЕЛЬ — зимний сезонный слой «Новый год 2027»
   Самодостаточный (без jQuery): кнопка в меню, гирлянда в шапке,
   снегопад и сугробы на герое главной и НГ-лендинга.
   Сезон: 1 декабря — 10 января; вне окна слой не включается.
   Подключается ПЕРЕД grand-mobile.js на всех страницах.
   ============================================================ */
(function () {
  'use strict';

  var now = new Date();
  var m = now.getMonth() + 1, d = now.getDate();
  if (!(m === 12 || (m === 1 && d <= 10))) return;

  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var page = location.pathname.split('/').pop() || 'index.html';

  document.body.classList.add('gh-winter');

  /* ---------- 1. Кнопка «Новый год 2027» в главном меню ---------- */
  var FLAKE_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true">' +
    '<path d="M12 2v20M4.2 6.5l15.6 11M19.8 6.5l-15.6 11"/>' +
    '<path d="M12 2l-2.4 2.4M12 2l2.4 2.4M12 22l-2.4-2.4M12 22l2.4-2.4' +
    'M4.2 6.5l3.3.3M4.2 6.5l.3 3.3M19.8 17.5l-3.3-.3M19.8 17.5l-.3-3.3' +
    'M19.8 6.5l-3.3.3M19.8 6.5l-.3 3.3M4.2 17.5l3.3-.3M4.2 17.5l.3-3.3"/></svg>';

  var menu = document.getElementById('mainmenu');
  var nyLi = null, anchor = null;
  if (menu) {
    nyLi = document.createElement('li');
    nyLi.className = 'gh-winter-ny';
    var a = document.createElement('a');
    a.className = 'gh-ny-pill';
    a.href = 'new-year.html';
    a.innerHTML = '<span class="gh-ny-pill-in">' + FLAKE_SVG + 'Новый год 2027</span>';
    if (page === 'new-year.html') {
      a.classList.add('gh-ny-current');
      a.setAttribute('aria-current', 'page');
    }
    nyLi.appendChild(a);
    var offers = menu.querySelector('a[href="special-offers.html"]');
    anchor = offers ? offers.parentNode : null;
    placePill();
  }

  function placePill() {
    if (!nyLi || !menu) return;
    var mobile = window.matchMedia('(max-width: 992px)').matches;
    if (mobile) {
      if (menu.firstChild !== nyLi) menu.insertBefore(nyLi, menu.firstChild);
    } else if (anchor) {
      if (anchor.nextSibling !== nyLi) menu.insertBefore(nyLi, anchor.nextSibling);
    } else if (nyLi.parentNode !== menu) {
      menu.appendChild(nyLi);
    }
  }

  /* ---------- 2. Гирлянда-огоньки по краю шапки ---------- */
  var header = document.querySelector('header');
  if (header && !header.querySelector('.gh-garland')) {
    var garland = document.createElement('div');
    garland.className = 'gh-garland';
    garland.setAttribute('aria-hidden', 'true');
    header.appendChild(garland);
  }

  /* ---------- 3. Снегопад и сугробы на герое ---------- */
  var DRIFT_SVG = '<svg viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true">' +
    '<path fill="rgba(245,240,232,.55)" d="M0,30 C120,45 240,10 360,22 C480,34 600,50 720,42 C840,34 960,12 1080,18 C1200,24 1320,44 1440,32 L1440,60 L0,60 Z"/>' +
    '<path fill="#F5F0E8" d="M0,42 C160,54 320,26 480,34 C640,42 800,58 960,50 C1120,42 1280,28 1440,40 L1440,60 L0,60 Z"/></svg>';

  var snowHosts = [];
  var driftHost = null, watchHost = null;

  if (page === 'new-year.html') {
    var nylHero = document.querySelector('.gh-nyl-hero');
    if (nylHero) { snowHosts = [nylHero]; driftHost = nylHero; watchHost = nylHero; }
  } else if (page === 'index.html' || page === '') {
    var heroSwiper = document.querySelector('#content .swiper');
    if (heroSwiper) {
      snowHosts = Array.prototype.slice.call(heroSwiper.querySelectorAll('.swiper-inner'));
      driftHost = heroSwiper;
      watchHost = heroSwiper;
    }
  }

  function buildSnow(host, count) {
    var snow = document.createElement('div');
    snow.className = 'gh-snow';
    snow.setAttribute('aria-hidden', 'true');
    var h = host.offsetHeight + 30;
    for (var i = 0; i < count; i++) {
      var f = document.createElement('i');
      var isX = (i % 6 === 0);
      if (isX) { f.className = 'gh-flake-x'; f.textContent = '\u2744'; }
      var size = isX ? 9 + Math.random() * 6 : 2 + Math.random() * 3.5;
      f.style.left = (Math.random() * 100).toFixed(2) + '%';
      f.style.setProperty('--d', (8 + Math.random() * 8).toFixed(2) + 's');
      f.style.setProperty('--delay', (-Math.random() * 16).toFixed(2) + 's');
      f.style.setProperty('--x', Math.round(Math.random() * 120 - 60) + 'px');
      f.style.setProperty('--h', h + 'px');
      f.style.setProperty('--o', (0.35 + Math.random() * 0.5).toFixed(2));
      if (isX) {
        f.style.setProperty('--s', size.toFixed(1) + 'px');
      } else {
        f.style.width = size.toFixed(1) + 'px';
        f.style.height = size.toFixed(1) + 'px';
      }
      snow.appendChild(f);
    }
    host.appendChild(snow);
  }

  if (!reduce && snowHosts.length) {
    var perHost = window.matchMedia('(max-width: 767px)').matches
      ? (snowHosts.length > 1 ? 12 : 18)
      : (snowHosts.length > 1 ? 22 : 32);
    for (var s = 0; s < snowHosts.length; s++) buildSnow(snowHosts[s], perHost);

    if (driftHost) {
      var drift = document.createElement('div');
      drift.className = 'gh-drift';
      drift.setAttribute('aria-hidden', 'true');
      drift.innerHTML = DRIFT_SVG;
      driftHost.appendChild(drift);
    }

    /* пауза снегопада, когда герой вне экрана */
    if ('IntersectionObserver' in window && watchHost) {
      new IntersectionObserver(function (entries) {
        var paused = !entries[0].isIntersecting;
        var layers = document.querySelectorAll('.gh-snow');
        for (var i = 0; i < layers.length; i++) layers[i].classList.toggle('gh-paused', paused);
      }, { threshold: 0 }).observe(watchHost);
    }
  }

  /* ---------- ресайз: позиция пилюли и высота падения снега ---------- */
  var rt;
  window.addEventListener('resize', function () {
    placePill();
    clearTimeout(rt);
    rt = setTimeout(function () {
      var flakes = document.querySelectorAll('.gh-snow i');
      for (var i = 0; i < flakes.length; i++) {
        var host = flakes[i].parentNode.parentNode;
        flakes[i].style.setProperty('--h', (host.offsetHeight + 30) + 'px');
      }
    }, 200);
  });
})();
