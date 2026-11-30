"""Vérifie (et met à jour avec --ecrire) les valeurs nutritionnelles des ingrédients de recettes.json
à partir de la table Ciqual convertie (aliments.json).

Chaque ingrédient de recettes.json qui a un champ « ciqual » (code de l'aliment dans la table)
reçoit les valeurs pour 100 g de cet aliment : kcal, p (protéines), c (glucides), f (lipides), s (sucres).
Les ingrédients absents de Ciqual (champ « source ») gardent leurs valeurs.

Usage (depuis la racine du dépôt) :
  python scripts/verifier_recettes_ciqual.py            # affiche les écarts
  python scripts/verifier_recettes_ciqual.py --ecrire   # met recettes.json à jour

À relancer après une mise à jour de aliments.json (nouvelle version de la table Ciqual).
Le nom des ingrédients n'est pas modifié : les textes lus par la voix restent identiques.
"""
import json
import sys

recettes = json.load(open("recettes.json", encoding="utf-8"))
ciqual = {a[0]: a for a in json.load(open("aliments.json", encoding="utf-8"))["aliments"]}
change = 0
for cle, ing in recettes["ingredients"].items():
    code = ing.get("ciqual")
    if not code:
        print(f"{cle:18} pas de code Ciqual ({ing.get('source', 'à compléter')})")
        continue
    a = ciqual.get(code)
    if not a:
        print(f"{cle:18} code {code} introuvable dans aliments.json")
        continue
    nouveau = {"kcal": a[3], "p": a[4], "c": a[5], "f": a[6], "s": a[7] if len(a) > 7 else None}
    ecarts = {k: (ing.get(k), v) for k, v in nouveau.items() if v is not None and ing.get(k) != v}
    if ecarts:
        change += 1
        print(f"{cle:18} {a[1][:50]:50} " + " ; ".join(f"{k} {x} → {y}" for k, (x, y) in ecarts.items()))
        ing.update({k: v for k, v in nouveau.items() if v is not None})
print(f"{change} ingrédient(s) à mettre à jour.")
if "--ecrire" in sys.argv and change:
    json.dump(recettes, open("recettes.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print("recettes.json mis à jour.")
