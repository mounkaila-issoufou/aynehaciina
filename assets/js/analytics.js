/* Mesure d'audience — désactivée tant que ANALYTICS.provider est vide.
   Outils sans cookies recommandés (pas de bandeau de consentement) :
   - Plausible : provider 'plausible', domain 'votre-domaine.org'
   - Umami     : provider 'umami', id 'identifiant-du-site', src 'https://.../script.js'
   Mettre à jour mentions-legales.html si un outil est activé. */
(function () {
  'use strict';
  var ANALYTICS = { provider: '', domain: '', id: '', src: '' };
  if (!ANALYTICS.provider) return;
  var s = document.createElement('script');
  s.defer = true;
  if (ANALYTICS.provider === 'plausible') {
    s.src = ANALYTICS.src || 'https://plausible.io/js/script.js';
    s.setAttribute('data-domain', ANALYTICS.domain);
  } else if (ANALYTICS.provider === 'umami') {
    s.src = ANALYTICS.src; s.setAttribute('data-website-id', ANALYTICS.id);
  } else return;
  document.head.appendChild(s);
})();
