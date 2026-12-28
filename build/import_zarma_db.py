#!/usr/bin/env python3
"""
Étape 0 (une seule fois) : transforme la base d'origine en fichier de travail.

    assets/data/zarma.db  ──►  assets/data/dictionnaire.json

Ce que fait le script :
  - regroupe les sens par mot (tables `mots`, `formes`, `sens`) ;
  - sépare « A / B » en mot + variante, ajoute les formes qui diffèrent ;
  - vide les faux exemples « Exemple (Zarma) : » / « Exemple (Français) : » ;
  - trie les mots par ordre alphabétique (sans tenir compte des accents).

ATTENTION : une fois que vous corrigez dictionnaire.json à la main, c'est LUI la source.
Relancer ce script écraserait vos corrections. Par sécurité il refuse de remplacer un
dictionnaire.json existant, sauf avec --ecraser (une copie de sauvegarde est alors faite).

Usage, depuis la racine du dépôt :
    python3 build/import_zarma_db.py              # crée le JSON s'il n'existe pas
    python3 build/import_zarma_db.py --ecraser    # remplace le JSON (sauvegarde .bak)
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

if os.path.exists(OUT) and '--ecraser' not in sys.argv:
    sys.exit('dictionnaire.json existe déjà : il est maintenant votre source de vérité.\n'
             'Pour le remplacer quand même (une sauvegarde .bak sera faite) : --ecraser')

c = sqlite3.connect(f'file:{DB}?mode=ro', uri=True)
mots = {i: m for i, m in c.execute('select id, mot from mots')}
formes = {}
for f, mid in c.execute('select forme, mot_id from formes'):
    formes.setdefault(mid, []).append(f)
sens = {}
for mid, cl, df, dz, ez, ef in c.execute('select mot_id, classe, definition, definition_zarma, exemple_zarma, exemple_fr from sens order by id'):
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
    out.append([titre, var, sens.get(mid, [])])
out.sort(key=lambda e: norm(e[0]))

if os.path.exists(OUT): shutil.copy(OUT, OUT + '.bak')
# une entrée par ligne : lisible, modifiable à la main, et GitHub montre exactement ce qui change
with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
    f.write('[\n' + ',\n'.join(json.dumps(e, ensure_ascii=False, separators=(',', ':')) for e in out) + '\n]\n')
print(f'{len(out)} mots écrits dans assets/data/dictionnaire.json')
