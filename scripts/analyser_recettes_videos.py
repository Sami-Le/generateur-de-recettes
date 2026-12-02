"""Recettes issues des vidéos : Gemini regarde des vidéos de videos.json (images et son) et en tire une
fiche recette complète, enregistrée dans recettes_videos.json :
  ingrédients et quantités (dites, écrites ou estimées à l'image), étapes avec leur moment dans la
  vidéo (début et fin en secondes, pour le mode Cuisiner), temps, portions, type de plat,
  valeurs nutritionnelles par portion calculées avec la table Ciqual.

Le fichier sert de cache : une vidéo n'est analysée qu'une fois. Les calculs Ciqual sont refaits à
chaque exécution (sans rappeler Gemini) pour profiter des corrections de correspondance.

Variables d'environnement : YOUTUBE_API_KEY et GEMINI_API_KEY (secrets du dépôt, jamais dans le code),
MAX_ANALYSES (20 par défaut), DUREE_MAX (480 secondes par défaut), GEMINI_MODELE (facultatif).
Lancé chaque jour par le workflow « Vidéos par ingrédient », après videos_ingredients.py.
"""
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
from videos_ingredients import VIDEOS, appel_json, raison, charger_ciqual, estimer  # noqa: E402

GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
MODELES = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
FICHIER = "recettes_videos.json"

SCHEMA = {
    "type": "object",
    "properties": {
        "est_une_recette": {"type": "boolean", "description": "true si la vidéo montre la préparation d'une recette (pas un vlog, un test de produit…)."},
        "nom": {"type": "string", "description": "Nom de la recette en français."},
        "type": {"type": "string", "enum": ["repas", "collation_salee", "collation_sucree"], "description": "Plat principal (repas), en-cas salé ou en-cas/dessert sucré."},
        "vegetarien": {"type": "boolean", "description": "true si la recette ne contient ni viande ni poisson ni fruits de mer."},
        "portions": {"type": "integer", "description": "Nombre de portions (estimé si non dit, 0 si impossible)."},
        "temps_min": {"type": "integer", "description": "Temps total de préparation et cuisson en minutes (0 si inconnu)."},
        "ingredients": {"type": "array", "items": {"type": "object", "properties": {
            "nom": {"type": "string", "description": "Nom générique de l'aliment, comme dans une table nutritionnelle (ex. « blanc de poulet cru »)."},
            "quantite_dite": {"type": "string", "description": "Quantité telle qu'elle est dite ou montrée (ex. « 2 c. à soupe »)."},
            "grammes": {"type": "number", "description": "Quantité convertie en grammes, 0 si impossible."},
            "source": {"type": "string", "enum": ["dit", "ecrit", "estime"], "description": "dit à l'oral, écrit à l'écran ou dans la description, ou estimé à l'image."}},
            "required": ["nom", "quantite_dite", "grammes", "source"]}},
        "etapes": {"type": "array", "items": {"type": "object", "properties": {
            "texte": {"type": "string", "description": "Consigne courte à l'impératif, en français."},
            "debut": {"type": "string", "description": "Moment où l'action commence dans la vidéo, MM:SS."},
            "fin": {"type": "string", "description": "Moment où l'action se termine, MM:SS."}},
            "required": ["texte", "debut", "fin"]}},
        "remarques": {"type": "string", "description": "Doutes éventuels (quantités devinées, passages non montrés…)."}},
    "required": ["est_une_recette", "nom", "type", "vegetarien", "portions", "temps_min", "ingredients", "etapes", "remarques"],
}
CONSIGNE = ("Regarde cette vidéo de recette en entier (images et son). Rédige la fiche recette en français : "
            "ingrédients avec quantités en grammes (1 œuf = 50 g, 1 c. à soupe d'huile = 10 g, 1 c. à café = 5 g…), "
            "et étapes dans l'ordre, chacune avec le moment exact (MM:SS) où l'action commence et se termine dans "
            "la vidéo. N'invente pas : si une quantité n'est ni dite ni écrite, estime-la à partir de l'image et "
            "indique source=estime. Ignore le sel, le poivre et l'eau. Si la vidéo présente plusieurs recettes, "
            "décris seulement la première.")


def secondes(mmss):
    """« 01:02 » ou « 1:02:03 » -> 62 ; None si illisible."""
    p = re.findall(r"\d+", str(mmss))
    if not p or len(p) > 3:
        return None
    s = 0
    for x in p:
        s = s * 60 + int(x)
    return s


