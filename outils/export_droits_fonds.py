"""Droits accumulés dans les fonds de capitalisation, par décile de niveau de vie (03/12/2026, décision d'Adrien : le fonds
est dans la macro et dans la micro). Pour les programmes dont les versements au fonds sont estimés et reviennent aux
ménages (Philippe, Retailleau, Le Pen, Zemmour ; le fonds de Lisnard est collectif et public : pas de droits individuels).

Les versements du moteur (clé physique `fonds_investi_md`) sont capitalisés au rendement financier du fonds
(`fonds_capitalisation.rendement_financier`, 3,2 % au médian, la même règle que le capital de la macro) ; chaque décile reçoit la part de ses salariés du privé (versement par tête, plafonné chez
Retailleau, Le Pen et Zemmour ; même cotisation par salarié chez Philippe, comme le régime additionnel des
fonctionnaires). Le revenu disponible ne change pas : ce sont des droits, pas un revenu de l'année.

    python -m outils.export_droits_fonds            écrit sorties/micro_droits_fonds.csv et sorties/comparaison_droits_fonds.csv (site)
"""
from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

from moteur import noyau
from moteur.noyau import ANNEES
from moteur.parametres import Parametres

RACINE = Path(__file__).resolve().parents[1]
PROGRAMMES = ("philippe", "retailleau", "le_pen", "zemmour")
ANS = (2037, 2050)
SCENARIO = noyau.SCENARIO_REFERENCE


def _salaries_par_decile() -> tuple[np.ndarray, np.ndarray]:
    """Salariés du privé et unités de consommation par décile (1 à 10) de la population synthétique."""
    from moteur import incidence_entreprises as ie
    pop = ie._population()
    d = ie.deciles_population(pop)
    sal = np.zeros(10)
    uc = np.zeros(10)
    from outils.openfisca_population import lire
    L = lire()
    men = np.array([l["menage"] for l in L])
    _, idx = np.unique(men, return_inverse=True)
    n_sal = np.bincount(idx, weights=np.array([1.0 if l["statut"] == "salarie_prive" else 0.0 for l in L]),
                        minlength=idx.max() + 1)
    for k in range(1, 11):
        m = d == k
        sal[k - 1] = (pop["poids"][m] * n_sal[m]).sum()
        uc[k - 1] = (pop["poids"][m] * pop["uc"][m]).sum()
    return sal / sal.sum(), uc


def droits(p: Parametres, nom: str) -> dict[int, float]:
    """Droits acquis cumulés (Md€ de 2026) par année : versements capitalisés au rendement net réel du capital, avant les
    pensions versées et la baisse du rendement que compte le moteur (capital du fonds dans la macro, moteur/capital.fonds_investi)."""
    r = p.val("fonds_capitalisation.rendement_financier", SCENARIO)
    mesures = noyau.charger(nom).mesures(p)[SCENARIO]
    verse = {t: 0.0 for t in ANNEES}
    for m in mesures:
        for cle in ("fonds_investi_md", "fonds_investi_entrants_md"):
            for t, v in (m.physique.get(cle) or {}).items():
                if t in verse:
                    verse[t] += v
    out, stock = {}, 0.0
    for t in ANNEES:
        stock = stock * (1 + r) + verse[t]
        out[t] = stock
    return out


def main() -> list[dict]:
    p = Parametres()
    part, uc = _salaries_par_decile()
    lignes = []
    for nom in PROGRAMMES:
        d = droits(p, nom)
        for t in ANS:
            for k in range(10):
                md = d[t] * part[k]
                lignes.append({"programme": nom, "scenario": SCENARIO, "annee": t, "decile": k + 1,
                               "droits_md": round(md, 3), "droits_eur_par_uc": round(md * 1e9 / uc[k], 1)})
    sortie = RACINE / "sorties" / "micro_droits_fonds.csv"
    with sortie.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    # même contenu pour le site du comparateur (recopie des comparaison_*.csv)
    (RACINE / "sorties" / "comparaison_droits_fonds.csv").write_text(sortie.read_text(encoding="utf-8"), encoding="utf-8")
    from outils import trace
    trace.enregistrer(["micro_droits_fonds.csv", "comparaison_droits_fonds.csv"], script="outils.export_droits_fonds")
    return lignes


if __name__ == "__main__":
    for l in main():
        if l["decile"] in (1, 5, 10):
            print(f"{l['programme']:11s} {l['annee']} D{l['decile']:<2d} {l['droits_md']:7.2f} Md€  {l['droits_eur_par_uc']:8.0f} €/UC")
