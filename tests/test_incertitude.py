"""Incertitude chiffrée (phase D, moteur/incertitude.py)."""
import pytest

from moteur import incertitude as inc
from moteur.parametres import Parametres


def test_loi_centiles():
    d = {"crise": 0.0, "prudent": 1.0, "median": 2.0, "optimiste": 4.0}
    assert inc._valeur(d, 0.0) == pytest.approx(2.0)
    assert inc._valeur(d, -inc.Z90) == pytest.approx(1.0)  # prudent = 10e centile
    assert inc._valeur(d, inc.Z90) == pytest.approx(4.0)   # optimiste = 90e centile
    assert inc._valeur(d, -10) == pytest.approx(0.0)       # borné par la crise
    assert inc._valeur(d, 10) == pytest.approx(6.0)        # un pas de plus que l'optimiste


def test_loi_sans_prudent_ecrit_et_sens_inverse():
    jeu = {"crise": 0.1, "median": 0.3, "optimiste": 0.4}  # jeux d'emploi : prudent = milieu crise / médian
    assert inc._valeur(jeu, -inc.Z90) == pytest.approx(0.2)
    inverse = {"crise": 9.0, "prudent": 8.0, "median": 7.0, "optimiste": 6.0}
    assert inc._valeur(inverse, -inc.Z90) == pytest.approx(8.0)
    assert inc._valeur(inverse, -10) == pytest.approx(9.0)


def test_tirages_communs_et_reproductibles():
    a = inc.z_tirage(2029, 3, 0.5, "macro.multiplicateur")
    assert a == inc.z_tirage(2029, 3, 0.5, "macro.multiplicateur")
    assert a != inc.z_tirage(2029, 4, 0.5, "macro.multiplicateur")
    # rho = 1 : même z pour toutes les hypothèses d'un tirage
    assert inc.z_tirage(2029, 3, 1.0, "a") == pytest.approx(inc.z_tirage(2029, 3, 1.0, "b"))


def test_tirage_ne_touche_que_la_colonne_mediane(monkeypatch):
    """Paramètre qui n'est pas lu en miroir : seule la colonne médiane est tirée."""
    p = Parametres()
    monkeypatch.setattr(inc, "z_tirage", lambda g, i, rho, nom: -inc.Z90)
    c = inc.tirer(p, 1, 0, 1.0)
    assert "macro.tendance" not in inc.MIROIR_CLES
    v, w = p["macro.tendance"].valeur, c["macro.tendance"].valeur
    assert w["median"] == pytest.approx(v["prudent"])
    assert {k: w[k] for k in ("crise", "prudent", "optimiste")} == {k: v[k] for k in ("crise", "prudent", "optimiste")}
    assert p["macro.tendance"].valeur["median"] == v["median"]  # l'original n'est pas modifié


def test_tirage_miroir(monkeypatch):
    """Paramètre lu en miroir (phase 3.2) : sa colonne prudente est tirée au point miroir. Au 10e centile, le
    médian tiré vaut le prudent et le miroir vaut le médian, comme dans le scénario prudent publié."""
    p = Parametres()
    monkeypatch.setattr(inc, "z_tirage", lambda g, i, rho, nom: -inc.Z90)
    c = inc.tirer(p, 1, 0, 1.0)
    v, w = p["macro.multiplicateur"].valeur, c["macro.multiplicateur"].valeur
    assert w["median"] == pytest.approx(v["prudent"])
    assert w["prudent"] == pytest.approx(v["median"])
    assert p["macro.multiplicateur"].valeur["prudent"] == v["prudent"]
    ancien = inc.tirer(p, 1, 0, 1.0, miroir=False)["macro.multiplicateur"].valeur
    assert ancien["prudent"] == v["prudent"]


def test_reference_du_multiplicateur_fixe():
    """Un multiplicateur médian tiré à zéro ne divise plus par zéro (2 et 5 tirages sur 600 écartés avant le
    16/11/2026) : les profils d'emploi sont rapportés au multiplicateur de référence, fixe."""
    from moteur import noyau
    p = Parametres().avec({"macro.multiplicateur/median": 0.0})
    r = noyau.simuler(p, noyau.charger("lisnard"), scenarios=("median",), contrefactuel=False)
    assert r["median"][2037]["deficit"] == r["median"][2037]["deficit"]  # nombre (pas NaN)
    assert Parametres().val("bouclage.multiplicateur_reference") == Parametres().val("macro.multiplicateur", "median")