def duree_s(iso):
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0) if m else 0


def durees(cle_yt, ids):
    out = {}
    for i in range(0, len(ids), 50):
        q = {"part": "contentDetails", "id": ",".join(ids[i:i + 50]), "key": cle_yt}
        for it in appel_json(VIDEOS + "?" + urllib.parse.urlencode(q)).get("items", []):
            out[it["id"]] = duree_s(it["contentDetails"]["duration"])
    return out


MODELE_ACTIF = []


def analyser(cle, vid, modele_prefere):
    """Fiche brute de Gemini, ou None si aucun modèle ne répond (on réessaiera au prochain lancement)."""
    if not MODELE_ACTIF:
        MODELE_ACTIF.extend([modele_prefere] + [m for m in MODELES if m != modele_prefere])
    corps = {"contents": [{"parts": [{"fileData": {"fileUri": f"https://www.youtube.com/watch?v={vid}"}}, {"text": CONSIGNE}]}],
             "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": SCHEMA, "temperature": 0}}
    while MODELE_ACTIF:
        m = MODELE_ACTIF[0]
        for essai in range(2):
            try:
                rep = appel_json(GEMINI.format(m=m), corps, {"x-goog-api-key": cle}, delai=240)
                texte = "".join(p.get("text", "") for p in rep["candidates"][0]["content"]["parts"])
                fiche = json.loads(re.sub(r"^```(json)?|```$", "", texte.strip()).strip())
                return fiche, m, rep.get("usageMetadata", {}).get("promptTokenCount")
            except urllib.error.HTTPError as e:
                print(f"  {m} : erreur {e.code} {raison(e)}")
                if e.code == 429:            # quota du jour atteint : inutile d'insister
                    raise
                if e.code in (500, 503) and essai == 0:
                    time.sleep(20)
                    continue
                if e.code == 400:            # vidéo refusée (privée, trop longue…) : on la marque
                    return {"erreur_video": raison(e)}, m, None
                break
            except (TimeoutError, urllib.error.URLError, KeyError, IndexError, ValueError) as e:
                print(f"  {m} : {type(e).__name__} {str(e)[:150]}")
                break
        # Ce modèle ne répond pas : on passe au suivant pour la suite de l'exécution
        MODELE_ACTIF.pop(0)
        if MODELE_ACTIF:
            print(f"  passage à {MODELE_ACTIF[0]}")
    return None, None, None


def construire(fiche, video, ingredient, duree, ciqual):
    """Recette au format du site à partir de la fiche Gemini (+ calcul Ciqual)."""
    etapes = []
    for e in fiche.get("etapes", []):
        d, f = secondes(e.get("debut")), secondes(e.get("fin"))
        if d is not None and duree and d > duree:     # moment hors de la vidéo : on ne le garde pas
            d = f = None
        if d is not None and (f is None or f <= d or (duree and f > duree)):
            f = min(d + 20, duree) if duree else d + 20
        etapes.append({"texte": e.get("texte", "").strip(), "debut": d, "fin": f})
    lignes = [{"nom": i["nom"], "quantite": i.get("quantite_dite", ""), "g": round(i.get("grammes") or 0), "source": i.get("source", "")}
              for i in fiche.get("ingredients", [])]
    r = {
        "id": "yt_" + video["id"], "video": video["id"], "video_titre": video.get("titre", ""), "video_chaine": video.get("chaine", ""),
        "image": video.get("image", ""), "duree_video_s": duree, "ingredient_recherche": ingredient,
        "nom": fiche.get("nom", "").strip() or video.get("titre", ""), "type": fiche.get("type", "repas"),
        "tags": (["vegetarien"] if fiche.get("vegetarien") else []),
        "portions": fiche.get("portions") or 0, "temps_min": fiche.get("temps_min") or 0,
        "ingredients": lignes, "etapes": etapes, "remarques": fiche.get("remarques", ""),
    }
    return recalculer(r, ciqual)


