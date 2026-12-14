# Journal alimentaire — accueil de la documentation

Site web de suivi de l'alimentation, inspiré de MyFitnessPal et Yazio : on note ce qu'on mange, le site calcule les calories et les macronutriments (protéines, glucides, lipides), les compare à un objectif quotidien et affiche l'historique de la semaine. Des recettes françaises riches en protéines servent d'inspiration.

Projet du cours *Introduction à la programmation* (Master Numérique, Enjeux et Technologies, Université Paris 8).

- Site en ligne : <https://sami-le.github.io/generateur-de-recettes/>
- Code source : <https://github.com/Sami-Le/generateur-de-recettes>

## Sommaire de la documentation

| Document | Pour qui | Contenu |
|---|---|---|
| [accueil.md](accueil.md) | Tout le monde | Présentation, versions, plan du site |
| [utilisateur.md](utilisateur.md) | Utilisateurs du site | Comment tenir son journal, lire l'historique, calculer ses besoins, trouver des recettes |
| [technique.md](technique.md) | Développeurs | Architecture, données, services externes, calculs |
| [installation.md](installation.md) | Développeurs | Lancer le site en local, le publier, utiliser le script des vidéos |

## Le problème traité

Suivre ce qu'on mange est fastidieux : il faut chercher les valeurs nutritionnelles de chaque aliment, faire les additions et savoir combien on devrait manger. Le site automatise la recherche des aliments (table Ciqual de l'ANSES pour les aliments génériques, Open Food Facts pour les produits de marque), le calcul des calories et des macros, le suivi sur 7 jours et l'estimation des besoins caloriques.

## Plan du site

```mermaid
flowchart TD
    A["Accueil<br/>index.html"] --> V17["V17 actuelle<br/>index16.html"]
    A --> V16["V16 Semainier et vide-frigo<br/>index15.html"]
    A --> V15["V15 Mesures des maquettes<br/>index14.html"]
    A --> V14["V14 Style des maquettes<br/>index13.html"]
    A --> V13["V13 Vidéos par ingrédient<br/>index12.html"]
    A --> V12["V12 Onglet Recettes unique<br/>index11.html"]
    A --> V11["V11 Carte des envies<br/>index10.html"]
    A --> V10["V10 Scan code-barres<br/>index9.html"]
    A --> V9["V9 Voix Piper<br/>index8.html"]
    A --> V8["V8 Cuisiner à la voix<br/>index7.html"]
    A --> V7["V7 Icônes et fautes<br/>index6.html"]
    A --> V6["V6 Ciqual<br/>index5.html"]
    A --> V5["V5 Historique et besoins<br/>index4.html"]
    A --> V4["V4 Recettes protéinées<br/>index3.html"]
    A --> V3["V3 Journal<br/>index2.html"]
    A --> V2["V2 Favoris<br/>index1.html"]
    A --> V1["V1 Recettes par ingrédients<br/>index0.html"]
    A --> G["Test Grist<br/>grist-widget.html"]

    V17 --> B["Bandeau Ma journée<br/>et mode Zen"]
    V17 --> J["Onglet Journal<br/>tiroir d'ajout rapide,<br/>page Scanner"]
    V17 --> C["Onglet Recettes<br/>catalogue unique, fiche,<br/>mode Cuisine vocal, boussole des envies"]
    V17 --> S["Onglet Semaine<br/>semainier"]
    V17 --> F["Onglet Frigo<br/>vide-frigo"]
    V17 --> L["Onglet Courses<br/>liste par rayon"]
    V17 --> H["Onglet Historique"]
    V17 --> P["Onglet Profil"]
```

## Évolution du projet

Chaque version reste accessible dans son propre fichier : le cours évalue la capacité à faire évoluer le projet.

```mermaid
timeline
    title Versions du projet
    V1 index0.html : Recettes par ingrédients (TheMealDB) : Filtres allergies et régime : Vidéo de la recette
    V2 index1.html : Favoris « J'aime » : Recommandations selon les goûts
    V3 index2.html : Journal alimentaire (4 repas) : Calories, macros, eau, objectif : Recherche Open Food Facts
    V4 index3.html : 12 recettes protéinées en français : Nutrition calculée : Mode Spoonacular
    V5 index4.html : Historique et graphique sur 7 jours : Calcul des besoins caloriques
    V6 index5.html : Recherche dans la table Ciqual (ANSES) : Aliments génériques et produits de marque
    V7 index6.html : Icônes par famille d'aliments : Tolérance aux fautes de frappe : Graphisme retouché
    V8 index7.html : Recettes guidées pas à pas : Lecture à voix haute : Commandes vocales
    V9 index8.html : Même voix sur tous les appareils : Fichiers audio générés avec Piper
    V10 index9.html : Scan du code-barres avec la caméra
    V11 index10.html : Carte des envies : Choisir une recette selon son envie ou ses calories restantes
    V12 index11.html : Un seul onglet Recettes : Filtres protéines, sucres, végétarien, rapide : Images et vidéos
    V13 index12.html : Vidéos de recettes par ingrédient : Liens YouTube, TikTok, Marmiton : Estimations nutritionnelles automatiques
    V14 index13.html : Nouveau style : Mode Zen et ajout rapide : Recettes tirées des vidéos et mode Cuisine en extraits : Liste de courses
    V15 index14.html : Espacements et tailles des maquettes : Tiroir d'ajout rapide en colonne
    V16 index15.html : Semainier : Vide-frigo
    V17 index16.html : Boussole des envies : Mode Cuisine vocal redessiné : Page Scanner
```

