"""Moteur « Vidéos de recettes » : pour une liste d'ingrédients courants, cherche sur YouTube
des vidéos de recettes en français et, si une clé Gemini est fournie, estime leurs valeurs
nutritionnelles à partir de la description de la vidéo et de la table Ciqual.

Fichiers produits (lus par la page) :
  videos.json       ingrédient -> 10 vidéos (identifiant, titre, chaîne, miniature, date)
  estimations.json  identifiant de vidéo -> estimation (ingrédients reconnus, valeurs pour 100 g
                    et par portion) ; une vidéo n'est analysée qu'une fois (cache).

Usage :
  - sur GitHub : workflow « Vidéos par ingrédient » (tous les jours et à la demande), avec les
    secrets YOUTUBE_API_KEY (obligatoire) et GEMINI_API_KEY (facultatif) ;
  - en local : YOUTUBE_API_KEY=... [GEMINI_API_KEY=...] python scripts/videos_ingredients.py

Quota YouTube : 1 recherche (100 unités) par ingrédient + quelques unités pour les détails,
soit environ 5 000 unités pour 50 ingrédients (quota gratuit : 10 000 par jour).
Gemini : au plus MAX_ESTIMATIONS appels par exécution (variable d'environnement), seulement
pour les descriptions qui contiennent des quantités ; les autres sont marquées « sans_quantites ».
Les valeurs obtenues sont des ESTIMATIONS automatiques, affichées comme telles sur le site.
"""
import datetime
import html
import json
import os
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

RECHERCHE = "https://www.googleapis.com/youtube/v3/search"
VIDEOS = "https://www.googleapis.com/youtube/v3/videos"
GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{modele}:generateContent"
PAR_INGREDIENT = 10
TITRES_EXCLUS = ("pendant", "jours", "defi", "challenge", "resultat", "test ", "asmr", "mukbang")

# clé, nom affiché, mots dont l'un doit figurer dans le titre (sans accents)
INGREDIENTS = [
    ("poulet", "Poulet", ["poulet"]), ("dinde", "Dinde", ["dinde"]), ("boeuf_hache", "Bœuf haché", ["hache", "boulette", "bolognaise", "burger"]),
    ("jambon", "Jambon", ["jambon"]), ("saumon", "Saumon", ["saumon"]), ("thon", "Thon", ["thon"]),
    ("cabillaud", "Cabillaud", ["cabillaud", "poisson blanc"]), ("crevettes", "Crevettes", ["crevette"]), ("oeufs", "Œufs", ["oeuf", "omelette"]),
    ("tofu", "Tofu", ["tofu"]), ("lentilles", "Lentilles", ["lentille"]), ("pois_chiches", "Pois chiches", ["pois chiche", "houmous"]),
    ("haricots_rouges", "Haricots rouges", ["haricot rouge", "chili"]), ("quinoa", "Quinoa", ["quinoa"]), ("riz", "Riz", ["riz"]),
    ("pates", "Pâtes", ["pates", "spaghetti", "penne", "tagliatelle"]), ("pommes_de_terre", "Pommes de terre", ["pomme de terre", "pommes de terre", "patate"]),
    ("patate_douce", "Patate douce", ["patate douce"]), ("courgette", "Courgette", ["courgette"]), ("brocoli", "Brocoli", ["brocoli"]),
    ("epinards", "Épinards", ["epinard"]), ("carottes", "Carottes", ["carotte"]), ("tomates", "Tomates", ["tomate"]),
    ("poivron", "Poivron", ["poivron"]), ("aubergine", "Aubergine", ["aubergine"]), ("champignons", "Champignons", ["champignon"]),
    ("chou_fleur", "Chou-fleur", ["chou-fleur", "chou fleur"]), ("avocat", "Avocat", ["avocat", "guacamole"]), ("butternut", "Butternut", ["butternut", "courge"]),
    ("haricots_verts", "Haricots verts", ["haricot vert", "haricots verts"]), ("petits_pois", "Petits pois", ["petits pois", "petit pois"]),
    ("fromage_blanc", "Fromage blanc", ["fromage blanc"]), ("skyr", "Skyr", ["skyr"]), ("yaourt_grec", "Yaourt grec", ["yaourt grec", "yaourt a la grecque"]),
    ("cottage_cheese", "Cottage cheese", ["cottage"]), ("mozzarella", "Mozzarella", ["mozzarella"]), ("feta", "Feta", ["feta"]),
    ("flocons_avoine", "Flocons d'avoine", ["avoine", "porridge", "overnight"]), ("banane", "Banane", ["banane"]), ("pomme", "Pomme", ["pomme"]),
    ("fraises", "Fraises", ["fraise"]), ("fruits_rouges", "Fruits rouges", ["fruits rouges", "myrtille", "framboise"]), ("chocolat", "Chocolat", ["chocolat"]),
    ("beurre_cacahuete", "Beurre de cacahuète", ["cacahuete", "peanut"]), ("noix_de_coco", "Noix de coco", ["coco"]), ("citron", "Citron", ["citron"]),
    ("semoule", "Semoule", ["semoule", "couscous", "taboule"]), ("lait_de_coco", "Lait de coco", ["lait de coco", "curry"]),
    ("pain_complet", "Pain complet", ["pain", "tartine", "toast", "sandwich"]), ("whey", "Protéine en poudre", ["proteine", "whey", "protein"]),
]


