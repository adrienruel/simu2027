"""Micro des entreprises, premier lot : ce que les mesures de prix changent pour les entreprises des secteurs concernés
(roadmap 3.1, 03/12/2026).

Pour chaque mesure `prix:` d'un programme (moteur/consommation.py) :
- le chiffre d'affaires hors taxe en plus (ou en moins) des entreprises qui vendent le produit : volumes achetés en plus
  (élasticité) ; réparti entre secteurs (`consommation_prix.repartition_secteurs`), puis entre tailles au prorata du
  chiffre d'affaires de la population d'entreprises (outils/population_entreprises.py) ;
- l'excédent brut en plus : au taux d'EBE de chaque cellule (EBE / chiffre d'affaires, Ésane), plus la part de la baisse de
  TVA que les entreprises gardent (1 − répercussion), directement dans leurs marges ;
- l'IS en plus au taux marginal des entreprises de la cellule.

Pas d'effet sur l'emploi ici (le canal de demande de Mésange le compte) ni d'effet d'investissement (deuxième lot).
Usage : python -m outils.entreprises_consommation [programme ...]  (écrit sorties/micro_entreprises_consommation.csv)
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

from moteur import consommation, noyau
from moteur.parametres import Parametres
from outils import entreprises_mesures as em

RACINE = Path(__file__).resolve().parents[1]
ANNEE, SCENARIO = 2032, "median"


def taux_marginal(base: em.Base) -> np.ndarray:
    """Taux marginal d'IS de chaque entreprise (0 si déficitaire, taux réduit sous le seuil et le plafond de CA)."""
    a = em.ACTUELLE
    r = base.r0
    reduit = (base.ca < a["ca_max_reduit"]) & (r > 0) & (r < a["seuil_reduit"])
    return np.where(r <= 0, 0.0, np.where(reduit, a["is_reduit"], a["is_normal"])) * np.array([e["part_is"] for e in base.pop], dtype=float)


def mesures_prix(nom: str, p: Parametres, s: str):
    prog = noyau.charger(nom)
    idx = prog.indices(p, s)
    for cle, par in p.items():
        if not cle.startswith(f"{nom}_mesures.") or not isinstance(par.valeur, dict) or "prix" not in par.valeur:
            continue
        x = dict(par.valeur)
        x["_montant"] = x["montant"][s] if isinstance(x["montant"], dict) else x["montant"]
        yield x, prog.serie(x, idx)


def effets(nom: str, base: em.Base, s: str = SCENARIO, t: int = ANNEE) -> list[dict]:
    p = Parametres(programme=nom)
    rep_sect = p.val("consommation_prix.repartition_secteurs")
    tau = taux_marginal(base)
    pop = base.pop
    sect = np.array([e["secteur"] for e in pop])
    ebe = np.array([e["ebe"] for e in pop], dtype=float)
    lignes = []
    for x, serie in mesures_prix(nom, p, s):
        y = x["prix"]
        ca = consommation.chiffre_affaires(p, s, x, serie).get(t, 0.0)
        garde = 0.0
        if "baisse_relative" not in y and consommation._repercussion(p, s, y) < 1.0:
            # marges gardées (Md€), hors taxe (relecture du 04/12/2026, C7 : division par 1 + τ1, comme moteur/consommation)
            garde = -serie[t] * (1.0 - consommation._repercussion(p, s, y)) / (1.0 + float(y["tva_apres"]))
        for secteur, part in rep_sect[y["famille"]].items():
            m = sect == secteur
            poids_ca = base.w * base.ca
            for taille in ("MIC", "PME", "GE_ETI"):
                c = m & (base.taille == taille)
                if not c.any():
                    continue
                f = poids_ca[c].sum() / poids_ca[m].sum()
                d_ca = ca * part * f
                taux_ebe = (base.w[c] @ ebe[c]) / (base.w[c] @ base.ca[c])
                d_ebe = d_ca * taux_ebe + garde * part * f
                marg = (poids_ca[c] @ tau[c]) / poids_ca[c].sum()
                lignes.append({"programme": nom, "mesure": x["id"], "secteur": secteur, "taille": taille,
                               "ca_md": round(d_ca, 3), "ebe_md": round(d_ebe, 3), "is_md": round(d_ebe * marg, 3)})
    return lignes


def main(programmes=None) -> None:
    base = em.Base()
    lignes = []
    for nom in programmes or ["le_pen", "roussel", "zemmour", "retailleau"]:
        lignes += effets(nom, base)
    for l in lignes:
        print(f"{l['programme']:8s} {l['mesure']:10s} {l['secteur']:20s} {l['taille']:7s} CA {l['ca_md']:+7.3f}  "
              f"EBE {l['ebe_md']:+7.3f}  IS {l['is_md']:+7.3f}")
    if lignes:
        with (RACINE / "sorties" / "micro_entreprises_consommation.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(lignes[0]))
            w.writeheader()
            w.writerows(lignes)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
