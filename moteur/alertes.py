"""Mesures au chiffrage annoncé surestimé (02/12/2026, demande d'Adrien) : indicateur commun à tous les programmes.

Une mesure porte un champ `annonce` quand le candidat en donne le montant ({md, annee, source} : Md€ par an, même signe
que `montant`). Pour une économie ou une recette annoncée, ratio = effet annoncé / effet estimé par le modèle au
scénario médian, à plein effet (montant de la mesure). Seuils : `alertes_annonces.seuils` (paramètres communs). L'indicateur
ne change aucun chiffre ; il est publié avec chaque mesure (sorties/comparaison_mesures.csv, colonnes alerte,
annonce_md, estime_md).
"""
from __future__ import annotations

from .parametres import Parametres


def favorable(poste: str, md: float) -> float:
    """Effet sur le solde (+ = l'améliore) d'un montant de mesure : une recette en plus, une dépense en moins."""
    return md if poste == "recettes" else -md


def verdict(p: Parametres, annonce: float, estime: float) -> str:
    """'', 'surestime' ou 'tres_surestime' ; annonce et estime : effets favorables (Md€, + = améliore le solde)."""
    s = p.val("alertes_annonces.seuils")
    if annonce <= 0:
        return ""
    if estime <= 0.0 or round(annonce / estime, 9) >= s["tres_surestime"]:
        return "tres_surestime"
    if round(annonce / estime, 9) >= s["surestime"]:
        return "surestime"
    return ""


def par_mesure(p: Parametres, prog) -> dict[str, dict]:
    """Nom de la mesure (« ID — libellé », comme dans le bilan) -> {alerte, annonce_md, estime_md, annee, source}."""
    out: dict[str, dict] = {}
    prefixe = f"{prog.nom}_mesures."
    for cle, par in getattr(prog, "pt", {}).items():
        if not cle.startswith(prefixe) or not isinstance(par.valeur, dict) or "annonce" not in par.valeur:
            continue
        x, a = par.valeur, par.valeur["annonce"]
        m = x["montant"]["median"] if isinstance(x["montant"], dict) else x["montant"]
        an, es = favorable(x["poste"], float(a["md"])), favorable(x["poste"], float(m))
        out[f"{x['id']} — {x['libelle']}"] = {"alerte": verdict(p, an, es), "annonce_md": round(an, 2),
                                             "estime_md": round(es, 2), "annee": a.get("annee"),
                                             "source": a.get("source", "")}
    return out
