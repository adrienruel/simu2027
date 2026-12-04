"""Consommation : volumes, TVA en retour et marges des entreprises quand un prix change (roadmap 3.1, 03/12/2026).

Une mesure marquée `prix:` change le prix payé par les ménages (baisse ou hausse de TVA sur une liste de produits). Le
moteur chiffrait jusqu'ici son coût statique (volumes fixes). Ce module ajoute trois effets, avec les mêmes règles
pour tous les programmes :

1. Le volume acheté bouge : q = élasticité × répercussion × variation du prix (élasticité de court terme la première
   année, de long terme après `consommation_prix.delai_annees`, Labandeira et al. 2017 pour l'énergie).
2. La TVA en retour : la base hors taxe change de q, au nouveau taux. Avec M le montant statique (négatif pour une
   baisse), τ0 l'ancien taux et τ1 le nouveau : TVA en retour = M / (τ1 − τ0) × q × (τ1 − (1 + τ1) × κ), où κ = τ/(1 + τ) est la part de la TVA moyenne dans le
   prix TTC : le volume en plus remplace d'autres achats, qui perdent leur TVA (relecture du 04/12/2026 ; avant, la TVA
   du volume en plus n'était pas nette de celle des achats déplacés).
3. Les marges : la part de la baisse de TVA qui ne passe pas dans le prix (1 − répercussion) reste aux entreprises,
   qui paient l'IS dessus (taux effectif d'`entreprises.retour_is_charges`). Une hausse non répercutée fait l'inverse.

Pas d'effet de revenu ni d'emploi ici : le pouvoir d'achat gagné est déjà dans l'impulsion de demande (moteur/offre.py,
instrument « consommation »). Une hausse de prix prend le scénario miroir pour l'élasticité (règle commune : prudent).
Le chiffre d'affaires du secteur (hors taxe) est donné par `chiffre_affaires`.
"""
from __future__ import annotations

from moteur.noyau import Mesure

from .miroir import MIROIR  # table unique (04/12/2026)
FAMILLES = {"energie": "energie", "produits": "produits"}


def _kappa(p) -> float:
    """Part de la TVA dans le prix TTC d'un achat moyen (τ / (1 + τ), taux moyen de la TVA du système actuel)."""
    tau = float(p.val("systeme_actuel.taux_tva_moyen"))
    return tau / (1.0 + tau)


def _elasticite(p, s: str, famille: str, t: int, debut: int, hausse: bool) -> float:
    sc = MIROIR[s] if hausse else s
    ct = p.val(f"consommation_prix.elasticite_{famille}_ct", sc)
    lt = p.val(f"consommation_prix.elasticite_{famille}_lt", sc)
    d = max(1.0, float(p.val("consommation_prix.delai_annees", sc)))
    w = min(1.0, max(0.0, (t - debut) / d))
    return ct + (lt - ct) * w


def _repercussion(p, s: str, y: dict) -> float:
    cle = "taux_normal" if y.get("repercussion", "normal") == "normal" else "taux_reduit"
    return float(p.val(f"consommation_prix.repercussion_{cle}", s))


def volume(p, s: str, x: dict, t: int) -> float:
    """Variation relative du volume acheté l'année t (+ = plus de consommation)."""
    y = x["prix"]
    if "baisse_relative" in y:  # prix bloqué : la baisse du prix payé est donnée directement
        d = float(y["baisse_relative"])  # < 0 : le prix payé baisse, le volume monte ; une hausse du prix prend le miroir
        return -_elasticite(p, s, y["famille"], t, int(x["debut"]), d > 0) * d
    t0, t1 = float(y["tva_avant"]), float(y["tva_apres"])
    hausse = t1 > t0
    dprix = _repercussion(p, s, y) * (t1 - t0) / (1.0 + t0)
    return -_elasticite(p, s, y["famille"], t, int(x["debut"]), hausse) * dprix


def chiffre_affaires(p, s: str, x: dict, serie: dict) -> dict[int, float]:
    """Variation du chiffre d'affaires hors taxe des entreprises du secteur (Md€) : base hors taxe × volume."""
    y = x["prix"]
    if "baisse_relative" in y:
        return {}  # prix bloqué : pas de base hors taxe unique, chiffre d'affaires non calculé
    t0, t1 = float(y["tva_avant"]), float(y["tva_apres"])
    base = {t: v / (t1 - t0) for t, v in serie.items()}
    return {t: base[t] * volume(p, s, x, t) for t in serie}