def sans_accent(t):
    return unicodedata.normalize("NFD", str(t).replace("œ", "oe").replace("Œ", "Oe")).encode("ascii", "ignore").decode().lower()


def appel_json(url, corps=None, entetes=None, delai=30):
    req = urllib.request.Request(url, data=json.dumps(corps).encode() if corps is not None else None,
                                 headers={"Content-Type": "application/json", **(entetes or {})})
    with urllib.request.urlopen(req, timeout=delai) as r:
        return json.load(r)


# ---------- YouTube ----------

def chercher_videos(cle, ing):
    cle_ing, nom, mots = ing
    params = {"part": "snippet", "type": "video", "maxResults": 25, "q": "recette " + nom.lower(),
              "relevanceLanguage": "fr", "regionCode": "FR", "safeSearch": "strict", "videoEmbeddable": "true", "key": cle}
    data = appel_json(RECHERCHE + "?" + urllib.parse.urlencode(params))
    retenues = []
    for it in data.get("items", []):
        s = it["snippet"]
        titre = html.unescape(s.get("title", ""))
        t = sans_accent(titre)
        if any(x in t for x in TITRES_EXCLUS) or not any(m in t for m in mots):
            continue
        th = s.get("thumbnails", {})
        retenues.append({"id": it["id"]["videoId"], "titre": titre, "chaine": html.unescape(s.get("channelTitle", "")),
                         "image": (th.get("high") or th.get("medium") or th.get("default") or {}).get("url", ""),
                         "date": s.get("publishedAt", "")[:10]})
    return retenues


def details_videos(cle, ids):
    """Description complète et langue des vidéos (1 unité par lot de 50)."""
    out = {}
    for i in range(0, len(ids), 50):
        params = {"part": "snippet", "id": ",".join(ids[i:i + 50]), "key": cle}
        for it in appel_json(VIDEOS + "?" + urllib.parse.urlencode(params)).get("items", []):
            s = it["snippet"]
            out[it["id"]] = {"description": s.get("description", ""),
                             "langue": (s.get("defaultAudioLanguage") or s.get("defaultLanguage") or "").lower()}
    return out


# ---------- Ciqual ----------

MOTS_VIDES = {"de", "du", "des", "la", "le", "les", "au", "aux", "a", "et", "en", "pour", "avec", "bio", "un", "une", "petit", "gros", "grosse"}
ETATS = {"cru", "crue", "cuit", "cuite", "cuits", "cuites"}
# Variantes à éviter sauf si la vidéo les nomme (sinon « chocolat noir » donnerait « chocolat noir fourré praliné »)
PARTICULIERS = {"fourre", "praline", "plantain", "edulcorant", "surgele", "seche", "sec", "lyophilise", "deshydrate", "poudre",
                "nourrisson", "age", "concentre", "allege", "leger", "aromatise", "sucre", "sale", "fume", "pane", "appertise"}
