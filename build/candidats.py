#!/usr/bin/env python3
"""Propose des mots à relire en priorité -> build/a_relire.csv
Critères : entrée propre (pas de « ? », définition et exemple traduit présents), puis classement
par fréquence d'apparition dans les phrases d'exemple du dictionnaire (indicateur imparfait de l'usage courant).
Ne publie rien : les mots à publier se déclarent dans assets/data/mots-relus.txt."""
import csv, json, os, re, collections
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(R, 'assets/data/dictionnaire.json'), encoding='utf-8'))
N = int(os.environ.get('N', 100))
tok = lambda s: re.findall(r"[\wɲŋɛɔšž]+", s.lower())
freq = collections.Counter(t for e in data for s in e[2] for t in tok(s[3]))
rows = []
for e in data:
    w = e[0]
    if '?' in w or ' ' in w.strip() or len(w.strip()) < 3 or any('?' in x for s in e[2] for x in s): continue
    ok = [s for s in e[2] if s[1] and s[3] and s[4] and '?' not in s[3] + s[4]]
    if not ok or len(ok) != len(e[2]) and not ok: continue
    rows.append((freq[w.lower()], w, e))
rows.sort(key=lambda x: (-x[0], x[1].lower()))
with open(os.path.join(R, 'build/a_relire.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    wr = csv.writer(f)
    wr.writerow(['mot', 'variantes', 'sens_n', 'classe', 'definition_fr', 'definition_zarma', 'exemple_zarma', 'exemple_fr',
                 'frequence_dans_exemples', 'a_publier_oui_non', 'correction_definition_fr', 'definition_zarma_a_ajouter', 'correction_exemple'])
    for fr, w, e in rows[:N]:
        for n, s in enumerate(e[2], 1):          # une ligne par sens : le relecteur voit tout
            wr.writerow([w, ', '.join(e[1]), n, s[0], s[1], s[2], s[3], s[4], fr if n == 1 else '', '', '', '', ''])
print(f'{min(N, len(rows))} mots écrits dans build/a_relire.csv (une ligne par sens)')
