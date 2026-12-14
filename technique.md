# Documentation technique

Retour à l'[accueil de la documentation](accueil.md). Pour lancer le projet : [installation.md](installation.md).

## Architecture générale

Le site est **statique** : des fichiers HTML (avec leur CSS et leur JavaScript intégrés) servis par GitHub Pages. Il n'y a ni serveur applicatif ni base de données : le navigateur appelle directement des API publiques et enregistre les données de l'utilisateur dans son `localStorage`.

```mermaid
flowchart LR
    subgraph GH["GitHub Pages (fichiers statiques)"]
        H["index0.html à index16.html"]
        R["recettes.json"]
        A["aliments.json<br/>table Ciqual"]
        V["audio/<br/>voix des recettes (MP3)"]
    end
    subgraph NAV["Navigateur de l'utilisateur"]
        JS["JavaScript de la page"]
        LS[("localStorage")]
    end
    subgraph API["Services externes"]
        OFF["Open Food Facts<br/>aliments et codes-barres"]
        MDB["TheMealDB<br/>recettes en anglais"]
        SP["Spoonacular<br/>mode démo, V4"]
        YT["YouTube<br/>lecteur intégré"]
    end
    H -->|"téléchargement"| JS
    R -->|"fetch (V4, V8)"| JS
    A -->|"fetch (V6)"| JS
    V -->|"fetch, Audio (V9)"| JS
    JS <--> LS
    JS -->|"fetch"| OFF
    JS -->|"fetch"| MDB
    JS -->|"fetch, clé de l'utilisateur"| SP
    JS -->|"iframe"| YT
```

Hors du site, deux scripts Python locaux préparent des données, sans jamais être exécutés par le site :

- `scripts/trouver_videos.py` interroge l'API YouTube Data pour ajouter une vidéo et une miniature à chaque recette de `recettes.json` ;
- `scripts/ciqual_vers_json.py` convertit la table Ciqual de l'ANSES (fichier Excel) en `aliments.json` ;
- `scripts/generer_audio.py` lit les textes des recettes avec la voix Piper et les enregistre en MP3 dans `audio/`.

## Fichiers du dépôt

| Fichier | Rôle |
|---|---|
| `index.html` | Accueil, liens vers toutes les versions |
| `index0.html` | V1 : recettes par ingrédients (TheMealDB), allergies, régime |
| `index1.html` | V2 : V1 + favoris et recommandations (`profilRecettes`) |
| `index2.html` | V3 : journal alimentaire |
| `index3.html` | V4 : recettes protéinées en français + mode Spoonacular |
| `index4.html` | V5 : journal + historique 7 jours + calcul des besoins |
| `index5.html` | V6 : V5 + recherche dans la table Ciqual |
| `index6.html` | V7 : V6 + icônes, tolérance aux fautes, graphisme retouché |
| `index7.html` | V8 : V7 + onglet Cuisiner guidé à la voix |
| `index8.html` | V9 : V8 + même voix partout (fichiers audio Piper) |
| `index9.html` | V10 : V9 + scan du code-barres par la caméra |
| `index10.html` | V11 : V10 + carte des envies (onglet Cuisiner) |
| `index11.html` | V12 : un seul onglet Recettes (filtres, images, vidéos), sans lien vers `index3.html` ; TheMealDB en section « Plus d'idées » |
| `index12.html` | V13 : V12 + vidéos de recettes par ingrédient (`videos.json`, `estimations.json`), liens YouTube / TikTok / Marmiton |
| `index13.html` | V14 : nouveau style (feuille de style maison, sans Tailwind), bandeau Ma journée, mode Zen, tiroir d'ajout rapide, catalogue unique (recettes.json + recettes_videos.json), fiche recette, mode Cuisine avec extraits et minuteur, liste de courses |
| `index14.html` | V15 : V14 + bloc CSS « V15 » reprenant les mesures des maquettes (Tailwind compilé localement pour les afficher), tiroir intégré à la grille du journal au-delà de 1024 px (`majTiroirOuvert()`), filtre « Toutes » et sélecteur `#typeRecette`, bouton `data-ajout-journal` sur les cartes |
| `index15.html` | V16 : V15 + onglets Semaine (`renderSemaine()`, clé `semainier`) et Frigo (`renderFrigo()`, liste `FRIGO`, clé `frigo`), fenêtres « Choisir une recette » et « Planifier » |
| `index16.html` | V17 : V16 + boussole des envies (`placerBoussole()`, `rendreBoussole()`, remplace la carte des envies), mode Cuisine vocal redessiné (`ingredientsEtape()`, vitesse, commandes simulées), page Scanner (`ouvrirScanner()`, `chercherCode()`, `rendreProduit()`) |
| `videos.json` | V13 : ingrédient → 10 vidéos YouTube (identifiant, titre, chaîne, miniature, date), régénéré chaque jour |
| `estimations.json` | V13 : identifiant de vidéo → estimation nutritionnelle (statut, ingrédients lus, valeurs par portion ou pour 100 g) ; sert aussi de cache |
| `recettes_videos.json` | Préparation V14 : recettes tirées des vidéos par Gemini (ingrédients, étapes avec début et fin en secondes, temps, portions, type, valeurs par portion Ciqual, statut `ok` / `incomplet` / `pas_une_recette` / `erreur_video`) ; sert aussi de cache |
| `scripts/analyser_recettes_videos.py` | Préparation V14 : Gemini regarde des vidéos YouTube en entier (images et son) et produit `recettes_videos.json` ; 20 vidéos de 45 s à 8 min par jour au maximum |
| `scripts/test_analyse_videos.py`, `.github/workflows/test-analyse-video.yml` | Test manuel de l'analyse vidéo (résultat téléchargeable, le dépôt n'est pas modifié) |
| `scripts/videos_ingredients.py` | V13 : recherche des vidéos par ingrédient et estimation avec Gemini + Ciqual |
| `.github/workflows/videos-ingredients.yml` | V13 : lance `videos_ingredients.py` chaque jour (et à la demande) avec les secrets `YOUTUBE_API_KEY` et `GEMINI_API_KEY` |
| `recettes.json` | Ingrédients (valeurs pour 100 g) et recettes de la V4 |
| `aliments.json` | Table Ciqual 2025 convertie : environ 3 300 aliments génériques (valeurs pour 100 g) |
| `grist-widget.html` | Vue personnalisée Grist chargée par URL (test du cours) |
| `scripts/trouver_videos.py` | Script local de remplissage des vidéos YouTube |
| `scripts/ciqual_vers_json.py` | Script local de conversion de la table Ciqual |
| `scripts/generer_audio.py` | Script qui génère la voix des recettes avec Piper |
| `scripts/verifier_recettes_ciqual.py` | Script local qui compare les ingrédients de `recettes.json` à la table Ciqual et les met à jour |
| `.github/workflows/videos.yml` | Workflow GitHub qui lance `trouver_videos.py` avec la clé YouTube rangée dans les secrets du dépôt |
| `.github/workflows/voix.yml` | Workflow GitHub Actions qui lance ce script sur les serveurs de GitHub |
| `audio/` | Fichiers MP3 des recettes et `voix.json` (lien texte → fichier, crédit de la voix) |
| `accueil.md`, `utilisateur.md`, `technique.md`, `installation.md` | Documentation |

