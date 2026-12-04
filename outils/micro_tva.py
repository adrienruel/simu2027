"""Calage de la TVA induite de la macro sur la micro (03/12/2026) → parametres/donnees/micro_tva_2026.csv.

Pour chaque programme : TVA induite de la micro (effet direct sur le revenu des ménages, OpenFisca, plus flux venus des
entreprises par décile : outils/reconciliation.py) rapportée à la TVA implicite de la macro (médian, 2032). Le facteur
(micro / macro sur le même périmètre : multiplicateur des seuls ménages, 04/12/2026) sert à moteur/consommation.tva_calee_micro ;
hors de [0,5 ; 2] ou de signe contraire : facteur 1 et écart publié (colonne ecart_md), au lieu d'un facteur borné. À relancer quand la micro ou l'incidence changent.

Usage : python -m outils.micro_tva [programme ...]   (un OpenFisca par programme : environ 1,5 minute chacun)
"""
from __future__ import annotations

import csv
import sys

from outils import reconciliation as rec
from outils.reconciliation import RACINE

PROGRAMMES = ["arthaud", "attal", "glucksmann", "le_pen", "lisnard", "melenchon", "philippe", "retailleau", "roussel",
              "tondelier", "zemmour"]


def main(programmes=None) -> None:
    f = RACINE / "parametres" / "donnees" / "micro_tva_2026.csv"
    anciennes = {}
    if f.exists():
        with f.open(encoding="utf-8") as g:
            anciennes = {l["programme"]: l for l in csv.DictReader(g)}
    for nom in programmes or PROGRAMMES:
        b = {l["poste"]: l["md"] for l in rec.bilan(nom, rec.tva_directe_openfisca(nom))}
        micro, macro = b["TVA induite : total micro"], b["TVA implicite de la macro"]
        r = micro / macro if abs(macro) >= 0.05 else 1.0
        k = r if 0.5 <= r <= 2.0 else 1.0
        anciennes[nom] = {"programme": nom, "tva_micro_md": micro, "tva_macro_md": macro, "facteur": round(k, 3),
                          "rapport": round(r, 3), "ecart_md": round(micro - macro, 2),
                          "statut": "cale" if k == r else "hors bornes : pas de calage"}
        print(f"{nom:11s} micro {micro:+6.2f}  macro {macro:+6.2f}  rapport {r:.2f}  facteur {k:.2f}", flush=True)
    with f.open("w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["programme", "tva_micro_md", "tva_macro_md", "facteur", "rapport", "ecart_md", "statut"])
        w.writeheader()
        w.writerows(sorted(anciennes.values(), key=lambda x: x["programme"]))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
