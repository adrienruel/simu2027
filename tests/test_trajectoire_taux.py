"""Trajectoires par taux long (sélecteur de l'onglet Économie, 04/12/2026) : le taux central redonne l'export principal
et un taux plus bas baisse le déficit du statu quo."""
import csv

from moteur.parametres import RACINE


def _lire(nom):
    return list(csv.DictReader((RACINE / "sorties" / nom).open(encoding="utf-8")))


def test_taux_central_identique_a_l_export_principal():
    principal = {(x["programme"], x["scenario"], x["annee"]): x for x in _lire("comparaison_trajectoire.csv")}
    for x in _lire("comparaison_trajectoire_taux.csv"):
        if x["taux"] != "central":
            continue
        t = principal[(x["programme"], x["scenario"], x["annee"])]
        for c in ("deficit", "dette_pib", "deficit_reaction_marches", "dette_pib_taux_sq", "ecart_solde_primaire_pib"):
            assert float(x[c]) == float(t[c]), (x["programme"], x["scenario"], x["annee"], c)


def test_taux_plus_bas_deficit_plus_bas():
    sq = {x["taux"]: float(x["deficit"]) for x in _lire("comparaison_trajectoire_taux.csv")
          if x["programme"] == "Statu quo" and x["scenario"] == "Médian" and x["annee"] == "2037"}
    assert sq["1"] < sq["3"] < sq["4"] < sq["central"]