# Aliments courants : nom générique -> nom exact dans Ciqual (complété par les ingrédients de recettes.json)
COURANTS = {
    "creme fraiche": "Crème 30% MG, épaisse, rayon frais", "creme": "Crème 30% MG, fluide, UHT",
    "banane": "Banane, chair sans peau, crue", "chocolat noir": "Chocolat noir 70 % de cacao environ, de dégustation, tablette",
    "chocolat": "Chocolat noir 50 % de cacao environ, tablette", "sucre": "Sucre blanc", "beurre": "Beurre à 80% MG minimum, doux",
    "lait": "Lait demi-écrémé, UHT", "pois chiche": "Pois chiche, bouilli/cuit à l'eau", "courgette": "Courgette, chair et peau, crue",
    "oeuf": "Oeuf cru", "farine": "Farine de blé tendre ou froment T65", "huile": "Huile d'olive vierge extra", "oignon": "Oignon, cru",
    "pates": "Pâtes sèches, standard, crues", "spaghetti": "Pâtes sèches, standard, crues", "penne": "Pâtes sèches, standard, crues",
    "tagliatelle": "Pâtes sèches, standard, crues", "macaroni": "Pâtes sèches, standard, crues",
    "jambon": "Jambon cuit, supérieur", "jambon cru": "Jambon cru", "viande hachee": "Boeuf, steak haché 15% MG cru",
    "boeuf hache": "Boeuf, steak haché 15% MG cru", "steak hache": "Boeuf, steak haché 15% MG cru",
    "marron": "Châtaigne ou marron, appertisé", "chataigne": "Châtaigne ou marron, appertisé",
    "graine soja": "Soja, graine entière", "soja jaune": "Soja, graine entière", "maizena": "Amidon de maïs ou fécule de maïs",
    "fecule mais": "Amidon de maïs ou fécule de maïs", "pousse soja": "Graine germée de haricot mungo ou pousse de \"soja\", crue",
    "lait soja": "Boisson au soja, nature, enrichie en calcium, préemballée", "boisson soja": "Boisson au soja, nature, enrichie en calcium, préemballée",
    "bouillon": "Bouillon de légumes, déshydraté reconstitué", "bouillon legume": "Bouillon de légumes, déshydraté reconstitué",
    "bouillon volaille": "Bouillon de volaille, déshydraté reconstitué", "bouillon poulet": "Bouillon de volaille, déshydraté reconstitué",
    "bouillon boeuf": "Bouillon de boeuf, déshydraté reconstitué",
    "creme liquide": "Crème 30% MG, fluide, UHT", "creme fluide": "Crème 30% MG, fluide, UHT", "creme entiere": "Crème 30% MG, fluide, UHT",
    "vin blanc": "Vin blanc sec", "vin rouge": "Vin rouge", "lait entier": "Lait entier, UHT", "lait ecreme": "Lait écrémé, UHT",
    "lait amande": "Boisson à l'amande, préemballée (aliment moyen)", "lait avoine": "Boisson à l'avoine, nature, sans sucres ajoutés, non enrichie, préemballée",
}
# Mots de découpe ou de forme : ils ne disent pas quel aliment c'est (« pavé de saumon » = saumon)
COUPES = {"pave", "filet", "dos", "morceau", "tranche", "escalope", "cube", "rondelle", "gousse", "branche", "brin",
          "feuille", "entier", "entiere", "piece", "noisette", "pincee", "zeste"}
# Aromates et assaisonnements : masse négligeable, comptés à 0 kcal (pas de correspondance hasardeuse)
AROMATES = {"bouquet", "garni", "laurier", "thym", "romarin", "girofle", "sel", "poivre", "eau", "glacon", "muscade", "cannelle"}


def mots(t):
    """Mots significatifs, sans accents ni pluriel simple."""
    out = []
    for m in re.findall(r"[a-z]+", sans_accent(t)):
        if len(m) > 3 and m[-1] in "sx" and not m.endswith("ss"):
            m = m[:-1]
        if len(m) >= 2 and m not in MOTS_VIDES:
            out.append(m)
    return out


