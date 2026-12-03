"""Séparation entre hypothèses communes et programme (4 novembre 2026)."""

import pytest

from moteur import parametres as mp
from moteur.parametres import ErreurParametre, Parametres


def test_sans_programme_seulement_les_fichiers_communs():
    """Depuis le 16/11/2026, Parametres() ne charge que les hypothèses communes ; un programme s'ajoute par son nom."""
    p = Parametres()
    assert p.programme is None
    assert {f.name for f in p.origine.values()} == {"economie.yaml", "options.yaml", "statu_quo.yaml", "ecologie.yaml", "microsimulation.yaml"}
    q = Parametres(programme="philippe")
    fichiers = {f.name if "commun" in str(f) else "programme" for f in q.origine.values()}
    assert q.programme == "philippe" and fichiers == {f.name for f in p.origine.values()} | {"programme"}


def test_hypotheses_communes_sans_mesure_du_programme():
    """Les fichiers communs ne contiennent que des sources, des hypothèses et des options de modèle :
    aucune décision de programme (les décisions admises sont des choix entre sources ou de modèle ; l'élasticité des
    moyens de l'enseignement aux effectifs, sans source, est devenue une décision de modèle en C1, le 13/11/2026 ; la corrélation des tirages de l'incertitude publie ses
    deux bornes, décision du 14/11/2026 ; la lecture commune des capitalisations sans taux, règle identique pour
    tous les programmes, décision du 16/11/2026)."""
    p = Parametres()
    decisions = sorted(x.cle for x in p if x.statut == "DECISION" and p.origine[x.cle].name == "economie.yaml")
    # programme_commun (16/11/2026, phase J2) : lectures communes à tous, rangées là au lieu d'être recopiées dans
    # chaque programme (multiplicateur actif pour tous ; allègements qui suivent le SMIC selon la loi actuelle ;
    # calendrier des économies non détaillées)
    # emploi.depenses_chomage_programme (18/11/2026, phase L, roadmap 4.1) : règle de modèle commune
    # 18/11/2026, roadmap 5.4 à 5.6 : générosité des allocations, prime d'activité des emplois, retour de l'incidence
    # demographie.ecole_cohortes et taux_emploi_tendance (19/11/2026, phase P) : options de modèle communes
    # demographie.conge_part_soutien (20/11/2026, phase Q) : règle commune du canal des naissances (congés indemnisés)
    # roadmap 4.4 (22/11/2026) : écarts de prélèvement des canaux communs du capital et des entrepreneurs individuels
    # roadmap du moteur R3.1 (26/11/2026) : baisse de l'écart de taux au point fixe, option de modèle commune (désactivée)
    # 29/11/2026 : tendance de productivité du COR au médian (décision d'Adrien, médian de référence)
    # 27/11/2026 : facteurs de scénario du barème de l'assurance chômage, 2027-2028 projetées (D3), BCE hors du calcul,
    # réaction des marchés en variante (décisions d'Adrien)
    assert decisions == ["assurance_chomage.facteurs", "bouclage.bce", "bouclage.echelle_profils_impots", "calendrier.croissance_2027_2028", "calendrier.inflation", "demographie.conge_part_soutien", "demographie.ecole_cohortes", "demographie.scenario_fecondite", "demographie.taux_emploi_tendance", "dividendes.ecart_prelevement_salaire_dividende", "emploi.depenses_chomage_programme", "emploi.generosite_programme", "emploi.prelevements_programme", "emploi.prime_activite_emplois", "entreprises.ecart_prelevement_ei_is", "entreprises.incidence_retour_budget", "incertitude.correlation", "lectures_communes.capitalisation", "macro.point_fixe_baisse_spread", "macro.taux_apparent_refinancement", "macro.tendance", "ministeres.elasticite_eleves_etudiants", "offre.micro_emploi", "programme_commun.enveloppe_debut", "programme_commun.enveloppe_plein", "programme_commun.macro_multiplicateur_actif", "programme_commun.smic_allegements_suivent_smic", "sante_trajectoire.pente_phase_1"]


