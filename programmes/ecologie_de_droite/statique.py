"""Calculs statiques du programme « Écologie de droite » sur la population synthétique de 2026 (12/12/2026).

Trois calculs que le noyau ne sait pas faire seul, faits sur les mêmes données que lui (population synthétique,
tables OpenFisca de 2026 du dépôt), puis ramenés aux masses du statu quo par un rapport (nouveau / actuel) :

1. impôt unique (proposition 1) : barème de l'ébauche appliqué au coût employeur, aux revenus des indépendants et aux
   pensions, à la place des cotisations, de la CSG, de la CRDS et de l'impôt sur le revenu actuels ;
2. revenu universel d'inactivité (RUI, 800 € par mois) : coût brut par public ;
3. retraites : baisse des pensions au-delà de 3 000 et 5 000 € par mois, part de la masse au-dessus du minimum.

Statique : aucun comportement. Les effets d'offre, d'emploi et de demande passent ensuite par les canaux communs du noyau
(programme.py). Lancer seul : python -m programmes.ecologie_de_droite.statique
"""
from __future__ import annotations

import csv
from functools import lru_cache

from moteur.distribution import DONNEES
from moteur.systeme_actuel import _interp, _table_openfisca

# barème de l'impôt unique (coût employeur, euros de 2026) ; valeur par défaut, le bouton est ecologie_de_droite_calcul.impot_unique.bareme : (seuil bas, taux marginal)
BAREME = ((0.0, 0.0), (12_500.0, 0.51), (24_000.0, 0.51), (40_000.0, 0.57), (55_000.0, 0.63))  # barème révisé (12/12/2026) ; ébauche du texte : 17,9 % de 12 500 à 24 000 €
DEMI_PART_PLAFOND = 1_000.0  # avantage d'une demi-part par enfant, plafonné
RUI_ANNUEL = 800.0 * 12
SMIC_BRUT_ANNUEL = 1_823.03 * 12  # SMIC brut 2026 à temps plein (35 h)
VERSANTS = {"etat_civils": 0.38, "etat_militaires": 0.07, "territoriale": 0.29, "hospitaliere": 0.26}


def bareme(r: float, tranches=None) -> float:
    tranches = tranches or BAREME
    impot = 0.0
    for i, (seuil, taux) in enumerate(tranches):
        haut = tranches[i + 1][0] if i + 1 < len(tranches) else float("inf")
        if r > seuil:
            impot += (min(r, haut) - seuil) * taux
    return impot


def impot_foyer(revenu: float, adultes: int, enfants: int, conjugal: bool = True, tranches=None) -> float:
    """Impôt unique d'un foyer : quotient conjugal (couples imposés ensemble) et demi-part par enfant plafonnée."""
    parts0 = float(adultes) if conjugal else 1.0
    if not conjugal:
        return bareme(revenu, tranches)
    sans_enfant = parts0 * bareme(revenu / parts0, tranches)
    if enfants == 0:
        return sans_enfant
    parts = parts0 + 0.5 * enfants
    avec = parts * bareme(revenu / parts, tranches)
    return max(avec, sans_enfant - DEMI_PART_PLAFOND * enfants)


@lru_cache(maxsize=1)
def population() -> list[dict]:
    with (DONNEES / "population_synthetique_2026.csv").open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    num = ("poids", "salaire_brut", "cout_employeur", "revenu_independant", "chomage_brut", "pension_brute",
           "dividendes", "revenus_fonciers", "plus_values")
    for r in rows:
        for k in num:
            r[k] = float(r[k] or 0.0)
        r["age"] = int(r["age"])
        r["mois_travailles"] = int(r["mois_travailles"] or 0)
        r["handicap"] = r["handicap"] not in ("", "0")
    return rows


def _foyers() -> dict:
    """Foyers : la personne de référence et son conjoint (couple), les enfants à charge ; les autres adultes du
    ménage forment chacun leur foyer."""
    foy: dict = {}
    for r in population():
        if r["role"] in ("ref", "conjoint"):
            cle = (r["menage"], "f")
        elif r["role"] == "enfant" and r["age"] < 18:
            cle = (r["menage"], "f")
        else:
            cle = (r["menage"], r["unite"], id(r))
        foy.setdefault(cle, []).append(r)
    return foy


def _cout_prive_equivalent(brut: float) -> float:
    T = _table_openfisca()
    return _interp(brut, T["brut"], T["cout_du_travail"])


def _prelevements_actuels_prive(brut: float) -> tuple[float, float]:
    """Cotisations + CSG + CRDS (coût − net) et impôt sur le revenu, personne seule (OpenFisca 2026)."""
    T = _table_openfisca()
    cout = _interp(brut, T["brut"], T["cout_du_travail"])
    net = _interp(brut, T["brut"], T["salaire_net"])
    ir = -_interp(brut, T["brut"], T["impot_revenu_restant_a_payer"])
    return cout - net, ir