def charger_ciqual():
    d = json.load(open("aliments.json", encoding="utf-8"))["aliments"]
    aliments = [a for a in d if a[3] is not None]
    par_nom = {a[1]: a for a in aliments}
    par_code = {a[0]: a for a in aliments}
    refs = {}
    for cle, nom in COURANTS.items():
        if nom in par_nom:
            refs[" ".join(mots(cle))] = par_nom[nom]
        else:
            print("Attention : nom Ciqual introuvable pour", cle, "->", nom)
    try:
        for ing in json.load(open("recettes.json", encoding="utf-8"))["ingredients"].values():
            if ing.get("ciqual") in par_code:
                refs.setdefault(" ".join(m for m in mots(ing["nom"]) if m not in ETATS), par_code[ing["ciqual"]])
    except (FileNotFoundError, KeyError):
        pass
    return {"aliments": [(a, mots(a[1])) for a in aliments], "refs": [(set(k.split()), a) for k, a in refs.items() if k]}


def trouver_ciqual(nom, ciqual):
    """Aliment Ciqual le plus proche du nom donné par Gemini (None si rien de fiable)."""
    q = mots(nom)
    if not q:
        return None
    qs = set(q)
    if qs & AROMATES and len(qs - AROMATES) <= 1:
        return "aromate"
    # 1. Aliment courant dont tous les mots sont dans le nom (le plus précis gagne)
    #    (et seulement si le nom Ciqual couvre aussi les autres mots : « lait de coco » n'est pas « lait »)
    refs = [(len(k), a) for k, a in ciqual["refs"] if k <= qs and not (qs - ETATS - COUPES - k - set(mots(a[1])))]
    if refs:
        return max(refs, key=lambda x: x[0])[1]
    # 2. Recherche par mots dans toute la table : au moins un mot en commun ;
    #    on préfère un aliment dont le nom commence par un mot cherché (« blanc de poireau » -> Poireau)
    cru = not (qs & {"cuit", "cuite", "cuits", "cuites"})
    coupes = qs & COUPES
    q = [m for m in q if m not in COUPES] or q
    qs = set(q)
    meilleur, score_min = None, None
    for a, w in ciqual["aliments"]:
        ws = set(w)
        if not (ws & (qs - ETATS)):
            continue
        manquants = len([m for m in q if m not in ws and m not in ETATS])
        particuliers = len((ws & PARTICULIERS) - qs)
        etat = 0 if (cru and ws & {"cru", "crue"}) or (not cru and ws & {"cuit", "cuite"}) else 1
        # « filet de poulet » : à égalité, on préfère un nom Ciqual qui contient aussi « filet »
        score = (manquants, -len(ws & coupes), particuliers, 0 if w[0] in qs else 1, 0 if w[0] == q[0] else 1, etat, len(w))
        if score_min is None or score < score_min:
            meilleur, score_min = a, score
    # Trop de mots non retrouvés : on préfère ne rien proposer
    if meilleur is None or score_min[0] > len(q) // 2:
        return None
    return meilleur


# ---------- Gemini ----------

SCHEMA = {
    "type": "object",
    "properties": {
        "portions": {"type": "integer", "description": "Nombre de portions indiqué, 0 s'il n'est pas indiqué."},
        "ingredients": {"type": "array", "items": {"type": "object", "properties": {
            "nom": {"type": "string", "description": "Nom générique de l'aliment en français, comme dans une table nutritionnelle (ex. « blanc de poulet cru », « riz cru », « huile d'olive »)."},
            "grammes": {"type": "number", "description": "Quantité convertie en grammes (1 œuf = 50 g, 1 c. à soupe d'huile = 10 g, 1 c. à soupe de sucre = 12 g, 1 c. à café = 5 g, 1 verre de lait = 200 g…), 0 si impossible."}},
            "required": ["nom", "grammes"]}},
        "liste_trouvee": {"type": "boolean", "description": "true si la description contient vraiment une liste d'ingrédients."}},
    "required": ["portions", "ingredients", "liste_trouvee"],
}
CONSIGNE = ("Voici la description d'une vidéo YouTube de recette. Extrais la liste des ingrédients avec leurs quantités "
            "converties en grammes et le nombre de portions. N'invente rien : si la description ne donne pas de liste "
            "d'ingrédients, réponds liste_trouvee=false et une liste vide. Ignore le sel, le poivre et l'eau.\n\nDescription :\n")