def _programme_temporaire(tmp_path, monkeypatch, texte_en_plus: str) -> str:
    racine = tmp_path / "racine"
    (racine / "programmes" / "essai").mkdir(parents=True)
    source = mp.dossier_programme("philippe") / "parametres.yaml"
    (racine / "programmes" / "essai" / "parametres.yaml").write_text(
        source.read_text(encoding="utf-8") + texte_en_plus, encoding="utf-8")
    monkeypatch.setattr(mp, "RACINE", racine)
    return "essai"


def test_un_programme_ne_redefinit_pas_une_hypothese_commune(tmp_path, monkeypatch):
    nom = _programme_temporaire(tmp_path, monkeypatch, (
        "\nmacro_essai_bis:\n  x:\n    valeur: 1\n    unite: taux\n    statut: HYPOTHESE\n"
        "\nchomage:\n  taux_2026:\n    valeur: 0.05\n    unite: taux\n    statut: HYPOTHESE\n"))
    with pytest.raises(ErreurParametre, match="chomage.taux_2026 défini deux fois"):
        Parametres(programme=nom)


def test_programme_inconnu():
    with pytest.raises(FileNotFoundError):
        Parametres(programme="inexistant")


def test_copie_garde_le_programme():
    p = Parametres(programme="philippe")
    assert p.avec({"macro.prime_dette": 0}).programme == p.programme == "philippe"
    assert p.en_crise().programme == p.programme




def test_participations_ont_une_fin():
    """Analyse indépendante du 27/11/2026 : un achat d'actifs (poste participations) sans `fin` est compté chaque
    année (Roussel : 250 Md€ par an au lieu d'un achat unique). Toute mesure sur ce poste doit dire quand elle s'arrête."""
    import yaml
    from pathlib import Path
    for f in Path(__file__).resolve().parents[1].glob("programmes/*/parametres.yaml"):
        for groupe in (yaml.safe_load(f.read_text(encoding="utf-8")) or {}).values():
            if not isinstance(groupe, dict):
                continue
            for nom, par in groupe.items():
                v = par.get("valeur") if isinstance(par, dict) else None
                if isinstance(v, dict) and v.get("poste") == "participations":
                    assert "fin" in v, f"{f.parent.name} {nom} : participation sans fin"


def test_cumul_participations_plafonne():
    """Audit I6 (27/11/2026) : les achats d'actifs cumulés d'un programme restent sous 15 % du PIB de 2029 (Roussel,
    nationalisations : 250 Md€, 8 % du PIB ; Mélenchon : 90 Md€). Un compte annuel au lieu d'un achat unique les
    ferait dépasser de loin, comme avant la correction de C1 (2 250 Md€ en 2037)."""
    from moteur import noyau
    from moteur import statu_quo as sq
    from moteur.parametres import Parametres
    pib = sq.pib(Parametres(), "prudent")[2029]
    for nom in noyau.programmes_disponibles()[1:]:
        prog, p = noyau.charger(nom), Parametres(programme=nom)
        for s, mesures in prog.mesures(p).items():
            # les achats d'actifs d'un fonds de capitalisation public (Lisnard, 03/12/2026) s'accumulent sur toute la période,
            # avec le réinvestissement de leur rendement : plafonnés à part, en part du PIB de la dernière année
            hors_fonds = sum(sum(m.valeurs.values()) for m in mesures
                             if m.poste == "participations" and "fonds public de capitalisation" not in m.nom)
            assert abs(hors_fonds) < 0.15 * pib, f"{nom} ({s}) : participations cumulées {hors_fonds:.0f} Md€"
            fonds = sum(sum(m.valeurs.values()) for m in mesures
                        if m.poste == "participations" and "fonds public de capitalisation" in m.nom)
            assert abs(fonds) < 0.30 * sq.pib(Parametres(), s)[2073], f"{nom} ({s}) : fonds public {fonds:.0f} Md€"
