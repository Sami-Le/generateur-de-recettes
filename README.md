# Journal alimentaire

Site web de suivi de l'alimentation inspiré de MyFitnessPal et Yazio : on note ce qu'on mange, le site calcule les calories et les macronutriments de la journée. Les recettes sont une fonction secondaire d'inspiration, avec un accent sur les repas et collations riches en protéines.

Projet réalisé dans le cadre du cours de programmation Web (Master Numérique, Enjeux et Technologies).

## Pages du projet
| Page | Contenu |
|---|---|
| `index.html` | Accueil avec liens vers les versions |
| `index0.html` | Version 1 : recettes par ingrédients, allergies, régime, vidéo |
| `index1.html` | Version 2 : favoris et recommandations personnalisées |
| `index2.html` | Version 3 : journal alimentaire (fonction principale) et idées de repas |
| `index3.html` | Version 4 : recettes protéinées en français, nutrition calculée, mode Spoonacular |
| `index4.html` | Version 5 : journal avec historique et graphique sur 7 jours, calcul des besoins caloriques |
| `index5.html` | Version 6 : recherche d'aliments dans la table Ciqual (ANSES) et Open Food Facts |
| `index6.html` | Version 7 : icônes par famille d'aliments, recherche tolérante aux fautes, graphisme retouché |
| `index7.html` | Version 8 : onglet Cuisiner, recettes guidées pas à pas à la voix |
| `index8.html` | Version 9 : même voix sur tous les appareils (fichiers audio générés avec Piper) |
| `index9.html` | Version 10 : scan du code-barres avec la caméra |
| `index10.html` | Version 11 : carte des envies pour choisir une recette |
| `index11.html` | Version 12 : un seul onglet Recettes avec filtres, images et vidéos |
| `index12.html` | Version 13 : vidéos de recettes par ingrédient, liens YouTube / TikTok / Marmiton, estimations nutritionnelles |
| `index13.html` | Version 14 : nouveau style, bandeau Ma journée, mode Zen, ajout rapide, catalogue unique, fiche recette, mode Cuisine avec extraits vidéo, liste de courses |
| `index14.html` | Version 15 : V14 avec les espacements et tailles des maquettes, tiroir d'ajout rapide en colonne sur grand écran |
| `index15.html` | Version 16 : semainier (déjeuner et dîner sur 7 jours) et vide-frigo |
| `index16.html` | Version 17 : boussole des envies, mode Cuisine vocal redessiné, page Scanner |
| `recettes_videos.json` | Recettes tirées des vidéos par Gemini (étapes avec leurs moments dans la vidéo), mis à jour chaque jour |
| `videos.json`, `estimations.json` | V13 : vidéos par ingrédient et estimations, mis à jour chaque jour par `.github/workflows/videos-ingredients.yml` |
| `audio/` | Voix des recettes en MP3, générée par `scripts/generer_audio.py` (automatiquement par GitHub Actions, `.github/workflows/voix.yml`) |
| `aliments.json` | Table Ciqual 2025 convertie (aliments génériques, valeurs pour 100 g) |
| `recettes.json` | Données de la V4 : tableau d'ingrédients et recettes |
| `grist-widget.html` | Test d'une vue personnalisée Grist (le test demandé a été fait avec le Custom Widget Builder dans Grist) |

## Documentation
- [Accueil de la documentation](accueil.md) : présentation, versions, plan du site
- [Guide utilisateur](utilisateur.md)
- [Documentation technique](technique.md) : architecture, données, calculs
- [Installation](installation.md) : lancer le site en local, publier, script des vidéos

## Problème
Suivre ce qu'on mange est fastidieux : il faut chercher les valeurs nutritionnelles de chaque aliment et faire les additions. Le site automatise la recherche des aliments, le calcul des calories et des macros, et la comparaison avec un objectif quotidien.

## Version 4 : recettes protéinées
- 30 recettes en français : 12 repas, 10 collations sucrées, 8 collations salées (dont 20 végétariennes), avec des ingrédients de la table Ciqual. Elles ont été rédigées pour le projet avec l'aide d'une IA et ne sont pas testées en cuisine ; les valeurs nutritionnelles sont calculées à partir de la table Ciqual.
- La nutrition par portion est calculée automatiquement dans le navigateur à partir des ingrédients en grammes et d'un tableau d'ingrédients (calories, protéines, glucides, lipides pour 100 g).
- Filtres : type de recette, protéines minimales par portion, recherche par nom ou ingrédient. Les résultats sont triés par protéines décroissantes.
- Bouton pour ajouter une portion au journal alimentaire de la V3, avec les vraies valeurs.
- Mode Spoonacular (démonstration) : recherche avec filtre minimal de protéines, sur une base plus large en anglais. La clé d'API est saisie par l'utilisateur et reste dans son navigateur. Le plan gratuit est limité à 50 points par jour.
- Pour ajouter une recette : éditer `recettes.json` (ingrédients par id, quantités en grammes, étapes).

