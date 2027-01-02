#!/usr/bin/env python3
"""
Génère la page Actualités et la bande « À l'agenda » de l'accueil.

    assets/data/actualites.csv   <- VOTRE fichier : une ligne par actualité (s'ouvre dans Excel)

Colonnes : date, type, titre, texte, source, lien
  date    AAAA-MM-JJ (un jour précis) ou AAAA-MM (un mois)
  type    Culture, Langue, Vidéo, Site… (libre)
  source  obligatoire pour une date de type Culture (règle du site : rien sans source)
  lien    facultatif : page du site (ressources.html#…) ou adresse https://
Une ligne dont la date commence par # est ignorée.

Produit :  actualites.html  et le bloc entre <!-- actu:start --> et <!-- actu:end --> dans index.html
Usage, depuis la racine du dépôt :   python3 build/build_actualites.py
"""
import csv, html, io, os, re, sys
from datetime import date, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = 'https://aynehaciina.org'
P = lambda *a: os.path.join(ROOT, *a)
esc = html.escape
TODAY = date.fromisoformat(os.environ['AYNEHA_TODAY']) if os.environ.get('AYNEHA_TODAY') else date.today()
MOIS = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août', 'septembre', 'octobre', 'novembre', 'décembre']

def rd(f): return open(P(f), encoding='utf-8').read()
def wr(f, t): open(P(f), 'w', encoding='utf-8', newline='\n').write(t)

# ---------- lecture (virgule ou point-virgule, UTF-8 avec ou sans BOM) ----------
raw = open(P('assets/data/actualites.csv'), encoding='utf-8-sig').read()
delim = ';' if raw.split('\n', 1)[0].count(';') > raw.split('\n', 1)[0].count(',') else ','
entries, warn = [], []
for n, r in enumerate(csv.DictReader(io.StringIO(raw), delimiter=delim), start=2):
    if None in r: warn.append(f'ligne {n} : colonnes en trop (un texte contenant une virgule doit être entre guillemets)')
    r = {k.strip().lower(): (v or '').strip() for k, v in r.items() if k}
    d = r.get('date', '')
    if not d or d.startswith('#'): continue
    m = re.fullmatch(r'(\d{4})-(\d{2})(?:-(\d{2}))?', d)
    if not m or not r.get('titre'):
        warn.append(f'ligne {n} ignorée (date AAAA-MM-JJ ou AAAA-MM, et titre obligatoires)'); continue
    y, mo, dd = int(m[1]), int(m[2]), int(m[3] or 1)
    try: eff = date(y, mo, dd)
    except ValueError: warn.append(f'ligne {n} ignorée (date impossible : {d})'); continue
    if r.get('type', '').lower() == 'culture' and not r.get('source'):
        warn.append(f'ligne {n} ignorée : une date de type Culture exige une source ({r["titre"]})'); continue
    precise = bool(m[3])
    label = f'{dd}{"er" if dd == 1 else ""} {MOIS[mo-1]} {y}' if precise else f'{MOIS[mo-1].capitalize()} {y}'
    entries.append(dict(eff=eff, precise=precise, label=label, type=r.get('type', ''), titre=r['titre'],
                        texte=r.get('texte', ''), source=r.get('source', ''), lien=r.get('lien', '')))

upcoming = sorted([e for e in entries if e['precise'] and e['eff'] >= TODAY], key=lambda e: e['eff'])
past = sorted([e for e in entries if e not in upcoming], key=lambda e: e['eff'], reverse=True)

def link_attrs(u):
    return f'href="{esc(u)}" target="_blank" rel="noopener"' if u.startswith('http') else f'href="{esc(u)}"'
def go(e): return '↗' if e['lien'].startswith('http') else '→'
def tag(e): return esc(e['label'] + (' · ' + e['type'] if e['type'] else ''))

def tile(e):
    body = (f'<span class="tile__tag">{tag(e)}</span><h3 class="tile__title">{esc(e["titre"])}</h3>'
            f'<p class="tile__desc">{esc(e["texte"])}</p>'
            + (f'<span class="tile__note">Source : {esc(e["source"])}</span>' if e['source'] else '')
            + (f'<span class="tile__go">Voir {go(e)}</span>' if e['lien'] else ''))
    return f'<a class="tile" {link_attrs(e["lien"])}>{body}</a>' if e['lien'] else f'<div class="tile">{body}</div>'

def tl(e):
    t = esc(e['titre'])
    if e['lien']: t = f'<a {link_attrs(e["lien"])}>{t}</a>'
    src = f' <em>Source : {esc(e["source"])}.</em>' if e['source'] else ''
    return f'<div class="tl"><div class="tl__d">{tag(e)}</div><div class="tl__t">{t}</div><div class="tl__x">{esc(e["texte"])}{src}</div></div>'

# ---------- page Actualités (menu et pied de page repris de corpus.html) ----------
tpl = rd('corpus.html')
nav = re.search(r'<nav class="nav".*?</nav>\s*<div class="nav__mobile">.*?</div>', tpl, re.S).group(0)
nav = re.sub(r'(<a href="[^"]+" class="nav__link) active"', r'\1"', nav)
nav = nav.replace('<a href="actualites.html" class="nav__link">', '<a href="actualites.html" class="nav__link active">')
foot = re.search(r'<footer class="footer".*?</footer>', tpl, re.S).group(0)

