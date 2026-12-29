#!/usr/bin/env python3
"""
Génère tout ce qui dérive du dictionnaire, à partir d'UN seul fichier de données :

    assets/data/dictionnaire.json      <- la source de vérité (on corrige / ajoute les mots ici)
    assets/data/mots-relus.txt         <- un mot par ligne : ceux qui ont été relus et sont publiés

Produit :
    assets/data/dictionnaire.js        (chargé par la page Ressources)
    assets/data/dictionnaire.csv       (export pour tableur)
    assets/data/phrases_zarma_fr.csv   (paires de phrases zarma - français, pour la page Corpus)
    mots/<mot>.html                    (une fiche par mot relu, indexable par Google)
    mots.html                          (liste A-Z des fiches)
    sitemap.xml

Usage, depuis la racine du dépôt :   python3 build/build_dictionnaire.py
Aucune dépendance : Python 3 seulement.
"""
import csv, html, json, os, re, sys, unicodedata
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOMAIN = 'https://zarma-songhay.org'
P = lambda *a: os.path.join(ROOT, *a)

# Pages statiques du sitemap : (fichier, fréquence, priorité)
PAGES = [('', 'weekly', '1.0'), ('langue.html', 'monthly', '0.9'), ('apprendre.html', 'monthly', '0.9'),
         ('ressources.html', 'weekly', '0.9'), ('mots.html', 'weekly', '0.7'), ('recherche.html', 'monthly', '0.6'),
         ('communaute.html', 'monthly', '0.5'), ('contribuer-audio.html', 'monthly', '0.5'),
         ('corpus.html', 'monthly', '0.4'), ('contact.html', 'yearly', '0.3'),
         ('mentions-legales.html', 'yearly', '0.2'), ('licence.html', 'yearly', '0.2')]

def rd(f): return open(P(f), encoding='utf-8').read()
def wr(f, t):
    os.makedirs(os.path.dirname(P(f)), exist_ok=True)
    open(P(f), 'w', encoding='utf-8', newline='\n').write(t)
esc = html.escape

# ---------- données ----------
data = json.load(open(P('assets/data/dictionnaire.json'), encoding='utf-8'))
relus_path = P('assets/data/mots-relus.txt')
relus = set()
if os.path.exists(relus_path):
    for l in open(relus_path, encoding='utf-8'):
        l = l.strip()
        if l and not l.startswith('#'): relus.add(l)

MAP = {'ɲ': 'ny', 'ŋ': 'ng', 'ɛ': 'e', 'ɔ': 'o', 'š': 's', 'ž': 'z', 'ã': 'a', 'ẽ': 'e', 'ĩ': 'i', 'õ': 'o', 'ũ': 'u'}
def slug(w):
    s = ''.join(MAP.get(c, c) for c in w.lower())
    s = unicodedata.normalize('NFD', s).encode('ascii', 'ignore').decode()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s or 'mot'

fiches = {}      # titre -> slug
used = set()
for e in data:
    if e[0] in relus:
        s = slug(e[0]); base = s; n = 2
        while s in used: s = f'{base}-{n}'; n += 1
        used.add(s); fiches[e[0]] = s
unknown = sorted(relus - {e[0] for e in data})
if unknown: print('ATTENTION, mots de mots-relus.txt introuvables dans le dictionnaire :', ', '.join(unknown))

# ---------- exports ----------
wr('assets/data/dictionnaire.js',
   '/* Généré par build/build_dictionnaire.py : ne pas modifier à la main */\n'
   'window.ZARMA_DICT=' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
   'window.ZARMA_FICHES=' + json.dumps({k: f'mots/{v}.html' for k, v in fiches.items()}, ensure_ascii=False, separators=(',', ':')) + ';\n')
