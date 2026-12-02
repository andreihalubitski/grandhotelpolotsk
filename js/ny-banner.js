(function () {
  var KEY = 'ghNyNight2026';
  try { if (sessionStorage.getItem(KEY)) return; } catch (e) { return; }
  var page = location.pathname.split('/').pop() || 'index.html';
  if (page === 'reservation.html' || page === 'booking.html') return;

  function open() {
    try { sessionStorage.setItem(KEY, '1'); } catch (e) {}
    var ov = document.createElement('div');
    ov.className = 'gh-ny-overlay';
    ov.setAttribute('role', 'dialog');
    ov.setAttribute('aria-modal', 'true');
    ov.setAttribute('aria-label', 'Новогодняя ночь в гостинице «Гранд Отель»');
    ov.innerHTML =
      '<div class="gh-ny-modal">' +
      '<button class="gh-ny-close" type="button" aria-label="Закрыть">&#10005;</button>' +
      '<div class="gh-ny-photo"><img src="images/offers/ny-night.jpg" alt="Праздничный стол в ресторане гостиницы «Гранд Отель»"></div>' +
      '<div class="gh-ny-body">' +
      '<div class="gh-ny-kicker">31 декабря 2026 — 1 января 2027</div>' +
      '<h2 class="gh-ny-title">Новогодняя ночь в гостинице «Гранд Отель»</h2>' +
      '<ul class="gh-ny-list">' +
      '<li>Праздничный банкет в ресторане «Гранд Паб»</li>' +
      '<li>Встреча Нового года в историческом центре Полоцка</li>' +
      '<li>Номера для гостей праздника — гибкие тарифы</li>' +
      '</ul>' +
      '<div class="gh-ny-note">Программа вечера и стоимость — по запросу при бронировании. Количество мест ограничено.</div>' +
      '<div class="gh-ny-actions">' +
      '<a class="gh-ny-btn" href="reservation.html">Забронировать</a>' +
      '<a class="gh-ny-btn-line" href="tel:+375214491880">+375 (214) 49-18-80</a>' +
      '</div></div></div>';
    document.body.appendChild(ov);
    document.body.style.overflow = 'hidden';
    setTimeout(function () { ov.classList.add('gh-ny-open'); }, 30);

    function close() {
      ov.classList.remove('gh-ny-open');
      document.body.style.overflow = '';
      document.removeEventListener('keydown', onKey);
      setTimeout(function () { ov.remove(); }, 350);
    }
    function onKey(e) { if (e.key === 'Escape') close(); }
    ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
    ov.querySelector('.gh-ny-close').addEventListener('click', close);
    document.addEventListener('keydown', onKey);
    ov.querySelector('.gh-ny-close').focus();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { setTimeout(open, 4000); });
  } else {
    setTimeout(open, 4000);
  }
})();