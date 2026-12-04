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


def test_tva_energie_baisse_nette_des_achats_deplaces():
    """Une baisse de TVA sur l'énergie augmente les volumes, mais la TVA du volume en plus (5,5 % du prix hors taxe) est
    inférieure à celle des achats qu'il remplace (TVA moyenne ≈ 11 % du TTC) : la TVA en retour est nette, négative et
    petite (relecture du 04/12/2026), et croît avec le délai."""
    x = _mesure("le_pen", "RN-FIS-01", "median", "TVA en retour")
    assert x is not None and x.valeurs[2029] < 0 and x.valeurs[2040] < x.valeurs[2029]
    statique = _mesure("le_pen", "RN-FIS-01", "median", "TVA de 20 %")
    assert abs(x.valeurs[2040]) < 0.05 * abs(statique.valeurs[2040])


def test_taux_zero_tva_des_achats_deplaces_et_marges():
    m0 = _mesure("le_pen", "RN-FIS-02", "median", "TVA en retour")
    assert m0 is not None and m0.valeurs[2029] <= 0  # plus de TVA sur le volume en plus, mais celle des achats déplacés se perd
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


def test_comportement_entreprises_investissement_et_coefficients():
    """La micro répartit la réponse du moteur : coefficients de taille de moyenne 1 (pondérée par l'investissement) ;
    une baisse de l'IS fait monter l'investissement, un peu moins que le moteur (taux réduit, déficitaires)."""
    import numpy as np
    from outils import entreprises_comportement as ec
    from outils import entreprises_mesures as em
    base = em.Base()
    rho = ec.coefficients_taille(base)
    inv = np.array([e["investissement"] for e in base.pop], dtype=float)
    pis = np.array([e["part_is"] for e in base.pop], dtype=float)
    w = base.w * inv * pis
    assert (w @ rho) / w.sum() == pytest.approx(1.0)
    ens = next(l for l in ec.effets("lisnard", base) if l["mesure"] == "LIS-FIS-03" and l["taille"] == "ensemble")
    assert 0 < ens["investissement_en_plus_md"] < ens["macro_investissement_en_plus_md"]


def test_reconciliation_incidence_identite():
    """Le bilan A-D : ce qui arrive aux ménages (salaires + prix + actionnaires) égale le montant laissé aux entreprises."""
    from outils import reconciliation as rec
    b = {l["poste"]: l["md"] for l in rec.bilan("lisnard")}
    assert b["Vers les ménages : total"] == pytest.approx(b["Laissé aux entreprises (impôts en moins)"], abs=0.02)


def test_tva_calee_sur_la_micro():
    """La ligne calée vaut (facteur − 1) × TVA implicite du multiplicateur des ménages seuls (ni offre, ni dépense de
    l'État, ni fonds) ; sans entrée de calage, aucune ligne (relecture du 04/12/2026). Programme calé (facteur dans les bornes) : Le Pen."""
    p = Parametres(programme="le_pen")
    k = consommation.calage_tva_micro()["le_pen"]
    consommation.BASES_MENAGES_ACTIVES = True
    try:
        ms = noyau.charger("le_pen").mesures(p)["median"]
        base = consommation.BASES_MENAGES[("le_pen", p.jeton, "median")]
    finally:
        consommation.BASES_MENAGES_ACTIVES = False
    ligne = next(m for m in ms if m.nom.startswith("Effet macro : TVA de la consommation, calée"))
    from moteur import statu_quo as sq
    part = sq.tva(p, "median")[2032]["total"] / sq.recettes(p, "median")[2032]
    assert ligne.valeurs[2032] == pytest.approx((k - 1.0) * part * base[2032])
    assert consommation.tva_calee_micro(p, "median", "inconnu", {2032: 1.0}, {2032: 1.0}, lambda t: part) == []


def test_base_menages_exclut_la_depense_de_l_etat():
    """L'impulsion des ménages ne contient ni la dépense de l'État, ni l'éducation, ni le capital des entreprises."""
    from moteur import offre
    from moteur.noyau import Mesure
    p = Parametres()
    dep = Mesure("dépense", "sante", {2030: 10.0})
    transfert = Mesure("transfert", "famille", {2030: 10.0})
    assert offre.impulsion_menages(p, [dep], [2030])[2030] == 0.0
    assert offre.impulsion_menages(p, [transfert], [2030])[2030] > 0.0


def test_miroir_median_symetrique_et_table_unique():
    """Décision du 04/12/2026 : le médian lit sa propre colonne dans les deux sens ; une seule table dans le moteur."""
    from moteur.miroir import MIROIR
    assert MIROIR == {"crise": "optimiste", "prudent": "median", "median": "median", "optimiste": "crise"}
    import pathlib
    import re
    for f in pathlib.Path("moteur").glob("*.py"):
        assert not re.search(r"^_?MIROIR *= *\{", f.read_text(encoding="utf-8"), re.M) or f.name == "miroir.py", f.name


