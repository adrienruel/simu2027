"""Calage de la TVA induite de la macro sur la micro (03/12/2026) → parametres/donnees/micro_tva_2026.csv.

Pour chaque programme : TVA induite de la micro (effet direct sur le revenu des ménages, OpenFisca, plus flux venus des
entreprises par décile : outils/reconciliation.py) rapportée à la TVA implicite de la macro (médian, 2032). Le facteur,
borné à [0,5 ; 2], sert à moteur/consommation.tva_calee_micro. À relancer quand la micro ou l'incidence changent.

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
        k = 1.0 if abs(macro) < 0.05 else max(0.5, min(2.0, micro / macro))
        anciennes[nom] = {"programme": nom, "tva_micro_md": micro, "tva_macro_md": macro, "facteur": round(k, 3)}
        print(f"{nom:11s} micro {micro:+6.2f}  macro {macro:+6.2f}  facteur {k:.2f}", flush=True)
    with f.open("w", newline="", encoding="utf-8") as g:
        w = csv.DictWriter(g, fieldnames=["programme", "tva_micro_md", "tva_macro_md", "facteur"])
        w.writeheader()
        w.writerows(sorted(anciennes.values(), key=lambda x: x["programme"]))


if __name__ == "__main__":
    main(sys.argv[1:] or None)
