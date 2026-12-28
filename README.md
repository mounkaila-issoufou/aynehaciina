# ay ne hã ciina Digital

Site de documentation et d'apprentissage du songhay-zarma : dictionnaire, cours de grammaire, carte des dialectes, bibliothèque de références.

## Stack
- HTML5 / CSS3 / JavaScript vanilla, sans build
- Déploiement : GitHub Pages ou Vercel (`main` = production, `dev` = travail)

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

## Commits
En anglais : `feat:`, `fix:`, `style:`, `content:`, `refactor:`.