with open(P('assets/data/dictionnaire.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['mot', 'classe', 'definition_fr', 'exemple_zarma', 'exemple_fr', 'definition_zarma'])
    for e in data:
        for s in e[2]: w.writerow([e[0], s[0], s[1], s[3], s[4], s[2]])

with open(P('assets/data/phrases_zarma_fr.csv'), 'w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f); w.writerow(['mot', 'sens_fr', 'phrase_zarma', 'phrase_fr'])
    for e in data:
        for s in e[2]:
            if s[3] and s[4]: w.writerow([e[0], s[1], s[3], s[4]])

# ---------- gabarit : nav et pied de page repris de corpus.html (une seule source) ----------
tpl = rd('corpus.html')
nav = re.search(r'<nav class="nav".*?</nav>\s*<div class="nav__mobile">.*?</div>', tpl, re.S).group(0)
foot = re.search(r'<footer class="footer".*?</footer>', tpl, re.S).group(0)
nav = re.sub(r'(<a href="[^"]+" class="nav__link) active"', r'\1"', nav)
def up(t):  # chemins relatifs -> ../ (les fiches sont dans /mots/)
    return re.sub(r'(href|src)="(?!https?:|#|mailto:|\.\./)([^"]+)"', r'\1="../\2"', t)
nav, foot = up(nav), up(foot)

HEAD = '''<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{title}</title>
  <meta name="description" content="{desc}" />
  <meta name="theme-color" content="#2C1A0E" />
  <link rel="canonical" href="{canon}" />
  <meta property="og:type" content="article" />
  <meta property="og:site_name" content="ay ne hã ciina Digital" />
  <meta property="og:locale" content="fr_FR" />
  <meta property="og:url" content="{canon}" />
  <meta property="og:title" content="{title}" />
  <meta property="og:description" content="{desc}" />
  <link rel="stylesheet" href="{pre}assets/css/fonts.css" />
  <link rel="icon" type="image/svg+xml" href="{pre}assets/img/icons/glyph_zarma_bold.svg" />
  <link rel="stylesheet" href="{pre}assets/css/global.css" />
  <link rel="stylesheet" href="{pre}assets/css/components.css" />
  <link rel="stylesheet" href="{pre}assets/css/pages/sous-pages.css" />
  <link rel="stylesheet" href="{pre}assets/css/pages/mot.css" />
{extra}</head>
<body>
  <a class="skip-link" href="#contenu">Aller au contenu</a>

  '''
TAIL = '''

  <script src="{pre}assets/js/main.js"></script>
  <script src="{pre}assets/js/analytics.js"></script>
</body>
</html>
'''

def senses_html(e):
    out = []
    for i, s in enumerate(e[2], 1):
        cls, fr, dz, ez, ef = s
        out.append(
            '<li class="sense"><span class="sense__n">%d</span><div>' % i
            + (f'<span class="sense__cls">{esc(cls)}</span>' if cls else '')
            + f'<div class="sense__def">{esc(fr) or "—"}</div>'
            + (f'<div class="sense__defz"><span class="sense__lbl">En zarma</span>{esc(dz)}</div>' if dz else '')
            + (f'<div class="sense__ex"><div class="sense__exz">{esc(ez)}</div>' + (f'<div class="sense__exf">{esc(ef)}</div>' if ef else '') + '</div>' if ez else '')
            + '</div></li>')
    return ''.join(out)

def fiche(e, sl):
    w, var = e[0], e[1]
    first = next((s for s in e[2] if s[1]), None)
    d1 = first[1] if first else ''
    desc = f'{w} en zarma : {d1}.' if d1 else f'{w} : mot zarma.'
    ex = next((s for s in e[2] if s[3] and s[4]), None)
    if ex: desc += f' Exemple : {ex[3]} ({ex[4]})'
    desc = desc[:300]
    title = f'{w} en zarma : définition et exemples — dictionnaire zarma-français'
    ld = {'@context': 'https://schema.org', '@type': 'DefinedTerm', 'name': w, 'description': d1 or w,
          'inLanguage': 'dje', 'url': f'{DOMAIN}/mots/{sl}.html',
          'inDefinedTermSet': {'@type': 'DefinedTermSet', 'name': 'ay ne hã ciina Digital : dictionnaire zarma-français', 'url': f'{DOMAIN}/ressources.html#dictionnaire'}}
    extra = '  <script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>\n'
    vh = f'<span class="entry__var"><b>Variante{"s" if len(var) > 1 else ""} :</b> {esc(", ".join(var))}</span>' if var else ''
    body = f'''<header class="pg-header pg-header--mot">
    <div class="pg-header__orb"></div>
    <div class="container">
      <div class="pg-header__inner">
        <div class="breadcrumb"><a href="../index.html">Accueil</a><span class="breadcrumb__sep">›</span><a href="../ressources.html#dictionnaire">Dictionnaire</a><span class="breadcrumb__sep">›</span><span>{esc(w)}</span></div>
        <div class="pg-header__label">Dictionnaire zarma – français</div>
        <h1 class="pg-header__title">{esc(w)}</h1>
        {('<p class="pg-header__desc">' + vh + '</p>') if vh else ''}
      </div>
    </div>
  </header>

  <main id="contenu">
    <section class="pg-section">
      <div class="container">
        <div class="mot-layout">
          <article class="entry mot-entry"><ol class="senses">{senses_html(e)}</ol></article>
          <aside class="mot-side">
            <form class="mot-search" action="../ressources.html#dictionnaire" method="get" role="search">
              <label for="q">Chercher un autre mot</label>
              <input id="q" type="search" name="q" placeholder="En zarma ou en français…" autocomplete="off" />
              <button type="submit" class="btn btn--primary btn--sm">Chercher</button>
            </form>
            <p class="mot-note">Cette entrée a été relue. Une erreur ? <a href="../contact.html?sujet=dictionnaire&amp;mot={esc(w, quote=True)}">Signalez-la</a>.</p>
            <p class="mot-note">Contenu sous licence <a href="../licence.html">CC BY-SA 4.0</a>.</p>
          </aside>
        </div>
      </div>
    </section>
  </main>'''
    return HEAD.format(title=esc(title), desc=esc(desc, quote=True), canon=f'{DOMAIN}/mots/{sl}.html', pre='../', extra=extra) + nav + '\n\n  ' + body + '\n\n  ' + foot + TAIL.format(pre='../')

# anciennes fiches supprimées si un mot n'est plus relu
os.makedirs(P('mots'), exist_ok=True)
wanted = {f'{s}.html' for s in fiches.values()}
for f in os.listdir(P('mots')):
    if f.endswith('.html') and f not in wanted: os.remove(P('mots', f))
by = {e[0]: e for e in data}
for t, s in fiches.items(): wr(f'mots/{s}.html', fiche(by[t], s))

# ---------- mots.html (liste A-Z) ----------
def first_letter(w):
    c = unicodedata.normalize('NFD', w[0].upper()).encode('ascii', 'ignore').decode()
    return c[:1] if c else '#'
groups = {}
for t, s in sorted(fiches.items(), key=lambda x: slug(x[0])):
    groups.setdefault(first_letter(t), []).append((t, s))
if groups:
    lst = ''.join(f'<div class="mots-grp"><h2>{l}</h2><ul>' + ''.join(f'<li><a href="mots/{s}.html">{esc(t)}</a></li>' for t, s in v) + '</ul></div>' for l, v in sorted(groups.items()))
else:
    lst = '<p class="pg-lead">Les premières fiches arrivent bientôt. En attendant, utilisez la <a href="ressources.html#dictionnaire">recherche du dictionnaire</a>.</p>'
nav0 = re.sub(r'(<a href="[^"]+" class="nav__link) active"', r'\1"', re.search(r'<nav class="nav".*?</nav>\s*<div class="nav__mobile">.*?</div>', tpl, re.S).group(0))
foot0 = re.search(r'<footer class="footer".*?</footer>', tpl, re.S).group(0)
page = HEAD.format(title='Mots du dictionnaire zarma — fiches relues — ay ne hã ciina Digital',
                   desc='Liste des mots zarma dont la fiche a été relue : définitions en français, exemples traduits, variantes.',
                   canon=f'{DOMAIN}/mots.html', pre='', extra='') + nav0 + f'''

  <header class="pg-header">
    <div class="pg-header__orb"></div>
    <div class="container"><div class="pg-header__inner">
      <div class="breadcrumb"><a href="index.html">Accueil</a><span class="breadcrumb__sep">›</span><a href="ressources.html#dictionnaire">Dictionnaire</a><span class="breadcrumb__sep">›</span><span>Fiches relues</span></div>
      <div class="pg-header__label">Dictionnaire</div>
      <h1 class="pg-header__title">Fiches relues</h1>
      <p class="pg-header__desc">{len(fiches)} mot{"s" if len(fiches) > 1 else ""} dont la fiche a été relue. Le reste du lexique est consultable par la recherche.</p>
    </div></div>
  </header>
  <main id="contenu"><section class="pg-section"><div class="container"><div class="mots-liste">{lst}</div></div></section></main>

  ''' + foot0 + TAIL.format(pre='')
wr('mots.html', page)

# ---------- 404.html (GitHub Pages l'affiche pour toute adresse inconnue) ----------
page404 = HEAD.format(title='Page introuvable — ay ne hã ciina Digital', desc='Cette page n’existe pas ou a été déplacée.',
                      canon=f'{DOMAIN}/404.html', pre='', extra='  <meta name="robots" content="noindex" />\n').replace('<meta charset="UTF-8" />', '<meta charset="UTF-8" />\n  <base href="/" />', 1) + nav0 + '''

  <main id="contenu"><section class="pg-section"><div class="container"><div class="pg-head">
    <span class="section-label">Erreur 404</span>
    <h1 class="section-title">Page introuvable</h1>
    <p class="pg-lead">Cette adresse n’existe pas ou a été déplacée. Essayez la recherche du dictionnaire ou revenez à l’accueil.</p>
    <div class="btnrow"><a class="btn btn--primary" href="index.html">Accueil</a><a class="btn btn--outline" href="ressources.html#dictionnaire">Dictionnaire</a></div>
  </div></div></section></main>

  ''' + foot0 + TAIL.format(pre='')
wr('404.html', page404)

# ---------- sitemap ----------
today = date.today().isoformat()
u = ''.join(f'  <url>\n    <loc>{DOMAIN}/{p}</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>{c}</changefreq>\n    <priority>{pr}</priority>\n  </url>\n' for p, c, pr in PAGES)
u += ''.join(f'  <url>\n    <loc>{DOMAIN}/mots/{s}.html</loc>\n    <lastmod>{today}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>\n' for s in sorted(fiches.values()))
wr('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + u + '</urlset>\n')

print(f'{len(data)} mots · {len(fiches)} fiches publiées · exports et sitemap à jour')
