"""Canal commun du prix relatif des importations (12/12/2026, docs/canal_prix_relatif.md).

Une mesure rend les produits importés plus chers que les produits français (ajustement carbone aux frontières,
TVA ou accise modulée selon l'origine ou le mode de production). Les acheteurs se reportent en partie sur la
production française : la demande adressée aux producteurs français monte, avec elle le PIB, l'emploi et les
recettes, et les importations baissent.

Déclaration, par les effets physiques d'une mesure (Mesure.physique), en Md€ de 2026 par an de surcoût payé sur les
importations de la catégorie :

- « prix_relatif_md:<catégorie> » : surcoût déjà compté au budget national par une mesure de recettes (ex. accise
  modulée, avec son instrument « consommation ») : le canal n'ajoute que le report vers la production française ;
- « prix_relatif_ue_md:<catégorie> » : surcoût hors du budget national (mesure européenne, ex. ajustement carbone aux
  frontières étendu) : le canal ajoute aussi la perte de pouvoir d'achat et la hausse des prix (inflation importée,
  DÉCISION d'Adrien du 12/12/2026, Q4), par le profil de Mésange d'une hausse de TVA (bouclage.profils_mesange).

Report, forme d'Armington linéarisée : pour un surcoût T sur les importations d'une catégorie dont la part importée
est m, la demande adressée aux producteurs français monte à long terme de σ × (1 − m) × T (σ : élasticité de
substitution du scénario, prix_relatif.elasticite ; miroir quand le surcoût baisse), atteinte par ajustement partiel
au rythme du canal d'offre (offre.vitesse). Cette demande entre dans l'impulsion générique du bouclage (poids 1,
comme une demande adressée) et dans la balance commerciale (importations évitées).

Rien n'est compté sans déclaration : un programme qui ne déclare aucune de ces clés garde exactement ses résultats.
Les baisses d'impôts de production restent hors du canal (DÉCISION d'Adrien du 12/12/2026, Q1 : déjà dans le canal
d'offre et la compétitivité-prix du bouclage).
"""
from __future__ import annotations

from . import statu_quo as sq
from .noyau import Mesure
from .parametres import Parametres

CLE = "prix_relatif_md:"
CLE_UE = "prix_relatif_ue_md:"
MIROIR = {"crise": "optimiste", "prudent": "median", "median": "prudent", "optimiste": "crise"}


def actif(p: Parametres) -> bool:
    return "macro.prix_relatif" in p and bool(p.val("macro.prix_relatif"))


def cles(nom: str) -> bool:
    """Vrai pour une clé physique du canal (lue ici, ignorée par les comptes d'émissions)."""
    return nom.startswith((CLE, CLE_UE))


def surcouts(p: Parametres, mesures, annees) -> dict[str, dict[str, dict[int, float]]]:
    """Surcoûts déclarés, sommés : {"national" | "ue": {catégorie: {année: Md€}}}. Une catégorie inconnue est une
    erreur."""
    cats = p.val("prix_relatif.part_importee")
    out: dict[str, dict[str, dict[int, float]]] = {"national": {}, "ue": {}}
    for m in mesures or []:
        for k, serie in (getattr(m, "physique", None) or {}).items():
            if not cles(k):
                continue
            ue = k.startswith(CLE_UE)
            cat = k[len(CLE_UE if ue else CLE):]
            if cat not in cats:
                raise ValueError(f"Mesure « {m.nom} » : catégorie inconnue du canal prix relatif {cat} "
                                 f"(catégories : {', '.join(cats)})")
            d = out["ue" if ue else "national"].setdefault(cat, {t: 0.0 for t in annees})
            for t in annees:
                d[t] += serie.get(t, 0.0)
    return out


def effets(p: Parametres, s: str, mesures, annees) -> dict | None:
    """Effets du canal, année par année (Md€ de 2026) : demande adressée aux producteurs français en plus
    (« demande », = importations évitées), surcoût hors budget national (« taxe_ue », payé par les résidents).
    None sans déclaration ou canal coupé."""
    if not actif(p):
        return None
    sc = surcouts(p, mesures, annees)
    if not sc["national"] and not sc["ue"]:
        return None
    annees = list(annees)
    m = p.val("prix_relatif.part_importee")
    el = {x: sq._v(p, "prix_relatif.elasticite", x) for x in (s, MIROIR[s])}
    v = sq._v(p, "offre.vitesse", s)
    cible = {t: 0.0 for t in annees}
    taxe_ue = {t: 0.0 for t in annees}
    for origine, par_cat in sc.items():
        for cat, serie in par_cat.items():
            for t in annees:
                x = serie[t]
                # hausse du surcoût : favorable au programme (élasticité du scénario) ; baisse : scénario miroir
                cible[t] += (el[s] if x >= 0 else el[MIROIR[s]]) * (1 - m[cat]) * x
                if origine == "ue":
                    taxe_ue[t] += x
    demande, d = {}, 0.0
    for t in annees:
        d += v * (cible[t] - d)
        demande[t] = d
    return {"demande": demande, "taxe_ue": taxe_ue, "cible": cible}


def mesure_frontiere_carbone(p: Parametres, nom: str, categories: list[str], prix_en_plus: dict[int, float],
                             probabilite: float = 1.0, nationale: bool = False) -> Mesure:
    """Mesure physique d'un prix du carbone aux frontières sur les importations hors Union des catégories données :
    surcoût = émissions importées de la catégorie (prix_relatif.emissions_importees, Mt CO2e) × part hors Union
    (prix_relatif.part_hors_ue) × prix en plus du statu quo (€ de 2026 par tonne, année par année) × probabilité
    d'adoption (mesure européenne : DÉCISION d'Adrien du 12/12/2026, Q3, probabilité affichée par la mesure).
    nationale : vrai si la recette entre au budget national (la mesure de recettes est alors déclarée à part)."""
    mt = p.val("prix_relatif.emissions_importees")
    hors_ue = p.val("prix_relatif.part_hors_ue")
    cle = CLE if nationale else CLE_UE
    physique = {}
    for c in categories:
        if c not in mt:
            raise ValueError(f"{nom} : catégorie sans émissions importées {c} (catégories : {', '.join(mt)})")
        # Mt × €/t = M€ ; /1000 : Md€
        physique[f"{cle}{c}"] = {t: mt[c] * hors_ue * x * probabilite / 1000 for t, x in prix_en_plus.items()}
    note = f"Probabilité d'adoption retenue : {probabilite:.0%}." if probabilite < 1 else ""
    return Mesure(nom, "recettes", {}, nature="physique", physique=physique, note=note)
