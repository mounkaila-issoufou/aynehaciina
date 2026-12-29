#!/usr/bin/env python3
"""Contrôle qualité du lexique : écrit build/anomalies.csv (une ligne par anomalie).
Usage : python3 build/controle_donnees.py   (lecture seule : ne modifie jamais le JSON)"""
import csv, json, os, re
RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(os.path.join(RACINE, 'assets/data/dictionnaire.json'), encoding='utf8'))
rows, vus = [], {}
def noter(mot, type_, champ, texte): rows.append((mot, type_, champ, texte[:90]))
for mot, variantes, sens in data:
    vus[mot.lower()] = vus.get(mot.lower(), 0) + 1
    if '?' in mot: noter(mot, 'point d’interrogation dans le mot (ɲ ou ŋ perdu ?)', 'mot', mot)
    if not sens: noter(mot, 'aucun sens', 'sens', '')
    deja = set()
    for i, (cl, dfr, dz, ez, ef) in enumerate(sens, 1):
        champs = {'définition fr': dfr, 'définition zarma': dz, 'exemple zarma': ez, 'exemple fr': ef}
        if not dfr.strip(): noter(mot, 'définition française vide', f'sens {i}', '')
        if bool(ez.strip()) != bool(ef.strip()): noter(mot, 'exemple sans traduction (ou l’inverse)', f'sens {i}', ez or ef)
        if (dfr, ez) in deja: noter(mot, 'sens en double', f'sens {i}', dfr)
        deja.add((dfr, ez))
        for nom, t in champs.items():
            if '?' in t and nom in ('exemple zarma', 'définition zarma'): noter(mot, '? dans un texte zarma', f'sens {i} · {nom}', t)
            if re.search(r'[a-zà-ÿ][,;:!][A-Za-zÀ-ÿ]', t) or re.search(r'[a-zà-ÿ]\.[A-ZÀ-Ý]', t): noter(mot, 'espace manquant après une ponctuation', f'sens {i} · {nom}', t)
            if '  ' in t or t != t.strip(): noter(mot, 'espaces en trop', f'sens {i} · {nom}', t)
for m, n in vus.items():
    if n > 1: noter(m, f'mot présent {n} fois', 'mot', m)
chemin = os.path.join(RACINE, 'build/anomalies.csv')
with open(chemin, 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['mot', 'anomalie', 'où', 'extrait']); w.writerows(rows)
from collections import Counter
print(f'{len(rows)} anomalies sur {len(data)} mots → build/anomalies.csv')
for t, n in Counter(r[1] for r in rows).most_common(): print(f'  {n:4d}  {t}')
