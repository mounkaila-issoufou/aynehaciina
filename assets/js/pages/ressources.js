/* ressources.html — bibliothèque : filtre par collection + recherche simple */
(function () {
  'use strict';
  var norm = function (s) { return s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); };
  var chips = document.querySelectorAll('.lib-chip'), find = document.getElementById('lib-find');
  var colls = document.querySelectorAll('.coll'), none = document.getElementById('lib-none');
  var cur = 'all';
  chips.forEach(function (b) {
    var n = b.dataset.f === 'all' ? document.querySelectorAll('.doc').length : document.querySelectorAll('.coll[data-coll="' + b.dataset.f + '"] .doc').length;
    var s = b.querySelector('span'); if (s) s.textContent = n;
  });

  function apply() {
    var q = norm(find.value.trim()), any = false;
    colls.forEach(function (c) {
      var show = cur === 'all' || c.dataset.coll === cur, n = 0;
      c.querySelectorAll('.doc').forEach(function (d) {
        var ok = show && (!q || norm(d.dataset.text).indexOf(q) >= 0);
        d.hidden = !ok; if (ok) n++;
      });
      c.querySelectorAll('.sub').forEach(function (s) { s.hidden = !s.querySelector('.doc:not([hidden])'); });
      c.hidden = n === 0; if (n) any = true;
    });
    none.hidden = any;
  }
  chips.forEach(function (b) {
    b.addEventListener('click', function () {
      cur = b.dataset.f;
      chips.forEach(function (x) { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); });
      apply();
    });
  });
  find.addEventListener('input', apply);

  var links = document.querySelectorAll('.res-nav__link');
  links.forEach(function (l) {
    l.addEventListener('click', function (e) {
      var t = document.querySelector(l.getAttribute('href')); if (!t) return;
      e.preventDefault();
      var h = parseInt(getComputedStyle(document.documentElement).getPropertyValue('--nav-height')) || 72;
      window.scrollTo({ top: t.getBoundingClientRect().top + window.scrollY - h - 8, behavior: 'smooth' });
    });
  });
  if ('IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) links.forEach(function (l) { l.classList.toggle('active', l.dataset.section === e.target.id); }); });
    }, { rootMargin: '-20% 0px -70% 0px' });
    ['dictionnaire', 'bibliotheque'].forEach(function (id) { var el = document.getElementById(id); if (el) obs.observe(el); });
  }
})();
