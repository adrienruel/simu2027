"""Micro des entreprises, deuxième lot : l'investissement réagit au coût du capital (roadmap 3.1, 03/12/2026).

Pour chaque mesure d'impôt sur les bénéfices de programmes/micro_entreprises.yaml (taux de l'IS, taux réduit, seuil) :
- chaque entreprise a son taux marginal d'IS avant et après (taux réduit ou normal, zéro si déficitaire) et son coût du
  capital (1 − τz)/(1 − τ), z = valeur actuelle des amortissements (is_investissement) ;
- son investissement change de : élasticité (macro.elasticite_invest, celle du moteur) × coefficient de taille ×
  baisse relative de son coût du capital. Le coefficient de taille vient de l'élasticité relative par taille
  (parametres/donnees/entreprises_tailles.csv : TPE 1,95, PME 1,5, ETI 1,2, GE 1,0), normalisé pour que la moyenne
  pondérée par l'investissement vaille 1 : la micro répartit la réponse du moteur, elle ne la change pas en moyenne ;
- rapprochement avec la macro : le moteur applique le taux normal (25 %) à toute la baisse de l'impôt (points de PIB
  d'IS en moins × baisse du coût par point, moteur/capital.py). La micro donne la baisse du coût du capital réellement
  vue par les entreprises (beaucoup d'entreprises sont au taux réduit ou déficitaires), pondérée par l'investissement.

Usage : python -m outils.entreprises_comportement [programme ...]  (écrit sorties/micro_entreprises_comportement.csv)
Pas d'effet sur les prix, l'emploi ni les salaires ici (deuxième partie du chantier, voir docs/consommation.md).
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

from moteur import capital, noyau
from moteur import statu_quo as sq
from moteur.parametres import Parametres
from outils import entreprises_mesures as em

RACINE = Path(__file__).resolve().parents[1]
SCENARIO = "median"
CLES_IS = ("is_normal", "is_reduit", "seuil_reduit", "ca_max_reduit", "taux_minimal", "taux_minimal_ca")


def taux_marginal(base: em.Base, leg: dict) -> np.ndarray:
    r = base.r0
    reduit = (base.ca < leg["ca_max_reduit"]) & (r > 0) & (r < leg["seuil_reduit"])
    return np.where(r <= 0, 0.0, np.where(reduit, leg["is_reduit"], leg["is_normal"]))


def cout_capital(tau: np.ndarray, z: float) -> np.ndarray:
    return (1.0 - tau * z) / (1.0 - tau)


def coefficients_taille(base: em.Base) -> np.ndarray:
    """Coefficient de réponse de chaque entreprise (élasticité relative de sa taille), moyenne pondérée par
    l'investissement des entreprises à l'IS égale à 1."""
    el = {}
    with (RACINE / "parametres" / "donnees" / "entreprises_tailles.csv").open(encoding="utf-8") as f:
        for l in csv.DictReader(f):
            el[l["taille"]] = float(l["elasticite_relative"])
    ge = (el["ETI"] * 3458 + el["GE"] * 3981) / (3458 + 3981)  # pondéré par l'emploi (etp_milliers)
    rho = np.array([{"MIC": el["TPE"], "PME": el["PME"], "GE_ETI": ge}[t] for t in base.taille])
    inv = np.array([e["investissement"] for e in base.pop], dtype=float)
    pis = np.array([e["part_is"] for e in base.pop], dtype=float)
    return rho / ((base.w * inv * pis) @ rho / (base.w * inv * pis).sum())


def effets(nom: str, base: em.Base, s: str = SCENARIO) -> list[dict]:
    spec = em.specs().get(nom, {})
    p = Parametres(programme=nom)
    z = p.val("is_investissement.valeur_actuelle_amortissements")
    eps = sq._v(p, "macro.elasticite_invest", s)
    inv = np.array([e["investissement"] for e in base.pop], dtype=float)
    pis = np.array([e["part_is"] for e in base.pop], dtype=float)
    rho = coefficients_taille(base)
    inv0_snf = p.val("is_investissement.investissement_snf_2025")
    y29 = sq.pib(p, s)[2029]
    tau0 = taux_marginal(base, em.ACTUELLE)
    lignes = []
    for ident, x in spec.items():
        ch = x["changements"]
        if not any(k in CLES_IS for k in ch):
            continue
        leg = {**em.ACTUELLE, **ch}
        tau1 = taux_marginal(base, leg)
        dcc = 1.0 - cout_capital(tau1, z) / cout_capital(tau0, z)  # baisse relative du coût du capital
        poids_inv = base.w * inv * pis
        d_moy = float(poids_inv @ dcc / poids_inv.sum())            # baisse moyenne vue par les entreprises à l'IS
        # moteur : baisse de l'IS en points de PIB × baisse du coût par point (taux normal)
        d_is = em.Base.reforme(base, ch)["is"]                      # Md€, + = recette en plus
        pts = -d_is / y29 * 100
        d_macro = pts * capital.baisse_cout_par_point(p, s)
        flux_micro = eps * float((poids_inv * rho * dcc).sum()) / poids_inv.sum() * inv0_snf
        flux_macro = eps * d_macro * inv0_snf
        for taille in ("MIC", "PME", "GE_ETI"):
            c = base.taille == taille
            w = poids_inv[c]
            lignes.append({"programme": nom, "mesure": ident, "taille": taille,
                           "part_investissement": round(float(w.sum() / poids_inv.sum()), 3),
                           "baisse_cout_capital_pct": round(float(w @ dcc[c] / w.sum()) * 100, 3),
                           "investissement_en_plus_md": round(eps * float((w * rho[c] * dcc[c]).sum()) / poids_inv.sum()
                                                              * inv0_snf, 3)})
        lignes.append({"programme": nom, "mesure": ident, "taille": "ensemble", "part_investissement": 1.0,
                       "baisse_cout_capital_pct": round(d_moy * 100, 3),
                       "investissement_en_plus_md": round(flux_micro, 3),
                       "macro_baisse_cout_pct": round(d_macro * 100, 3), "macro_investissement_en_plus_md": round(flux_macro, 3)})
    return lignes


def main(programmes=None) -> None:
    base = em.Base()
    lignes = []
    for nom in programmes or ["lisnard"]:
        lignes += effets(nom, base)
    for l in lignes:
        print(f"{l['programme']:9s} {l['mesure']:10s} {l['taille']:9s} part inv. {l['part_investissement']:.2f}  "
              f"coût du capital {l['baisse_cout_capital_pct']:+.3f} %  investissement {l['investissement_en_plus_md']:+.3f} Md€/an"
              + (f"   | moteur : {l['macro_baisse_cout_pct']:+.3f} %  {l['macro_investissement_en_plus_md']:+.3f} Md€/an"
                 if "macro_baisse_cout_pct" in l else ""))
    if lignes:
        champs = ["programme", "mesure", "taille", "part_investissement", "baisse_cout_capital_pct", "investissement_en_plus_md",
                  "macro_baisse_cout_pct", "macro_investissement_en_plus_md"]
        with (RACINE / "sorties" / "micro_entreprises_comportement.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=champs)
            w.writeheader()
            w.writerows(lignes)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