sec = ''
if upcoming:
    sec += ('<section class="pg-section" id="a-venir" aria-labelledby="t-av"><div class="container">'
            '<div class="pg-head"><span class="section-label">Agenda</span><h2 class="section-title" id="t-av">À venir</h2></div>'
            '<div class="pg-grid pg-grid--3">' + ''.join(tile(e) for e in upcoming) + '</div></div></section>\n')
if past:
    alt = '' if upcoming else ''
    sec += ('<section class="pg-section pg-section--alt" id="journal" aria-labelledby="t-jr"><div class="container">'
            '<div class="pg-head"><span class="section-label">Journal</span><h2 class="section-title" id="t-jr">Récemment</h2></div>'
            '<div class="timeline">' + ''.join(tl(e) for e in past) + '</div></div></section>\n')
if not sec:
    sec = '<section class="pg-section"><div class="container"><p class="pg-lead">Aucune actualité pour le moment.</p></div></section>\n'

title, desc = 'Actualités — ay ne hã ciina Digital', 'Dates de la culture zarma-songhay, nouveautés du site et nouvelles vidéos. Chaque date est accompagnée de sa source.'
page = f'''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <meta name="theme-color" content="#2C1A0E" />
  <link rel="canonical" href="{DOMAIN}/actualites.html" />
  <link rel="icon" type="image/svg+xml" href="assets/img/icons/glyph_zarma_bold.svg" />
  <meta property="og:type" content="website" />
  <meta property="og:site_name" content="ay ne hã ciina Digital" />
  <meta property="og:locale" content="fr_FR" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <meta property="og:url" content="{DOMAIN}/actualites.html" />
  <link rel="stylesheet" href="assets/css/fonts.css" />
  <link rel="stylesheet" href="assets/css/global.css" />
  <link rel="stylesheet" href="assets/css/components.css" />
  <link rel="stylesheet" href="assets/css/pages/sous-pages.css" />
</head>
<body>
  <a class="skip-link" href="#contenu">Aller au contenu</a>

  {nav}

  <header class="pg-header">
    <div class="pg-header__orb"></div>
    <div class="container">
      <div class="pg-header__inner">
        <div class="breadcrumb"><a href="index.html">Accueil</a><span class="breadcrumb__sep">›</span><span>Actualités</span></div>
        <div class="pg-header__label">Agenda · Journal</div>
        <h1 class="pg-header__title">Actualités</h1>
        <p class="pg-header__desc">Dates de la culture zarma-songhay, nouveautés du site et nouvelles vidéos. Chaque date culturelle est accompagnée de sa source.</p>
      </div>
    </div>
  </header>

  <main id="contenu">
{sec}    <section class="pg-section" aria-label="Suivre et proposer">
      <div class="container">
        <p class="pg-lead">Les vidéos paraissent d’abord sur <a href="https://www.tiktok.com/@ayneha" class="lnk" target="_blank" rel="noopener">TikTok</a>, <a href="https://www.youtube.com/@aynehaciina" class="lnk" target="_blank" rel="noopener">YouTube</a> et <a href="https://www.facebook.com/profile.php?id=61551012583501" class="lnk" target="_blank" rel="noopener">Facebook</a>. Une date, un événement ou une erreur à signaler ? <a href="contact.html" class="lnk">Écrivez-nous</a>.</p>
      </div>
    </section>
  </main>

  {foot}

  <script src="assets/js/main.js"></script>
  <script src="assets/js/analytics.js"></script>
</body>
</html>
'''
wr('actualites.html', page)

# ---------- bande de l'accueil : de J-14 à J+30, au plus 3 cartes, sinon rien ----------
win = [e for e in entries if TODAY - timedelta(days=14) <= e['eff'] <= TODAY + timedelta(days=30)]
win = sorted([e for e in win if e['eff'] >= TODAY], key=lambda e: e['eff']) + sorted([e for e in win if e['eff'] < TODAY], key=lambda e: e['eff'], reverse=True)
win = win[:3]
def card(e):
    inner = (f'<span class="path__who">{tag(e)}</span><h3 class="path__title">{esc(e["titre"])}</h3>'
             f'<p class="path__desc">{esc(e["texte"])}</p>' + (f'<span class="path__go">Voir {go(e)}</span>' if e['lien'] else ''))
    return f'<a class="path" {link_attrs(e["lien"])}>{inner}</a>' if e['lien'] else f'<div class="path">{inner}</div>'
band = ''
if win:
    band = ('\n  <section class="week" aria-labelledby="week-title">\n    <div class="container">\n'
            '      <div class="shelf__head"><div><span class="section-label">Agenda</span><h2 class="section-title" id="week-title">À l’agenda</h2></div>'
            '<a href="actualites.html" class="btn btn--outline">Toutes les actualités</a></div>\n'
            '      <div class="week__grid">\n        ' + '\n        '.join(card(e) for e in win) + '\n      </div>\n    </div>\n  </section>\n  ')
idx = rd('index.html')
new, k = re.subn(r'<!-- actu:start -->.*?<!-- actu:end -->', lambda _: '<!-- actu:start -->' + band + '<!-- actu:end -->', idx, flags=re.S)
if k != 1: sys.exit('index.html : repères <!-- actu:start --> / <!-- actu:end --> introuvables')
wr('index.html', new)

for w in warn: print('ATTENTION,', w)
print(f'{len(entries)} actualités · {len(upcoming)} à venir · {len(win)} sur l’accueil')