Règle du projet : une nouvelle version = un nouveau fichier `indexN.html` ; les versions précédentes ne sont jamais modifiées.

## Organisation de `index4.html` (V5) à `index6.html` (V7)

La V6 reprend la V5 à l'identique, sauf la recherche d'aliments. La V7 reprend la V6 et ajoute les icônes, la correction des fautes et un nouveau style (voir plus bas). La page fonctionne avec quatre onglets (des `<section>` affichées ou masquées par `showTab()`).

```mermaid
flowchart TD
    N["Barre d'onglets<br/>showTab()"] --> J["Journal<br/>render()"]
    N --> H["Historique<br/>renderHistory()"]
    N --> I["Idées de repas<br/>TheMealDB"]
    N --> P["Profil<br/>computeNeeds()"]
    J -->|"lit et écrit"| D[("journalData")]
    H -->|"lit"| D
    H -->|"bouton Ouvrir"| J
    P -->|"écrit"| PU[("profilUtilisateur")]
    P -->|"setGoal()"| G[("journalGoal")]
    J -->|"lit"| G
    H -->|"lit"| G
    I -->|"ajoute une portion"| D
```

| Fonction | Rôle |
|---|---|
| `render()` | Affiche le jour choisi : résumé, macros, eau, liste des repas |
| `calc(produit, grammes)` | Calcule kcal et macros à partir des valeurs pour 100 g d'Open Food Facts |
| `search()` / `byCode()` | Recherche d'un aliment par nom ou par code-barres |
| `chargerCiqual()` / `chercherCiqual(q)` | V6 : charge `aliments.json` au premier besoin et y cherche les aliments |
| `familleDe(aliment)` / `icone(famille)` | V7 : trouve la famille d'un aliment et renvoie son icône SVG |
| `corriger(q)` / `distance(a, b)` | V7 : corrige les fautes de frappe à partir des mots de la table Ciqual |
| `majJour()` / `decaler(n)` | V7 : flèches jour précédent / suivant |
| `chargerRecettes()` / `parPortion(r)` | V8 : charge `recettes.json` et calcule la nutrition d'une portion |
| `ouvrirGuide(i)` / `aller(n)` / `fermerGuide()` | V8 : mode cuisine, une étape à la fois |
| `dire(texte)` | V8 : lecture à voix haute (synthèse vocale du navigateur) ; V9 : joue d'abord le fichier MP3 du texte s'il existe |
| `clipPour(texte)` / `taire()` / `parle()` | V9 : fichier audio d'un texte, arrêt de la voix, voix en cours |
| `demarrerScan()` / `arreterScan()` / `codeValide(c)` | V10 : caméra, lecture du code-barres, vérification du chiffre de contrôle |
| `placerRecettes()` / `dessinerCarte()` / `proposer(x, y)` / `envie(cle)` | V11 : position des recettes sur la carte, dessin, recettes les plus proches, envies prédéfinies |
| `correspond(r)` / `rendreRecettes()` / `carteRecette(r)` / `ajouterPortion(i)` | V12 : filtres et recherche, liste des recettes, carte d'une recette (image, badges, vidéo), ajout d'une portion au journal |
| `demarrerEcoute()` / `commande(texte)` | V8 : reconnaissance vocale et commandes |
| `renderHistory()` | Calcule et affiche le résumé, le graphique et le tableau des 7 jours |
| `dayTotals(clé)` | Totaux d'un jour, **sans créer d'entrée vide** dans le journal |
| `isoDate(date)` | Date locale au format `AAAA-MM-JJ`, le format des clés du journal |
| `computeNeeds(enregistrer)` | Calcule métabolisme, dépense, objectif conseillé et macros |
| `setGoal(valeur)` | Enregistre l'objectif dans `journalGoal` et met le journal à jour |
| `esc(texte)` | Échappe le HTML avant tout affichage d'une donnée externe |

## Valeurs nutritionnelles des recettes

