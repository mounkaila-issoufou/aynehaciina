/* Boutons « Copier » des blocs de code (corpus, références) */
(function () {
  'use strict';
  document.querySelectorAll('[data-copy]').forEach(function (b) {
    b.addEventListener('click', function () {
      var el = document.getElementById(b.dataset.copy); if (!el) return;
      var t = el.textContent;
      (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () {
        b.textContent = 'Copié'; setTimeout(function () { b.textContent = 'Copier'; }, 1800);
      }).catch(function () {
        var r = document.createRange(); r.selectNodeContents(el);
        var s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = 'Sélectionné';
      });
    });
  });
})();