def _net_public(brut: float) -> tuple[float, float]:
    """Net et impôt sur le revenu d'un agent public (moyenne des quatre versants, personne seule)."""
    net = ir = 0.0
    for v, part in VERSANTS.items():
        T = _table_openfisca(versant=v)
        net += part * _interp(brut, T["brut"], T["salaire_net"])
        ir += part * -_interp(brut, T["brut"], T["impot_revenu_restant_a_payer"])
    return net, ir


@lru_cache(maxsize=1)
def _table_pensions() -> dict:
    with (DONNEES / "openfisca_retraites_2026.csv").open(encoding="utf-8") as f:
        L = list(csv.DictReader(f))
    return {k: [float(x[k]) for x in L] for k in L[0]}


def _prelevements_pension(annuelle: float, couple: bool) -> float:
    T = _table_pensions()
    m = annuelle / 12
    c = "couple" if couple else "seul"
    return (_interp(m, T["pension_brute_mensuelle"], T[f"{c}_prelevements_sociaux"])
            + _interp(m, T["pension_brute_mensuelle"], T[f"{c}_impot_revenu"]))


def impot_unique(conjugal: bool = True, taux_independants_actuel: float | None = None, tranches=None) -> dict:
    """Prélèvements actuels et impôt unique sur la population synthétique (Md€ de 2026, économie de 2026).

    Revenu imposable du foyer : coût employeur des salariés du privé ; coût employeur aligné sur le privé (même brut)
    des agents publics ; revenu des indépendants (lecture haute : tout au barème) ; pensions brutes (sans abattement).
    L'impôt du foyer est réparti entre ses revenus au prorata. Actuel : OpenFisca 2026, personne seule (comme le
    contrôle du statu quo, statu_quo.prelevements_activite) ; indépendants : taux moyen des recettes du statu quo."""
    if taux_independants_actuel is None:
        taux_independants_actuel = 38.19 / 115.7  # structure_impots.independants / revenus de la population
    out = {k: {"actuel": 0.0, "nouveau": 0.0, "base": 0.0} for k in ("prive", "public", "independants", "retraites")}
    out["public"]["cout_actuel"] = 0.0
    out["public"]["cout_aligne"] = 0.0
    out["public"]["net_actuel"] = 0.0
    for membres in _foyers().values():
        adultes = [r for r in membres if not (r["role"] == "enfant" and r["age"] < 18)]
        enfants = len(membres) - len(adultes)
        w = membres[0]["poids"]
        couple = len(adultes) == 2
        revenus = []
        for r in adultes:
            if r["statut"] == "salarie_prive" or (r["salaire_brut"] > 0 and r["statut"] != "agent_public"):
                c = r["cout_employeur"]
                pa, ir = _prelevements_actuels_prive(r["salaire_brut"])
                revenus.append(("prive", c, pa + ir))
            elif r["statut"] == "agent_public":
                c = _cout_prive_equivalent(r["salaire_brut"])
                net, ir = _net_public(r["salaire_brut"])
                revenus.append(("public", c, r["cout_employeur"] - net + ir))
                out["public"]["cout_actuel"] += w * r["cout_employeur"] / 1e9
                out["public"]["cout_aligne"] += w * c / 1e9
                out["public"]["net_actuel"] += w * (net - ir) / 1e9
            if r["revenu_independant"] > 0:
                revenus.append(("independants", r["revenu_independant"],
                                taux_independants_actuel * r["revenu_independant"]))
            if r["pension_brute"] > 0:
                revenus.append(("retraites", r["pension_brute"], _prelevements_pension(r["pension_brute"], couple)))
        tot = sum(x[1] for x in revenus)
        if tot <= 0:
            continue
        imp = impot_foyer(tot, max(1, len(adultes)), enfants, conjugal, tranches) if conjugal else sum(
            bareme(x[1], tranches) for x in revenus)
        for cat, base, actuel in revenus:
            out[cat]["base"] += w * base / 1e9
            out[cat]["actuel"] += w * actuel / 1e9
            out[cat]["nouveau"] += w * imp * base / tot / 1e9
    return out