`recettes.json` contient 30 recettes (12 depuis la V4, 18 ajoutées le 01/12 : 8 repas, 4 collations salées, 6 collations sucrées), écrites à la main faute d'API gratuite de recettes en français. Chaque ingrédient a ses valeurs pour 100 g (`kcal`, `p`, `c`, `f`) et, quand il existe dans la table Ciqual, son code (`ciqual`). Depuis le 30/11, ces valeurs sont celles de la table Ciqual 2025 ; seuls le cottage cheese, le skyr et la protéine whey, absents de la table, gardent une estimation (champ `source`). Les plus gros écarts corrigés : thon au naturel (110 → 143 kcal), avocat (160 → 203 kcal), chocolat noir 70 % (glucides 35 → 26,9 g). Effet par portion : de −21 à +32 kcal selon la recette.

`scripts/verifier_recettes_ciqual.py` affiche les écarts entre `recettes.json` et `aliments.json`, et les corrige avec `--ecrire` (à relancer après une nouvelle version de la table). Les noms des ingrédients ne changent pas, donc les textes lus par la voix non plus. Pour ajouter une recette : ajouter ses ingrédients avec leur code Ciqual, lancer `verifier_recettes_ciqual.py --ecrire`, puis pousser `recettes.json` ; les workflows génèrent la voix (automatiquement) et la vidéo (Run workflow « Trouver les vidéos des recettes »). Dans les textes lus, « de » devient « d' » devant une voyelle ou un h muet, mais pas devant « yaourt » ni « haricot » (h aspiré).

## Modèle de données (localStorage)

Les pages `index2.html`, `index3.html` et `index4.html` partagent les mêmes clés : un aliment ajouté depuis les recettes apparaît dans le journal et dans l'historique.

```mermaid
erDiagram
    JOURNAL_DATA ||--o{ JOUR : "une clé par date"
    JOUR ||--|{ REPAS : "breakfast lunch dinner snack"
    REPAS ||--o{ ENTREE : contient
    JOURNAL_GOAL {
        int objectif "800 à 6000 kcal"
    }
    PROFIL_UTILISATEUR {
        string sexe "h ou f"
        float age
        float poids "kg"
        float taille "cm"
        float activite "1.2 à 1.9"
        string but "perdre maintenir prendre"
    }
    JOUR {
        string date "AAAA-MM-JJ"
        int water "ml"
    }
    ENTREE {
        string name
        float grams "0 pour une portion"
        float kcal
        float p "protéines g"
        float c "glucides g"
        float f "lipides g"
        string fam "famille, V7"
        string src "Ciqual ou marque, V7"
    }
```

Exemple de `journalData` :

```json
{
  "2026-11-03": {
    "meals": {
      "breakfast": [{"name": "Skyr nature", "grams": 150, "kcal": 90, "p": 15, "c": 6, "f": 0.3}],
      "lunch": [], "dinner": [], "snack": []
    },
    "water": 750
  }
}
```

| Clé | Écrite par | Contenu |
|---|---|---|
| `journalData` | V3, V4, V5 | Journal par date (voir ci-dessus) |
| `journalGoal` | V3, V5 | Objectif calorique (entier) |
| `profilUtilisateur` | V5 | Profil utilisé pour le calcul des besoins |
| `spoonKey` | V4 | Clé Spoonacular saisie par l'utilisateur |
| `profilRecettes` | V2 | Goûts (catégories et cuisines aimées) |
| `modeZen` | V14 | `true` si le mode Zen est activé |
| `favorisAliments` | V14 | Aliments favoris du tiroir d'ajout rapide : `{cle, nom, sous, fam, src, per100: {kcal,p,c,f}}` ou `portion` pour une recette |
| `listeCourses` | V14 | `{recettes: {id: {nom, portions}}, libres: [{id, nom, qte, rayon}], coches: {cle: true}, placards: [id], retires: {cle: true}}` ; les articles sont recalculés à partir des recettes à chaque affichage ; V16 : `semaine: {id: portions}` et `semaineTitre` (recettes envoyées par le semainier, remplacées à chaque envoi) |
| `semainier` | V16 | `{"AAAA-MM-JJ": {lunch: {id, portions, note?}, dinner: {...}}}` ; `note: true` quand le repas a été noté au journal |
| `frigo` | V16 | Clés des ingrédients cochés dans le vide-frigo, ex. `["oeufs", "pates", "tomate"]` |
| `vitesseVoix` | V17 | Vitesse de la voix du mode Cuisine : `0.9`, `1` ou `1.15` |

Depuis la V14, une entrée du journal ajoutée en portions (recette, ou aliment « récent » noté en portion) a `grams: 0` et `portions: n`.

## Calculs

### Calories d'un aliment (Open Food Facts)

Valeurs pour 100 g multipliées par `grammes / 100`. Si `energy-kcal_100g` est absent, on convertit les kilojoules : `energy_100g / 4,184`.

### Recherche d'aliments (V6)

```mermaid
flowchart TD
    Q["Texte tapé"] --> N["Minuscules sans accents"]
    N --> C{"aliments.json<br/>déjà chargé ?"}
    C -->|"non"| L["fetch aliments.json<br/>une seule fois"]
    C -->|"oui"| F
    L --> F["Filtre : tous les mots dans le nom<br/>tri : commence par le 1er mot, puis nom court"]
    F --> R1["8 aliments Ciqual<br/>affichés tout de suite"]
    Q --> O["Open Food Facts<br/>cgi/search.pl"]
    O --> R2["8 produits de marque<br/>affichés ensuite"]
    O -.->|"erreur réseau"| E["Message, les résultats Ciqual restent"]
```

- Chaque aliment Ciqual est transformé en objet au même format qu'un produit Open Food Facts (`product_name`, `nutriments`) : `calc()`, `pick()` et l'ajout au journal fonctionnent sans modification.
- Un compteur (`rechercheNo`) empêche une réponse lente d'Open Food Facts d'écraser une recherche plus récente.
- Format compact de `aliments.json` (un tableau par aliment, environ 315 Ko) :

