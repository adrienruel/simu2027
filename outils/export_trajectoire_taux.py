"""Trajectoires complètes (par année) pour plusieurs taux longs, pour le sélecteur de taux de l'onglet Économie
(demande d'Adrien, 04/12/2026).

Écrit sorties/comparaison_trajectoire_taux.csv : les colonnes de finances publiques de comparaison_trajectoire.csv,
pour le taux long central (4,75 %) et les taux alternatifs (4 %, 3 %, 1 %), par programme, scénario et année. Chaque
taux s'applique au statu quo comme aux programmes ; le calcul est le même que celui de l'export principal.

    python -m outils.export_trajectoire_taux
"""
from __future__ import annotations

import csv

from moteur import decomposition, noyau, reaction_marches
from moteur import statu_quo as sq
from moteur.parametres import RACINE, Parametres

SCENARIOS = {"crise": "Crise", "prudent": "Prudent", "median": "Médian", "optimiste": "Optimiste"}
# libellé du taux → valeur de macro.taux_long_terme (None : valeur centrale des paramètres)
TAUX = {"central": None, "4": 0.04, "3": 0.03, "1": 0.01}


def calcul() -> list[dict]:
    p0 = Parametres()
    noms = noyau.programmes_disponibles()
    lignes = []
    for cle, val in TAUX.items():
        p = p0 if val is None else p0.avec({"macro.taux_long_terme": val})
        base = sq.simuler(p)
        p_r = reaction_marches.parametres(p)
        base_r = sq.simuler(p_r)
        taux = round(p.val("macro.taux_long_terme") * 100, 2) if hasattr(p, "val") and val is None else round(val * 100, 2)
        for nom in noms:
            prog = noyau.charger(nom)
            lib = getattr(prog, "libelle", nom)
            res = base if nom == "statu_quo" else noyau.simuler(p, prog)
            res_r = base_r if nom == "statu_quo" else noyau.simuler(p_r, prog)
            for s, v in res.items():
                tsq = decomposition.aux_taux_statu_quo(v, base[s])
                for t, x in v.items():
                    lignes.append({
                        "taux": cle, "taux_pct": taux, "programme": lib, "scenario": SCENARIOS[s], "annee": t,
                        "deficit": round(x["deficit"], 3), "dette_pib": round(x["dette_pib"], 2),
                        "solde_primaire_pib": round(x["solde_primaire"] / x["pib"] * 100, 3),
                        "interets_pib": round(x["charge_dette"] / x["pib"] * 100, 3),
                        "recettes_pib": round(x["recettes_pib"], 3),
                        "depenses_primaires_pib": round(x["depenses_primaires_pib"], 3),
                        "ecart_solde_primaire_pib": round((x["solde_primaire"] / x["pib"] - base[s][t]["solde_primaire"] / base[s][t]["pib"]) * 100, 3),
                        "deficit_taux_sq": round(tsq[t]["deficit"], 3), "dette_pib_taux_sq": round(tsq[t]["dette_pib"], 2),
                        "deficit_reaction_marches": round(res_r[s][t]["deficit"], 3),
                        "dette_pib_reaction_marches": round(res_r[s][t]["dette_pib"], 2)})
    return lignes


def main() -> None:
    lignes = calcul()
    nom = "comparaison_trajectoire_taux.csv"
    with (RACINE / "sorties" / nom).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    from outils import trace
    trace.enregistrer(nom, script="outils.export_trajectoire_taux")
    print(f"Écrit : sorties/{nom} ({len(lignes)} lignes)")


if __name__ == "__main__":
    main()
