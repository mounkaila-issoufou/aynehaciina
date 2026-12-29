/* ressources.html — dictionnaire : recherche unique (zarma ou français) */
(function () {
  'use strict';
  var PER = 20;
  var $ = function (id) { return document.getElementById(id); };
  var box = $('dict-results'); if (!box) return;
  var input = $('dict-input'), status = $('dict-status'), clearBtn = $('dict-clear');
  var DATA = [], hits = [], shown = 0, letter = '', q = '';

  var MAP = { 'ɲ': 'n', 'ŋ': 'n', 'ɛ': 'e', 'ɔ': 'o', 'ə': 'e', 'ɗ': 'd', 'œ': 'o', 'æ': 'a' };
  function nc(ch) { var l = ch.toLowerCase(); if (MAP[l]) return MAP[l]; var d = l.normalize('NFD').charAt(0); return d || l; }
  function norm(s) { var o = ''; for (var i = 0; i < s.length; i++) o += nc(s.charAt(i)); return o; }   /* même longueur que s */
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  function mark(text, toks) {
    if (!text) return '';
    if (!toks.length) return esc(text);
    var n = norm(text), flag = new Array(text.length + 1).fill(false);
    toks.forEach(function (t) { var i = -1; while ((i = n.indexOf(t, i + 1)) >= 0) for (var k = i; k < i + t.length; k++) flag[k] = true; });
    var out = '', on = false;
    for (var i = 0; i < text.length; i++) {
      if (flag[i] && !on) { out += '<mark>'; on = true; }
      if (!flag[i] && on) { out += '</mark>'; on = false; }
      out += esc(text.charAt(i));
    }
    return out + (on ? '</mark>' : '');
  }

  function prep(raw) {
    return raw.map(function (e) {
      var s = e[2];
      return {
        w: e[0], v: e[1], s: s,
        k: norm(e[0]), kv: e[1].map(norm),
        fr: norm(s.map(function (x) { return x[1]; }).join(' ; ')),
        zd: norm(s.map(function (x) { return x[2]; }).join(' ; ')),
        ex: norm(s.map(function (x) { return x[3] + ' ' + x[4]; }).join(' ; '))
      };
    });
  }

  function score(e, toks) {
    var total = 0;
    for (var i = 0; i < toks.length; i++) {
      var t = toks[i], sc = 0;
      if (e.k === t) sc = 100;
      else if (e.kv.indexOf(t) >= 0) sc = 90;
      else if (e.k.indexOf(t) === 0) sc = 80;
      else if (e.kv.some(function (v) { return v.indexOf(t) === 0; })) sc = 70;
      else if (e.k.indexOf(t) > 0) sc = 50;
      else if ((' ' + e.fr).indexOf(' ' + t) >= 0) sc = 40;
      else if (e.fr.indexOf(t) >= 0) sc = 30;
      else if (e.zd.indexOf(t) >= 0) sc = 25;
      else if (e.ex.indexOf(t) >= 0) sc = 10;
      if (!sc) return 0;
      total += sc;
    }
    return total;
  }

  function entryHtml(e, toks) {
    var vars = e.v.length ? '<span class="entry__var"><b>Variante' + (e.v.length > 1 ? 's' : '') + ' :</b> ' + e.v.map(function (v) { return mark(v, toks); }).join(', ') + '</span>' : '';
    var senses = e.s.map(function (s, i) {
      return '<li class="sense"><span class="sense__n">' + (i + 1) + '</span><div>' +
        (s[0] ? '<span class="sense__cls">' + esc(s[0]) + '</span>' : '') +
        '<div class="sense__def">' + mark(s[1] || '—', toks) + '</div>' +
        (s[2] ? '<div class="sense__defz"><span class="sense__lbl">En zarma</span>' + mark(s[2], toks) + '</div>' : '') +
        (s[3] ? '<div class="sense__ex"><div class="sense__exz">' + mark(s[3], toks) + '</div>' + (s[4] ? '<div class="sense__exf">' + mark(s[4], toks) + '</div>' : '') + '</div>' : '') +
        '</div></li>';
    }).join('');
    var fiche = (window.ZARMA_FICHES || {})[e.w];
    var link = fiche ? '<a class="entry__fiche" href="' + fiche + '">Fiche complète →</a>' : '';
    return '<article class="entry"><header class="entry__head"><h3 class="entry__word">' + mark(e.w, toks) + '</h3>' + vars + link + '</header><ol class="senses">' + senses + '</ol></article>';
  }

  function more() {
    var toks = q ? q.split(/\s+/) : [];
    var old = box.querySelector('.dict-more'); if (old) old.remove();
    var end = Math.min(shown + PER, hits.length), html = '';
    for (var i = shown; i < end; i++) html += entryHtml(hits[i], toks);
    box.insertAdjacentHTML('beforeend', html); shown = end;
    if (shown < hits.length) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'btn btn--outline dict-more';
      b.textContent = 'Voir les ' + Math.min(PER, hits.length - shown) + ' suivants (' + (hits.length - shown) + ' restants)';
      b.addEventListener('click', more); box.appendChild(b);
    }
  }

  function discover() {
    var pool = DATA.filter(function (e) { return e.s.some(function (s) { return s[3] && s[4]; }); });
    var pick = [];
    while (pick.length < 4 && pool.length) pick.push(pool.splice(Math.floor(Math.random() * pool.length), 1)[0]);
    hits = []; shown = 0;
    status.innerHTML = '<span><strong>Mots à découvrir</strong></span><button type="button" class="dict-chip" id="dict-shuffle">Autres mots</button>';
    box.innerHTML = pick.map(function (e) { return entryHtml(e, []); }).join('');
    $('dict-shuffle').addEventListener('click', discover);
  }

  function run() {
    q = norm(input.value.trim()).replace(/\s+/g, ' ');
    clearBtn.classList.toggle('on', !!input.value);
    var url = new URL(location.href);
    if (input.value.trim()) url.searchParams.set('q', input.value.trim()); else url.searchParams.delete('q');
    try { history.replaceState(null, '', url); } catch (e) {}
    document.querySelectorAll('.dict-az__l button').forEach(function (b) { b.classList.toggle('on', b.dataset.l === letter && !q); });
    if (!q && !letter) { discover(); return; }
    var toks = q ? q.split(' ') : [];
    if (q) {
      hits = DATA.map(function (e) { return [score(e, toks), e]; }).filter(function (x) { return x[0] > 0; })
        .sort(function (a, b) { return b[0] - a[0] || a[1].k.localeCompare(b[1].k); });
      /* un mot cité seulement dans un exemple n'est montré que s'il n'y a rien de mieux */
      var strong = hits.filter(function (x) { return x[0] >= 25 * toks.length; });
      hits = (strong.length ? strong : hits).map(function (x) { return x[1]; });
    } else {
      hits = DATA.filter(function (e) { return e.k.charAt(0).toUpperCase() === letter; });
    }
    shown = 0; box.innerHTML = '';
    var label = q ? 'pour « <strong>' + esc(input.value.trim()) + '</strong> »' : 'à la lettre <strong>' + letter + '</strong>';
    if (!hits.length) {
      status.textContent = '';
      box.innerHTML = '<div class="dict-empty"><strong>Aucun résultat ' + (q ? 'pour « ' + esc(input.value.trim()) + ' »' : '') + '</strong>Vérifiez l’orthographe, ou essayez un mot plus court. Vous pouvez écrire n à la place de ɲ ou ŋ.</div>';
      return;
    }
    status.innerHTML = '<span><strong>' + hits.length.toLocaleString('fr-FR') + '</strong> résultat' + (hits.length > 1 ? 's' : '') + ' ' + label + '</span>';
    more();
  }

  function buildAz() {
    var ls = {}; DATA.forEach(function (e) { var c = e.k.charAt(0).toUpperCase(); if (/[A-Z]/.test(c)) ls[c] = 1; });
    $('dict-az-l').innerHTML = Object.keys(ls).sort().map(function (l) { return '<button type="button" data-l="' + l + '">' + l + '</button>'; }).join('');
    $('dict-az-l').addEventListener('click', function (ev) {
      var b = ev.target.closest('button'); if (!b) return;
      letter = b.dataset.l; input.value = ''; run();
      box.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }

  var t;
  input.addEventListener('input', function () { letter = ''; clearTimeout(t); t = setTimeout(run, 120); });
  clearBtn.addEventListener('click', function () { input.value = ''; letter = ''; run(); input.focus(); });
  document.querySelectorAll('[data-try]').forEach(function (b) { b.addEventListener('click', function () { input.value = b.dataset.try; letter = ''; run(); }); });
  document.querySelectorAll('[data-char]').forEach(function (b) {
    b.addEventListener('click', function () {
      var s = input.selectionStart == null ? input.value.length : input.selectionStart, e = input.selectionEnd == null ? s : input.selectionEnd;
      input.value = input.value.slice(0, s) + b.dataset.char + input.value.slice(e);
      input.focus(); input.setSelectionRange(s + 1, s + 1); letter = ''; run();
    });
  });

  box.innerHTML = '<div class="dict-empty">Chargement du dictionnaire…</div>';
  function start(raw) {
    DATA = prep(raw);
    var n = $('dict-total'); if (n) n.textContent = DATA.length.toLocaleString('fr-FR');
    buildAz();
    var p = new URLSearchParams(location.search).get('q'); if (p) input.value = p;
    run();
  }
  if (window.ZARMA_DICT) start(window.ZARMA_DICT);
  else fetch('assets/data/dictionnaire.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(start).catch(function () {
    box.innerHTML = '<div class="dict-empty"><strong>Le dictionnaire n’a pas pu se charger.</strong>Rechargez la page.</div>';
  });
})();
