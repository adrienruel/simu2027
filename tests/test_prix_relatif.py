"""Canal commun du prix relatif des importations (12/12/2026, moteur/prix_relatif.py, docs/canal_prix_relatif.md)."""
from __future__ import annotations

import pytest

from moteur import bouclage, noyau, prix_relatif as pr, statu_quo as sq
from moteur.noyau import Mesure
from moteur.parametres import Parametres
from moteur.programme_simple import TOUTES

ANS = list(TOUTES)


@pytest.fixture(scope="module")
def p():
    return Parametres()


def _mesure(montant: float, ue: bool = False, cat: str = "manufactures_hors_macf", debut: int = 2030) -> Mesure:
    cle = (pr.CLE_UE if ue else pr.CLE) + cat
    return Mesure("test", "recettes", {}, nature="physique",
                  physique={cle: {t: (montant if t >= debut else 0.0) for t in ANS}})


def test_sans_declaration_aucun_effet(p):
    assert pr.effets(p, "median", [], ANS) is None
    assert pr.effets(p, "median", [Mesure("x", "recettes", {2030: 1.0})], ANS) is None


def test_canal_coupe(p):
    q = p.avec({"macro.prix_relatif": False})
    assert pr.effets(q, "median", [_mesure(1.0)], ANS) is None


def test_report_armington(p):
    """Long terme : σ × (1 − m) × surcoût ; montée par ajustement partiel (offre.vitesse)."""
    m = p.val("prix_relatif.part_importee")["manufactures_hors_macf"]
    for s in sq.SCENARIOS:
        e = pr.effets(p, s, [_mesure(10.0)], ANS)
        sigma = sq._v(p, "prix_relatif.elasticite", s)
        assert e["cible"][2040] == pytest.approx(sigma * (1 - m) * 10.0)
        assert 0 < e["demande"][2031] < e["demande"][2040] < e["cible"][2040]
        assert e["demande"][2073] == pytest.approx(e["cible"][2073], rel=5e-2)
        assert e["demande"][2029] == 0.0
        assert not any(e["taxe_ue"].values())


def test_lineaire_et_signe(p):
    a = pr.effets(p, "median", [_mesure(1.0)], ANS)["demande"]
    b = pr.effets(p, "median", [_mesure(2.0)], ANS)["demande"]
    assert b[2050] == pytest.approx(2 * a[2050])
    # baisse du surcoût : effet négatif, à l'élasticité du scénario miroir (médian → prudent)
    c = pr.effets(p, "median", [_mesure(-1.0)], ANS)["cible"][2050]
    m = p.val("prix_relatif.part_importee")["manufactures_hors_macf"]
    assert c == pytest.approx(-sq._v(p, "prix_relatif.elasticite", "prudent") * (1 - m))


def test_tout_importe_pas_de_report(p):
    q = p.avec({"prix_relatif.part_importee": {"macf": 1.0, "manufactures_hors_macf": 1.0}})
    assert pr.effets(q, "median", [_mesure(5.0)], ANS)["demande"][2060] == 0.0


def test_categorie_inconnue(p):
    with pytest.raises(ValueError):
        pr.effets(p, "median", [_mesure(1.0, cat="inconnue")], ANS)


def test_frontiere_carbone_montant(p):
    """17 Mt × 75 % hors Union × 100 € × probabilité 0,5 = 0,6375 Md€ ; recette européenne par défaut."""
    m = pr.mesure_frontiere_carbone(p, "test", ["macf"], {t: 100.0 for t in ANS}, probabilite=0.5)
    assert m.nature == "physique" and not m.valeurs
    assert m.physique["prix_relatif_ue_md:macf"][2040] == pytest.approx(17 * 0.75 * 100 * 0.5 / 1000)
    n = pr.mesure_frontiere_carbone(p, "test", ["macf"], {2040: 100.0}, nationale=True)
    assert "prix_relatif_md:macf" in n.physique


def test_emissions_ignorent_les_cles(p):
    from moteur.ecologie import emissions
    assert emissions.physique([_mesure(1.0), _mesure(1.0, ue=True)]) == {}


def test_bouclage_surcout_national(p):
    """Surcoût déjà au budget : le canal n'ajoute que la demande reportée (PIB en plus, importations évitées)."""
    rep = bouclage.reponse(p, "median", {t: 0.0 for t in ANS}, ANS, [_mesure(10.0)])
    assert rep["dpib"][2035] > 0
    assert rep["prix_relatif"]["demande"][2035] > 0
    ctx = bouclage.contexte(p, "median", rep)
    assert ctx["importations_evitees"][2035] == pytest.approx(rep["prix_relatif"]["demande"][2035])


def test_bouclage_surcout_europeen_inflation_importee(p):
    """Surcoût hors budget national (Q4) : les prix montent, comme pour une hausse de TVA."""
    nat = bouclage.reponse(p, "median", {t: 0.0 for t in ANS}, ANS, [_mesure(10.0)])
    ue = bouclage.reponse(p, "median", {t: 0.0 for t in ANS}, ANS, [_mesure(10.0, ue=True)])
    assert ue["prix"][2031] > nat["prix"][2031]
    assert ue["dpib"][2031] < nat["dpib"][2031]
    assert ue["prix_relatif"]["taxe_ue"][2031] == 10.0


def test_bouclage_sans_declaration_identique(p):
    """Non-régression : sans déclaration, la réponse est identique canal actif ou coupé."""
    q = p.avec({"macro.prix_relatif": False})
    cout = {t: (5.0 if t >= 2030 else 0.0) for t in ANS}
    mes = [Mesure("dépense", "etat_missions", cout)]
    a, b = bouclage.reponse(p, "median", cout, ANS, mes), bouclage.reponse(q, "median", cout, ANS, mes)
    assert a == b
    assert "importations_evitees" not in bouclage.contexte(p, "median", a)


def test_balance_commerciale(p):
    """Les importations évitées s'ajoutent à la balance (Q2 : la formule de Mésange est gardée)."""
    y = sq.pib(p, "median")
    base = noyau.trajectoire(p, "median", contexte={"prix_bouclage": {t: 0.0 for t in noyau.ANNEES}})
    avec = noyau.trajectoire(p, "median", contexte={"prix_bouclage": {t: 0.0 for t in noyau.ANNEES},
                                                     "importations_evitees": {t: 10.0 for t in noyau.ANNEES}})
    assert avec[2040]["balance_commerciale"] - base[2040]["balance_commerciale"] == pytest.approx(10.0 / y[2040] * 100, rel=1e-3)


def test_aucun_programme_ne_declare():
    """Garde-fou : tant qu'aucun programme ne déclare de surcoût, le canal ne change aucun résultat publié."""
    for nom in noyau.programmes_disponibles()[1:]:
        prog, q = noyau.charger(nom), Parametres(programme=nom)
        for s, mes in prog.mesures(q).items():
            assert not any(pr.cles(k) for m in mes for k in (m.physique or {})), (nom, s)


@pytest.mark.lent
@pytest.mark.parametrize("nom", ["retailleau", "melenchon"])
def test_non_regression_programme(nom):
    """Trajectoires identiques au centime, canal actif ou coupé."""
    prog = noyau.charger(nom)
    q = Parametres(programme=nom)
    a = noyau.simuler(q, prog)
    b = noyau.simuler(q.avec({"macro.prix_relatif": False}), noyau.charger(nom))
    assert a.keys() == b.keys()
    for s in a:
        for t in noyau.ANNEES:
            for k, v in a[s][t].items():
                if isinstance(v, float):
                    assert v == b[s][t][k], (s, t, k)