def rui(recours: float = 1.0, part_etudiants: float = 0.455) -> dict:
    """Coût brut du RUI (Md€ de 2026, économie de 2026), par public, avant les prestations qu'il remplace.

    - adultes sans emploi de 18 ans à l'âge de la retraite (chômeurs, inactifs) : RUI plein ; allocataires de l'AAH
      (inactifs handicapés) exclus, l'AAH étant maintenue et plus haute (lecture) ;
    - étudiants de 18 ans et plus : part_etudiants de RUI plein en moyenne (plein sous le plafond des bourses, moitié
      juste au-dessus, nul au-delà : ≈ 38 % de boursiers + 15 % × 0,5) ;
    - salariés et indépendants : complément au prorata de ce qui manque pour atteindre un SMIC à temps plein
      (revenu d'activité rapporté au SMIC brut annuel) ;
    - enfants mineurs : 15 % du RUI, 30 % dans une famille monoparentale."""
    c = {"sans_emploi": 0.0, "etudiants": 0.0, "complement_actifs": 0.0, "enfants": 0.0}
    n = {k: 0.0 for k in c}
    for r in population():
        w = r["poids"]
        a, st = r["age"], r["statut"]
        if st == "enfant" or (a < 18):
            k = 0.30 if r["type"] == "monoparentale" else 0.15
            c["enfants"] += w * k * RUI_ANNUEL / 1e9
            n["enfants"] += w / 1e6
        elif st in ("chomeur", "inactif") and a < 65:
            if st == "inactif" and r["handicap"]:
                continue
            c["sans_emploi"] += w * recours * RUI_ANNUEL / 1e9
            n["sans_emploi"] += w / 1e6
        elif st == "etudiant":
            c["etudiants"] += w * recours * part_etudiants * RUI_ANNUEL / 1e9
            n["etudiants"] += w / 1e6
        elif st in ("salarie_prive", "agent_public", "independant") and a < 65:
            rev = r["salaire_brut"] + r["revenu_independant"]
            manque = max(0.0, 1.0 - rev / SMIC_BRUT_ANNUEL)
            if manque > 0:
                c["complement_actifs"] += w * recours * manque * RUI_ANNUEL / 1e9
                n["complement_actifs"] += w / 1e6
    return {"cout": c, "personnes_millions": n, "total": sum(c.values())}


def pensions() -> dict:
    """Parts de la masse des pensions de la population synthétique : baisse de 10 % de la part au-delà de 3 000 € par
    mois et de 10 % de plus au-delà de 5 000 € ; masse des pensions au-dessus du minimum vieillesse (ASPA, 1 034 €)."""
    tot = baisse = dessus = 0.0
    for r in population():
        m = r["pension_brute"] / 12
        if m <= 0:
            continue
        w = r["poids"]
        tot += w * m
        baisse += w * (0.10 * max(0.0, m - 3000) + 0.10 * max(0.0, m - 5000))
        if m > 1034.28:
            dessus += w * m
    return {"part_baisse_hautes": baisse / tot, "part_au_dessus_minimum": dessus / tot}


def epargne_obligatoire(age_max: int = 49) -> dict:
    """Versements au fonds (Md€ de 2026, économie de 2026) des salariés de moins de 50 ans : taux nul au SMIC net
    (après impôt unique), 10 % à partir de deux SMIC, linéaire entre les deux, appliqué au revenu net après impôt unique
    (lecture de « jusqu'à 10 % du revenu net après impôt »). Rend aussi la masse de tous les salariés (montée en charge :
    les générations de 50 ans et plus en 2029 restent dans l'ancien système)."""
    smic_cout = _cout_prive_equivalent(SMIC_BRUT_ANNUEL)
    smic_net = smic_cout - bareme(smic_cout)
    jeunes = tous = net_jeunes = 0.0
    for r in population():
        if r["statut"] not in ("salarie_prive", "agent_public") or r["salaire_brut"] <= 0:
            continue
        c = r["cout_employeur"] if r["statut"] == "salarie_prive" else _cout_prive_equivalent(r["salaire_brut"])
        net = c - bareme(c)  # imposition individuelle : ordre de grandeur
        taux = min(0.10, max(0.0, 0.10 * (net - smic_net) / smic_net))
        v = r["poids"] * taux * net / 1e9
        tous += v
        if r["age"] <= age_max:
            jeunes += v
            net_jeunes += r["poids"] * net / 1e9
    return {"versements_moins_50": jeunes, "versements_tous": tous, "net_moins_50": net_jeunes,
            "taux_moyen_moins_50": jeunes / net_jeunes}


if __name__ == "__main__":
    print(epargne_obligatoire())
    for conj in (True, False):
        iu = impot_unique(conjugal=conj)
        print("quotient conjugal" if conj else "imposition individuelle")
        for k, v in iu.items():
            print(f"  {k:13s} base {v['base']:7.1f}  actuel {v['actuel']:6.1f}  impôt unique {v['nouveau']:6.1f}"
                  f"  rapport {v['nouveau'] / v['actuel']:.3f}")
        pu = iu["public"]
        print(f"  public : coût actuel {pu['cout_actuel']:.1f}, aligné {pu['cout_aligne']:.1f}, net actuel {pu['net_actuel']:.1f}")
    print(rui())
    print(pensions())
