"""TEST (ne modifie pas le site) : Gemini regarde quelques vidéos YouTube de videos.json et en tire
une fiche recette complète : ingrédients et quantités, étapes avec leur moment dans la vidéo
(MM:SS), temps, portions. Le résultat est écrit dans test_analyse.json (téléchargeable depuis
l'exécution du workflow « Test analyse vidéo »), rien n'est enregistré dans le dépôt.

Variables d'environnement : YOUTUBE_API_KEY, GEMINI_API_KEY (secrets du dépôt),
NB (nombre de vidéos, 4 par défaut), IDS (identifiants YouTube séparés par des virgules, facultatif).
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse

sys.path.insert(0, os.path.dirname(__file__))
from videos_ingredients import VIDEOS, appel_json, raison, charger_ciqual, estimer  # noqa: E402

MODELES = ["gemini-3.8-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite"]
GEMINI = "https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"

SCHEMA = {
    "type": "object",
    "properties": {
        "est_une_recette": {"type": "boolean", "description": "true si la vidéo montre la préparation d'une recette."},
        "nom": {"type": "string", "description": "Nom de la recette en français."},
        "portions": {"type": "integer", "description": "Nombre de portions (estimé si non dit, 0 si impossible)."},
        "temps_min": {"type": "integer", "description": "Temps total de préparation et cuisson en minutes (0 si inconnu)."},
        "ingredients": {"type": "array", "items": {"type": "object", "properties": {
            "nom": {"type": "string", "description": "Nom générique de l'aliment, comme dans une table nutritionnelle (ex. « blanc de poulet cru »)."},
            "quantite_dite": {"type": "string", "description": "Quantité telle qu'elle est dite ou montrée (ex. « 2 c. à soupe »)."},
            "grammes": {"type": "number", "description": "Quantité convertie en grammes, 0 si impossible."},
            "source": {"type": "string", "enum": ["dit", "ecrit", "estime"], "description": "dit à l'oral, écrit à l'écran ou dans la description, ou estimé visuellement."}},
            "required": ["nom", "quantite_dite", "grammes", "source"]}},
        "etapes": {"type": "array", "items": {"type": "object", "properties": {
            "texte": {"type": "string", "description": "Consigne courte à l'impératif, en français."},
            "debut": {"type": "string", "description": "Moment où l'action commence dans la vidéo, MM:SS."},
            "fin": {"type": "string", "description": "Moment où l'action se termine, MM:SS."}},
            "required": ["texte", "debut", "fin"]}},
        "remarques": {"type": "string", "description": "Doutes éventuels (quantités devinées, passages non montrés…)."}},
    "required": ["est_une_recette", "nom", "portions", "temps_min", "ingredients", "etapes", "remarques"],
}
CONSIGNE = ("Regarde cette vidéo de recette en entier (images et son). Rédige la fiche recette en français : "
            "ingrédients avec quantités en grammes (1 œuf = 50 g, 1 c. à soupe d'huile = 10 g…), et étapes "
            "dans l'ordre, chacune avec le moment exact (MM:SS) où l'action commence et se termine dans la vidéo. "
            "N'invente pas : si une quantité n'est ni dite ni écrite, estime-la à partir de l'image et indique "
            "source=estime. Ignore le sel, le poivre et l'eau.")


def duree_s(iso):
    m = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    return int(m[1] or 0) * 3600 + int(m[2] or 0) * 60 + int(m[3] or 0) if m else 0


def choisir(cle_yt, nb, ids):
    data = json.load(open("videos.json", encoding="utf-8"))
    par_id = {v["id"]: (k, v) for k, e in data["ingredients"].items() for v in e["videos"]}
    if ids:
        choix = [i for i in ids if i in par_id] or ids
    else:
        # Une vidéo par ingrédient, de 1 à 8 minutes, en commençant par des ingrédients variés
        cles = ["poulet", "lentilles", "courgette", "saumon", "oeufs", "tofu", "pates", "skyr"]
        candidats = [v["id"] for k in cles for v in data["ingredients"].get(k, {}).get("videos", [])]
        durees = {}
        for i in range(0, len(candidats), 50):
            q = {"part": "contentDetails", "id": ",".join(candidats[i:i + 50]), "key": cle_yt}
            for it in appel_json(VIDEOS + "?" + urllib.parse.urlencode(q)).get("items", []):
                durees[it["id"]] = duree_s(it["contentDetails"]["duration"])
        choix, vus = [], set()
        for vid in candidats:
            k = par_id[vid][0]
            if k not in vus and 60 <= durees.get(vid, 0) <= 480:
                choix.append(vid)
                vus.add(k)
            if len(choix) >= nb:
                break
        for vid in choix:
            par_id[vid][1]["duree_s"] = durees[vid]
    return [(vid, par_id.get(vid, ("?", {"titre": "?"}))) for vid in choix]


def analyser(cle, vid):
    corps = {"contents": [{"parts": [{"fileData": {"fileUri": f"https://www.youtube.com/watch?v={vid}"}}, {"text": CONSIGNE}]}],
             "generationConfig": {"responseMimeType": "application/json", "responseJsonSchema": SCHEMA, "temperature": 0}}
    for m in MODELES:
        for essai in range(2):
            debut = time.time()
            try:
                rep = appel_json(GEMINI.format(m=m), corps, {"x-goog-api-key": cle}, delai=240)
                texte = "".join(p.get("text", "") for p in rep["candidates"][0]["content"]["parts"])
                return {"modele": m, "secondes": round(time.time() - debut), "jetons": rep.get("usageMetadata", {}),
                        "fiche": json.loads(re.sub(r"^```(json)?|```$", "", texte.strip()).strip())}
            except urllib.error.HTTPError as e:
                print(f"  {m} : erreur {e.code} {raison(e)}")
                if e.code in (500, 503) and essai == 0:
                    time.sleep(20)
                    continue
                break
            except (TimeoutError, urllib.error.URLError, KeyError, ValueError) as e:
                print(f"  {m} : {type(e).__name__} {str(e)[:150]}")
                break
    return {"erreur": "aucun modèle n'a répondu"}


def main():
    cle_yt, cle = os.environ.get("YOUTUBE_API_KEY"), os.environ.get("GEMINI_API_KEY")
    if not (cle_yt and cle):
        sys.exit("Il faut les secrets YOUTUBE_API_KEY et GEMINI_API_KEY.")
    nb = int(os.environ.get("NB") or 4)
    ids = [i.strip() for i in (os.environ.get("IDS") or "").split(",") if i.strip()]
    ciqual = charger_ciqual()
    resultats = []
    for vid, (ing, v) in choisir(cle_yt, nb, ids):
        print(f"\n=== {v.get('titre', '?')} ({ing}, {v.get('duree_s', '?')} s) https://youtu.be/{vid}")
        r = analyser(cle, vid)
        r.update({"id": vid, "titre": v.get("titre"), "ingredient": ing, "duree_s": v.get("duree_s")})
        f = r.get("fiche")
        if f:
            extraction = {"liste_trouvee": True, "portions": f.get("portions"),
                          "ingredients": [{"nom": i["nom"], "grammes": i.get("grammes")} for i in f.get("ingredients", [])]}
            r["calcul_ciqual"] = estimer(extraction, ciqual)
            print(f"  {r['modele']} en {r['secondes']} s, jetons : {r['jetons'].get('promptTokenCount')} en entrée")
            print(f"  {f.get('nom')} - {f.get('portions')} portions, {f.get('temps_min')} min")
            for i in f.get("ingredients", []):
                print(f"   - {i['nom']} : {i['quantite_dite']} = {i['grammes']} g ({i['source']})")
            for e in f.get("etapes", []):
                print(f"   [{e['debut']}-{e['fin']}] {e['texte']}")
            c = r["calcul_ciqual"]
            print("  Calcul :", c.get("statut"), c.get("par_portion") or c.get("pour_100g") or "")
            print("  Remarques :", f.get("remarques"))
        resultats.append(r)
        time.sleep(5)
    json.dump(resultats, open("test_analyse.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
