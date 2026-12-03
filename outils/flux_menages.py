"""Flux des entreprises vers les ménages, calculés sur les ménages de la micro (03/12/2026, amélioration n° 2).

Avant : l'incidence des entreprises (salaires, prix, actionnaires) était répartie en déciles de revenu avant impôts sur la
population synthétique, puis superposée aux déciles de niveau de vie d'OpenFisca. Ici, chaque flux est réparti entre les
ménages de la micro (mêmes ménages, mêmes poids) puis classé par décile de niveau de vie initial d'OpenFisca :

- salaires : au prorata des salaires bruts du secteur privé du ménage ;
- actionnaires : au prorata de ses dividendes et plus-values ;
- prix : au prorata de sa consommation (fonction de consommation du moteur appliquée à son niveau de vie).

Fonctions sur des tableaux numpy, testables sans OpenFisca (tests/test_flux_menages.py).
"""
from __future__ import annotations

import numpy as np


def repartir(montant_md: float, cle: np.ndarray, poids: np.ndarray) -> np.ndarray:
    """Euros reçus par chaque ménage (par an) : montant (Md€) réparti au prorata de `cle` × poids ; 0 si la clé est nulle."""
    tot = float((poids * cle).sum())
    return montant_md * 1e9 * cle / tot if tot > 0 else np.zeros_like(cle, dtype=float)


def flux_par_menage(montants: dict, salaires: np.ndarray, capital: np.ndarray, conso: np.ndarray,
                    poids: np.ndarray) -> np.ndarray:
    """Somme des trois flux reçus par chaque ménage (€ par an) ; montants : {salaires, actionnaires, prix} en Md€."""
    return (repartir(montants.get("salaires", 0.0), salaires, poids)
            + repartir(montants.get("actionnaires", 0.0), capital, poids)
            + repartir(montants.get("prix", 0.0), conso, poids))


def deciles(nv: np.ndarray, poids_personnes: np.ndarray) -> np.ndarray:
    """Décile (0 à 9) de niveau de vie, personnes pondérées."""
    o = np.argsort(nv)
    cum = np.cumsum(poids_personnes[o]) / poids_personnes.sum()
    d = np.empty(len(o), int)
    d[o] = np.minimum((cum * 10).astype(int), 9)
    return d


def tva_par_decile(nv0: np.ndarray, nv1: np.ndarray, uc: np.ndarray, poids: np.ndarray, poids_personnes: np.ndarray,
                   conso_ht, taux: float) -> list[dict]:
    """TVA induite (Md€ par an) par décile de niveau de vie initial : variation de la consommation hors taxe
    (`conso_ht(niveau de vie)`, fonction du moteur) × unités de consommation × poids × taux de TVA ; avec les unités de
    consommation et le nombre de personnes de chaque décile (poids publiés, amélioration n° 1)."""
    dec = deciles(nv0, poids_personnes)
    dc = np.array([conso_ht(max(b, 0.0)) - conso_ht(max(a, 0.0)) for a, b in zip(nv0, nv1)]) * uc
    out = []
    for k in range(10):
        m = dec == k
        out.append({"decile": k + 1, "personnes_millions": float(poids_personnes[m].sum() / 1e6),
                    "uc_millions": float((poids * uc)[m].sum() / 1e6),
                    "tva_md": float(taux * (poids * dc)[m].sum() / 1e9)})
    return out
