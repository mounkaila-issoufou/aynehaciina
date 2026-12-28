/* contact.html — prépare un email (aucun serveur) */
(function () {
  'use strict';
  var form = document.getElementById('contact-form'); if (!form) return;
  var err = document.getElementById('ct-err'), done = document.getElementById('ct-done');
  var SUJETS = { dictionnaire: 'Correction du dictionnaire', voix: 'Enregistrements audio', ressource: 'Proposition de document', recherche: 'Collaboration', presse: 'Presse et médias', autre: 'Contact' };
  var p = new URLSearchParams(location.search).get('sujet');
  if (p && SUJETS[p]) form.sujet.value = p;
  var mot = new URLSearchParams(location.search).get('mot');
  if (mot) form.message.value = 'Mot concerné : ' + mot + '\n\nCorrection proposée : ';

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var nom = form.nom.value.trim(), mail = form.email.value.trim(), msg = form.message.value.trim();
    if (!nom || !/^\S+@\S+\.\S+$/.test(mail) || !msg) {
      err.textContent = 'Merci de renseigner votre nom, une adresse email valide et un message.'; err.hidden = false; return;
    }
    err.hidden = true;
    var subject = '[ay ne hã ciina] ' + SUJETS[form.sujet.value];
    var body = msg + '\n\n— ' + nom + ' (' + mail + ')';
    document.getElementById('ct-copy').value = 'Sujet : ' + subject + '\n\n' + body;
    form.hidden = true; done.hidden = false;
    location.href = 'mailto:' + form.dataset.to + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
  });
  document.getElementById('ct-copybtn').addEventListener('click', function () {
    var t = document.getElementById('ct-copy'); t.select();
    if (navigator.clipboard) navigator.clipboard.writeText(t.value); else document.execCommand('copy');
    this.textContent = 'Copié';
  });
})();
