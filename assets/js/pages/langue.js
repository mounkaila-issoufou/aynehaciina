/* langue.html — synchronisation onglets/sommaire et cartes interactives */
(function () {
  var sections  = document.querySelectorAll('.lng-section[id]');
  var tabBtns   = document.querySelectorAll('.tab-btn');
  var sideLinks = document.querySelectorAll('.side-nav__link');

  if ('IntersectionObserver' in window) {
    var obs = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        var id = e.target.id;
        tabBtns.forEach(function (b) { b.classList.toggle('active', b.getAttribute('href') === '#' + id); });
        sideLinks.forEach(function (l) { l.classList.toggle('active', l.getAttribute('href') === '#' + id); });
      });
    }, { rootMargin: '-25% 0px -65% 0px' });
    sections.forEach(function (s) { obs.observe(s); });
  }

  /* ── Cartes : fiche de chaque variété ── */
  var N = 'Songhay du Nord', S = 'Songhay du Sud';
  var D = {
    koranje:    { n: 'Korandje',      g: N, w: 'Algérie, oasis (Tabelbala)',            t: 'Variété la plus septentrionale, isolée dans le Sahara.' },
    tadaksahak: { n: 'Tadaksahak',    g: N, w: 'Sahara malien et nigérien',              t: 'Variété saharienne ; zone d\'après la carte de référence.' },
    tasawaq:    { n: 'Tasawaq',       g: N, w: 'Niger, région d\'In-Gall',               t: 'Nom lié aux Isawaghen (Wikipédia).' },
    taqdal:     { n: 'Taqdal',        g: N, w: 'Centre-nord du Niger',                   t: 'Variété saharienne ; zone d\'après la carte de référence.' },
    dendi:      { n: 'Dendi',         g: S, w: 'Bénin (Kandi, Malanville, Parakou, Djougou)', t: 'Mutuellement intelligible avec le zarma au Niger (Wikipédia).' },
    gaawo:      { n: 'Gaawo senni',   g: S, w: 'Gao, Mali',                              t: 'Koyraboro Senni, environ 400 000 locuteurs. Retenu pour l\'école primaire au Mali (Wikipédia).' },
    honbori:    { n: 'Honbori senni', g: S, w: 'Hombori, Mali',                          t: 'Hombori marque la limite occidentale de l\'habitat traditionnel (Hama 1967).' },
    jenne:      { n: 'Jenne ciini',   g: S, w: 'Djenné, Mali',                           t: 'Djenné marque l\'autre limite occidentale de l\'habitat (Hama 1967).' },
    kaado:      { n: 'Kaado senni',   g: S, w: 'Ouest du Niger',                         t: 'Position à confirmer : placée d\'après la carte de référence.' },
    maranse:    { n: 'Maranse',       g: S, w: 'Nord du Burkina Faso',                   t: 'Position à confirmer : placée d\'après la carte de référence.' },
    tunbutu:    { n: 'Tunbutu ciini', g: S, w: 'Tombouctou, Mali',                       t: 'Koyra Chiini : décrit comme non tonal, à ordre SVO (Wikipédia).' },
    zarma:      { n: 'Zarma senni',   g: S, w: 'Sud-ouest du Niger, Niamey',             t: '2 à 3 millions de locuteurs ; plus de la moitié des locuteurs songhay (Wikipédia).' }
  };
  var COUNTRY = { 'Algeria': 'Algérie', 'Mali': 'Mali', 'Niger': 'Niger', 'Burkina Faso': 'Burkina Faso', 'Benin': 'Bénin', 'Nigeria': 'Nigeria', 'Ghana': 'Ghana', 'Togo': 'Togo', 'Chad': 'Tchad', 'Mauritania': 'Mauritanie', 'Libya': 'Libye', "Côte d\'Ivoire": "Côte d\'Ivoire", 'Cameroon': 'Cameroun', 'Senegal': 'Sénégal', 'Guinea': 'Guinée', 'Morocco': 'Maroc', 'Western Sahara': 'Sahara occidental', 'Tunisia': 'Tunisie', 'Sierra Leone': 'Sierra Leone', 'Liberia': 'Liberia', 'Gambia': 'Gambie', 'Guinea-Bissau': 'Guinée-Bissau', 'Sudan': 'Soudan' };

  var svgs = document.querySelectorAll('.map-svg');
  if (!svgs.length) return;
  var tip = document.createElement('div');
  tip.className = 'dmap-tip'; tip.setAttribute('role', 'tooltip');
  document.body.appendChild(tip);
  var info = document.getElementById('dmap-info');
  var items = document.querySelectorAll('.dmap__item');
  var pinned = null;

  function esc(t) { return String(t).replace(/[&<>]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]; }); }
  function card(d) {
    return '<div class="dmap__info-name">' + esc(d.n) + '</div><div class="dmap__info-meta">' + esc(d.g) + ' · ' + esc(d.w) + '</div><div>' + esc(d.t) + '</div>';
  }
  function highlight(id) {
    svgs.forEach(function (svg) {
      svg.classList.toggle('has-focus', !!id);
      svg.querySelectorAll('.dz').forEach(function (z) { z.classList.toggle('is-on', z.dataset.dialect === id); });
    });
    items.forEach(function (i) { i.classList.toggle('is-on', i.dataset.dialect === id); });
  }
  function showInfo(id) {
    if (!info) return;
    info.innerHTML = id && D[id] ? card(D[id]) : '<span class="dmap__info-hint">Survolez ou sélectionnez une variété pour afficher sa fiche. Un clic la maintient affichée.</span>';
  }
  function place(ev) {
    var x = ev.clientX + 14, y = ev.clientY + 14, w = tip.offsetWidth, h = tip.offsetHeight;
    if (x + w > innerWidth - 8) x = ev.clientX - w - 14;
    if (y + h > innerHeight - 8) y = ev.clientY - h - 14;
    tip.style.left = x + 'px'; tip.style.top = y + 'px';
  }
  function tipFor(el) {
    if (el.dataset.dialect && D[el.dataset.dialect]) {
      var d = D[el.dataset.dialect];
      return '<div class="dmap-tip__name">' + esc(d.n) + '</div><div class="dmap-tip__meta">' + esc(d.g) + ' · ' + esc(d.w) + '</div>';
    }
    if (el.dataset.country) return '<div class="dmap-tip__name">' + esc(COUNTRY[el.dataset.country] || el.dataset.country) + '</div>';
    return '';
  }
  function hide() { tip.classList.remove('is-on'); }

  svgs.forEach(function (svg) {
    svg.addEventListener('mousemove', function (ev) {
      var el = ev.target.closest('.dz, .mc');
      if (!el) { hide(); if (!pinned) { highlight(null); showInfo(null); } return; }
      var html = tipFor(el);
      if (!html) { hide(); return; }
      tip.innerHTML = html; tip.classList.add('is-on'); place(ev);
      if (el.classList.contains('dz') && !pinned) { highlight(el.dataset.dialect); showInfo(el.dataset.dialect); }
      else if (!pinned) { highlight(null); showInfo(null); }
    });
    svg.addEventListener('mouseleave', function () { hide(); if (!pinned) { highlight(null); showInfo(null); } else { highlight(pinned); showInfo(pinned); } });
    svg.querySelectorAll('.dz').forEach(function (z) {
      z.addEventListener('click', function () { pinned = pinned === z.dataset.dialect ? null : z.dataset.dialect; highlight(pinned); showInfo(pinned); });
      z.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); z.dispatchEvent(new Event('click')); } });
      z.addEventListener('focus', function () { if (!pinned) { highlight(z.dataset.dialect); showInfo(z.dataset.dialect); } });
      z.addEventListener('blur',  function () { if (!pinned) { highlight(null); showInfo(null); } });
    });
  });
  items.forEach(function (i) {
    i.addEventListener('mouseenter', function () { if (!pinned) { highlight(i.dataset.dialect); showInfo(i.dataset.dialect); } });
    i.addEventListener('mouseleave', function () { if (!pinned) { highlight(null); showInfo(null); } });
    i.addEventListener('focus',      function () { if (!pinned) { highlight(i.dataset.dialect); showInfo(i.dataset.dialect); } });
    i.addEventListener('blur',       function () { if (!pinned) { highlight(null); showInfo(null); } });
    i.addEventListener('click',      function () { pinned = pinned === i.dataset.dialect ? null : i.dataset.dialect; highlight(pinned); showInfo(pinned); });
  });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') { pinned = null; highlight(null); showInfo(null); hide(); } });
  showInfo(null);
})();