def test_fonds_investi_dans_le_capital():
    """03/12/2026 : les versements d'un fonds de capitalisation s'investissent dans le capital (hors éviction de
    l'épargne volontaire) et produisent du PIB ; sans versement, rien. 04/12/2026 : rendement décroissant et pensions
    versées (le capital sort du fonds à la liquidation)."""
    from moteur import capital
    from moteur.parametres import Parametres
    from moteur.noyau import ANNEES
    p = Parametres()
    r = capital.fonds_investi(p, "median", {t: 10.0 for t in ANNEES}, ANNEES)
    ev = p.val("consommation.eviction_epargne_volontaire", "median")
    assert r["flux"][2030] == pytest.approx(10.0 * (1 - ev))
    assert r["capital"][2050] > r["capital"][2030] > 0
    # le rendement du fonds est réinvesti, un peu moins que r (rendement décroissant) : K_t ≤ K_(t−1) × (1 + r) + flux_t
    r_f = p.val("fonds_capitalisation.rendement_financier", "median")
    borne = r["capital"][2031] - r["flux"][2031]
    assert 0.97 * r["capital"][2030] * (1 + r_f) < borne <= r["capital"][2030] * (1 + r_f)
    assert r["pib"][2050] < r["capital"][2050] * capital.valeur_euro(p, "median")  # produit marginal décroissant
    assert all(v == 0 for v in capital.fonds_investi(p, "median", {}, ANNEES)["pib"].values())
    # pensions : rien tant que personne n'est à la retraite (entrants : première cohorte après 44 ans), puis des rentes
    assert r["pensions"][2030] == 0 and r["pensions"][2073] > r["pensions"][2050] > 0
    e = capital.fonds_investi(p, "median", {}, ANNEES, None, {t: 10.0 for t in ANNEES})
    assert max(e["pensions"][t] for t in range(2029, 2072)) == 0
    # un fonds public de réserve ne verse rien et cumule ses versements
    n = capital.fonds_investi(p, "median", {}, ANNEES, {t: 5.0 for t in ANNEES})
    assert n["reserve"][2073] == pytest.approx(n["capital"][2073]) and n["pensions"][2073] == 0


def test_droits_du_fonds_par_decile():
    """03/12/2026 : les droits accumulés se répartissent entre les dix déciles et leur somme est celle des versements
    capitalisés ; ils croissent entre 2037 et 2050 ; Lisnard (fonds public) n'en a pas."""
    from outils import export_droits_fonds as ed
    p = Parametres()
    l = ed.main()
    for nom in ed.PROGRAMMES:
        for t in ed.ANS:
            tot = sum(x["droits_md"] for x in l if x["programme"] == nom and x["annee"] == t)
            assert tot == pytest.approx(ed.droits(p, nom)[t], rel=1e-3)
        assert ed.droits(p, nom)[2050] > ed.droits(p, nom)[2037] > 0
    assert "lisnard" not in {x["programme"] for x in l}


def test_mesures_de_prix_annotees():
    """03/12/2026 : l'accise de Zemmour, la TVA écologique de Tondelier et la TVA du solaire de Retailleau passent par la
    règle commune (volumes, TVA en retour, marges)."""
    p = Parametres()
    for nom, ident, motif in (("zemmour", "ZEM-FIS-01b", "fiscalité sur les volumes"), ("tondelier", "REC-40", "TVA en retour"),
                              ("retailleau", "RET-ENE-02b", "TVA en retour")):
        ms = noyau.charger(nom).mesures(p)["median"]
        assert any(m.nom.startswith(ident) and motif in m.nom for m in ms), (nom, ident)


def test_fonds_public_de_lisnard_ne_baisse_pas_la_dette():
    """03/12/2026 : l'économie de la désindexation est achetée en actifs par le fonds public : la dette brute ne baisse pas
    (participations négatives égales aux versements et au revenu réinvesti), le fonds touche un revenu, et la macro n'en
    investit que la part qui devient de l'épargne nationale (poids de demande des retraites)."""
    p = Parametres()
    ms = noyau.charger("lisnard").mesures(p)["median"]
    achat = next(m for m in ms if "achat d'actifs" in m.nom)
    revenu = next(m for m in ms if "revenu des actifs" in m.nom)
    inv = next(m for m in ms if "investissements du fonds" in m.nom)
    eco = next(m for m in ms if m.nom.startswith("LIS-RET-01 — pensions au-delà"))
    for t in (2030, 2037, 2050):
        verse = -eco.valeurs[t]
        assert achat.poste == "participations" and achat.valeurs[t] == pytest.approx(-(verse + revenu.valeurs[t]))
        assert revenu.valeurs[t] > 0
        assert inv.physique["fonds_investi_net_md"][t] == pytest.approx(p.val("demande.poids")["retraites"] * verse)


def test_cotisations_obligatoires_baissent_la_consommation():
    """03/12/2026 : l'épargne forcée du privé baisse la demande (hors éviction de l'épargne volontaire), sans effet sur le solde."""
    from moteur import offre
    p = Parametres()
    ms = noyau.charger("retailleau").mesures(p)["median"]
    m = next(x for x in ms if "consommation en moins" in x.nom)
    ev = p.val("consommation.eviction_epargne_volontaire", "median")
    assert m.poste == "recettes" and not m.valeurs and m.nature == "physique"
    assert m.physique["demande_md"][2037] < 0
    assert offre.impulsion(p, [m], (2037,))[2037] == pytest.approx(m.physique["demande_md"][2037])
    assert 0 < ev < 1
