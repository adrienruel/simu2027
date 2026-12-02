"""Chiffrages annoncés surestimés (02/12/2026) : règle commune, indicateur seulement (moteur/alertes.py)."""
import pytest

from moteur import alertes, noyau
from moteur.parametres import Parametres


@pytest.fixture(scope="module")
def p():
    return Parametres()


def test_seuils(p):
    assert alertes.verdict(p, 1.4, 1.0) == ""
    assert alertes.verdict(p, 1.5, 1.0) == "surestime"
    assert alertes.verdict(p, 3.0, 1.0) == "tres_surestime"
    assert alertes.verdict(p, 1.0, 0.0) == "tres_surestime"
    assert alertes.verdict(p, 1.0, -0.5) == "tres_surestime"
    assert alertes.verdict(p, -2.0, -0.5) == ""  # coût annoncé : pas d'alerte de surestimation


def test_annonces_completes_et_sans_effet_sur_les_chiffres(p):
    for nom in noyau.programmes_disponibles():
        if nom == "statu_quo":
            continue
        prog = noyau.charger(nom)
        for cle, par in prog.pt.items():
            if isinstance(par.valeur, dict) and "annonce" in par.valeur:
                a = par.valeur["annonce"]
                assert isinstance(a["md"], (int, float)) and a.get("source"), cle
        for nom_m, x in alertes.par_mesure(p, prog).items():
            assert x["alerte"] in ("", "surestime", "tres_surestime"), nom_m


def test_exemples(p):
    lp = alertes.par_mesure(p, noyau.charger("le_pen"))
    rachats = next(v for k, v in lp.items() if k.startswith("RN-CB-045"))
    assert rachats["alerte"] == "tres_surestime"  # 11,35 Md€ annoncés en 2027, régime permanent ≈ 0,5
    tva = next(v for k, v in lp.items() if k.startswith("RN-FIS-02"))
    assert tva["alerte"] == ""  # coût : jamais signalé comme surestimé
    at = alertes.par_mesure(p, noyau.charger("attal"))
    assert all(v["alerte"] == "" for v in at.values())  # 5 Md€ annoncés pour 3,6 estimés : ratio 1,4
