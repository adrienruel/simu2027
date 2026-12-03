"""Module consommation (roadmap 3.1, 03/12/2026) : volumes, TVA en retour, marges des entreprises, prix bloqué."""
import pytest

from moteur import consommation, noyau
from moteur.parametres import Parametres


def _mesure(nom_prog, prefixe, s, contient):
    p = Parametres(programme=nom_prog)
    for x in noyau.charger(nom_prog).mesures(p)[s]:
        if x.nom.startswith(prefixe) and contient in x.nom:
            return x
    return None


def test_tva_energie_baisse_rend_de_la_tva():
    """Une baisse de TVA sur l'énergie augmente les volumes : la TVA en retour est positive et croît avec le délai."""
    x = _mesure("le_pen", "RN-FIS-01", "median", "TVA en retour")
    assert x is not None and x.valeurs[2029] > 0 and x.valeurs[2040] > x.valeurs[2029]
    statique = _mesure("le_pen", "RN-FIS-01", "median", "TVA de 20 %")
    # la TVA en retour reste un petit retour (moins de 5 % du coût statique) : élasticités de court terme faibles
    assert x.valeurs[2040] < 0.05 * abs(statique.valeurs[2040])


def test_taux_zero_pas_de_tva_en_retour_mais_marges():
    assert _mesure("le_pen", "RN-FIS-02", "median", "TVA en retour") is None
    m = _mesure("le_pen", "RN-FIS-02", "median", "marges")
    assert m is not None and m.valeurs[2029] > 0  # la part non répercutée paie de l'IS


def test_prix_bloque_fiscalite_en_plus():
    x = _mesure("roussel", "PCF-FIS-07", "prudent", "volumes de carburant")
    assert x is not None and x.valeurs[2029] > 0 and x.valeurs[2040] > x.valeurs[2029]


def test_hausse_prend_le_scenario_miroir():
    """Une baisse garde l'élasticité du scénario, une hausse celle du scénario miroir (règle commune)."""
    p = Parametres(programme="le_pen")
    e_baisse = consommation._elasticite(p, "prudent", "energie", 2040, 2028, False)
    e_hausse = consommation._elasticite(p, "prudent", "energie", 2040, 2028, True)
    assert e_baisse == p.val("consommation_prix.elasticite_energie_lt", "prudent")
    assert e_hausse == p.val("consommation_prix.elasticite_energie_lt", "median") > e_baisse


def test_sans_changement_de_taux_rien():
    p = Parametres(programme="le_pen")
    x = {"id": "T", "debut": 2028, "prix": {"famille": "energie", "tva_avant": 0.2, "tva_apres": 0.2}}
    assert consommation.suites(p, "median", x, {2030: 1.0}, "t") == []


def test_micro_entreprises_somme_au_chiffre_d_affaires_du_module():
    """Le chiffre d'affaires réparti entre secteurs et tailles retombe sur celui de moteur/consommation.py ; la baisse
    de TVA gardée dans les marges se retrouve dans l'excédent brut."""
    from outils import entreprises_consommation as ec
    from outils import entreprises_mesures as em
    base = em.Base()
    lignes = [l for l in ec.effets("le_pen", base) if l["mesure"] == "RN-FIS-01"]
    p = Parametres(programme="le_pen")
    x, serie = next((x, s) for x, s in ec.mesures_prix("le_pen", p, "median") if x["id"] == "RN-FIS-01")
    attendu = consommation.chiffre_affaires(p, "median", x, serie)[ec.ANNEE]
    assert sum(l["ca_md"] for l in lignes) == pytest.approx(attendu, abs=0.01)
    lignes2 = [l for l in ec.effets("le_pen", base) if l["mesure"] == "RN-FIS-02"]
    x2, serie2 = next((x, s) for x, s in ec.mesures_prix("le_pen", p, "median") if x["id"] == "RN-FIS-02")
    assert sum(l["ebe_md"] for l in lignes2) == pytest.approx(-serie2[ec.ANNEE] * 0.7, rel=0.05)  # (1 − 0,3) × coût statique