def raison(e):
    """Message d'erreur renvoyé par l'API (sans la clé), pour comprendre un refus."""
    try:
        err = json.loads(e.read().decode("utf-8", "replace")).get("error", {})
        motif = (err.get("errors") or [{}])[0].get("reason") or err.get("status") or ""
        return f"{motif} : {err.get('message', '')}"[:300]
    except Exception:
        return ""


FORMAT_GEMINI = ["nouveau"]   # passe à « ancien » si l'API refuse responseFormat


# Modèles essayés dans l'ordre : si le premier est surchargé (503) ou inconnu (404), on passe au suivant
MODELES_SECOURS = ["gemini-3.6-flash", "gemini-3.5-flash-lite"]
MODELE_ACTIF = []


def appel_gemini(cle, modele, corps):
    """Appel avec 2 nouvelles tentatives par modèle si Gemini est surchargé, puis modèle de secours."""
    if not MODELE_ACTIF:
        MODELE_ACTIF.extend([modele] + [m for m in MODELES_SECOURS if m != modele])
    while True:
        m = MODELE_ACTIF[0]
        changer = False
        for essai in range(3):
            try:
                return appel_json(GEMINI.format(modele=m), corps, {"x-goog-api-key": cle}, delai=90), m
            except urllib.error.HTTPError as e:
                if e.code in (500, 503) and essai < 2:
                    attente = 15 * (essai + 1)
                    print(f"Gemini {m} surchargé ({e.code}), nouvel essai dans {attente} s")
                    time.sleep(attente)
                    continue
                if e.code in (404, 500, 503) and len(MODELE_ACTIF) > 1:
                    print(f"Gemini {m} indisponible ({e.code}) : passage à {MODELE_ACTIF[1]}")
                    changer = True
                    break
                raise
            except (TimeoutError, urllib.error.URLError) as e:
                # Pas de réponse en 90 s : modèle saturé, on passe au suivant
                if len(MODELE_ACTIF) > 1:
                    print(f"Gemini {m} ne répond pas ({e}) : passage à {MODELE_ACTIF[1]}")
                    changer = True
                    break
                raise
        if not changer:
            raise RuntimeError("Gemini : aucune réponse")
        MODELE_ACTIF.pop(0)


def extraire_gemini(cle, modele, description):
    texte_demande = {"contents": [{"parts": [{"text": CONSIGNE + description[:6000]}]}]}
    nouveau = {"responseFormat": {"text": {"mimeType": "APPLICATION_JSON", "schema": SCHEMA}}, "temperature": 0}
    ancien = {"responseMimeType": "application/json", "responseJsonSchema": SCHEMA, "temperature": 0}
    if FORMAT_GEMINI[0] == "nouveau":
        try:
            rep, modele = appel_gemini(cle, modele, {**texte_demande, "generationConfig": nouveau})
        except urllib.error.HTTPError as e:
            if e.code != 400:
                raise
            print("Format responseFormat refusé, passage à l'ancien format :", raison(e))
            FORMAT_GEMINI[0] = "ancien"
    if FORMAT_GEMINI[0] == "ancien":
        rep, modele = appel_gemini(cle, modele, {**texte_demande, "generationConfig": ancien})
    texte = "".join(p.get("text", "") for p in rep["candidates"][0]["content"]["parts"])
    texte = re.sub(r"^```(json)?|```$", "", texte.strip()).strip()
    return json.loads(texte), modele