@pytest.mark.lent
def test_rho1_dixieme_centile_retrouve_le_prudent():
    """Contrôle remis en test (phase 3.2, 16/11/2026) : ρ = 1 et tous les z au 10e centile redonnent le scénario
    prudent publié, à l'écart près des règles propres au prudent (moyennes de jeux, lectures hors miroir). Mesuré le
    16/11/2026, écart au statu quo en 2037 (tirage − publié, points de PIB) : statu quo −0,04 ; de −0,04 (Bertrand) à
    −0,73 (Arthaud) ; avant le tirage des miroirs, jusqu'à −1,36. Mesuré le 21/11/2026, après le taux apparent au
    rythme du refinancement : de −0,04 (Bertrand) à −0,87 (Mélenchon, dont le déficit de 30 % du PIB rend les intérêts
    plus sensibles à la dette nouvelle) ; seuil relevé de 0,8 à 0,9 point. 26/11/2026 (roadmap du moteur R0.5,
    DÉCISION d'Adrien) : Mélenchon 0,917, effet de la table des emplois recalculée sur la population recalée du 25/11
    (micro_emploi_2026.csv : 0,857 → 0,918 à elle seule ; LFI-PRE-01 surtout) ; seuil relevé à 0,95 point. 04/12/2026 (médian symétrique, DÉCISION d'Adrien) : le tirage lit sa colonne médiane
    dans les deux sens, donc le 10e centile prend la valeur prudente aussi pour les effets favorables, que le prudent publié
    lit au médian (MIROIR[prudent] = médian) : écart attendu de −1,45 (Mélenchon), −1,32 (Arthaud), −1,05 (Tondelier),
    −0,94 (Roussel) ; seuil relevé à 1,5 point."""
    from moteur import noyau
    noms = inc.programmes()
    base, propres, listes = inc._preparer(noms)
    z = lambda nom: -inc.Z90
    p = inc.tirer_z(base, z, listes["base"])
    pub_sq = noyau.simuler(base, None, scenarios=("prudent",), contrefactuel=False)["prudent"][2037]["deficit"]
    t_sq = noyau.simuler(p, None, scenarios=("median",), contrefactuel=False)["median"][2037]["deficit"]
    assert abs(t_sq - pub_sq) < 0.1
    for nom in noms:
        pub = noyau.simuler(base, noyau.charger(nom), scenarios=("prudent",), contrefactuel=False)["prudent"][2037]["deficit"]
        prog = noyau.charger(nom)
        if nom in propres:
            prog.pt = inc.tirer_z(propres[nom], z, listes[nom])
        t = noyau.simuler(p, prog, scenarios=("median",), contrefactuel=False)["median"][2037]["deficit"]
        assert abs((t - t_sq) - (pub - pub_sq)) < 1.5, nom


def test_loi_sourcee_remplace_les_colonnes_de_scenario(monkeypatch):
    """Roadmap 6.1 : une loi de lois.yaml remplace les ancres de scénario pour le tirage seulement."""
    from moteur import incertitude as inc
    from moteur.parametres import Parametres
    p = Parametres()
    cle = "macro.ia_productivite"
    monkeypatch.setattr(inc, "_LOIS", {cle: {"prudent": 0.0, "optimiste": 0.01, "source": "essai"}})
    q = inc.tirer_z(p, lambda n: inc.Z90, [(cle, ())])
    assert q.val(cle, "median") == pytest.approx(0.01)
    assert q.val(cle, "optimiste") == p.val(cle, "optimiste")  # colonnes publiées inchangées
    q = inc.tirer_z(p, lambda n: -inc.Z90, [(cle, ())])
    assert q.val(cle, "median") == pytest.approx(0.0)


def test_correlation_historique_productivite_emploi():
    """Roadmap 6.2 : les tendances de la productivité et de l'emploi ne sont pas bonnes ou mauvaises ensemble
    (Insee, comptes nationaux 1978-2025) : la borne ρ = 1 du climat commun n'est pas soutenue par l'histoire."""
    from outils.correlations_historiques import correlations
    c = correlations()["productivite_emploi"]
    assert all(-0.5 < v < 0.3 for v in c.values())
    assert c["glissant_10_ans"] < 0


def test_correlation_historique_taux_productivite():
    """Roadmap du moteur R4.3 (27/11/2026) : le taux réel long (OAT à 10 ans, OCDE) est élevé quand la productivité
    croît vite, y compris hors de leur baisse commune : un taux défavorable va avec une productivité favorable, à
    l'inverse de la borne ρ = 1 (tout favorable ou tout défavorable ensemble)."""
    from outils.correlations_historiques import correlations
    c = correlations()["taux_reel_productivite"]
    assert c["glissant_5_ans"] > 0.7 and c["glissant_5_ans_hors_tendance"] > 0.2 and c["annuel_hors_2020_2021"] > 0.3


def test_rangs_ex_aequo_au_rang_moyen():
    assert inc._rangs([3.0, 1.0, 2.0]) == [2.0, 0.0, 1.0]
    assert inc._rangs([1.0, 2.0, 2.0, 0.0]) == [1.0, 2.5, 2.5, 0.0]
    assert inc._rangs([5.0, 5.0, 5.0]) == [1.0, 1.0, 1.0]


def test_reprise_refusee_si_le_modele_a_change(tmp_path, monkeypatch):
    """Les tirages déjà écrits ne sont repris que s'ils viennent du même état du modèle (02/12/2026)."""
    monkeypatch.setattr(inc, "SORTIE", tmp_path / "incertitude.json")
    calcules = []

    def faux_tirage(i, graine, rho, noms, base, propres, listes):
        calcules.append(i)
        return {"statu_quo": {t: {g: float(i) for g in inc.GRANDEURS} for t in inc.ANNEES_CLES}}

    monkeypatch.setattr(inc, "un_tirage", faux_tirage)
    etat = {"calcul": "a"}
    monkeypatch.setattr(inc, "signature", lambda noms, graine, rho: {"graine": graine, "rho": rho, **etat})
    inc.simuler(3, rho=0.0, noms=[])
    assert calcules == [0, 1, 2]
    calcules.clear()
    inc.simuler(5, rho=0.0, noms=[])          # même état : seuls les tirages manquants sont calculés
    assert calcules == [3, 4]
    calcules.clear()
    etat["calcul"] = "b"                       # paramètres ou code changés : tout est recalculé
    inc.simuler(5, rho=0.0, noms=[])
    assert calcules == [0, 1, 2, 3, 4]
    calcules.clear()
    inc.fichier_signature(0.0, 2029).unlink()  # fichier sans signature (antérieur au 02/12/2026) : recalcul
    inc.simuler(5, rho=0.0, noms=[])
    assert calcules == [0, 1, 2, 3, 4]
