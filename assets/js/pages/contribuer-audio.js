/* contribuer-audio.html — enregistrement local : rien n'est envoyé automatiquement.
   Les phrases viennent des exemples du dictionnaire (en cours de relecture). */
(function () {
  'use strict';
  var PHRASES = [{"id": "2053", "m": "Torko", "z": "Torko bon no zara koy habu.", "f": "C'est sur une charrette que Zara est alléé au marché."}, {"id": "0377", "m": "Canse", "z": "Ali ga canse gumo.", "f": "Ali est très jalous."}, {"id": "1646", "m": "Mutte", "z": "Lokkalize mutte inga cawandikey ga.", "f": "Les élèves se sont revoltés contre leurs maîtres."}, {"id": "0800", "m": "Gar", "z": "Ay koy ni kwara ay man ni gar.", "f": "Je suis allé chez toi je ne t’ai pas trouvé."}, {"id": "1839", "m": "Sifa", "z": "Ni go ga a sifa tari bon.", "f": "Tu es en train de le vanter pour rien."}, {"id": "0854", "m": "Goy", "z": "Ali go ga goy kalo ra.", "f": "Ali est en train de travailler dans le jardin."}, {"id": "0879", "m": "Gungum", "z": "Ay banda ga dooru, ay si hin ga gungum.", "f": "Mon dos me fait mal, je ne peux pas me courber."}, {"id": "0687", "m": "Fiti", "z": "A go ga fiti cina.", "f": "Il construit un nid."}, {"id": "0823", "m": "Go", "z": "Saadou go inga kwara.", "f": "Saadou est chez lui."}, {"id": "0650", "m": "Fassu", "z": "A na turi kamba fasu.", "f": "Il a taillé la branche."}, {"id": "0651", "m": "Fata", "z": "Curoizo fata ceeri.", "f": "l'aile de l'oiseau est cassée."}, {"id": "0065", "m": "Alhaali", "z": "Boro wo alhaalo sanda follokom.", "f": "Cet homme semble être fou."}, {"id": "2014", "m": "Tigina", "z": "Kwaye borey kambey gonda tigina.", "f": "Les mains des villageois ont des cals."}, {"id": "0540", "m": "Dirgan", "z": "Ay dirgan ay noro fu.", "f": "J'ai obublié mon argent à la maison."}, {"id": "1844", "m": "Siiri", "z": "Ni fuo yolla siiri.", "f": "Le toit de ta case est courbé."}, {"id": "1928", "m": "Taabi", "z": "Taabi ga hin ga boro wi.", "f": "La souffrance peut tuer."}, {"id": "1389", "m": "Kumsay", "z": "Ay ga kumsay hirri caney se.", "f": "Je vais tendre un piege aux souris."}, {"id": "0077", "m": "Alkurana Alqur'aan", "z": "Alfaga no ga alkuraana caw.", "f": "C'est le marabout qui lit le Coran."}, {"id": "1215", "m": "Kaati", "z": "Zankey go ga kaati.", "f": "Les enfants sont en train de crier."}, {"id": "2063", "m": "Tukunci", "z": "Boro kulu kan di ay fejo ga du tukunci.", "f": "Je donnerai une récompense à tout celui qui trouvera mon mouton."}, {"id": "1866", "m": "Soboro", "z": "Niamey gonda soboro bobo.", "f": "Il y'a beaucoup de moustiques à Niamey."}, {"id": "1254", "m": "Kanandi", "z": "Tomati ga foy kanandi.", "f": "La tomate donne un bon goût à la sauce."}, {"id": "0171", "m": "Bakilu,bakiili", "z": "Issa ya bakiilu no.", "f": "Issa est un avare."}, {"id": "1169", "m": "Jingar", "z": "Suba no ga ti jingaro.", "f": "C'est demain la fête."}, {"id": "0995", "m": "Harimun", "z": "Kociya harimon daro bon.", "f": "L'enfant a uriné sur le lit."}, {"id": "1457", "m": "Laamu/biledu", "z": "Ay gonda lamu muradu.", "f": "J'ai besoin d'une lame de rasoir."}, {"id": "1029", "m": "Hayfunay", "z": "Hayfunay no ay hunkuna.", "f": "J'ai la paresse aujourdhui."}, {"id": "0285", "m": "Bo? Futo", "z": "Kociyo bon futu no.", "f": "Ce garçon est un malchanceux."}, {"id": "1007", "m": "Haw", "z": "Haw bobo gono hunkuna.", "f": "Il y'a beaucoup de vent aujourdhui."}, {"id": "0558", "m": "Dondonandi", "z": "Ay ga ba ni ma ay dondonandi Zarma cine.", "f": "Je voudrais que tu m'enseignes le Zarma."}];
  var $ = function (id) { return document.getElementById(id); };
  var S = { i: 0, rec: false, done: false, blob: null, url: null, mr: null, chunks: [], timer: null, secs: 0, saved: 0, big: false, ext: 'webm' };

  function toast(msg, type) {
    var t = $('toast'); t.textContent = msg; t.className = 'toast' + (type ? ' toast--' + type : '') + ' show';
    clearTimeout(t._t); t._t = setTimeout(function () { t.classList.remove('show'); }, 2800);
  }
  function setState(txt, cls) { var el = $('stage-state'); el.textContent = txt; el.className = 'stage-state ' + (cls || ''); }

  window.setMode = function (m) {
    ['record', 'write'].forEach(function (x) { $('panel-' + x).style.display = x === m ? 'block' : 'none'; $('tab-' + x).classList.toggle('active', x === m); $('tab-' + x).setAttribute('aria-selected', x === m); });
  };

  function load(i) {
    var p = PHRASES[i];
    $('phrase-zarma').textContent = p.z;
    $('phrase-fr').textContent = '« ' + p.f + ' »';
    $('phrase-counter').textContent = (i + 1) + ' / ' + PHRASES.length;
    reset();
  }
  function reset() {
    S.rec = false; S.done = false; S.blob = null; S.url = null; clearInterval(S.timer); S.secs = 0;
    var b = $('mic-btn'); b.className = 'mic-btn mic-btn--idle'; b.textContent = 'REC'; b.setAttribute('aria-label', 'Démarrer l’enregistrement');
    $('wave-timer').textContent = '0:00'; $('wave-timer').classList.remove('active');
    $('wave-label').textContent = 'Prêt à enregistrer';
    $('wave-idle').classList.remove('rec'); $('wave-canvas').style.display = 'none'; $('wave-idle').style.display = 'flex';
    setState('Lisez la phrase à voix naturelle, puis appuyez sur REC.', '');
    $('btn-play').disabled = true; $('btn-submit').disabled = true;
  }

  function mime() {
    var c = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg'];
    for (var i = 0; i < c.length; i++) if (window.MediaRecorder && MediaRecorder.isTypeSupported(c[i])) return c[i];
    return '';
  }

  async function start() {
    if (!navigator.mediaDevices || !window.MediaRecorder) { toast('Enregistrement non pris en charge par ce navigateur', 'error'); return; }
    try {
      var stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      var mt = mime(); S.chunks = [];
      S.mr = mt ? new MediaRecorder(stream, { mimeType: mt }) : new MediaRecorder(stream);
      S.ext = /mp4/.test(S.mr.mimeType) ? 'm4a' : /ogg/.test(S.mr.mimeType) ? 'ogg' : 'webm';
      S.mr.ondataavailable = function (e) { if (e.data.size) S.chunks.push(e.data); };
      S.mr.onstop = function () {
        stream.getTracks().forEach(function (t) { t.stop(); });
        S.blob = new Blob(S.chunks, { type: S.mr.mimeType || 'audio/webm' }); S.url = URL.createObjectURL(S.blob); finish();
      };
      S.mr.start(); S.rec = true;
      var b = $('mic-btn'); b.className = 'mic-btn mic-btn--rec'; b.textContent = 'STOP'; b.setAttribute('aria-label', 'Arrêter');
      $('wave-idle').classList.add('rec'); $('wave-label').textContent = 'Enregistrement…';
      setState('Enregistrement en cours.', 'rec');
      S.secs = 0; $('wave-timer').classList.add('active');
      S.timer = setInterval(function () {
        S.secs++; $('wave-timer').textContent = Math.floor(S.secs / 60) + ':' + String(S.secs % 60).padStart(2, '0');
        if (S.secs >= 30) stop();
      }, 1000);
      wave(stream);
    } catch (e) { toast('Accès au micro refusé : vérifiez les autorisations', 'error'); }
  }
  function stop() { if (S.mr && S.mr.state !== 'inactive') S.mr.stop(); clearInterval(S.timer); S.rec = false; }
  function finish() {
    S.done = true;
    var b = $('mic-btn'); b.className = 'mic-btn mic-btn--done'; b.textContent = 'REFAIRE'; b.setAttribute('aria-label', 'Refaire l’enregistrement');
    $('wave-idle').classList.remove('rec'); $('wave-timer').classList.remove('active'); $('wave-label').textContent = 'Enregistrement terminé';
    $('btn-play').disabled = false; $('btn-submit').disabled = false;
    setState('Réécoutez, puis enregistrez le fichier sur votre appareil.', 'done');
  }
  function wave(stream) {
    var cv = $('wave-canvas'), ctx = cv.getContext('2d'), AC = window.AudioContext || window.webkitAudioContext; if (!AC) return;
    var ac = new AC(), an = ac.createAnalyser(); ac.createMediaStreamSource(stream).connect(an); an.fftSize = 512;
    var buf = new Uint8Array(an.frequencyBinCount); cv.style.display = 'block'; $('wave-idle').style.display = 'none';
    (function draw() {
      if (!S.rec) { ac.close(); return; }
      requestAnimationFrame(draw); an.getByteTimeDomainData(buf);
      cv.width = cv.offsetWidth; cv.height = cv.offsetHeight; ctx.clearRect(0, 0, cv.width, cv.height);
      ctx.lineWidth = 2.5; ctx.strokeStyle = 'rgba(196,136,42,.9)'; ctx.beginPath();
      var sw = cv.width / buf.length;
      for (var i = 0; i < buf.length; i++) { var y = (buf[i] / 128) * cv.height / 2; i ? ctx.lineTo(i * sw, y) : ctx.moveTo(0, y); }
      ctx.stroke();
    })();
  }

  window.toggleRecord = function () { if (S.rec) stop(); else if (S.done) reset(); else start(); };
  window.playback = function () { if (S.url) new Audio(S.url).play(); };
  window.saveRecording = function () {
    if (!S.blob) return;
    var dial = $('dialect').value, p = PHRASES[S.i];
    var a = document.createElement('a'); a.href = S.url; a.download = 'zarma_' + p.id + '_' + dial + '.' + S.ext;
    document.body.appendChild(a); a.click(); a.remove();
    S.saved++; $('st-saved').textContent = S.saved;
    toast('Fichier enregistré sur votre appareil'); next();
  };
  function go(d) { S.i = (S.i + d + PHRASES.length) % PHRASES.length; load(S.i); }
  function next() { go(1); }
  window.nextPhrase = next; window.prevPhrase = function () { go(-1); };
  window.skipPhrase = function () { S.skipped = (S.skipped || 0) + 1; $('st-skip').textContent = S.skipped; next(); };
  window.toggleFont = function () { S.big = !S.big; $('phrase-zarma').classList.toggle('big', S.big); };
  window.reportPhrase = function () {
    var p = PHRASES[S.i];
    location.href = 'contact.html?sujet=dictionnaire';
  };

  /* Écrire : prépare un email avec la phrase proposée */
  window.submitPhrase = function () {
    var z = $('w-zarma').value.trim(), f = $('w-fr').value.trim();
    if (!z || !f) { toast('Phrase en zarma et traduction requises', 'error'); return; }
    var to = $('w-to').dataset.to, sub = '[ay ne hã ciina] Phrase proposée (' + $('w-dialect').value + ')';
    var body = 'Zarma : ' + z + '\nFrançais : ' + f + (S.note ? '' : '') + '\nVariété : ' + $('w-dialect').value;
    location.href = 'mailto:' + to + '?subject=' + encodeURIComponent(sub) + '&body=' + encodeURIComponent(body);
    toast('Votre messagerie s’ouvre'); ['w-zarma', 'w-fr'].forEach(function (id) { $(id).value = ''; });
  };

  $('phrase-total').textContent = PHRASES.length;
  load(0);
  document.querySelectorAll('[data-act]').forEach(function (b) {
    b.addEventListener('click', function () { var f = window[b.dataset.act]; if (f) f(b.dataset.arg); });
  });
})();
