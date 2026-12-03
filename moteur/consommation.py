"""Consommation : volumes, TVA en retour et marges des entreprises quand un prix change (roadmap 3.1, 03/12/2026).

Une mesure marquée `prix:` change le prix payé par les ménages (baisse ou hausse de TVA sur une liste de produits). Le
moteur chiffrait jusqu'ici son coût statique (volumes fixes). Ce module ajoute trois effets, avec les mêmes règles
pour tous les programmes :

1. Le volume acheté bouge : q = élasticité × répercussion × variation du prix (élasticité de court terme la première
   année, de long terme après `consommation_prix.delai_annees`, Labandeira et al. 2017 pour l'énergie).
2. La TVA en retour : la base hors taxe change de q, au nouveau taux. Avec M le montant statique (négatif pour une
   baisse), τ0 l'ancien taux et τ1 le nouveau : TVA en retour = M × τ1 / (τ1 − τ0) × q (zéro si le nouveau taux est 0).
3. Les marges : la part de la baisse de TVA qui ne passe pas dans le prix (1 − répercussion) reste aux entreprises,
   qui paient l'IS dessus (taux effectif d'`entreprises.retour_is_charges`). Une hausse non répercutée fait l'inverse.

Pas d'effet de revenu ni d'emploi ici : le pouvoir d'achat gagné est déjà dans l'impulsion de demande (moteur/offre.py,
instrument « consommation »). Une hausse de prix prend le scénario miroir pour l'élasticité (règle commune : prudent).
Le chiffre d'affaires du secteur (hors taxe) est donné par `chiffre_affaires`.
"""
from __future__ import annotations

from moteur.noyau import Mesure

MIROIR = {"crise": "optimiste", "prudent": "median", "median": "prudent", "optimiste": "crise"}
FAMILLES = {"energie": "energie", "produits": "produits"}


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
        d = float(y["baisse_relative"])
        return _elasticite(p, s, y["famille"], t, int(x["debut"]), d < 0) * d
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
        d, k = float(y["baisse_relative"]), float(y["part_fiscale_apres"])
        return [Mesure(f"{x['id']} — fiscalité sur les volumes de carburant en plus", "recettes",
                       {t: -v * k * volume(p, s, x, t) / d for t, v in serie.items()}, note=court)]
    t0, t1 = float(y["tva_avant"]), float(y["tva_apres"])
    if t1 == t0:
        return []
    r = t1 / (t1 - t0) if t1 > 0 else 0.0
    ident = x["id"]
    out = []
    if r:  # nouveau taux nul : la TVA en retour est nulle, pas de ligne
        out.append(Mesure(f"{ident} — TVA en retour : volumes achetés qui changent", "recettes",
                          {t: v * r * volume(p, s, x, t) for t, v in serie.items()}, note=court))
    rep = _repercussion(p, s, y)
    if rep < 1.0:
        rc = p.val("entreprises.retour_is_charges")
        # montant statique négatif (baisse) : la part non répercutée, (1 − rep), reste aux entreprises ; l'IS prend
        # son taux effectif dessus (+ pour une baisse). Même signe que la mesure : − M × (1 − rep) × taux.
        out.append(Mesure(f"{ident} — impôt sur les sociétés : baisse de TVA gardée dans les marges", "recettes",
                          {t: -v * (1.0 - rep) * rc["taux_is_effectif"] for t, v in serie.items()}, note=court))
    return out


# --- TVA de la consommation induite par le revenu des ménages, calée sur la micro (03/12/2026) -------------------------
_CALAGE: dict | None = None
LIGNES_MACRO = ("Effet macro : multiplicateur", "Effet d'offre : impôts et transferts")


def calage_tva_micro() -> dict[str, float]:
    """{programme: facteur} lu dans parametres/donnees/micro_tva_2026.csv (outils/micro_tva.py) : TVA induite de la micro
    (effet direct sur les ménages, OpenFisca, plus les flux venus des entreprises) rapportée à la TVA implicite de la
    macro (part de la TVA dans les recettes × effets macro), médian 2032, bornée à [0,5 ; 2]."""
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


_CALAGE_ANNEES: dict | None = None


def calage_tva_annees() -> dict[tuple[str, str, int], float]:
    """{(programme, scénario, année): facteur} lu dans parametres/donnees/micro_tva_annees.csv (colonnes programme,
    scenario, annee, facteur ; scenario vide : tous les scénarios), sans bornes : facteur par année et par scénario
    quand la micro vieillie est disponible. Prioritaire sur le facteur constant de `calage_tva_micro`."""
    global _CALAGE_ANNEES
    if _CALAGE_ANNEES is None:
        import csv
        from moteur.parametres import RACINE
        _CALAGE_ANNEES = {}
        f = RACINE / "parametres" / "donnees" / "micro_tva_annees.csv"
        if f.exists():
            with f.open(encoding="utf-8") as g:
                for l in csv.DictReader(g):
                    _CALAGE_ANNEES[(l["programme"], l.get("scenario", ""), int(l["annee"]))] = float(l["facteur"])
    return _CALAGE_ANNEES


def facteur_tva(nom: str, s: str, t: int) -> float | None:
    """Facteur de calage de la TVA pour un programme, un scénario et une année (année la plus proche si l'année manque)."""
    ann = calage_tva_annees()
    mine = {a: v for (n, sc, a), v in ann.items() if n == nom and sc in (s, "")}
    if mine:
        a = min(mine, key=lambda x: abs(x - t))
        return mine[a]
    return calage_tva_micro().get(nom)


def tva_calee_micro(p, s: str, nom: str, liste: list, part_tva) -> list:
    """Ligne « TVA de la consommation, calée sur la micro » : le niveau vient de la micro (consommation des ménages
    selon leur revenu, par décile), la dynamique de la macro. Les lignes d'effet macro comptent déjà la TVA au taux moyen
    de la part de la TVA dans les recettes ; on ajoute (facteur − 1) fois cette TVA implicite. Ni double compte avec la
    macro (même base), ni effet sur le PIB (le multiplicateur et l'offre ne changent pas)."""
    if nom not in calage_tva_micro() and not any(n == nom for (n, _, _) in calage_tva_annees()):
        return []
    base = {}
    for m in liste:
        if m.nature == "effet_macro" and m.poste == "recettes" and m.nom.startswith(LIGNES_MACRO):
            for t, v in m.valeurs.items():
                base[t] = base.get(t, 0.0) + v
    if not base:
        return []
    k0 = facteur_tva(nom, s, 2032)
    return [Mesure(f"Effet macro : TVA de la consommation, calée sur la micro (facteur {k0:.2f} en 2032)", "recettes",
                   {t: (facteur_tva(nom, s, t) - 1.0) * part_tva(t) * v for t, v in base.items()}, nature="effet_macro")]
