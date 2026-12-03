# Installation

Retour à l'[accueil de la documentation](accueil.md). Fonctionnement interne : [technique.md](technique.md).

Le site n'a pas besoin d'installation pour être utilisé : il suffit d'ouvrir <https://sami-le.github.io/generateur-de-recettes/>. Cette page explique comment le faire tourner sur son ordinateur, le publier et utiliser le script des vidéos.

## Prérequis

| Outil | Pour quoi faire | Obligatoire ? |
|---|---|---|
| Un navigateur récent (Firefox, Chrome, Edge, Safari) | Utiliser et tester le site | Oui |
| [Git](https://git-scm.com/) | Récupérer et publier le code | Oui pour développer |
| [Python 3](https://www.python.org/) | Serveur local et script des vidéos | Pour `index3.html` et le script |
| Une clé YouTube Data API | Script des vidéos | Seulement pour le script |

## Étapes

```mermaid
flowchart TD
    A["Cloner le dépôt"] --> B{"Quelle page ?"}
    B -->|"index0 à index2, index4"| C["Double-clic sur le fichier HTML"]
    B -->|"index3 et index5<br/>(chargent un fichier JSON)"| D["Lancer un serveur local<br/>python -m http.server"]
    D --> E["Ouvrir http://localhost:8000"]
    C --> F["Modifier le code"]
    E --> F
    F --> G["Tester dans le navigateur<br/>console F12"]
    G --> H["git add, commit, push"]
    H --> I["GitHub Pages publie<br/>en 1 à 2 minutes"]
```

### 1. Récupérer le code

```bash
git clone https://github.com/Sami-Le/generateur-de-recettes.git
cd generateur-de-recettes
```

### 2. Lancer le site en local

Les pages `index0.html`, `index1.html`, `index2.html` et `index4.html` s'ouvrent directement par un double-clic.

`index3.html` charge `recettes.json` et `index5.html` charge `aliments.json` avec `fetch`, ce que le navigateur bloque pour un fichier ouvert directement (`file://`). Il faut un petit serveur local, lancé depuis le dossier du projet :

```bash
python -m http.server 8000
```

Puis ouvrir <http://localhost:8000/> (ou <http://localhost:8000/index5.html>). `Ctrl + C` arrête le serveur.

### 3. Déboguer

Ouvrir les outils de développement (F12 ou clic droit → Inspecter), onglet **Console** : les erreurs JavaScript et les `console.log` y apparaissent. L'onglet **Application** (Chrome) ou **Stockage** (Firefox) → *Local Storage* montre les données enregistrées (`journalData`, `journalGoal`, `profilUtilisateur`…).

### 4. Publier avec GitHub Pages

GitHub Pages est activé sur la branche `main`, à la racine du dépôt (réglage : *Settings → Pages → Deploy from a branch*). Chaque `push` met le site à jour :

```bash
git add index4.html
git commit -m "Description de la modification"
git push origin main
```

Pour une nouvelle version, créer un nouveau fichier `indexN.html` (sans modifier les précédents) et ajouter son lien dans `index.html`.

### 5. Ajouter les vidéos YouTube aux recettes (facultatif)

Le script `scripts/trouver_videos.py` cherche une vidéo pour chaque recette de `recettes.json` qui n'en a pas encore, et ajoute son identifiant, son titre, sa chaîne et sa miniature (affichée comme image de la recette).

**Méthode A : sur GitHub (recommandée).**

1. Créer une clé « YouTube Data API v3 » dans la [Google Cloud Console](https://console.cloud.google.com/) : nouveau projet → « API et services » → « Bibliothèque » → activer **YouTube Data API v3** → « Identifiants » → « Créer des identifiants » → **Clé API**. Dans les restrictions de la clé, limiter l'API à « YouTube Data API v3 ».
2. Sur GitHub, dans le dépôt : **Settings → Secrets and variables → Actions → New repository secret**, nom `YOUTUBE_API_KEY`, valeur : la clé. Elle n'apparaît jamais dans le code ni dans les journaux.
3. Onglet **Actions → Trouver les vidéos des recettes → Run workflow**. Le champ « refaire » permet de changer la vidéo de certaines recettes (identifiants séparés par des virgules, ex. `bowl_poulet_riz`).
4. Relire les vidéos trouvées sur le site (elles sont choisies automatiquement ; une vidéo n'est retenue que si son titre contient au moins 60 % des mots de la recette, sinon la recette reste sans vidéo). Pour en changer une, relancer le workflow avec son identifiant dans « refaire » : la vidéo refusée est notée dans `video_exclues` et ne revient plus.
5. Pour imposer une vidéo précise, relancer le workflow en remplissant « choix » : `id_recette=lien YouTube`, séparés par des virgules (ex. `skyr_fraises_miel=https://youtu.be/XXXXXXXXXXX`).

**Méthode B : sur ton ordinateur.**

1. Créer la clé comme ci-dessus.
2. La passer en variable d'environnement (elle ne doit **jamais** être écrite dans le code ni poussée sur GitHub) :

   ```bash
   # macOS / Linux
   export YOUTUBE_API_KEY="ta_cle"
   ```

   ```powershell
   # Windows PowerShell
   $env:YOUTUBE_API_KEY="ta_cle"
   ```

3. Lancer le script depuis la racine du dépôt :

   ```bash
   python scripts/trouver_videos.py
   ```

4. Relire les vidéos ajoutées dans `recettes.json` (elles sont choisies automatiquement et peuvent être hors sujet), puis commiter le fichier.

Coût : environ 100 unités de quota par recette, sur 10 000 par jour.

### 5 bis. Vidéos par ingrédient et estimations (V13)

Le workflow **Vidéos par ingrédient** (`.github/workflows/videos-ingredients.yml`) tourne tout seul chaque jour vers 10 h (heure de Paris) et peut être lancé à la main : **Actions → Vidéos par ingrédient → Run workflow**. Il utilise la même clé `YOUTUBE_API_KEY` que ci-dessus et écrit `videos.json` et `estimations.json`.

Pour les estimations nutritionnelles (facultatif) :

1. Créer une clé sur [Google AI Studio](https://aistudio.google.com/) (menu **Get API key → Create API key**). Vérifier le niveau d'utilisation : le niveau gratuit a des quotas réduits et des conditions particulières dans l'Union européenne.
2. Sur GitHub : **Settings → Secrets and variables → Actions → New repository secret**, nom `GEMINI_API_KEY`, valeur : la clé.
3. Relancer le workflow. Sans cette clé, les vidéos sont quand même mises à jour, sans estimation.
4. Pour tester les estimations sans dépenser le quota YouTube, cocher **seulement_estimations** au lancement : les vidéos de `videos.json` sont gardées et seules les estimations sont calculées.

Si la recherche YouTube s'arrête en route (quota), les ingrédients non rafraîchis gardent les vidéos de la veille. Si Gemini est surchargé (erreur 503), le script réessaie 3 fois, puis reprend le lendemain.

En local : `YOUTUBE_API_KEY=... GEMINI_API_KEY=... python scripts/videos_ingredients.py` (variables d'environnement, jamais dans le code).

La V14 (`index13.html`) lit `recettes.json`, `recettes_videos.json`, `videos.json`, `estimations.json`, `aliments.json` et `audio/voix.json` : comme les versions précédentes, elle doit être ouverte via un serveur (GitHub Pages ou `python -m http.server`), pas en double-cliquant sur le fichier.

Le même workflow regarde aussi chaque jour jusqu'à 20 vidéos en entier avec Gemini (champ **max_analyses**) pour en tirer des recettes avec étapes (`recettes_videos.json`). Pour essayer l'analyse sur quelques vidéos sans rien modifier : **Actions → Test analyse vidéo → Run workflow**.

Les trois workflows qui écrivent dans le dépôt (voix, vidéos des recettes, vidéos par ingrédient) partagent le groupe `ecriture-depot` : ils passent l'un après l'autre et récupèrent la dernière version du dépôt avant d'enregistrer.

### 6. Mettre à jour la table Ciqual (`aliments.json`)

Quand l'ANSES publie une nouvelle version de la table :

1. Télécharger le fichier Excel de la table en français sur <https://ciqual.anses.fr/> (ou sur data.gouv.fr si le site est en maintenance).
2. Installer la bibliothèque qui lit Excel : `pip install xlrd` pour un fichier `.xls`, `pip install openpyxl` pour un `.xlsx`.
3. Depuis la racine du dépôt :

   ```bash
   python scripts/ciqual_vers_json.py chemin/vers/Table_Ciqual_2025_FR.xls
   ```

4. Le script affiche le nombre d'aliments écrits dans `aliments.json`. Vérifier quelques valeurs dans le site, puis commiter `aliments.json`. Le fichier Excel lui-même n'a pas besoin d'être dans le dépôt.
5. Mettre à jour les ingrédients des recettes avec la nouvelle table : `python scripts/verifier_recettes_ciqual.py` (affiche les écarts), puis `python scripts/verifier_recettes_ciqual.py --ecrire`, et commiter `recettes.json`.

### 7. Générer la voix des recettes (`audio/`)

Le mode Cuisiner lit les recettes avec des fichiers MP3 générés par Piper. À refaire après avoir ajouté ou modifié une recette (sinon le site utilise la voix du navigateur pour les textes changés).

**Sur GitHub, sans terminal (méthode conseillée)** : le fichier `.github/workflows/voix.yml` fait tout sur les serveurs de GitHub (GitHub Actions). Il se lance automatiquement quand `recettes.json` ou le script changent. Pour le lancer à la main : onglet **Actions** du dépôt → **Générer la voix des recettes** → **Run workflow**, en indiquant la voix (ex. `fr_FR-siwis-medium`) et la vitesse, ou en laissant vide pour garder les réglages actuels ; changer de voix ou de vitesse régénère tous les fichiers. Il installe Piper, télécharge la voix, génère les MP3 et enregistre le dossier `audio/` dans le dépôt.

```mermaid
flowchart LR
    A["Modification de recettes.json<br/>ou Run workflow"] --> B["GitHub Actions<br/>installe Piper et la voix"]
    B --> C["generer_audio.py"]
    C --> D["Commit automatique<br/>du dossier audio/"]
    D --> E["GitHub Pages<br/>republie le site"]
```

**Sur son ordinateur (alternative)** :

1. Installer Piper et l'encodeur MP3 (Python 3.9 ou plus) :

   ```bash
   pip install piper-tts lameenc
   ```

2. Télécharger la voix française (environ 60 Mo, une seule fois) dans `scripts/voix/`, qui n'est pas envoyé sur GitHub :

   ```bash
   python -m piper.download_voices fr_FR-siwis-medium --download-dir scripts/voix
   ```

3. Depuis la racine du dépôt :

   ```bash
   python scripts/generer_audio.py
   ```

   Options : `--vitesse 1.1` pour une voix plus lente, `--tout` pour tout régénérer.

4. Écouter le résultat en local (`python -m http.server`, onglet Cuisiner), puis commiter le dossier `audio/`.

## Problèmes courants

| Symptôme | Cause probable | Solution |
|---|---|---|
| `index3.html` n'affiche aucune recette, ou `index5.html` affiche « La table Ciqual n'a pas pu être chargée » | Fichier ouvert par double-clic | Passer par `python -m http.server` |
| L'action « Générer la voix des recettes » échoue à l'étape « Enregistrer les fichiers dans le dépôt » | Droits d'écriture des actions désactivés | Settings → Actions → General → Workflow permissions : « Read and write permissions » |
| L'action échoue à l'étape « Télécharger la voix » | Nom de voix inexistant | Vérifier le nom exact (ex. `fr_FR-siwis-medium`) et relancer |
| Le bouton Scanner affiche « La caméra n'est pas disponible ici » | Page ouverte par double-clic (`file://`) | Passer par `python -m http.server` ou tester sur GitHub Pages (https) |
| `generer_audio.py` affiche « Modèle introuvable » | Voix pas encore téléchargée | Refaire l'étape 7.2 depuis la racine du dépôt |
| `pip install piper-tts` échoue | Version de Python trop ancienne ou non prise en charge | Installer Python 3.11 à 3.13 depuis python.org et réessayer |
| Le script Ciqual affiche « Colonne introuvable » | L'ANSES a renommé une colonne | Le script liste les en-têtes lus : ajouter le nouveau libellé dans `COLONNES` |
| Le site en ligne ne montre pas la dernière modification | Publication en cours ou cache du navigateur | Attendre 1 à 2 minutes, puis recharger avec `Ctrl + F5` |
| « Erreur de connexion à Open Food Facts » | API indisponible ou hors ligne | Réessayer plus tard |
| Le script affiche « Définis la variable d'environnement YOUTUBE_API_KEY » | Clé absente | Refaire l'étape 2 dans le même terminal |
| Erreur 403 dans le script | Quota YouTube dépassé ou clé non autorisée | Attendre le lendemain ou vérifier la clé |