| Version | Fichier | Nouveautés |
|---|---|---|
| V1 | `index0.html` | Recettes par ingrédients (français ou anglais), filtres allergies et régime, vidéo |
| V2 | `index1.html` | Bouton « J'aime » et recommandations personnalisées stockées dans le navigateur |
| V3 | `index2.html` | Journal alimentaire : 4 repas, recherche d'aliments, code-barres saisi, calories, macros, eau, objectif |
| V4 | `index3.html` | Recettes protéinées en français (`recettes.json`), filtres, vidéos YouTube, mode Spoonacular |
| V5 | `index4.html` | Onglet Historique (7 jours, graphique, tableau) et calcul des besoins caloriques dans le Profil |
| V6 | `index5.html` | Recherche d'aliments dans la table Ciqual de l'ANSES (aliments génériques) en plus d'Open Food Facts (produits de marque) |
| V7 | `index6.html` | Icônes par famille d'aliments, recherche tolérante aux fautes de frappe, boutons de quantité rapide, flèches de jour, graphisme retouché |
| V8 | `index7.html` | Onglet Cuisiner : les recettes de `recettes.json` guidées pas à pas, lues à voix haute, avec commandes vocales (« suivant », « précédent », « répète », « stop ») |
| V9 | `index8.html` | Même voix sur tous les appareils : les textes des recettes sont lus depuis des fichiers MP3 générés avec Piper (`scripts/generer_audio.py`), avec repli sur la voix du navigateur |
| V10 | `index9.html` | Bouton **Scanner** : le code-barres d'un produit est lu avec la caméra du téléphone ou de l'ordinateur, puis cherché dans Open Food Facts |
| V11 | `index10.html` | **Carte des envies** (onglet Cuisiner) : les recettes placées sur une carte sucré ↔ salé et léger ↔ copieux ; on touche la carte ou on choisit une envie (« Envie de douceur », « Grosse faim », « Selon ce qu'il me reste aujourd'hui »…) pour obtenir des propositions |
| V12 | `index11.html` | **Un seul onglet Recettes** : les recettes françaises (ex-page « Recettes protéinées ») avec filtres à cocher (riche en protéines, faible en sucres, végétarien, rapide), recherche, images et vidéos YouTube, ajout d'une portion au journal ; les idées en anglais (TheMealDB) passent dans une section « Plus d'idées » |
| V13 | `index12.html` | **Vidéos de recettes** : une cinquantaine d'ingrédients courants, 10 vidéos YouTube en français par ingrédient, mises à jour chaque jour ; boutons « Voir plus » vers YouTube, TikTok et Marmiton ; pour certaines vidéos, **estimation automatique** des calories, protéines et sucres à partir des ingrédients lus dans la description |
| V14 | `index13.html` | **Nouveau style** (inspiré de maquettes réalisées avec Gemini) ; **bandeau « Ma journée »** sur tous les onglets ; **mode Zen** qui masque les chiffres ; **tiroir d'ajout rapide** par repas (récents, favoris, code-barres) ; **un seul catalogue** de recettes (site + recettes tirées des vidéos) avec **fiche recette** ; **mode Cuisine** avec l'extrait vidéo de chaque étape et un **minuteur** ; **liste de courses** par rayon ; TheMealDB retiré |
| V15 | `index14.html` | Mise en page **fidèle aux maquettes** : mêmes espacements et tailles (mesurés en compilant leur Tailwind) ; sur grand écran, le **tiroir d'ajout rapide** est une colonne à droite du journal ; filtres de recettes en une rangée ; « + Ajouter » une portion au journal depuis une carte |
| V16 | `index15.html` | **Semainier** (onglet Semaine) : déjeuner et dîner des 7 jours, une recette par case, « ✨ Remplir les cases vides », nombre de personnes, dupliquer au lendemain, « ✓ Noter » au journal, « 🛒 Envoyer la semaine aux courses », « 📅 Planifier » depuis une fiche ; **Vide-frigo** (onglet Frigo) : je coche ce que j'ai, le site trie les recettes « faisables tout de suite » et « à 1 ou 2 ingrédients près », et envoie les manquants aux courses |
| V17 | `index16.html` | D'après le prototype « Labo créatif » : **boussole des envies** (palet à glisser sur les axes de la carte des envies, sucré ↔ salé et léger ↔ copieux, roulette, recettes classées par affinité) ; **mode Cuisine vocal** redessiné (ingrédients de l'étape, vitesse de la voix, boutons pour tester les commandes sans micro) ; **page Scanner** depuis l'ajout rapide (Nutri-Score, portion naturelle ou grammes) |

## Technologies

Site statique hébergé sur GitHub Pages : HTML, CSS et JavaScript, sans serveur ni base de données. Les données de l'utilisateur restent dans son navigateur (localStorage). Détails dans [technique.md](technique.md).

## Avertissement

Les valeurs nutritionnelles et les besoins calculés sont des **estimations indicatives**. Le site ne remplace pas l'avis d'un médecin ou d'un diététicien.
