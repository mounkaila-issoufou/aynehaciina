#!/usr/bin/env python3
"""
Étape 1 : transforme la base de travail en fichier du site.

    assets/data/zarma.db  ──►  assets/data/dictionnaire.json

zarma.db est VOTRE SOURCE : vous la modifiez avec build/zarma_gui.py. Ce script la convertit
en dictionnaire.json, que le site lit. Ne modifiez donc pas dictionnaire.json à la main :
il est réécrit à chaque lancement (l'ancienne version est gardée dans dictionnaire.json.bak).

Ce que fait le script :
  - regroupe les sens par mot (tables `mots`, `formes`, `sens`) ;
  - sépare « A / B » en mot + variante, ajoute les formes qui diffèrent ;
  - vide les faux exemples « Exemple (Zarma) : » / « Exemple (Français) : » ;
  - laisse de côté les sens dont la source contient « à vérifier » (ils restent dans la base,
    mais ne sont pas publiés tant que vous n'avez pas retiré cette mention) ;
  - trie les mots par ordre alphabétique (sans tenir compte des accents).

Usage, depuis la racine du dépôt :
    python3 build/import_zarma_db.py
Aucune dépendance : Python 3 seulement.
"""
import json, os, re, shutil, sqlite3, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, 'assets/data/zarma.db')
OUT = os.path.join(ROOT, 'assets/data/dictionnaire.json')

def norm(s): return unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode().lower().strip()
def clean(x):
    x = (x or '').strip()
    return '' if re.match(r'^Exemple\s*\((Zarma|Fran[çc]ais)\)\s*:?\s*$', x, re.I) else x

c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
mots = {i: m for i, m in c.execute('select id, mot from mots')}
formes = {}
for f, mid in c.execute('select forme, mot_id from formes'):
    formes.setdefault(mid, []).append(f)
sens = {}
for mid, cl, df, dz, ez, ef in c.execute("select mot_id, classe, definition, definition_zarma, exemple_zarma, exemple_fr from sens where lower(coalesce(source,'')) not like '%à vérifier%' order by id"):
    sens.setdefault(mid, []).append([(cl or '').strip(), (df or '').strip(), (dz or '').strip(), clean(ez), clean(ef)])

out = []
for mid, m in mots.items():
    parts = [p.strip() for p in re.split(r'\s+/\s+', m) if p.strip()]
    if not parts: continue
    titre, var = parts[0], parts[1:]
    for f in formes.get(mid, []):
        for p in re.split(r'\s+/\s+', f):
            p = p.strip()
            if p and norm(p) != norm(titre) and p not in var: var.append(p)
    if mid not in sens: continue  # mot sans sens publiable (ex. tous « à vérifier »)
    out.append([titre, var, sens[mid]])
out.sort(key=lambda e: norm(e[0]))

if os.path.exists(OUT): shutil.copy(OUT, OUT + '.bak')
# une entrée par ligne : lisible, modifiable à la main, et GitHub montre exactement ce qui change
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write('[\n' + ',\n'.join(json.dumps(e, ensure_ascii=False, separators=(',', ':')) for e in out) + '\n]\n')
print(f'{len(out)} mots écrits dans assets/data/dictionnaire.json')
