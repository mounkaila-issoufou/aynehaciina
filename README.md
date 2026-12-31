# ay ne hã ciina Digital

Site de documentation et d'apprentissage du songhay-zarma : dictionnaire, cours de grammaire, carte des dialectes, bibliothèque de références.

## Stack
- HTML5 / CSS3 / JavaScript vanilla, sans build
- Hébergement : GitHub Pages (`main` = production, `dev` = travail)
- Polices hébergées dans `assets/fonts/` (aucune requête vers Google)

## Pages
| Fichier | Contenu |
|---|---|
| `index.html` | Accueil, recherche dans le dictionnaire, mot du jour |
| `langue.html` | Histoire, géographie, carte des dialectes, sons et tons |
| `apprendre.html` | Cours de grammaire en huit leçons |
| `ressources.html` | Dictionnaire (2 334 mots) et bibliothèque de références |
| `recherche.html` | Références : sources, apports, désaccords, citation |
| `communaute.html` | Chaînes, façons de participer, nouveautés |
| `contribuer-audio.html` | Enregistrement local de phrases (aucun envoi automatique) |
| `corpus.html` | Données : état, format, limites, téléchargements |
| `contact.html` | Formulaire qui prépare un email |
| `licence.html`, `mentions-legales.html` | Mentions obligatoires |
| `mots.html`, `mots/*.html`, `404.html` | Générés (ne pas modifier à la main) |

## Organisation
- `assets/css/global.css`, `components.css` : variables, composants partagés (menu, pied de page, boutons)
- `assets/css/pages/<page>.css`, `assets/js/pages/<page>.js` : un fichier par page, jamais de CSS/JS en ligne
- `assets/css/pages/sous-pages.css` : styles communs des pages secondaires
- `assets/data/` : dictionnaire (`.js`, `.json`, `.csv`, `.db`) et phrases alignées
- `assets/docs/` : PDF de la bibliothèque

## Règles de contenu
- Uniquement du contenu sourcé ; les désaccords entre sources sont signalés
- Aucun chiffre sans origine (les compteurs des réseaux viennent des comptes eux-mêmes)
- Pas d'emoji ; menu et pied de page identiques sur toutes les pages
- Pas de style ni de script en ligne (`style="…"`, `onclick="…"`) : tout va dans `assets/css` et `assets/js`
- Le domaine `https://aynehaciina.org` apparaît dans `build/build_dictionnaire.py`, `robots.txt`, `recherche.html`, `licence.html` et les balises `canonical` des pages ; à changer partout (`grep -rn aynehaciina.org .`) si le domaine diffère

## Commits
En anglais : `feat:`, `fix:`, `style:`, `content:`, `refactor:`, `chore:`, `docs:`.

## Maintenance du dictionnaire

Une seule source de données : **`assets/data/zarma.db`**, que vous modifiez avec `python build/zarma_gui.py`. Tout le reste en est dérivé : `dictionnaire.json`, `dictionnaire.js`, `dictionnaire.csv`, `phrases_zarma_fr.csv`, les fiches `mots/*.html`, `mots.html`, `404.html` et `sitemap.xml`. Ne modifiez jamais ces fichiers à la main.

| Je veux… | Je fais… |
|---|---|
| Corriger ou ajouter un mot | Dans `zarma_gui.py` (rechercher, modifier un sens, + Nouveau mot) |
| Voir ce qui manque | `zarma_gui.py` → bouton **Statistiques** (classe, exemples, traductions, « ? »), puis « Voir les mots » filtre la liste |
| Publier une fiche | Ajouter le mot dans `assets/data/mots-relus.txt` (une ligne), après relecture par un locuteur |
| Retirer une fiche | Supprimer la ligne dans `mots-relus.txt` |
| Choisir quoi relire | `python3 build/candidats.py` écrit `build/a_relire.csv` |
| Repérer les erreurs de données | `python3 build/controle_donnees.py` écrit `build/anomalies.csv` (lecture seule) |
| Mettre le site à jour | `python3 build/import_zarma_db.py` puis `python3 build/build_dictionnaire.py`, puis `git add`, `commit`, `push` |

Format d'une entrée du JSON : `[mot, [variantes], [[classe, définition_fr, définition_zarma, exemple_zarma, exemple_fr], …]]`. Les champs inconnus restent des chaînes vides `""`.

### Chaîne complète, de bout en bout

```
zarma_gui.py ──► zarma.db ──► import_zarma_db.py ──► dictionnaire.json ──► build_dictionnaire.py ──► js, csv, fiches, sitemap
 (vous éditez)  (VOTRE SOURCE)    (convertit)           (généré)              (génère le site)
```

- `build/zarma_gui.py` : l'outil de travail (tkinter, rien à installer). Pensez à copier `zarma.db` avant un gros import ou un nettoyage.
- `build/import_zarma_db.py` : transforme `zarma.db` en `dictionnaire.json` (l'ancienne version est gardée en `.bak`, ignoré par Git).
- `build/build_dictionnaire.py` : fabrique tout le reste à partir du JSON.
- `dictionnaire.json` contient une entrée par ligne : lisible dans n'importe quel éditeur, et chaque commit montre précisément ce qui a changé.
