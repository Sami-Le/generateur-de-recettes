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
« video_exclues » et ne sera plus proposée. Une vidéo n'est retenue que si son titre contient au moins 60 %
des mots de la recette ; sinon la recette reste sans vidéo.
Variable CHOIX : vidéos choisies à la main, ex. CHOIX="skyr_fraises_miel=https://www.youtube.com/watch?v=XXXXXXXXXXX".
Vérifie les vidéos trouvées.
"""
import html
import json
import math
import os
import re
import sys
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

FICHIER = "recettes.json"
URL = "https://www.googleapis.com/youtube/v3/search"
URL_VIDEOS = "https://www.googleapis.com/youtube/v3/videos"
MOTS_VIDES = {"aux", "avec", "les", "des", "une", "pour", "sans", "et", "au", "la", "le", "de", "du"}
TITRES_EXCLUS = ("pendant", "jours", "defi", "challenge", "resultat", "test ")


def sans_accent(t):
    return unicodedata.normalize("NFD", t.replace("œ", "oe")).encode("ascii", "ignore").decode().lower()


def titre_correspond(nom, titre):
    """Le titre doit contenir au moins 60 % des mots de la recette (début de mot, sans accents)."""
    mots = [m for m in re.findall(r"[a-z]+", sans_accent(nom)) if len(m) >= 3 and m not in MOTS_VIDES]
    t = sans_accent(titre)
    if any(x in t for x in TITRES_EXCLUS):
        return False
    trouves = sum(1 for m in mots if m[:5] in t)
    return trouves >= max(2, math.ceil(0.6 * len(mots)))


def details(item_id, snippet):
    thumbs = snippet.get("thumbnails", {})
    miniature = (thumbs.get("high") or thumbs.get("medium") or thumbs.get("default") or {}).get("url", "")
    return {
        "video": item_id,
        "video_titre": html.unescape(snippet.get("title", "")),
        "video_chaine": html.unescape(snippet.get("channelTitle", "")),
        "image": miniature,
    }


def video_par_id(cle, video_id):
    """Détails d'une vidéo choisie à la main (1 unité de quota)."""
    params = {"part": "snippet", "id": video_id, "key": cle}
    with urllib.request.urlopen(URL_VIDEOS + "?" + urllib.parse.urlencode(params), timeout=20) as r:
        items = json.load(r).get("items", [])
    return details(video_id, items[0]["snippet"]) if items else None


def id_youtube(texte):
    """Identifiant de 11 caractères à partir d'un lien YouTube (watch, youtu.be, shorts) ou de l'identifiant seul."""
    m = re.search(r"(?:v=|youtu\.be/|shorts/|embed/)([\w-]{11})", texte) or re.fullmatch(r"\s*([\w-]{11})\s*", texte)
    return m.group(1) if m else None


def chercher(cle, requete, exclues=(), nom=None):
    """Première vidéo trouvée qui n'est pas dans « exclues » (vidéos déjà refusées)
    et dont le titre correspond à la recette (si « nom » est donné)."""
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
    items = [i for i in data.get("items", []) if i["id"]["videoId"] not in exclues
             and (nom is None or titre_correspond(nom, html.unescape(i["snippet"].get("title", ""))))]
    if not items:
        return None
    return details(items[0]["id"]["videoId"], items[0]["snippet"])


def main():
    cle = os.environ.get("YOUTUBE_API_KEY")
    if not cle:
        sys.exit("Définis la variable d'environnement YOUTUBE_API_KEY.")
    with open(FICHIER, encoding="utf-8") as f:
        db = json.load(f)
    refaire = set(filter(None, os.environ.get("REFAIRE", "").replace(" ", "").split(",")))
    # CHOIX : vidéos choisies à la main, « id_recette=lien YouTube » séparés par des virgules
    choix = {}
    for morceau in filter(None, os.environ.get("CHOIX", "").split(",")):
        rid, _, lien = morceau.partition("=")
        vid = id_youtube(lien)
        if rid.strip() and vid:
            choix[rid.strip()] = vid
        else:
            print("choix ignoré (format attendu : id_recette=lien) :", morceau.strip())
    for r in db["recettes"]:
        if r["id"] in refaire:
            # La vidéo actuelle est refusée : on la note pour ne plus la reproposer
            if r.get("video"):
                r.setdefault("video_exclues", [])
                if r["video"] not in r["video_exclues"]:
                    r["video_exclues"].append(r["video"])
            for k in ("video", "video_titre", "video_chaine", "image"):
                r.pop(k, None)
        if r["id"] in choix:
            try:
                res = video_par_id(cle, choix[r["id"]])
            except urllib.error.HTTPError as e:
                print("Erreur HTTP", e.code, "- arrêt (quota dépassé ou clé invalide ?)")
                break
            if res:
                r.update(res)
                print("choisie à la main :", r["nom"], "->", res["video"], "|", res["video_titre"])
            else:
                print("vidéo introuvable :", choix[r["id"]])
            continue
        if r.get("video"):
            print("déjà fait :", r["nom"])
            continue
        try:
            res = chercher(cle, "recette " + r["nom"], r.get("video_exclues", []), r["nom"])
        except urllib.error.HTTPError as e:
            print("Erreur HTTP", e.code, "- arrêt (quota dépassé ou clé invalide ?)")
            break
        if res:
            r.update(res)
            print("ok :", r["nom"], "->", res["video"])
        else:
            print("aucune vidéo qui correspond au titre :", r["nom"], "(choisis-en une avec CHOIX)")
    with open(FICHIER, "w", encoding="utf-8") as f:
        json.dump(db, f, ensure_ascii=False, separators=(",", ":"))
    print(FICHIER, "mis à jour.")


if __name__ == "__main__":
    main()
