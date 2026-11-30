"""Ajoute une vidéo YouTube (identifiant, titre, chaîne, miniature) à chaque recette de recettes.json.

Usage :
  - sur GitHub (recommandé) : onglet Actions → « Trouver les vidéos des recettes » → Run workflow
    (la clé est rangée dans les secrets du dépôt sous le nom YOUTUBE_API_KEY) ;
  - en local, depuis la racine du dépôt :
      export YOUTUBE_API_KEY="ta_cle"        (PowerShell : $env:YOUTUBE_API_KEY="ta_cle")
      python scripts/trouver_videos.py

Coût : environ 100 unités de quota par recette sans vidéo (quota par défaut : 10 000 par jour).
Les recettes qui ont déjà une vidéo sont ignorées, sauf celles listées dans la variable REFAIRE
(identifiants séparés par des virgules, ex. REFAIRE=bowl_poulet_riz) : leur vidéo actuelle est notée dans
« video_exclues » et ne sera plus proposée. Vérifie les vidéos trouvées.
"""
import html
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

FICHIER = "recettes.json"
URL = "https://www.googleapis.com/youtube/v3/search"


def chercher(cle, requete, exclues=()):
    """Première vidéo trouvée qui n'est pas dans « exclues » (vidéos déjà refusées)."""
    params = {
        "part": "snippet",
        "type": "video",
        "maxResults": 10,
        "q": requete,
        "relevanceLanguage": "fr",
        "regionCode": "FR",
        "videoEmbeddable": "true",
        "safeSearch": "strict",
        "key": cle,
    }
    with urllib.request.urlopen(URL + "?" + urllib.parse.urlencode(params), timeout=20) as r:
        data = json.load(r)
    items = [i for i in data.get("items", []) if i["id"]["videoId"] not in exclues]
    if not items:
        return None
    item = items[0]
    s = item["snippet"]
    thumbs = s.get("thumbnails", {})
    miniature = (thumbs.get("high") or thumbs.get("medium") or thumbs.get("default") or {}).get("url", "")
    return {
        "video": item["id"]["videoId"],
        "video_titre": html.unescape(s.get("title", "")),
        "video_chaine": html.unescape(s.get("channelTitle", "")),
        "image": miniature,
    }


def main():
    cle = os.environ.get("YOUTUBE_API_KEY")
    if not cle:
        sys.exit("Définis la variable d'environnement YOUTUBE_API_KEY.")
    with open(FICHIER, encoding="utf-8") as f:
        db = json.load(f)
    refaire = set(filter(None, os.environ.get("REFAIRE", "").replace(" ", "").split(",")))
    for r in db["recettes"]:
        if r["id"] in refaire:
            # La vidéo actuelle est refusée : on la note pour ne plus la reproposer
            if r.get("video"):
                r.setdefault("video_exclues", [])
                if r["video"] not in r["video_exclues"]:
                    r["video_exclues"].append(r["video"])
            for k in ("video", "video_titre", "video_chaine", "image"):
                r.pop(k, None)
        if r.get("video"):
            print("déjà fait :", r["nom"])
            continue
        try:
            res = chercher(cle, "recette " + r["nom"], r.get("video_exclues", []))
        except urllib.error.HTTPError as e:
            print("Erreur HTTP", e.code, "- arrêt (quota dépassé ou clé invalide ?)")
            break
        if res:
            r.update(res)
            print("ok :", r["nom"], "->", res["video"])
        else:
            print("aucun résultat :", r["nom"])
    with open(FICHIER, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, separators=(",", ":"))
    print(FICHIER, "mis à jour.")


if __name__ == "__main__":
    main()