def recalculer(r, ciqual):
    """Valeurs par portion (Ciqual) ; statut « ok » seulement si le calcul est assez complet."""
    if r.get("statut") in ("pas_une_recette", "erreur_video"):
        return r
    est = estimer({"liste_trouvee": True, "portions": r.get("portions"),
                   "ingredients": [{"nom": i["nom"], "grammes": i["g"]} for i in r["ingredients"]]}, ciqual)
    detail = {x["nom"]: x for x in est.get("ingredients", [])}
    for i in r["ingredients"]:
        d = detail.get(i["nom"], {})
        i["ciqual"], i["nom_ciqual"] = d.get("ciqual"), d.get("nom_ciqual")
    r["nutrition"] = est.get("par_portion")
    r["pour_100g"] = est.get("pour_100g")
    a_des_etapes = sum(1 for e in r["etapes"] if e["debut"] is not None) >= 2
    r["statut"] = "ok" if est.get("statut") == "ok" and r["nutrition"] and a_des_etapes else "incomplet"
    tags = [t for t in r.get("tags", []) if t != "proteine"]
    if r["nutrition"] and r["nutrition"]["p"] >= 20:
        tags.append("proteine")
    r["tags"] = tags
    return r


def main():
    cle_yt, cle = os.environ.get("YOUTUBE_API_KEY"), os.environ.get("GEMINI_API_KEY")
    if not cle:
        print("Pas de GEMINI_API_KEY : pas d'analyse des vidéos cette fois.")
        return
    max_a = int(os.environ.get("MAX_ANALYSES") or 20)
    duree_max = int(os.environ.get("DUREE_MAX") or 480)
    modele = os.environ.get("GEMINI_MODELE") or MODELES[0]
    ciqual = charger_ciqual()

    try:
        donnees = json.load(open(FICHIER, encoding="utf-8"))
    except FileNotFoundError:
        donnees = {"methode": ("Fiches tirées des vidéos YouTube par Gemini (images et son) ; quantités dites, écrites ou "
                               "estimées à l'image ; valeurs calculées avec la table Ciqual (ANSES). Estimations automatiques."),
                   "recettes": {}}
    recettes = donnees["recettes"]
    for k in list(recettes):
        recettes[k] = recalculer(recettes[k], ciqual)

    videos = json.load(open("videos.json", encoding="utf-8"))["ingredients"]
    # Vidéos pas encore analysées, un ingrédient après l'autre pour varier (poulet, dinde, … puis 2e vidéo de chaque)
    files = [[(k, v) for v in e["videos"] if "yt_" + v["id"] not in recettes] for k, e in videos.items()]
    ordre = [x for rang in range(max((len(f) for f in files), default=0)) for f in files if rang < len(f) for x in [f[rang]]]
    if not ordre:
        print("Toutes les vidéos sont déjà analysées.")
    else:
        d = durees(cle_yt, [v["id"] for _, v in ordre[:300]]) if cle_yt else {}
        faits = 0
        for ing, v in ordre:
            if faits >= max_a:
                break
            duree = d.get(v["id"], 0)
            if not (45 <= duree <= duree_max):
                continue
            print(f"\n{v['titre'][:70]} ({ing}, {duree} s)")
            try:
                fiche, m, jetons = analyser(cle, v["id"], modele)
            except urllib.error.HTTPError:
                print("Quota Gemini atteint : arrêt des analyses pour aujourd'hui.")
                break
            if fiche is None:
                print("Aucun modèle Gemini ne répond : arrêt des analyses, reprise au prochain lancement.")
                break
            faits += 1
            date = datetime.date.today().isoformat()
            if "erreur_video" in fiche:
                recettes["yt_" + v["id"]] = {"id": "yt_" + v["id"], "statut": "erreur_video", "detail": fiche["erreur_video"], "date": date}
            elif not fiche.get("est_une_recette"):
                recettes["yt_" + v["id"]] = {"id": "yt_" + v["id"], "statut": "pas_une_recette", "date": date}
            else:
                r = construire(fiche, v, ing, duree, ciqual)
                r.update({"modele": m, "date": date})
                recettes[r["id"]] = r
                n = r.get("nutrition") or {}
                print(f"  {r['statut']} : {r['nom']} - {len(r['etapes'])} étapes, {n.get('kcal', '?')} kcal/portion ({m}, {jetons} jetons)")
            time.sleep(5)
        print(f"\n{faits} vidéo(s) analysée(s).")

    donnees["genere"] = datetime.date.today().isoformat()
    json.dump(donnees, open(FICHIER, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    ok = sum(1 for r in recettes.values() if r.get("statut") == "ok")
    print(f"{FICHIER} : {ok} recette(s) complète(s) sur {len(recettes)} vidéo(s) analysée(s).")


if __name__ == "__main__":
    main()