```json
{"colonnes": ["code", "nom", "groupe", "kcal", "p", "c", "f"],
 "aliments": [["20009", "Carotte, crue", "légumes", 30, 0.8, 5.2, 0.2]]}
```

- Conversion des valeurs Ciqual par le script : « traces » → 0, « < x » → x / 2, « - » → inconnu ; protéines « N × facteur de Jones », sinon « N × 6,25 » ; les aliments sans énergie sont ignorés.

### Icônes par famille (V7)

Douze familles (`legumes`, `fruits`, `viandes`, `poissons`, `oeufs`, `laitages`, `cereales`, `sucre`, `boissons`, `plats`, `matieres`, `autre`), chacune avec un tracé SVG et deux couleurs (`FAMILLES`). La famille est trouvée par mots-clés (`REGLES`, testées dans l'ordre) :

```mermaid
flowchart TD
    A["Aliment"] --> S{"Source ?"}
    S -->|"Ciqual"| G["Sous-groupe Ciqual<br/>ex. « viandes cuites »"]
    S -->|"Open Food Facts"| C["Catégories, de la plus précise<br/>à la plus générale<br/>ex. en:carrots, en:vegetables"]
    S -->|"Entrée ancienne du journal"| N["Nom de l'aliment"]
    G --> R["Mots-clés REGLES<br/>testés dans l'ordre"]
    C --> R
    N --> R
    R -->|"trouvé"| F["Famille → icône"]
    R -->|"rien"| O["Famille « autre »"]
```

La famille (`fam`) et la source (`src`) sont enregistrées avec chaque nouvel aliment du journal ; les anciennes entrées sont devinées par leur nom.

### Fautes de frappe (V7)

- Seulement si Ciqual ne trouve rien : chaque mot inconnu (4 lettres ou plus, qui n'est pas le début d'un mot connu) est remplacé par le mot le plus proche du vocabulaire de la table Ciqual.
- Proximité mesurée par la distance de Damerau-Levenshtein (lettres ajoutées, supprimées, remplacées ou inversées) : 1 faute jusqu'à 6 lettres, 2 au-delà ; à égalité, le mot le plus fréquent gagne.
- Le texte corrigé est aussi envoyé à Open Food Facts. Le bouton « Chercher quand même » relance avec le texte tapé (`search(true)`).

### Mode cuisine guidé à la voix (V8)

Deux fonctions intégrées aux navigateurs, gratuites, sans clé ni serveur (Web Speech API) :

- **Synthèse vocale** (`speechSynthesis`) : lit le texte de l'étape avec une voix française (`fr-FR`) si le système en a une.
- **Reconnaissance vocale** (`SpeechRecognition`, préfixée `webkitSpeechRecognition` dans Chrome et Safari) : écoute en continu en français. Absente de Firefox, le bouton micro est alors masqué. Selon le navigateur, l'audio peut être envoyé au service de reconnaissance de l'éditeur (Google pour Chrome).

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant P as Page
    participant TTS as Synthèse vocale
    participant SR as Reconnaissance vocale
    U->>P: Cuisiner (une recette)
    P->>TTS: dire(ingrédients)
    U->>P: Activer les commandes vocales
    P->>SR: start() en continu, fr-FR
    U->>SR: « suivant »
    SR-->>P: onresult("suivant")
    P->>P: commande() → aller(étape + 1)
    P->>TTS: dire(« Étape 2 sur 4. … »)
    SR-->>P: onend (silence)
    P->>SR: start() à nouveau
```

- Le mode cuisine est une liste d'étapes : ingrédients, puis les étapes de `recettes.json`, puis une étape finale avec l'ajout d'une portion au journal (`fam` = `plats` ou `sucre`, `src` = `Recette`).
- Les commandes sont reconnues par expressions régulières (`COMMANDES`) : « suivant », « précédent », « répète », « stop », « ingrédients », « ferme » et leurs variantes.
- Pendant la lecture, seule la commande « stop » est acceptée, pour que le site ne réagisse pas à sa propre voix captée par le micro.
- Chrome arrête l'écoute après un silence : `onend` la relance tant que les commandes vocales sont actives.
- `navigator.wakeLock` garde l'écran allumé pendant la recette quand le navigateur le permet.
- Le micro n'est autorisé que sur une page sécurisée : GitHub Pages (https) ou `localhost`.

### Même voix sur tous les appareils (V9)

La synthèse vocale du navigateur ne peut utiliser que les voix installées sur l'appareil. Pour avoir la même voix partout, les textes fixes des recettes sont lus **une fois**, sur l'ordinateur du développeur, par **Piper** (moteur de synthèse vocale libre, sans clé ni serveur), puis enregistrés en MP3.

```mermaid
flowchart LR
    R["recettes.json"] --> S["scripts/generer_audio.py<br/>(GitHub Actions ou ordinateur)"]
    M["Voix Piper<br/>fr_FR-siwis-medium.onnx"] --> S
    S --> F["audio/&lt;recette&gt;/0.mp3, 1.mp3…"]
    S --> J["audio/voix.json<br/>texte → fichier, crédit"]
    F --> P["index8.html"]
    J --> P
    P -->|"texte identique"| A["Lecture du MP3"]
    P -->|"pas de fichier ou texte changé"| B["Voix du navigateur"]
```

- Le script construit les mêmes textes que la page (ingrédients, « Étape k sur n. … », fin). La page n'utilise un fichier que si son texte est exactement celui à lire : une recette modifiée sans relancer le script reste lue par la voix du navigateur.
- MP3 mono à 48 kbit/s (encodeur `lameenc`), environ 6 Ko par seconde de parole. Seuls les textes changés sont régénérés.
- Voix `fr_FR-siwis-medium` : entraînée sur la SIWIS French Speech Synthesis Database, licence CC BY 4.0 ; le crédit est enregistré dans `voix.json` et affiché dans le mode cuisine.
- Le modèle de voix (environ 60 Mo, dans `scripts/voix/`) n'est pas mis dans le dépôt (`.gitignore`).
- Le script peut tourner sur GitHub (workflow `.github/workflows/voix.yml`, lancé à la main depuis l'onglet Actions ou automatiquement quand `recettes.json` change) : il télécharge la voix, génère les MP3 et les enregistre dans le dépôt par un commit automatique.
- La commande « stop » met le fichier en pause ; pendant la lecture d'un fichier, seule « stop » est écoutée, comme avec la voix du navigateur.

### Scan du code-barres (V10)

```mermaid
flowchart TD
    B["Bouton Scanner"] --> C{"BarcodeDetector<br/>dans le navigateur ?"}
    C -->|"oui (Chrome/Edge Android, Chrome macOS…)"| D["getUserMedia : caméra arrière<br/>detect() toutes les 150 ms"]
    C -->|"non (Firefox, Safari, Windows…)"| Z["Chargement de ZXing<br/>(une seule fois, depuis jsDelivr)"]
    Z --> E["decodeFromConstraints : caméra + décodage"]
    D --> V{"Chiffre de contrôle<br/>EAN-13 / EAN-8 / UPC-A valide ?"}
    E --> V
    V -->|"non"| D
    V -->|"oui"| S["Arrêt de la caméra"]
    S --> O["byCode() : fiche Open Food Facts"]
    O --> Q["Choix de la quantité, ajout au journal"]
```

- Deux moteurs : le détecteur de codes-barres intégré au navigateur (`BarcodeDetector`, sans téléchargement) et, sinon, la bibliothèque libre ZXing (`@zxing/browser` 0.1.5, environ 400 Ko), chargée seulement au premier scan.
- Formats lus : EAN-13, EAN-8, UPC-A, UPC-E (les codes des produits alimentaires). Le chiffre de contrôle est vérifié pour écarter les lectures erronées.
- La caméra est coupée dès qu'un code est lu, avec le bouton **Arrêter la caméra**, en fermant le panneau, en changeant d'onglet ou quand la page passe en arrière-plan.
- `getUserMedia` n'est autorisé que sur une page sécurisée : GitHub Pages (https) ou `localhost`. Aucune image n'est enregistrée ni envoyée : seul le numéro lu part vers Open Food Facts.

### Onglet Recettes et filtres (V12)

L'ancien onglet « Cuisiner », la page `index3.html` (Recettes protéinées) et l'onglet « Idées de repas » sont réunis dans un seul onglet **Recettes**.

```mermaid
flowchart TD
    R["recettes.json<br/>(valeurs Ciqual, vidéos)"] --> N["parPortion(r)<br/>kcal, p, c, f, sucres,<br/>sucres pour 100 g"]
    F["Filtres cochés<br/>+ recherche + type"] --> C{"correspond(r)"}
    N --> C
    C -->|"oui"| L["Liste : image, badges,<br/>vidéo, Cuisiner, + 1 portion"]
    C -->|"oui"| K["Carte des envies : point normal"]
    C -->|"non"| E["Carte : point estompé,<br/>jamais proposé"]
```

| Filtre | Règle (par portion, sauf sucres) |
|---|---|
| Riche en protéines | protéines ≥ 20 g |
| Faible en sucres | sucres ≤ 5 g pour 100 g de plat (seuil réglementaire « faible teneur en sucres ») |
| Végétarien | étiquette `vegetarien` de la recette |
| Rapide | `temps_min` ≤ 15 |

- Les sucres viennent de la table Ciqual (colonne « Sucres » ajoutée à `aliments.json` par `ciqual_vers_json.py`, puis aux ingrédients par `verifier_recettes_ciqual.py`) ; cottage cheese, skyr et whey : estimations.
- **Vidéos et images** : champs `video` (identifiant YouTube), `video_titre`, `video_chaine` et `image` (miniature) de chaque recette, remplis par `scripts/trouver_videos.py`. Le lecteur (`youtube-nocookie.com`) n'est chargé qu'à l'ouverture de « Voir la vidéo ».
- **TheMealDB** reste disponible dans une section repliable « Plus d'idées » (mêmes fonctions qu'avant).

### Vidéos de recettes par ingrédient (V13)

```mermaid
flowchart TD
    W["Workflow quotidien<br/>videos-ingredients.yml"] --> Y["YouTube Data API<br/>search.list : « recette + ingrédient »<br/>fr, FR, intégrable"]
    Y --> T["Tri : l'ingrédient dans le titre,<br/>pas de « défi », « pendant 7 jours »…"]
    T --> D["videos.list : description et langue<br/>(vidéos non françaises écartées)"]
    D --> V["videos.json<br/>10 vidéos par ingrédient"]
    D --> Q{"Quantités dans<br/>la description ?"}
    Q -->|"non"| S["sans_quantites<br/>(pas d'appel Gemini)"]
    Q -->|"oui"| G["Gemini : liste d'ingrédients<br/>en grammes + portions (JSON)"]
    G --> C["Correspondance avec Ciqual<br/>trouver_ciqual()"]
    C --> E["estimations.json<br/>affiché seulement si statut = ok"]
    V --> P["index12.html :<br/>puces, recherche, grille,<br/>lecteur youtube-nocookie"]
    E --> P
```

- **Quota YouTube** : 50 recherches × 100 unités + quelques unités pour `videos.list` ≈ 5 000 unités par jour sur 10 000. Si le quota est dépassé, la recherche s'arrête et `videos.json` garde le contenu de la veille ; rien n'est facturé.
- **Gemini** : appel REST `models/<modèle>:generateContent` avec l'en-tête `x-goog-api-key` et une sortie JSON imposée par un schéma (`portions`, `ingredients[{nom, grammes}]`, `liste_trouvee`). Modèle par défaut `gemini-3.8-flash` (variable `GEMINI_MODELE` pour en changer). Au plus `MAX_ESTIMATIONS` vidéos (60 par défaut) par exécution, 4 s entre deux appels ; chaque vidéo n'est analysée qu'une fois (cache dans `estimations.json`).
- **Calcul** : chaque ingrédient est rapproché d'un aliment Ciqual (aliments courants de `recettes.json` et liste `COURANTS` d'abord, puis recherche par mots) ; l'estimation n'est gardée (`statut: ok`) que si au moins 85 % de la masse est reconnue. Sinon : `incomplet`, `sans_liste` ou `erreur`, non affichés.
- **Page** : `chargerVideos()` (après `recettes.json`), `ingredientsCherches(q)` (mots sans accents ni pluriel, l'ingrédient le plus précis l'emporte : « pomme de terre » → Pommes de terre, pas Pomme), `rendreVideos()`, `carteVideo(v)`, `lienRecherche(terme)`. La section reste cachée si `videos.json` n'existe pas. Le lecteur n'est chargé qu'au clic.
- **Recettes tirées des vidéos (préparation V14)** : après la recherche des vidéos, le même workflow lance `analyser_recettes_videos.py`. Gemini reçoit le lien YouTube de la vidéo (vidéos publiques seulement) et rend une fiche JSON (schéma imposé) : ingrédients avec `source` dit / écrit / estimé, étapes avec moments `MM:SS` convertis en secondes (un moment hors de la vidéo est écarté). Une vidéo de 2 à 4 minutes consomme environ 9 000 à 22 000 jetons (test du 2 décembre 2026). Statut `ok` seulement si le calcul Ciqual est complet et s'il y a au moins 2 étapes situées dans la vidéo. Cette étape continue même en cas d'erreur, pour ne pas bloquer l'enregistrement des vidéos.
- **Correspondance Ciqual** : les mots de découpe (pavé, filet, tranche, gousse…) ne servent pas à choisir l'aliment (« pavé de saumon » → saumon) ; le bouillon est compté préparé, pas en poudre.
- **Recherche** : depuis la V13, `sansAccent()` transforme aussi « œ » en « oe » et la recherche de recettes ignore le pluriel simple (« tomates » trouve « tomate »).

### V14 : catalogue unique, fiche, mode Cuisine et courses

```mermaid
flowchart TD
    R["recettes.json<br/>30 recettes du site"] --> CAT["chargerCatalogue()<br/>CATALOGUE : même forme pour tout<br/>{id, src, nom, type, tags, portions, temps,<br/>image, video, ingredients, etapes, n}"]
    RV["recettes_videos.json<br/>statut ok seulement"] --> CAT
    CAT --> L["Liste filtrée<br/>correspond() : filtres, type, recherche"]
    CAT --> CA["Carte des envies"]
    L --> F["Fiche : portions, ingrédients,<br/>étapes avec ▶ moment"]
    F --> J["ajouterPortion()<br/>journalData"]
    F --> G["Mode Cuisine<br/>texte + voix + extrait vidéo<br/>start/end, minuteur"]
    F --> C["ajouterAuxCourses()<br/>listeCourses"]
    C --> A["articles() : additionne par code Ciqual,<br/>rayon selon le groupe Ciqual"]
```

- **Recettes du site** : `n = parPortion(r)` comme avant ; les étapes n'ont pas de moments (la vidéo associée montre une recette proche). Les textes lus en mode Cuisine restent identiques à ceux de `scripts/generer_audio.py` pour les portions d'origine : les 140 fichiers MP3 Piper sont toujours utilisés (vérifié).
- **Recettes tirées des vidéos** : `n = nutrition` de `recettes_videos.json`, `s100 = pour_100g.s`. En mode Cuisine, chaque étape charge `youtube-nocookie.com/embed/ID?start=début&end=fin&autoplay=1&mute=1` : l'extrait est muet pour laisser la voix lire l'étape.
- **Minuteur** : une durée trouvée dans le texte de l'étape (« 5 minutes ») est proposée et réglée automatiquement ; sonnerie (Web Audio) et vibration à la fin ; commande vocale « minuteur ».
- **Courses** : rayon d'un article = groupe Ciqual du code de l'ingrédient (`aliments.json`, colonne groupe) ; sans code, famille devinée par le nom. Les « placards » sont des listes de mots-clés.
- **Mode Zen** : classe `zen` sur `body` ; tout ce qui porte la classe `chiffre` est masqué, ce qui porte `zen-seul` n'apparaît qu'en mode Zen.
- **Correction** : la tolérance aux fautes (V7) acceptait par erreur un mot à une faute de plus que le seuil (« skyr » devenait « sur ») ; corrigé en V14.

### V16 : semainier et vide-frigo

```mermaid
flowchart TD
    CAT["CATALOGUE<br/>(recettes du site + vidéos)"] --> CH["Fenêtre Choisir<br/>rendreChoix()"]
    CAT --> RE["remplirCasesVides()<br/>type repas, sans doublon"]
    CH --> P[("semainier<br/>date → lunch / dinner")]
    RE --> P
    FI["Fiche ou carte Frigo<br/>📅 Planifier"] --> PL["ouvrirPlanif()<br/>premier créneau libre"] --> P
    P --> RS["renderSemaine()<br/>7 cartes, moyennes"]
    P --> NO["noterAuJournal(k, s)"] --> J[("journalData")]
    P --> SC["semaineAuxCourses()"] --> LC[("listeCourses.semaine")]
    FR[("frigo")] --> AF["analyseFrigo(r)<br/>cleFrigo() par ingrédient"]
    CAT --> AF
    AF --> RF["renderFrigo()<br/>prêtes / 1-2 manquants"]
    RF --> MC["manquantsAuxCourses(r)"] --> LC2[("listeCourses.libres")]
```

- **Semainier** : la semaine commence le lundi (`lundiDe()`), flèches pour changer de semaine. Les moyennes ne comptent que les repas prévus, une portion chacun (rien n'est inventé pour le petit-déjeuner). Sur téléphone, l'onglet défile jusqu'à la carte du jour (`allerAujourdhui()`).
- **Reconnaissance des ingrédients** : `cleFrigo(nom)` met le nom sans accents et cherche des mots-clés **en début de mot** (« bœuf » ne contient pas « œuf », « corail » ne contient pas « ail »). Les expressions précises passent d'abord (« pomme de terre » avant « pomme », « fromage blanc » avant « fromage », « beurre de cacahuète » = fruits secs). Résultat : `"placard"` (sel, poivre, eau, huile, épices, condiments, farine, sucre, bouillon… ou un placard coché dans Courses), une clé de `FRIGO`, ou rien. Sur les 394 ingrédients des recettes, seuls « vin blanc » et « marron cuit » ne sont pas reconnus : ils comptent comme manquants.
- **Classement** : une recette doit utiliser au moins un ingrédient coché ; « prête » s'il ne manque rien, « presque » s'il manque 1 ou 2 ingrédients (12 au plus, triées par nombre de manquants puis d'ingrédients utilisés).
- **Clics dans les cartes** : les boutons 📅 et 🛒 sont dans des cartes cliquables (`data-fiche`) ; leur écouteur est posé sur `window` en phase de capture pour passer avant l'ouverture de la fiche.

### V17 : boussole des envies, mode Cuisine vocal, page Scanner

Les trois fonctions viennent du prototype « Labo créatif » (maquette HTML). Le prototype contenait 8 recettes inventées avec des coordonnées fixées à la main, 4 produits avec de faux codes-barres et une « reconnaissance frigo » simulée (cadres de détection dessinés à l'avance) : rien de cela n'est repris. Le site utilise ses propres recettes, Open Food Facts pour les produits, et l'onglet Frigo (V16) pour « que cuisiner avec ce que j'ai ».

```mermaid
flowchart TD
    CAT["CATALOGUE<br/>valeurs par portion, temps"] --> PB["placerBoussole()<br/>rangs : kcal, part des lipides, sucres,<br/>temps, part des protéines"]
    PB --> POS["Position x, y de chaque recette<br/>(écartées pour rester touchables)"]
    PAL["Palet : glisser (pointer events),<br/>zones, flèches, roulette"] --> RB["rendreBoussole()<br/>distance → affinité %"]
    POS --> RB
    FIL["correspond() : filtres, type, recherche"] --> RB
    RB --> CARTES["carteFiche(r, {affinite, cuisiner})"]
    CARTES -->|"🎙️"| G["ouvrirGuide()"]
    G --> IE["ingredientsEtape(étape)<br/>mots du nom présents dans le texte"]
    G --> V["dire(texte, forcer)<br/>MP3 Piper × vitesse ou voix du navigateur"]
    SIM["Boutons « Tester sans micro »"] --> CMD["commande(texte, simulé)"]
    MIC["Micro (SpeechRecognition)"] --> CMD
    TIR["Ajout rapide<br/>📷 Scanner"] --> SC["ouvrirScanner()"]
    SC --> CAM["demarrerScan()<br/>BarcodeDetector ou ZXing"]
    SC --> EAN["Code tapé"]
    CAM --> CC["chercherCode()<br/>Open Food Facts v2"]
    EAN --> CC
    CC --> RP["rendreProduit()<br/>Nutri-Score, portion ou grammes, repas"]
    RP --> J[("journalData")]
```

- **Axes de la boussole** : les mêmes critères que la carte des envies (V11). x (sucré → salé) : les collations sucrées à gauche, les collations salées et les repas à droite ; dans chaque groupe, plus la part des glucides est grande, plus la recette se rapproche du centre. y (copieux en haut → léger en bas) : rang des calories d'une portion dans le catalogue (le rang étale les points au lieu de les tasser autour d'une recette très calorique). Les points trop proches sont ensuite écartés. Affinité = 1 − distance / 2,4, en %.
- **Ingrédients de l'étape** : un ingrédient est affiché si un mot important de son nom (au singulier, hors mots comme « frais », « blanc », « filet ») apparaît dans le texte de l'étape. Sur les 393 étapes du catalogue, 325 ont au moins un ingrédient reconnu ; les autres n'affichent pas l'encart.
- **Voix** : les textes lus restent exactement ceux de `scripts/generer_audio.py`, donc les fichiers MP3 Piper sont toujours utilisés ; la vitesse change `playbackRate` du fichier audio (ou `rate` de la voix du navigateur).
- **Commandes simulées** : `commande(texte, true)` passe même pendant que la voix parle (le micro, lui, n'écoute que « stop » à ce moment-là pour ne pas s'entendre lui-même).
- **Scanner** : `CHAMPS_SCAN` ajoute à la requête `serving_quantity`, `serving_size`, `nutriscore_grade` et `image_front_small_url`. Sans portion indiquée par Open Food Facts, seul le mode « Grammes précis » est proposé. Le Nutri-Score n'est affiché que s'il est connu.

### Carte des envies (V11)

Chaque recette de `recettes.json` reçoit une position sur une carte carrée de 0 à 1, calculée à partir de sa nutrition par portion (`parPortion`) :

- **x (sucré → salé)** : base selon le type (collation sucrée 0,18 ; collation salée 0,62 ; repas 0,82), ajustée selon la part des glucides dans les calories, puis limitée entre 0,06 et 0,94 ;
- **y (léger → copieux)** : calories par portion ramenées entre la recette la plus légère (0,08) et la plus copieuse (0,92) ;
- **taille du point** : protéines par portion ; **couleur** : type de recette.

Les points trop proches sont écartés. Depuis la V12, les recettes exclues par les filtres sont estompées (classe `hors`) et jamais proposées. Toucher la carte (ou un point) donne une position (x, y) ; `proposer()` trie les recettes par distance à ce point et affiche les 3 plus proches. Une envie est une position prédéfinie avec un filtre : « Envie de douceur » (0,18 ; 0,30) et « Besoin de réconfort » (0,18 ; 0,85) parmi les recettes sucrées, « Grosse faim » (0,85 ; 0,90) et « Envie de léger » (0,80 ; 0,12) parmi les salées. « Selon ce qu'il me reste aujourd'hui » calcule `objectif − calories du jour` (`journalGoal`, `journalData`) et ne garde que les recettes en dessous de ce reste.

Les points sont de vrais boutons (navigation au clavier, nom lu par les lecteurs d'écran) et les envies offrent une alternative au clic sur la carte.

### Historique sur 7 jours

```mermaid
sequenceDiagram
    participant U as Utilisateur
    participant H as renderHistory()
    participant D as journalData
    U->>H: Ouvre l'onglet Historique
    loop Pour chacun des 7 jours
        H->>D: dayTotals(date)
        D-->>H: kcal, p, c, f, eau, nombre d'aliments
    end
    H->>H: Moyennes sur les jours saisis
    H->>H: Hauteur des barres = kcal / max
    H-->>U: Résumé, graphique, tableau
    U->>H: ‹ 7 jours avant
    H-->>U: Période précédente
```

- La fin de période (`histEnd`) vaut aujourd'hui ; les boutons la décalent de 7 jours.
- Un jour est « saisi » s'il contient au moins un aliment ; les moyennes ignorent les jours vides.
- Échelle du graphique : `max = max(objectif × 1,25 ; jour le plus haut)`, hauteur d'une barre en `%` de cette valeur. Le graphique est fait en HTML/CSS, sans bibliothèque.
- Accessibilité : le graphique a une description (`role="img"` et `aria-label`) et le tableau donne les mêmes chiffres.

### Besoins caloriques (formule de Mifflin-St Jeor)

- Métabolisme de base (MB) = 10 × poids (kg) + 6,25 × taille (cm) − 5 × âge (ans) + 5 (homme) ou − 161 (femme)
- Dépense quotidienne = MB × facteur d'activité (1,2 ; 1,375 ; 1,55 ; 1,725 ; 1,9)
- Objectif conseillé = dépense × 0,85 (perdre), × 1 (maintenir) ou × 1,1 (prendre du muscle), arrondi à 10 kcal et borné entre 800 et 6 000
- Protéines = 1,6 g par kg ; lipides = 30 % des calories (÷ 9) ; glucides = le reste (÷ 4)

Exemple : homme, 25 ans, 70 kg, 175 cm, activité modérée → MB = 1 674 kcal, dépense = 2 594 kcal, objectif « maintenir » = 2 590 kcal.

## Services externes

| Service | Utilisé par | Limites |
|---|---|---|
| [Table Ciqual, ANSES](https://ciqual.anses.fr/) | V6 (fichier `aliments.json`) | Aliments génériques, sans marques ; Licence Ouverte Etalab, source à citer |
| [Open Food Facts](https://openfoodfacts.github.io/openfoodfacts-server/api/) | V3, V5, V6 | Base collaborative (erreurs possibles), surtout des produits emballés |
| [TheMealDB](https://www.themealdb.com/api.php) | V1 à V3, V5 | En anglais, sans valeurs nutritionnelles |
| [Spoonacular](https://spoonacular.com/food-api) | V4 | Clé personnelle, quota gratuit limité, résultats en anglais |
| YouTube (lecteur `youtube-nocookie.com`) | V4, V12 | Vidéos choisies par le script, à relire |
| YouTube Data API | scripts Python (V12, V13) | Quota de 10 000 unités par jour, 100 par recherche ; au-delà, requêtes refusées (jamais facturées) |
| [API Gemini](https://ai.google.dev/gemini-api/docs) | V13 (estimations) | Niveau gratuit à quotas réduits, remis à zéro à minuit (heure du Pacifique) ; conditions particulières dans l'Union européenne ; résultats à vérifier |
| TikTok, Marmiton | V13 | Simples liens de recherche (pas d'API utilisée) |

## Règles de sécurité et de qualité

- **Aucune clé d'API dans le code ni dans le dépôt** : la clé Spoonacular est saisie par l'utilisateur, les clés YouTube et Gemini passent par les secrets du dépôt GitHub (variables d'environnement du workflow).
- Toute chaîne venant d'une API est échappée avec `esc()` avant `innerHTML`.
- Champs de données sans espaces ni accents (consigne du cours, évite les `undefined`).
- Les nutriments et les besoins sont des estimations indicatives.

## Limites connues

- Données liées à un seul navigateur, sans compte ni synchronisation.
- Ingrédients de `recettes.json` : valeurs Ciqual 2025 (champ `ciqual` = code de l'aliment), sauf cottage cheese, skyr et whey, absents de la table (estimations, champ `source`).
- Scan du code-barres : dépend de la caméra et de la lumière ; certains vieux navigateurs n'ont pas accès à la caméra (saisie manuelle possible).
- Commandes vocales absentes de Firefox ; la reconnaissance dépend du navigateur et de la qualité du micro.
- Estimations des vidéos (V13) : dépendent de la description (souvent sans quantités) et de la lecture par Gemini ; affichées comme « estimation automatique ».
- Aucun test automatique : les tests sont faits à la main dans le navigateur.