## Feuille de route
| Version | Contenu |
|---|---|
| V1 | Recettes par ingrédients, allergies, régime, vidéo (livrée) |
| V2 | Favoris et recommandations personnalisées (livrée) |
| V3 | Journal alimentaire, calories et macros (livrée) |
| V4 | Recettes protéinées en français, nutrition calculée, Spoonacular (livrée) |
| V5 | Historique et graphique des calories sur 7 jours, calcul des besoins caloriques (livrée) |
| V6 | Recherche d'aliments dans la table Ciqual de l'ANSES en plus d'Open Food Facts (livrée) |
| V7 | Icônes par famille d'aliments, tolérance aux fautes de frappe, graphisme retouché (livrée) |
| V8 | Mode recette guidé à la voix : lecture des étapes, commandes « suivant », « précédent », « répète », « stop » (livrée) |
| V9 | Même voix sur tous les appareils : fichiers audio générés avec Piper (livrée) |
| V10 | Scan de code-barres avec la caméra (livrée) |
| V11 | Carte des envies (carte conceptuelle + envies) pour choisir une recette (livrée) |
| Ciqual | Valeurs nutritionnelles des ingrédients de `recettes.json` vérifiées et alignées sur la table Ciqual 2025 (livré) |
| V12 | Un seul onglet Recettes : filtres riche en protéines, faible en sucres, végétarien, rapide ; images et vidéos YouTube (workflow GitHub) ; TheMealDB en complément (livrée) |
| V13 | Vidéos de recettes en français par ingrédient (YouTube, mises à jour chaque jour), liens YouTube / TikTok / Marmiton, estimation automatique des valeurs nutritionnelles à partir de la description des vidéos (Gemini + Ciqual) |
| V14 | Nouveau style inspiré de maquettes réalisées avec Gemini (sans Tailwind) ; bandeau « Ma journée » ; mode Zen (masque les chiffres) ; tiroir d'ajout rapide par repas avec récents et favoris ; un seul catalogue (30 recettes du site + recettes tirées des vidéos par Gemini) ; fiche recette (portions, ingrédients à cocher, étapes avec moments de la vidéo) ; mode Cuisine avec extrait vidéo par étape et minuteur ; liste de courses par rayon (placards, mode magasin) ; TheMealDB retiré |
| V15 | Espacements et tailles repris des maquettes (Tailwind compilé pour les mesurer) ; tiroir d'ajout rapide en colonne à droite du journal sur grand écran ; filtres de recettes en une rangée (actif en terracotta) ; cartes de recettes avec « + Ajouter » au journal et 🛒 pour les courses ; quantités en gras dans la fiche ; × par article dans les courses |
| V16 | **Semainier** : déjeuner et dîner sur 7 jours, choix d'une recette par case, « Remplir les cases vides », nombre de personnes, dupliquer au lendemain, « Noter » au journal du jour prévu, envoi de la semaine aux courses, « 📅 Planifier » depuis une fiche ; **Vide-frigo** : une cinquantaine d'ingrédients à cocher, recettes faisables tout de suite ou à 1 ou 2 ingrédients près, manquants envoyés aux courses |
| V17 | D'après le prototype « Labo créatif » : **boussole des envies** (remplace la carte des envies : axes frais ↔ gourmand et énergie ↔ cocooning calculés à partir des valeurs des recettes, palet à glisser, 4 zones, roulette, recettes classées par affinité) ; **mode Cuisine vocal** redessiné (points d'étapes, ingrédients de l'étape, minuteur, vitesse de la voix, lecture auto, boutons pour tester les commandes sans micro, commande « ingrédients ») ; **page Scanner** ouverte depuis l'ajout rapide (caméra ou code tapé, Nutri-Score, portion naturelle ou grammes, repas). La « reconnaissance frigo » du prototype, simulée, n'est pas reprise |
| Suite | Bilan 7 jours avec tampons, carnet de recettes, atelier bol (maquettes) ; FatSecret via un serveur relais |
| Piste | Veille automatique de recettes populaires (tâche planifiée qui met à jour un fichier JSON après relecture humaine) |

## Choix techniques
| Besoin | Solution |
|---|---|
| Hébergement | GitHub Pages (site statique) |
| Front | HTML, CSS, JavaScript |
| Aliments génériques | Table Ciqual de l'ANSES (`aliments.json`) |
| Aliments emballés | API Open Food Facts |
| Recettes françaises | Fichier `recettes.json` |
| Recettes en anglais | API TheMealDB (V1 à V3), API Spoonacular (V4) |
| Données utilisateur | localStorage |
| Voix (V8) | Web Speech API du navigateur : synthèse et reconnaissance vocales |
| Vidéos par ingrédient (V13) | YouTube Data API, appelée chaque jour par un workflow GitHub (clé dans les secrets) |
| Recettes tirées des vidéos (V14) | API Gemini (analyse de la vidéo YouTube : ingrédients, étapes et leurs moments) + table Ciqual pour le calcul |
| Estimations nutritionnelles (V13) | API Gemini (lecture des ingrédients dans la description) + table Ciqual pour le calcul |
| Voix identique partout (V9) | Piper (voix choisie au lancement, par défaut fr_FR-siwis-medium, CC BY 4.0), fichiers MP3 générés par GitHub Actions ou en local |
| Données tabulaires | Grist (vue personnalisée) |

## Limites connues
- Les valeurs des ingrédients de `recettes.json` viennent de la table Ciqual 2025 (code Ciqual noté pour chacun), sauf le cottage cheese, le skyr et la protéine whey, absents de la table : ce sont des estimations.
- 30 recettes françaises : il n'existe pas d'API gratuite de recettes en français, elles sont écrites dans `recettes.json` (ingrédients rattachés à la table Ciqual).
- Spoonacular : résultats en anglais, clé personnelle nécessaire, quota gratuit limité.
- Open Food Facts est centrée sur les produits emballés, ses valeurs sont collaboratives et peuvent contenir des erreurs.
- Les recettes tendance des réseaux sociaux ne peuvent pas être récupérées directement (API de recherche TikTok réservée aux chercheurs, API Instagram destinée aux comptes professionnels).
- Les données restent dans un seul navigateur, sans compte utilisateur.
- Estimations indicatives, qui ne remplacent pas un avis diététique.
