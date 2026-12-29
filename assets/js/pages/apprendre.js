/* apprendre.html — filtre des leçons et mot du cours */
    /* ── FILTRE DES LEÇONS ───────────────────── */
    const filterBtns = document.querySelectorAll('.filter-btn');
    const lessonEls  = document.querySelectorAll('.lecon[data-level], .cours-index li[data-level]');

    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        const filter = btn.dataset.filter;
        lessonEls.forEach(el => {
          el.style.display = (filter === 'all' || el.dataset.level === filter) ? '' : 'none';
        });
      });
    });

    /* ── MOT DU COURS (exemples tirés des sources) ── */
    const mots = [
      { word: 'lokkol',  phonetic: '',          def: 'école',                       zarma: 'A ga koy lokkol.',          fr: "Elle va à l'école." },
      { word: 'haaru',   phonetic: '[há:rú]',   def: 'rire',                        zarma: 'Zankey ga haaru.',          fr: 'Les enfants rient.' },
      { word: 'deene',   phonetic: '[dè:nè]',   def: 'langue (organe) ; défini : deena', zarma: '',                      fr: '' },
      { word: 'baaba',   phonetic: '[bà:bà]',   def: 'père',                        zarma: '',                          fr: '' },
      { word: 'hari',    phonetic: '',          def: 'eau ; défini : haro',         zarma: 'Bintu ga hari gur dayoo ga.', fr: "Bintou puise de l'eau au puits." },
    ];

    let motIdx = 0;

    const setMot = (idx) => {
      const m = mots[idx];
      document.getElementById('mot-word').textContent     = m.word;
      document.getElementById('mot-phonetic').textContent = m.phonetic;
      document.getElementById('mot-def').textContent      = m.def;
      document.getElementById('mot-ex-zarma').textContent = m.zarma;
      document.getElementById('mot-ex-fr').textContent    = m.fr;
      document.getElementById('mot-example').style.display = m.zarma ? '' : 'none';
      document.getElementById('mot-counter').textContent  = `${idx + 1} / ${mots.length}`;
    };

    document.getElementById('mot-next').addEventListener('click', () => {
      motIdx = (motIdx + 1) % mots.length;
      setMot(motIdx);
    });

    document.getElementById('mot-prev').addEventListener('click', () => {
      motIdx = (motIdx - 1 + mots.length) % mots.length;
      setMot(motIdx);
    });

    setMot(0);
