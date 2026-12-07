# Guide utilisateur

Ce guide explique comment utiliser la version actuelle du site (V17, `index16.html`). La V17 redessine trois fonctions d'après le prototype « Labo créatif » : la **boussole des envies** (section 5), le **mode Cuisine vocal** (section 6) et la **page Scanner** (section 2). La V16 avait ajouté les onglets **Semaine** et **Frigo** (sections 7 ter et 7 quater). La V15 avait les mêmes fonctions que la V14 avec la mise en page des maquettes : sur ordinateur, le tiroir d'ajout rapide reste ouvert à droite du journal (✕ pour le fermer, « + Ouvrir l'ajout rapide » pour le rouvrir) ; dans Recettes, les filtres sont sur une rangée (« Toutes » les enlève), le type est dans une liste, et chaque carte a **+ Ajouter** (une portion au journal) et 🛒 (aux courses).

Retour à l'[accueil de la documentation](accueil.md).

## Parcours général

```mermaid
flowchart LR
    A["Ouvrir le site"] --> B["Profil : renseigner âge,<br/>poids, taille, activité, but"]
    B --> C["Utiliser l'objectif<br/>conseillé"]
    C --> D["Journal : ajouter<br/>les aliments du jour"]
    D --> E["Historique : suivre<br/>la semaine"]
    E --> D
    D -.-> F["Recettes : fiche,<br/>mode Cuisine, + Courses"]
    F -.-> D
    F -.-> G["Courses : liste<br/>par rayon"]
    F -.-> S["Semaine : planifier<br/>déjeuners et dîners"]
    S -.-> G
    FR["Frigo : ce que j'ai"] -.-> F
```

## 1. Renseigner son profil et calculer ses besoins

Onglet **Profil** :

1. Choisis ton sexe (utilisé par la formule de calcul), puis indique ton âge, ton poids, ta taille et ton niveau d'activité.
2. Choisis ton but : perdre du poids, maintenir ou prendre du muscle.
3. Le bloc **Mes besoins estimés** se met à jour tout seul :
   - **Métabolisme de base** : énergie dépensée au repos ;
   - **Dépense quotidienne** : métabolisme × niveau d'activité ;
   - **Objectif conseillé** : la dépense, −15 % pour perdre du poids ou +10 % pour prendre du muscle ;
   - une répartition indicative des protéines, lipides et glucides.
4. Clique sur **Utiliser comme objectif du journal** pour que le journal compare tes repas à cette valeur.

Tu peux aussi saisir un objectif à la main (entre 800 et 6 000 kcal) dans le cadre **Objectif de calories par jour**. La section « Comment c'est calculé ? » détaille le calcul avec tes valeurs.

```mermaid
flowchart TD
    A["Âge, poids, taille, sexe"] --> B["Métabolisme de base<br/>formule de Mifflin-St Jeor"]
    N["Niveau d'activité<br/>de 1,2 à 1,9"] --> C
    B --> C["Dépense quotidienne"]
    C --> D{"Mon but"}
    D -->|"Perdre"| E["Dépense − 15 %"]
    D -->|"Maintenir"| F["Dépense"]
    D -->|"Prendre du muscle"| G["Dépense + 10 %"]
    E --> H["Objectif du journal"]
    F --> H
    G --> H
```

## 2. Tenir son journal

Onglet **Journal** :

1. Choisis le jour avec les flèches ‹ › ou le calendrier (aujourd'hui par défaut, pas de jour dans le futur).
2. Dans un repas (petit-déjeuner, déjeuner, dîner, collations), clique sur **+ Ajouter**.
3. Cherche un aliment par son nom (ex. « carotte crue », « donut ») ou saisis son code-barres (les chiffres sous le code-barres de l'emballage). Les résultats arrivent en deux groupes :
   - **Aliments génériques (Ciqual, ANSES)** : valeurs moyennes officielles d'un type d'aliment (« Carotte, crue », « Riz blanc, cuit »). Idéal pour les aliments bruts et le fait maison.
   - **Produits de marque (Open Food Facts)** : produits de supermarché précis (une marque, un distributeur). Le code-barres cherche uniquement dans ce groupe.

   Les accents et majuscules n'ont pas d'importance, et tous les mots tapés doivent figurer dans le nom (« poulet cuit »).

   **Fautes de frappe** : si rien n'est trouvé, le site corrige automatiquement (« carrote » → « carotte », « frommage » → « fromage ») et l'indique dans un bandeau jaune. Le lien **Chercher quand même** relance la recherche avec le mot tapé.

   Chaque résultat a une **icône de sa famille** (légumes, fruits, viandes, poissons, œufs, laitages, céréales, sucré, boissons, plats, matières grasses, autre).
4. Choisis un résultat, indique la quantité en grammes (ou clique sur 50, 100 ou 150 g) : un aperçu des calories et des macros s'affiche.
5. Clique sur **Ajouter au journal**.

Le résumé du jour affiche les calories consommées par rapport à l'objectif, ce qui reste (ou le dépassement), une barre de progression, les macros en grammes et en pourcentage, et l'eau bue (boutons −250 / +250 ml). Chaque aliment du journal garde son icône, sa quantité et sa source (Ciqual ou la marque). La croix supprime un aliment.

**Scanner un code-barres (page Scanner, V17)** : dans le panneau d'ajout, touche **📷 Scanner ou taper un code-barres**. La page Scanner s'ouvre : **Activer ma caméra** (puis autorise-la) et place le code-barres dans le cadre, ou tape les chiffres sous le code-barres et **Rechercher**. La fiche du produit s'affiche avec son **Nutri-Score** quand Open Food Facts le connaît. Choisis **Portion naturelle** (la portion indiquée sur l'emballage, − / + par demi-portion) ou **Grammes précis**, vérifie l'impact sur ta journée, choisis le repas et touche **+ Ajouter**. Échap ou × ferme la page ; la caméra s'arrête aussi quand tu changes d'application.

```mermaid
sequenceDiagram
    actor U as Utilisateur
    participant S as Site
    participant C as Table Ciqual
    participant O as Open Food Facts
    U->>S: Clique sur « + Ajouter » dans un repas
    U->>S: Tape un nom d'aliment
    S->>C: Recherche dans aliments.json
    C-->>S: Aliments génériques
    S-->>U: Résultats Ciqual tout de suite
    S->>O: Recherche des produits de marque
    O-->>S: Produits et valeurs pour 100 g
    S-->>U: Résultats Open Food Facts ensuite
    U->>S: Choisit un produit et la quantité en grammes
    S-->>U: Aperçu des calories et des macros
    U->>S: Ajouter au journal
    S-->>U: Résumé du jour mis à jour
```

> Si Open Food Facts ne répond pas, les résultats Ciqual restent affichés. Open Food Facts est une base collaborative : un produit peut manquer ou avoir des valeurs incomplètes.

## 3. Suivre la semaine

Onglet **Historique** :

- Le titre indique la période affichée : les 7 derniers jours par défaut. Les boutons **‹ 7 jours avant** et **7 jours après ›** permettent de changer de période (on ne peut pas dépasser aujourd'hui).
- Le résumé donne, pour les jours où tu as saisi quelque chose, la moyenne des calories, le nombre de jours sous l'objectif, la moyenne de protéines et d'eau.
- Le graphique montre les calories de chaque jour :
  - barre verte : sous l'objectif ;
  - barre orange : au-dessus de l'objectif ;
  - trait pointillé horizontal : l'objectif ;
  - petit cadre pointillé : pas de saisie ce jour-là.
- Le tableau détaille chaque jour (calories, écart à l'objectif, protéines, glucides, lipides, eau). Le bouton **Ouvrir** affiche le journal de ce jour pour le compléter.

## 0. Nouveautés de la V14

- **Bandeau « Ma journée »** en haut de chaque onglet : calories du jour, ce qu'il reste, protéines, glucides et lipides. Le bouton **✨ Dans mon budget** ouvre les recettes qui rentrent dans ce qu'il te reste.
- **Mode Zen** (interrupteur 🌿 en haut à droite, ou dans le Profil) : les calories et les macros disparaissent de tout le site. Le journal continue d'enregistrer ce que tu manges.
- **Ajout rapide** : dans le Journal, chaque repas a un bouton **+ Ajout rapide** qui ouvre un tiroir :
  - choisis le repas (petit-déj, déjeuner, collation, dîner) ;
  - tape un aliment, ou choisis dans **Récents** (ce que tu as déjà noté) ou **Favoris** (touche ♡ pour garder un aliment) ;
  - règle la quantité (−/+, 50, 100, 150, 200 g) : l'aperçu montre ce qu'il te restera dans la journée ;
  - le code-barres (saisi ou scanné) est dans « Code-barres d'un produit », en bas du tiroir.
- **Recettes** : une seule liste (voir section 4), une **fiche** par recette, un **mode Cuisine** avec minuteur et extraits vidéo (section 6).
- **Courses** : un nouvel onglet avec la liste par rayon (section 7).

## 4. Trouver une recette (onglet Recettes)

> **V14** : les recettes du site et les **recettes tirées de vidéos** sont dans **une seule liste**. Une seule barre de recherche (avec suggestions), des filtres en boutons (dont **Dans mon budget**), et le type **Tirées de vidéos**. Toucher une recette ouvre sa **fiche** :
> - à gauche : photo ou vidéo, choix des **portions** (1, 2, 4 pers.), valeurs par portion et part de ton objectif du jour, **Ajouter 1 portion à mon journal**, **Lancer le mode Cuisine**, **Envoyer les ingrédients aux courses** ;
> - à droite : ingrédients à cocher (quantités recalculées selon les portions) et étapes. Pour une recette tirée d'une vidéo, chaque étape a un bouton **▶ 02:15** qui lance la vidéo à ce moment.
> - Les recettes tirées de vidéos sont produites automatiquement par Gemini en regardant la vidéo : certaines quantités sont **estimées** à l'image (étiquette « estimée »). Vérifie avec la vidéo.
> - Quand tu cherches un ingrédient, **Plus de vidéos** montre les vidéos pas encore transformées en fiches, et les liens **Voir plus sur YouTube / TikTok / Marmiton**. La section « Plus d'idées » (TheMealDB, en anglais) a été retirée.
> - La **carte des envies** est dans le bouton **Carte des envies** en haut de l'onglet.

Ce qui suit décrit la V12 et la V13, toujours valable pour les filtres.

L'onglet **Recettes** réunit les 30 recettes françaises du site, avec leurs calories, protéines et sucres par portion.

- **Filtres à cocher**, qui se combinent :
  - **Riche en protéines** : 20 g de protéines ou plus par portion ;
  - **Faible en sucres** : 5 g de sucres ou moins pour 100 g de plat (seuil de la mention « faible teneur en sucres ») ;
  - **Végétarien** ; **Rapide** : 15 minutes ou moins.
- **Recherche** par nom ou par ingrédient (ex. « thon », « banane ») et choix du type (repas, collation sucrée, collation salée).
- Sur chaque recette : une image et **Voir la vidéo** quand une vidéo a été trouvée, **Cuisiner** (mode guidé à la voix, section 6) et **+ 1 portion au journal** (ajoutée au repas de l'heure : petit-déjeuner avant 10 h, déjeuner avant 15 h, collations avant 18 h, dîner ensuite).
- En bas de l'onglet, **Plus d'idées** ouvre une recherche dans la base anglaise TheMealDB (section 7).
- Sous la liste, **Vidéos de recettes** montre des vidéos pour l'ingrédient cherché (section 4 bis).

## 4 bis. Vidéos de recettes (V13)

- **Choisis un ingrédient** dans la liste de boutons (poulet, lentilles, courgette, skyr…) ou **tape-le** dans la recherche de l'onglet : le site affiche jusqu'à 10 vidéos de recettes en français trouvées sur YouTube. Les vidéos sont mises à jour chaque jour.
- Clique sur une miniature pour **lire la vidéo** sur la page.
- Les boutons **Voir plus sur YouTube**, **Voir plus sur TikTok** et **Voir plus sur Marmiton** ouvrent la recherche « recette + ingrédient » sur ces sites, dans un nouvel onglet. Ils marchent aussi pour un ingrédient absent de la liste (ex. « lasagnes »).
- Certaines vidéos affichent des calories, protéines et sucres marqués **estimation automatique** : les ingrédients ont été lus dans la description de la vidéo par un outil d'IA (Gemini), puis les valeurs calculées avec la table Ciqual. Ouvre « Ingrédients lus dans la description » pour vérifier. Ces chiffres peuvent être faux : vérifie avant de les reporter dans ton journal.

## 5. Choisir une recette avec la boussole des envies (V17)

Onglet **Recettes**, bouton **Boussole des envies** (à côté de « Liste »). Elle remplace la carte des envies de la V11.

- La boussole a deux axes : **frais** à gauche, **gourmand** à droite ; **énergie & boost** en haut, **doux & cocooning** en bas. Chaque point est une recette.
- **Glisse le palet** (ou touche un endroit de la boussole) : les recettes à droite se classent par **affinité** (proximité avec le palet). Les 3 premières sont reliées au palet et colorées en terracotta.
- **Les 4 zones** (Vitalité fraîche, Boost gourmand, Pause légère, Soirée cocooning) placent le palet en un geste ; toucher un point le place sur la recette.
- **🎲 Lancer la roulette** fait sauter le palet puis l'arrête sur une recette au hasard.
- Au clavier : sélectionne le palet (Tab) et déplace-le avec les flèches.
- Les filtres du haut (rapide, protéines, végé, sucres, budget) et la recherche s'appliquent : les recettes exclues sont estompées.
- Sur chaque carte : **🎙️** lance le mode Cuisine vocal, **+ Ajouter** note une portion au journal.

Comment les recettes sont placées : à partir de leurs valeurs, comparées à celles des autres recettes. Frais → gourmand : calories d'une portion et part des lipides. Énergie → cocooning : plus de protéines et une préparation rapide tirent vers l'énergie ; plus de sucres ou une préparation longue vers le cocooning. C'est un repère pour choisir, pas une mesure exacte.

```mermaid
flowchart LR
    P["Palet glissé, zone,<br/>point ou roulette"] --> D["Distance à chaque recette"]
    F["Filtres et recherche"] --> D
    D --> A["Recettes classées<br/>par affinité (top 3 reliés)"]
    A --> C["🎙️ Mode Cuisine vocal"]
    A --> J["+ Ajouter au journal"]
```

## 6. Cuisiner une recette pas à pas, à la voix

Ouvre une fiche recette et touche **Lancer le Mode Cuisine** (ou **🎙️** sur une carte de la boussole). La recette s'affiche une étape à la fois, et le site la lit à voix haute : les ingrédients d'abord, puis chaque étape.

Depuis la V17 : les **points** en haut à droite permettent d'aller directement à une étape ; l'encart **Pour cette étape** montre les ingrédients cités dans l'étape, avec leur quantité ; le **minuteur** se règle tout seul quand l'étape donne une durée ; **🔊 Lire l'étape** relit l'étape ; la **vitesse de la voix** se règle (0,9×, 1×, 1,15×) et la case **Lecture auto** choisit si chaque étape est lue automatiquement ; les boutons **Tester sans micro** envoient les mêmes commandes que la voix (utile pour une démonstration ou un navigateur sans micro).

Depuis la V9, la voix est la même sur tous les appareils (voix Piper enregistrée dans des fichiers audio) ; la voix utilisée est indiquée en bas de l'écran. Si un texte n'a pas de fichier audio, le site utilise la voix du navigateur.

- **Sans les mains** : clique une fois sur **Activer le micro** et autorise-le. Dis ensuite :

| Tu dis | Effet |
|---|---|
| « suivant », « après », « continue » | Étape suivante |
| « précédent », « retour », « reviens » | Étape précédente |
| « répète », « encore » | Relit l'étape |
| « stop », « arrête », « pause » | Coupe la lecture et met le minuteur en pause |
| « ingrédients » | Lit les ingrédients de l'étape (sinon revient à la liste) |
| « minuteur », « chrono » | Démarre ou met en pause le minuteur |
| « ferme », « quitte » | Quitte le mode cuisine |

- Pendant que le site parle, seul « stop » est écouté (le micro entend aussi la voix du site). Attends la fin de la lecture pour dire « suivant ».
- **Avec les mains** : boutons Précédent / Étape suivante, ou flèches ← → du clavier ; Échap pour quitter. Décocher **Lecture auto** coupe la lecture automatique.
- À la dernière étape, le bouton **Ajouter 1 portion au journal** l'enregistre dans le repas choisi, avec ses calories et ses macros.
- L'écran reste allumé pendant la recette quand le navigateur le permet.

```mermaid
stateDiagram-v2
    [*] --> Ingredients: Cuisiner
    Ingredients --> Etape1: « suivant »
    Etape1 --> Etape2: « suivant »
    Etape2 --> Etape1: « précédent »
    Etape2 --> Etape2: « répète »
    Etape2 --> Fin: « suivant » (dernière étape)
    Fin --> [*]: Ajouter au journal / « ferme »
    Etape1 --> Etape1: « ingrédients » (ceux de l'étape)
```

> Les commandes vocales marchent dans Chrome, Edge et Safari, pas dans Firefox (la lecture à voix haute et les boutons, si). Le micro ne fonctionne que sur le site en ligne (https) ou en local (`localhost`).

## 7. Faire ses courses (onglet Courses, V14)

- Dans une fiche recette ou sur une carte, **+ Courses** envoie les ingrédients dans la liste, pour le nombre de personnes choisi. Les ingrédients communs à plusieurs recettes sont additionnés.
- La liste est rangée **par rayon** (fruits et légumes, frais, viandes-poissons-œufs, épicerie, boulangerie et divers). Touche un article pour le cocher.
- En haut : la progression du panier, les **recettes incluses** (− / + pour changer le nombre de personnes, ✕ pour retirer une recette) et le **Mode magasin** (cases et textes plus grands).
- **Déjà dans mes placards** : coche ce que tu as déjà (huile, sel et poivre, épices, ail et oignon…) pour le masquer de la liste.
- **Ajouter un article** libre (ex. « citrons », « 250 g ») dans le rayon de ton choix. **Retirer les cochés** vide ce qui est déjà dans le panier.

## 7 ter. Planifier sa semaine (onglet Semaine, V16)

- Chaque jour a deux cases, **Déjeuner** et **Dîner**. Touche « + Planifier un repas » pour choisir une recette (recherche et filtres « Prêt en 15 min », « Riche en protéines », « Végé » ; « Toutes » montre aussi les collations).
- **✨ Remplir les cases vides** tire au sort des recettes de repas qui ne sont pas déjà dans la semaine. ↻ change la recette d'une case, × la retire.
- **− / +** règle le nombre de personnes (utilisé pour les quantités des courses). **⧉** recopie le repas au lendemain (pratique pour cuisiner une fois pour deux jours).
- **✓ Noter** ajoute une portion au journal **du jour prévu**, dans le bon repas.
- **🛒 Envoyer la semaine aux courses** met tous les ingrédients de la semaine dans la liste (un nouvel envoi remplace le précédent ; × sur « Semaine… » dans Courses pour la retirer).
- Depuis une fiche recette ou le vide-frigo, **📅 Planifier** choisit le jour (14 jours à venir) et le repas ; le site propose la première case libre.
- Le résumé donne la moyenne des repas prévus par jour planifié (petit-déjeuner et collations non comptés). En mode Zen, seul le nombre de repas est affiché.

```mermaid
flowchart LR
    A["Case vide"] --> B["Choisir une recette<br/>ou Remplir les cases vides"]
    B --> C["Case remplie<br/>personnes, ⧉, ↻, ×"]
    C --> D["✓ Noter<br/>journal du jour prévu"]
    C --> E["🛒 Semaine<br/>aux courses"]
```

## 7 quater. Que cuisiner avec ce que j'ai ? (onglet Frigo, V16)

1. Touche les ingrédients que tu as (légumes et fruits, protéines, féculents et crèmerie). Le champ « Filtrer » aide à les retrouver ; les boutons « Les basiques », « Frigo de fin de semaine », « Express œufs & pâtes » en cochent plusieurs d'un coup.
2. Le sel, le poivre, l'huile, les épices, les condiments, la farine, le sucre… sont toujours comptés comme disponibles, ainsi que ce que tu as coché dans **Courses › Déjà dans mes placards**.
3. **Faisable tout de suite** : il ne manque rien. **À 1 ou 2 ingrédients près** : la carte indique ce qui manque ; **🛒 Manquants** les ajoute à la liste de courses.
4. Touche une carte pour ouvrir la fiche, ou **📅 Planifier** pour la mettre dans ta semaine.

Ta sélection est gardée dans le navigateur pour la prochaine visite.

## 7 bis. Plus d'idées (recettes en anglais, jusqu'à la V13)

En bas de l'onglet **Recettes**, ouvre **Plus d'idées** et indique des ingrédients séparés par des virgules (ex. « poulet, riz ») : le site cherche des recettes dans la base TheMealDB (en anglais, sans valeurs nutritionnelles ; tu saisis les calories de ta portion pour l'ajouter au journal). Les filtres ne s'appliquent pas à ces recettes.

## 8. Où sont mes données ?

Tout est enregistré **dans ton navigateur** (localStorage) : il n'y a pas de compte. Conséquences :

- tes données ne passent pas d'un ordinateur ou d'un navigateur à l'autre ;
- vider les données du site dans le navigateur efface le journal ;
- le bouton **Effacer toutes mes données** (onglet Profil) vide le journal, et depuis la V14 les favoris et la liste de courses (depuis la V16, aussi le semainier et le frigo).

## Questions fréquentes

| Problème | Solution |
|---|---|
| « Erreur de connexion à Open Food Facts » | Vérifie ta connexion, puis réessaie : le service public est parfois lent ou indisponible. |
| Un produit n'a pas de calories | Il n'est pas affiché : la fiche Open Food Facts est incomplète. Essaie un autre produit. |
| Le bouton « Utiliser comme objectif » est grisé | Une valeur du profil est hors limites (âge 15–100 ans, poids 30–300 kg, taille 120–230 cm). |
| Mon historique est vide | Les données sont propres à chaque navigateur : utilise celui où tu as rempli ton journal. |
| Je ne vois plus les calories | Le **mode Zen** est activé : touche l'interrupteur 🌿 en haut, ou « Réafficher les chiffres ». |
| L'extrait vidéo ne se lance pas en mode Cuisine | Le navigateur bloque parfois la lecture automatique : touche la vidéo. Elle est sans le son pour laisser la voix lire l'étape. |
| Le bouton « Activer les commandes vocales » n'apparaît pas | Le navigateur ne gère pas la reconnaissance vocale (Firefox) : utilise Chrome, Edge ou Safari. |
| « Micro refusé » | Autorise le micro pour le site (icône à gauche de l'adresse), puis réactive les commandes vocales. |
| « Accès à la caméra refusé » | Autorise la caméra pour le site (icône à gauche de l'adresse), puis clique à nouveau sur Scanner. |
| Le scan ne lit pas le code | Éclaire bien l'emballage, tiens le téléphone à 10–20 cm et le code bien droit dans le cadre ; sinon tape les chiffres. |
| Aucune vidéo pour mon ingrédient | Il n'est pas dans la liste des ingrédients suivis : utilise les boutons « Voir plus » vers YouTube, TikTok ou Marmiton. |
| Le site ne parle pas | Vérifie le volume et la case « Lire les étapes à voix haute » ; sur iPhone, le mode silencieux coupe la voix. |

Les valeurs affichées sont des **estimations indicatives**, pas un avis médical ni diététique.
