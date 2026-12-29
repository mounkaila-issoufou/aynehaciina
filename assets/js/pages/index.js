/* index.html — mot du jour (extrait du dictionnaire) */
(function () {
  'use strict';
  var WORDS = [
  {
    "w": "Wura",
    "d": "l'or",
    "z": "Wura ga cada sohon.",
    "f": "Maintenant l'or coûte cher.",
    "c": ""
  },
  {
    "w": "Takuba",
    "d": "le sabre",
    "z": "Surgey ga ba takuba foori",
    "f": "Les touaregs aiment le jeu de sabre.",
    "c": ""
  },
  {
    "w": "Barma",
    "d": "le grenier",
    "z": "Ay na hayni nda dunguri dan ay barma ra.",
    "f": "J'ai mis du mil et du haricot dans mon grenier.",
    "c": ""
  },
  {
    "w": "Godaala",
    "d": "la cuisine",
    "z": "Wayborey ga hina godaala ra.",
    "f": "Les femmes préparent dans la cuisine.",
    "c": ""
  },
  {
    "w": "Lalle",
    "d": "le henné",
    "z": "Ay ga haw lalle jingaro se.",
    "f": "Je mettrai du henné pour la fête.",
    "c": ""
  },
  {
    "w": "Hayra",
    "d": "les parents",
    "z": "Ize hima ga hayra beerandi",
    "f": "Les enfants doivent respecter les parents.",
    "c": ""
  },
  {
    "w": "Cale",
    "d": "compagnon",
    "z": "A caley kulu koy Niamey.",
    "f": "Tout ses compagnons sont allés à Niamey.",
    "c": ""
  },
  {
    "w": "Magar",
    "d": "peut-être",
    "z": "Magar haran a ga koy Makka.",
    "f": "Peut-être cette année il ira à la Mecque.",
    "c": ""
  }
];
  var el = document.getElementById('wotd'); if (!el) return;
  var day = Math.floor(Date.now() / 86400000), w = WORDS[day % WORDS.length];
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  el.innerHTML =
    '<div class="hero__word-zarma">' + esc(w.w) + '</div>' +
    '<div class="hero__word-fr">' + esc(w.d) + (w.c ? ' · ' + esc(w.c) : '') + '</div>' +
    '<div class="hero__divider"></div>' +
    '<div class="hero__word-ex">' + esc(w.z) + '</div>' +
    '<div class="hero__word-exfr">' + esc(w.f) + '</div>' +
    '<a class="hero__card-link" href="ressources.html?q=' + encodeURIComponent(w.w) + '#dictionnaire">Voir la fiche complète →</a>';
})();