def estimer(extraction, ciqual):
    """Valeurs pour 100 g et par portion à partir des ingrédients extraits ; None si trop incomplet."""
    if not extraction.get("liste_trouvee") or not extraction.get("ingredients"):
        return {"statut": "sans_liste"}
    lignes, total_g, connu_g = [], 0.0, 0.0
    tot = {"kcal": 0, "p": 0, "c": 0, "f": 0, "s": 0}
    for ing in extraction["ingredients"]:
        g = ing.get("grammes")
        if not g or g <= 0:
            lignes.append({"nom": ing["nom"], "g": None, "ciqual": None})
            continue
        a = trouver_ciqual(ing["nom"], ciqual)
        if a == "aromate":
            lignes.append({"nom": ing["nom"], "g": round(g), "ciqual": None, "nom_ciqual": "aromate (négligé)"})
            continue
        total_g += g
        lignes.append({"nom": ing["nom"], "g": round(g), "ciqual": a[0] if a else None, "nom_ciqual": a[1] if a else None})
        if a:
            connu_g += g
            for k, i in (("kcal", 3), ("p", 4), ("c", 5), ("f", 6), ("s", 7)):
                tot[k] += (a[i] or 0) * g / 100
    sans_quantite = sum(1 for l in lignes if l["g"] is None)
    if total_g < 100 or connu_g / total_g < 0.85 or sans_quantite > max(1, len(lignes) // 4):
        return {"statut": "incomplet", "ingredients": lignes, "portions": extraction.get("portions")}
    # Valeurs ramenées à la masse reconnue (les ingrédients non reconnus pèsent moins de 15 %)
    cent = {k: round(v / connu_g * 100, 1) for k, v in tot.items()}
    portions = extraction.get("portions")
    portion = {k: round(v / portions, 1) for k, v in tot.items()} if portions and portions > 0 else None
    return {"statut": "ok", "ingredients": lignes, "portions": portions, "pour_100g": cent, "par_portion": portion}


# ---------- Programme ----------

def recalculer(cache, ciqual):
    """Refait le calcul des estimations déjà extraites (sans rappeler Gemini), avec la correspondance Ciqual actuelle."""
    for k, x in list(cache["videos"].items()):
        if x.get("statut") in ("ok", "incomplet") and x.get("ingredients"):
            extraction = {"liste_trouvee": True, "portions": x.get("portions"),
                          "ingredients": [{"nom": i["nom"], "grammes": i.get("g")} for i in x["ingredients"]]}
            nouveau = estimer(extraction, ciqual)
            nouveau.update({c: x[c] for c in ("modele", "date") if c in x})
            cache["videos"][k] = nouveau


def main():
    cle_yt = os.environ.get("YOUTUBE_API_KEY")
    if not cle_yt:
        sys.exit("Définis la variable d'environnement YOUTUBE_API_KEY (secret du dépôt sur GitHub).")
    cle_gemini = os.environ.get("GEMINI_API_KEY", "")
    modele = os.environ.get("GEMINI_MODELE") or "gemini-3.8-flash"
    max_estim = int(os.environ.get("MAX_ESTIMATIONS") or 60)

    seulement_estim = os.environ.get("SEULEMENT_ESTIMATIONS", "").lower() in ("true", "1", "oui")

    # Vidéos de la dernière exécution : gardées pour les ingrédients qui ne sont pas rafraîchis
    try:
        ancien = json.load(open("videos.json", encoding="utf-8"))
    except FileNotFoundError:
        ancien = {"genere": "", "ingredients": {}}
    resultat = {"genere": datetime.date.today().isoformat(),
                "source": "YouTube Data API v3 (recherche « recette + ingrédient », en français)", "ingredients": {}}
    nouveaux = set()
    if seulement_estim:
        print("Estimations seulement : pas de nouvelle recherche YouTube.")
        resultat = ancien
    else:
        for ing in INGREDIENTS:
            try:
                liste = chercher_videos(cle_yt, ing)
            except urllib.error.HTTPError as e:
                print("Erreur HTTP", e.code, "pendant la recherche - arrêt :", raison(e))
                print("Les ingrédients suivants gardent les vidéos de la dernière exécution.")
                break
            resultat["ingredients"][ing[0]] = {"nom": ing[1], "videos": liste}
            nouveaux.add(ing[0])
        if not nouveaux:
            print("Aucune recherche n'a abouti : on garde les vidéos de la dernière exécution.")
            resultat = ancien
        else:
            for ing in INGREDIENTS:
                if ing[0] not in resultat["ingredients"] and ing[0] in ancien["ingredients"]:
                    resultat["ingredients"][ing[0]] = ancien["ingredients"][ing[0]]
    if not resultat["ingredients"]:
        sys.exit("Pas de vidéos : videos.json n'est pas créé.")
    # Détails (langue, description) : 1 unité de quota par lot de 50 vidéos
    ids = sorted({v["id"] for e in resultat["ingredients"].values() for v in e["videos"]})
    try:
        details = details_videos(cle_yt, ids) if ids else {}
    except urllib.error.HTTPError as e:
        print("Erreur HTTP", e.code, "pendant la lecture des descriptions :", raison(e))
        details = {}
    for k, e in resultat["ingredients"].items():
        if k in nouveaux:   # vidéos non françaises écartées (seulement pour les nouvelles recherches)
            e["videos"] = [v for v in e["videos"] if not details.get(v["id"], {}).get("langue") or details[v["id"]]["langue"].startswith("fr")][:PAR_INGREDIENT]
        print(f"{e['nom']:22} {len(e['videos'])} vidéo(s){'' if k in nouveaux or seulement_estim else ' (dernière exécution)'}")
    json.dump(resultat, open("videos.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))

    # Estimations nutritionnelles (facultatif)
    try:
        cache = json.load(open("estimations.json", encoding="utf-8"))
    except FileNotFoundError:
        cache = {"methode": "Ingrédients extraits de la description de la vidéo par Gemini, valeurs calculées avec la table Ciqual (ANSES). Estimation automatique.", "videos": {}}
    if not cle_gemini:
        print("Pas de GEMINI_API_KEY : pas d'estimation nutritionnelle cette fois.")
    else:
        ciqual = charger_ciqual()
        recalculer(cache, ciqual)
        faits = 0
        for e in resultat["ingredients"].values():
            for v in e["videos"]:
                if v["id"] in cache["videos"] or faits >= max_estim:
                    continue
                desc = details.get(v["id"], {}).get("description", "")
                # Pas de quantités dans la description : inutile d'appeler Gemini
                if not re.search(r"\d+\s*(g|gr|kg|ml|cl|l)\b|\d+\s*(oeufs?|œufs?)", desc, re.I):
                    cache["videos"][v["id"]] = {"statut": "sans_quantites"}
                    continue
                try:
                    extraction, _ = extraire_gemini(cle_gemini, modele, desc)
                    est = estimer(extraction, ciqual)
                except urllib.error.HTTPError as err:
                    print("Gemini : erreur HTTP", err.code, "- arrêt des estimations pour cette fois :", raison(err))
                    break
                except (TimeoutError, urllib.error.URLError, OSError) as err:
                    # Réseau ou Gemini sans réponse : on enregistre ce qui est déjà fait et on reprendra demain
                    print("Gemini : pas de réponse (", err, ") - arrêt des estimations pour cette fois")
                    break
                except (KeyError, ValueError, json.JSONDecodeError) as err:
                    est = {"statut": "erreur", "detail": str(err)[:120]}
                est.update({"modele": MODELE_ACTIF[0] if MODELE_ACTIF else modele, "date": datetime.date.today().isoformat()})
                cache["videos"][v["id"]] = est
                faits += 1
                print("estimation", est["statut"], ":", v["titre"][:60])
                time.sleep(4)   # reste sous la limite de requêtes par minute du niveau gratuit
            else:
                continue
            break
        print(faits, "vidéo(s) analysée(s) par Gemini.")
    # Le cache ne garde que les vidéos encore affichées
    garder = {v["id"] for e in resultat["ingredients"].values() for v in e["videos"]}
    cache["videos"] = {k: v for k, v in cache["videos"].items() if k in garder}
    json.dump(cache, open("estimations.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(garder), "vidéos au total ;", sum(1 for v in cache["videos"].values() if v.get("statut") == "ok"), "avec estimation.")


if __name__ == "__main__":
    main()