def suites(p, s: str, x: dict, serie: dict, court: str) -> list:
    """Mesures de TVA en retour et d'IS sur les marges pour une mesure annotée `prix:` (serie : montant statique)."""
    y = x["prix"]
    if "baisse_relative" in y:
        # prix bloqué (baisse relative d du prix payé, k = fiscalité par unité après le blocage / prix du statu quo) :
        # coût statique M = − d × P0 × V ; recette en plus = q × V × k × P0 = − M × q × k / d, avec q = élasticité × d
        # Net de la TVA des achats déplacés (relecture du 04/12/2026) : le volume en plus est payé par moins d'autres achats,
        # qui portaient la TVA moyenne (κ = τ/(1 + τ) du prix TTC) ; le multiplicateur dépense déjà le gain sur le panier moyen.
        d, k = float(y["baisse_relative"]), float(y["part_fiscale_apres"])
        kap = _kappa(p)
        return [Mesure(f"{x['id']} — fiscalité sur les volumes de carburant en plus, nette de la TVA des achats déplacés", "recettes",
                       {t: v * volume(p, s, x, t) / d * (k - kap * (1.0 + d)) for t, v in serie.items()}, note=court,
                       demande="consommation")]
    t0, t1 = float(y["tva_avant"]), float(y["tva_apres"])
    if t1 == t0:
        return []
    # TVA du volume en plus (nouveau taux t1 sur la base hors taxe v / (t1 − t0)), moins celle des achats déplacés
    # (relecture du 04/12/2026 : le gain est déjà dépensé par le multiplicateur sur le panier moyen)
    r = (t1 - (1.0 + t1) * _kappa(p)) / (t1 - t0)
    ident = x["id"]
    out = []
    if r:
        out.append(Mesure(f"{ident} — TVA en retour : volumes achetés qui changent, nette de la TVA des achats déplacés", "recettes",
                          {t: v * r * volume(p, s, x, t) for t, v in serie.items()}, note=court, demande="consommation"))
    rep = _repercussion(p, s, y)
    if rep < 1.0:
        rc = p.val("entreprises.retour_is_charges")
        # La part non répercutée (1 − rep) baisse le prix hors taxe : (1 − rep) × M / (1 + τ1) de marge absorbée (hausse) ou
        # gardée (baisse), M étant le montant statique TTC. L'IS prend son taux effectif sur les employeurs soumis à l'IS ;
        # la TVA perd (ou gagne) τ1 fois cette variation de la base hors taxe (relecture du 03/12/2026, C7).
        marge = {t: (1.0 - rep) * v / (1.0 + t1) for t, v in serie.items()}
        out.append(Mesure(f"{ident} — impôt sur les sociétés : variation de TVA non répercutée, absorbée par les marges", "recettes",
                          {t: -m * rc["taux_is_effectif"] * rc["part_employeurs_is"] for t, m in marge.items()}, note=court,
                          demande="capital_entreprises"))
        if t1 > 0:
            out.append(Mesure(f"{ident} — TVA : prix hors taxe qui baisse (ou monte) avec la part non répercutée", "recettes",
                              {t: -t1 * m for t, m in marge.items()}, note=court, demande="consommation"))
    return out


# --- TVA de la consommation induite par le revenu des ménages, calée sur la micro (03/12/2026, refondue le 04/12/2026) ----
_CALAGE: dict | None = None
BASES_MENAGES_ACTIVES = False  # vrai pour le calage (outils/micro_tva.py), qui lit BASES_MENAGES même sans calage
BASES_MENAGES: dict = {}  # (programme, jeton des paramètres, scénario) → {année : PIB en plus par le revenu des ménages × part des recettes}


def calage_tva_micro() -> dict[str, float]:
    """{programme: facteur} lu dans parametres/donnees/micro_tva_2026.csv (outils/micro_tva.py) : TVA induite de la micro
    (effet direct sur les ménages, OpenFisca, plus les flux venus des entreprises) rapportée à la TVA implicite de la
    macro sur le même périmètre (voir base_menages), médian 2032. Hors de [0,5 ; 2], ou de signe contraire : facteur 1 et
    écart publié (relecture du 04/12/2026 ; avant, le facteur était borné et cachait l'écart)."""
    global _CALAGE
    if _CALAGE is None:
        import csv
        from moteur.parametres import RACINE
        _CALAGE = {}
        f = RACINE / "parametres" / "donnees" / "micro_tva_2026.csv"
        if f.exists():
            with f.open(encoding="utf-8") as g:
                _CALAGE = {l["programme"]: float(l["facteur"]) for l in csv.DictReader(g)}
    return _CALAGE


def base_menages(p, s: str, liste_demande: list, actif: bool) -> dict:
    """PIB en plus (Md€) que l'impulsion des seuls ménages (premier tour : transferts, pensions, travail, cotisations,
    consommation, capital des ménages) produit par le multiplicateur : le périmètre de la TVA de la micro. Relecture du
    04/12/2026 : avant, la TVA de la macro comptait aussi la dépense de l'État et l'offre, que la micro ne voit pas, et un
    programme qui dépense avait un facteur trop bas, un programme qui baisse les impôts des ménages un facteur trop haut."""
    from . import offre, bouclage
    from .programme_simple import multiplicateur
    annees = range(2027, 2074)
    imp = offre.impulsion_menages(p, liste_demande, annees)
    if not actif:
        return {t: 0.0 for t in annees}
    ms = [m for m in liste_demande if m.nature == "physique" or offre.cle_demande(m) in offre.CLES_MENAGES]
    return (bouclage.reponse(p, s, imp, annees, ms)["dpib"] if bouclage.actif(p) else multiplicateur(p, s, imp, annees))


def tva_calee_micro(p, s: str, nom: str, dpib_menages: dict, part_rec: dict, part_tva) -> list:
    """Ligne « TVA de la consommation, calée sur la micro » : le niveau vient de la micro (consommation des ménages
    selon leur revenu, par décile), la dynamique de la macro. On ajoute (facteur − 1) fois la TVA implicite du seul
    multiplicateur des ménages (base_menages × part des recettes × part de la TVA) : ni l'offre, ni la dépense de l'État,
    ni le fonds ne reçoivent le facteur. Pas d'effet sur le PIB."""
    k = calage_tva_micro().get(nom)
    if k is None or abs(k - 1.0) < 1e-9:
        return []
    base = {t: dpib_menages[t] * part_rec[t] for t in dpib_menages if t in part_rec}
    if not any(base.values()):
        return []
    return [Mesure(f"Effet macro : TVA de la consommation, calée sur la micro (facteur {str(round(k, 2)).replace('.', ',')} ; "
                   "calage seulement entre 0,5 et 2)", "recettes",
                   {t: (k - 1.0) * part_tva(t) * v for t, v in base.items()}, nature="effet_macro")]
