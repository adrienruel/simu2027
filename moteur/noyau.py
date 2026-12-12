"""Noyau commun : un programme = le statu quo + des mesures (4 novembre 2026).

Le noyau tient la comptabilité publique de 2029 à 2073 pour tous les programmes : recettes et dépenses par bloc du
statu quo (moteur/statu_quo.py), auxquelles un programme ajoute ses mesures, puis intérêts, dette et déficit au sens
de Maastricht, avec la même mécanique pour tous (taux apparent qui rejoint le taux de marché, effet de Fisher, prime
de taux liée à la dette).

Points d'entrée d'un programme :
- **mesures** : montants (Md€ de 2026, par scénario et par année) qui s'ajoutent à un poste : « recettes », un bloc
  de dépense du statu quo (statu_quo.BLOCS), un bloc nouveau (« nouveau:<nom> », dépense que le système actuel n'a
  pas, comme une nouvelle allocation), ou « participations » (flux de dette hors solde, par exemple des
  participations de l'État remises à un fonds) ;
- **contexte** : ce que le programme change dans l'économie : PIB, inflation, taux d'intérêt en plus ou en moins
  (points), chômage, dette au 31 décembre 2028 (mesures de 2027-2028). La prime de dette est calculée par le noyau seul.

Un programme vide (aucune mesure, aucun contexte) donne exactement le statu quo : c'est le même calcul.

Deux mécanismes génériques servent aux programmes dont des flux dépendent du déficit lui-même (12 novembre 2026) :
- **dynamiques** : objets à état, un par scénario, appelés chaque année (`debut(t, etat)` rend des flux en plus du
  statu quo : PIB, recettes, blocs de dépense, participations, emplois, chômage ; `fin(t, etat)` les met à jour une
  fois les comptes de l'année connus). Exemple : un fonds dont le capital grossit avec l'épargne et rapporte au PIB ;
- **règle de trajectoire** (`Regle`) : cible de déficit (points de PIB) atteinte par des leviers ordonnés, chacun avec
  sa capacité du moment et son rendement au solde. Le noyau fait l'arithmétique (écart à la cible, remplissage des
  leviers dans l'ordre, écritures budgétaires) ; ce que chaque levier fait ensuite (effet récessif, créances) est
  dans le levier. Le noyau publie les comptes avec et sans la règle.
Un programme qui en a besoin fournit `entrees(p)` → {scénario: Entree} au lieu de `mesures` et `contexte` seuls.

Un programme est un objet avec un attribut `nom` et deux méthodes, `mesures(p)` → {scénario: [Mesure]} et
`contexte(p)` → {scénario: {clé: valeur}} (clés de CONTEXTE). Voir moteur/programme_simple.py.
"""
from __future__ import annotations

import importlib
from dataclasses import dataclass, field, replace
from typing import Any, Callable

from .parametres import Parametres

ANNEES = list(range(2029, 2074))
# scénario de référence des sorties à un seul scénario et du comparateur (DÉCISION d'Adrien du 28/11/2026 : le
# médian ; avant, le prudent)
SCENARIO_REFERENCE = "median"
POSTES = ("recettes", "participations")  # en plus des blocs de dépense du statu quo
CONTEXTE = ("pib", "inflation", "taux_supplementaire", "chomage", "dette_depart", "emploi", "emplois_canaux",
            "pib_hors_consommation", "inflation_taux", "taux_marche", "inflation_bouclage", "prix_bouclage", "facture_energie",
            "importations_evitees", "chomeurs_depenses", "generosite_chomage")
# generosite_chomage : {année: (facteur du bloc chômage, facteur du bloc pauvreté)} coût d'un chômeur du programme
# rapporté à celui du statu quo (roadmap 5.4, emploi.generosite_programme)
# chomeurs_depenses : {année: personnes} chômeurs en plus (+) ou en moins (−) du programme par rapport au statu quo
# qui changent les dépenses sensibles au chômage (phase L, roadmap 4.1, emploi.depenses_chomage_programme) : sans les
# canaux dont la mesure compte déjà le budget, ni les seniors, ni la démographie ; le noyau y ajoute les chômeurs de la
# baisse ou de la hausse du PIB par les taux (rétroaction de la phase E1)
# facture_energie : {année: Md€} importations de pétrole et de gaz en plus dues aux mesures (bouclage.facture_energie)
# importations_evitees : {année: Md€} importations remplacées par la production française sous l'effet du canal commun
# du prix relatif des importations (moteur/prix_relatif.py), ajoutées à la balance commerciale (DÉCISION du 12/12/2026)
# prix_bouclage : {année: fraction} niveau des prix en plus du statu quo dû au programme, pour la balance commerciale
# inflation_bouclage : {année: points} inflation due au programme (moteur/bouclage.py) ; les pensions, revalorisées
# au 1er janvier sur l'inflation passée, perdent cette année-là autant de pouvoir d'achat (phase E2)
# inflation_taux : inflation que suivent les taux de marché (effet de Fisher), par défaut l'inflation du programme ;
# en union monétaire, celle de la zone (moteur/bouclage.py, phase E). taux_marche : {année: points} hausse du taux de
# marché au-delà de Fisher (réaction de la BCE), rejointe par le taux apparent au rythme du renouvellement de la dette
# pib_hors_consommation : {année: Md€} part du PIB du programme qui ne va pas à la consommation des ménages (épargne
# retenue, investissement), retirée du PIB pour les émissions importées, qui suivent la consommation
# emploi : personnes en emploi, année par année ; emplois_canaux : {année: {canal: emplois en plus (+) ou en moins (−)
# par rapport au statu quo}}, pour la restitution (la somme n'a pas à retrouver l'écart d'emploi : le reste est publié)


@dataclass
class Mesure:
    """Une mesure : un montant par année sur un poste (Md€ de 2026 ; recettes : + = recette en plus ; bloc de
    dépense : + = dépense en plus ; participations : + = dette remboursée hors solde)."""
    nom: str
    poste: str
    valeurs: dict[int, float]
    nature: str = "mesure"  # mesure, effet_macro, methode (écart de méthode avec le statu quo, à résorber), physique
    note: str = ""
    # effets physiques, sans montant (moteur/ecologie/emissions.py) : {"emissions_mt:<secteur>": {année: Mt}, ...}
    physique: dict[str, dict[int, float]] = field(default_factory=dict)
    vert: str = ""  # classement du budget vert : favorable, defavorable, mixte, neutre ("" : non classé)
    # instrument du canal d'offre commun (moteur/offre.py) : travail, cout_travail, capital_entreprises,
    # capital_menages, successions, consommation, transferts_actifs ("" : pas d'effet d'offre)
    instrument: str = ""
    # incidence d'une mesure sur le travail (instrument « travail ») : proportionnel, ir, bas, haut (moteur/offre.py)
    incidence: str = ""
    # poids dans l'impulsion de demande (clé de demande.poids) quand il diffère de celui du poste et qu'il n'y a pas
    # d'instrument : ex. un capital versé aux ménages sur le poste retraites (« capital_menages », 13/11/2026)
    demande: str = ""
    # soutien aux enfants (canal commun des naissances, moteur/naissances.py) : None = selon le poste (famille : oui),
    # True / False, "garde" (accueil du jeune enfant : effet des places, demographie.creches_effet) ou "conge" (congé
    # indemnisé : demographie.conge_part_soutien du montant)
    enfants: bool | str | None = None
    # mesure « garde » : coût public de fonctionnement d'une place (€ de 2026 par an), pour compter les places créées
    cout_place: float = 0.0
    # fonds de capitalisation hors des administrations publiques (variante de classement, moteur/fonds_apu.py) :
    # "versement" = argent public versé au fonds, consolidé (retiré) si le fonds est compté dans les APU
    fonds: str = ""


@dataclass
class Levier:
    """Un levier de la règle de trajectoire.

    capacite(t, etat) : quantité maximale utilisable cette année (unités du levier : Md€) ;
    rendement : solde gagné par unité utilisée (1 pour une recette, moins de 1 si l'unité fait perdre de la TVA) ;
    ecritures(t, x) : [(poste, montant)] écrits dans les comptes pour x unités, mêmes conventions que les mesures
    (défaut : x × rendement de recettes) ;
    appliquer(t, x, etat) : suite propre au levier (historique, créances, retrait du capital d'un fonds…) ;
    detail(t, x, etat) : grandeurs à publier avec le levier (points de contribution, montants versés…)."""
    nom: str
    capacite: Callable
    rendement: float = 1.0
    ecritures: Callable | None = None
    appliquer: Callable | None = None
    detail: Callable | None = None


@dataclass
class Regle:
    """Règle de trajectoire : ramène le déficit au sens de Maastricht à `cible` (points de PIB) en remplissant les
    leviers dans l'ordre, jusqu'en `derniere_annee`. `automatiques` : fonctions (t, etat, declenchee) → solde (Md€,
    écrit en recettes) qui jouent d'elles-mêmes dès que la règle est déclenchée (déficit au-dessus de la cible la
    première année) et que les leviers déduisent de ce qu'ils ont à couvrir."""
    cible: float
    leviers: list
    derniere_annee: int = 2073
    automatiques: list = field(default_factory=list)
    declenchee: float | None = None


@dataclass
class Entree:
    """Ce qu'un programme donne au noyau pour un scénario."""
    mesures: list
    contexte: dict = field(default_factory=dict)
    dynamiques: list = field(default_factory=list)
    regle: Regle | None = None


@dataclass
class ProgrammeVide:
    nom: str = "statu_quo"
    libelle: str = "Statu quo"

    def mesures(self, p: Parametres) -> dict[str, list[Mesure]]:
        return {}

    def contexte(self, p: Parametres) -> dict[str, dict]:
        return {}


def programmes_disponibles(tous: bool = False) -> list[str]:
    """Statu quo, puis les programmes publiés (programmes/publies.yaml), par ordre alphabétique.

    tous=True : chaque dossier programmes/<nom>/ qui a un programme.py, publié ou non."""
    import yaml
    from .parametres import RACINE
    noms = sorted(d.name for d in (RACINE / "programmes").iterdir() if (d / "programme.py").exists())
    if not tous:
        publies = set(yaml.safe_load((RACINE / "programmes" / "publies.yaml").read_text(encoding="utf-8"))["publies"])
        manquants = publies - set(noms)
        if manquants:
            raise FileNotFoundError(f"programmes/publies.yaml : programmes sans dossier {sorted(manquants)}")
        noms = [n for n in noms if n in publies]
    return ["statu_quo"] + noms


def charger(nom: str):
    """Programme du dossier programmes/<nom>/ (module programme.py, fonction programme())."""
    if nom in ("statu_quo", "vide", None):
        return ProgrammeVide()
    return importlib.import_module(f"programmes.{nom}.programme").programme()


def _valider(m: Mesure) -> None:
    """Poste connu : recettes, participations, un bloc du statu quo, ou un bloc nouveau (« nouveau:<nom> »)."""
    from .statu_quo import BLOCS
    if m.poste not in POSTES + BLOCS and not m.poste.startswith("nouveau:"):
        raise ValueError(f"Mesure « {m.nom} » : poste inconnu {m.poste}")


def prime_marche(p: Parametres, s: str, ratio: float, ratio_ref: float) -> float:
    """Prime de taux de marché liée à la dette (taux) : prime_dette par point de dette/PIB au-dessus ou au-dessous
    de la référence, bornée (macro.prime_dette_bornes). Une dette négative compte pour zéro : l'État qui détient des
    actifs ne prête pas au taux de sa propre signature diminué d'une prime."""
    from .statu_quo import _v
    bas, haut = p.val("macro.prime_dette_bornes")
    brute = _v(p, "macro.prime_dette", s) * (max(ratio, 0.0) - ratio_ref)
    return max(bas, min(haut, brute))


def ecart_taux_borne(p: Parametres, prime: float, supplement: float) -> float:
    """Prime de dette + écart de taux propre à un programme, dont la baisse totale ne peut dépasser l'écart de
    l'OAT au Bund (borne basse de macro.prime_dette_bornes) : la crédibilité ne fait pas passer sous le taux
    allemand, et la prime de dette et une baisse d'écart décidée par un programme ne se cumulent pas au-delà."""
    return max(p.val("macro.prime_dette_bornes")[0], prime + supplement)


def ratio_reference(p: Parametres, s: str) -> float:
    """Dette/PIB de référence de la prime : celle du statu quo en 2029, commune à tous les programmes."""
    from . import statu_quo as sq
    return sq.dette_fin_2028(p) / facteur_2027_2028(p) / sq.pib(p, s)[2029]


def facteur_2027_2028(p: Parametres) -> float:
    """Croissance cumulée de 2027 et 2028 (calendrier.croissance_2027_2028, nulle par défaut : économie de 2026 placée
    en 2029). Non nulle (variante de la décision D3) : la dette de fin 2028 est rapportée à une économie qui a grandi
    pendant ces deux ans, ce qui revient à la diviser par ce facteur, les flux du statu quo restant inchangés."""
    if "calendrier.croissance_2027_2028" not in p:
        return 1.0
    f = 1.0
    for g in p.val("calendrier.croissance_2027_2028").values():
        f *= 1 + g
    return f


def trajectoire(p: Parametres, s: str, mesures: list[Mesure] | None = None, contexte: dict | None = None,
                dynamiques=(), regle: Regle | None = None) -> dict[int, dict]:
    """Comptes de chaque année d'un scénario : statu quo + mesures, dans le contexte du programme.

    Chaque année : flux des dynamiques → PIB, recettes et blocs → mesures → intérêts → règle de trajectoire (si le
    programme en a une) → dette et déficit → mise à jour des dynamiques. Les comptes publiés contiennent ce que la
    règle a fait (`regle`) et le déficit de l'année avant ses leviers (`deficit_avant_regle` : même dette et même PIB
    que le publié, donc PAS le scénario sans règle, que seul `simuler` calcule, en `sans_regle`). Une dynamique peut
    avoir une méthode `quasi_dette()` (Md€ dus en fin d'année hors dette publique, par exemple des créances rendues
    plus tard aux ménages) : publiée en `quasi_dette` et `dette_et_quasi_dette_pib`."""
    from . import statu_quo as sq
    mesures, ctx = mesures or [], contexte or {}
    if regle is not None:
        # copie (R2.2, 25/11/2026) : _appliquer_regle note `declenchee` la première année ; sur l'objet reçu, une
        # règle réutilisée garderait l'état de l'appel précédent sans erreur visible
        regle = replace(regle)
    for m in mesures:
        _valider(m)
    for k in ctx:
        if k not in CONTEXTE:
            raise ValueError(f"Contexte inconnu : {k}")
    y_base = ctx.get("pib") or sq.pib(p, s)
    y = dict(y_base)
    infl = ctx.get("inflation") or sq.inflation(p, s)
    infl_taux = ctx.get("inflation_taux") or infl
    marche = ctx.get("taux_marche") or {}
    sup = ctx.get("taux_supplementaire") or {}
    rec_sq, bl_sq = sq.recettes(p, s), sq.blocs(p, s)
    e = sq.effectifs(p, s)
    chom = ctx.get("chomage") or {t: e[t]["taux_chomage"] * 100 for t in ANNEES}
    emploi = ctx.get("emploi") or {t: e[t]["emploi"] for t in ANNEES}
    canaux = ctx.get("emplois_canaux") or {}
    infl_ref = p.val("calendrier.inflation")
    app0, lt = p.val("macro.taux_apparent_2029"), p.val("macro.taux_long_terme")
    n_lt, mat = p.val("macro.annees_taux_long_terme"), p.val("macro.maturite_moyenne_dette")
    fisher_actif = p.val("inflation.active") and p.val("inflation.effet_fisher")
    dette_prec = (ctx.get("dette_depart") or sq.dette_fin_2028(p)) / facteur_2027_2028(p)
    fisher = prime = bce = 0.0
    # 21/11/2026 (roadmap 1.3) : taux apparent au rythme du refinancement. Chaque année, la dette échue (1 / maturité)
    # et la dette nouvelle (hausse de la dette de l'année précédente) se financent au taux du moment ; le reste garde
    # son taux. Avant : convergence en ligne droite vers le taux long en macro.annees_taux_long_terme ans, plus rapide
    # que la Commission (taux apparent de 4,1 % en 2035 au médian, contre 3,7 % dans le Debt Sustainability Monitor 2025)
    refi = p.val("macro.taux_apparent_refinancement")
    taux_base = app0
    dette_prec_prec = None
    ratio_ref, pib_ref_2029 = ratio_reference(p, s), sq.pib(p, s)[2029]
    ecart_scen = sq._v(p, "macro.ecart_taux_scenario", s)
    # phase E1 (14/11/2026) : la hausse du taux de marché par rapport au statu quo (prime de dette, écart propre au
    # programme, BCE) pèse sur la demande, par les taux des crédits (moteur/bouclage.py) ; le statu quo est le repère
    retro = _retroaction_active(p) and bool(mesures or ctx or dynamiques)
    if retro:
        m_sq = _marche_statu_quo(p, s)
        f_b = p.val("bouclage.forme")
        tr = {sc: sq._v(p, "bouclage.prime_demande", sc) for sc in (s, _MIROIR[s])}
        y_sq = sq.pib(p, s)
    ch_dep = ctx.get("chomeurs_depenses") if p.val("emploi.depenses_chomage_programme") else None
    if ch_dep is not None:
        alloc_ch, part_ac = p.val("emploi.allocation_chomeur_evitee"), p.val("emploi.part_allocation_assurance_chomage")
        part_al = p.val("emploi.part_allocation_logement")
        w_ch = sq.salaires(p, s)
        gen = ctx.get("generosite_chomage") or {}
        ppa_t = ppa_par_emploi(p, s) if p.val("emploi.prime_activite_emplois") else None
    zr = xr = qr = 0.0
    out: dict[int, dict[str, Any]] = {}
    for t in ANNEES:
        etat = {"s": s, "t": t, "dette_prec": dette_prec, "pib": y, "publie": out}
        flux: dict[str, Any] = {"pib": 0.0, "recettes": 0.0, "blocs": {}, "participations": 0.0, "emploi": 0.0, "chomage": 0.0, "detail": {}}
        for d in dynamiques:
            for k, v in (d.debut(t, etat) or {}).items():
                if k == "blocs":
                    for b, x in v.items():
                        flux["blocs"][b] = flux["blocs"].get(b, 0.0) + x
                elif k == "detail":
                    flux["detail"].update(v)
                else:
                    flux[k] += v
        ratio0 = dette_prec / (y[t - 1] if t > 2029 else pib_ref_2029)
        marche_t = ecart_taux_borne(p, prime_marche(p, s, ratio0, ratio_ref), sup.get(t, 0.0)) + marche.get(t, 0.0)
        dy_r = 0.0
        if retro:
            dm = marche_t - m_sq[t]
            # taux plus haut que le statu quo : transmission du scénario ; plus bas : celle du scénario miroir
            k = tr[s] if dm >= 0 else tr[_MIROIR[s]]
            zr = f_b["mu"] * zr + f_b["sigma"] * k * dm * 100
            xr = f_b["b"] * xr - f_b["c"] * qr - zr
            qr += f_b["kappa"] * xr
            dy_r = xr / 100 * y_sq[t]
            # plancher du chômage commun (emploi_canaux.plancher_chomage) : près du chômage incompressible, le PIB en
            # plus par les taux bute sur l'emploi disponible (même raccord exponentiel)
            if dy_r > 0:
                import math
                u0 = chom[t] + flux["chomage"]
                u1 = u0 - _okun(p, s, dy_r, y_base[t] + flux["pib"] + dy_r, e[t])
                u_inc, b_pl = p.val("emploi.chomage_incompressible") * 100, p.val("emploi.marge_plancher") * 100
                if u1 < u_inc + b_pl and u0 > u1:
                    u_star = max(u1, u_inc + b_pl * math.exp((u1 - u_inc - b_pl) / b_pl)) if u0 >= u_inc + b_pl else u0
                    k_pl = max(0.0, min(1.0, (u0 - u_star) / (u0 - u1)))
                    xr *= k_pl
                    dy_r *= k_pl
        y[t] = y_base[t] + flux["pib"] + dy_r
        emplois_taux = dy_r / y[t] * sq._v(p, "macro.emplois_par_point_pib", s) * e[t]["emploi"] if retro else 0.0
        bl = dict(bl_sq[t])
        for b, x in flux["blocs"].items():
            bl[b] = bl.get(b, 0.0) + x
        rec = rec_sq[t] + flux["recettes"] + (dy_r * rec_sq[t] / y_sq[t] if retro else 0.0)
        part = flux["participations"]
        for m in mesures:
            v = m.valeurs.get(t, 0.0)
            if m.poste == "recettes":
                rec += v
            elif m.poste == "participations":
                part += v
            else:
                bl[m.poste] = bl.get(m.poste, 0.0) + v
        # phase E2 : revalorisation en retard sur les prix. Niveau réel d'une pension revalorisée en janvier sur
        # l'inflation de l'année passée : R_t / R_(t-1) = (1 + π_(t-1)) / (1 + π_t), soit un écart au statu quo de −dπ_t
        erosion = 0.0
        if ctx.get("inflation_bouclage") and "retraites" in bl:
            erosion = ctx["inflation_bouclage"].get(t, 0.0) * bl["retraites"]
            bl["retraites"] -= erosion
        # phase L (roadmap 4.1) : dépenses sensibles au chômage (assurance chômage, RSA) sur les chômeurs du programme
        dep_chom = 0.0
        if ch_dep is not None:
            d_ch = ch_dep.get(t, 0.0)
            if retro:
                d_ch -= dy_r / y[t] * sq._v(p, "macro.emplois_par_point_pib", s) * e[t]["emploi"]
            k_ac, k_pa = gen.get(t, (1.0, 1.0))
            base = d_ch * alloc_ch * w_ch[t] / w_ch[2029] / 1e9
            # roadmap 2.4 (22/11/2026) : assurance chômage, aides au logement et RSA évités, parts de la micro
            d_ac, d_al = part_ac * base * k_ac, part_al * base
            d_pa = (1 - part_ac - part_al) * base * k_pa
            # roadmap 5.5 : un emploi en plus (un chômeur en moins) ouvre la prime d'activité
            if ppa_t is not None:
                d_pa -= d_ch * ppa_t[t] * k_pa / 1e9
            dep_chom = d_ac + d_pa + d_al
            bl["chomage"] = bl.get("chomage", 0.0) + d_ac
            bl["logement"] = bl.get("logement", 0.0) + d_al
            bl["pauvrete"] = bl.get("pauvrete", 0.0) + d_pa
        # dette de fin d'année précédente sur le PIB de cette année-là (dette/PIB publiée) ; pour 2029, PIB du statu
        # quo, comme la référence
        ratio = dette_prec / (y[t - 1] if t > 2029 else pib_ref_2029)
        if refi:
            nouvelle = max(0.0, dette_prec - dette_prec_prec) / dette_prec if (dette_prec_prec and dette_prec > 0) else 0.0
            q = min(1.0, 1 / mat + nouvelle)
        else:
            q = 1 / mat
        dette_prec_prec = dette_prec
        prime += (prime_marche(p, s, ratio, ratio_ref) - prime) * q
        if fisher_actif:
            fisher += ((infl_taux[t] - infl_ref) - fisher) * q
        bce += (marche.get(t, 0.0) - bce) * q
        # composantes du taux apparent nominal, publiées pour la décomposition du déficit (moteur/decomposition.py)
        if refi:
            if t > 2029:
                taux_base += (lt - taux_base) * q
        else:
            taux_base = min(lt, app0 + (lt - app0) * (t - 2029) / n_lt)
        taux_prime = ecart_taux_borne(p, prime, sup.get(t, 0.0))
        taux_scen = ecart_scen * min(1.0, (t - 2029) / n_lt)
        nominal = (taux_base + fisher + bce + taux_prime
                   + taux_scen)
        interets_reels = (nominal - infl[t]) * dette_prec
        # emprunt aux ménages déjà dans la dette (phase A6, DÉCISION d'Adrien du 12/11/2026) : ce que l'État leur doit
        # porte le rendement servi (taux_quasi_dette, réel), pas le taux de la dette de marché. Écart compté en intérêts
        interets_menages = 0.0
        for d in dynamiques:
            if getattr(d, "quasi_dette_dans_dette", False) and hasattr(d, "taux_quasi_dette"):
                interets_menages += (d.taux_quasi_dette() - (nominal - infl[t])) * getattr(d, "quasi_dette_debut", 0.0)
        interets_reels += interets_menages
        detail_regle = None
        sans_regle = None
        if regle is not None:
            solde_av = rec - sum(bl.values()) - interets_reels
            sans_regle = -(solde_av - infl[t] * dette_prec) / y[t] * 100
            detail_regle = _appliquer_regle(regle, t, etat, sans_regle / 100, y[t], rec, bl)
            rec, bl = detail_regle.pop("rec"), detail_regle.pop("bl")
        primaire = sum(bl.values())
        solde = rec - primaire - interets_reels
        dette = dette_prec - solde - part
        maastricht = (solde - infl[t] * dette_prec) / y[t]
        out[t] = {
            "pib": y[t], "recettes": rec, "depenses_primaires": primaire, "blocs": bl,
            "interets_reels": interets_reels, "charge_dette": interets_reels + infl[t] * dette_prec,
            "interets_menages": interets_menages, "depenses_chomage_programme": dep_chom,
            "taux_apparent": nominal, "taux_bce": bce, "taux_base": taux_base, "taux_fisher": fisher, "taux_prime": taux_prime,
            "taux_scenario": taux_scen, "dette_debut": dette_prec, "ecart_marche": marche_t, "pib_taux": dy_r, "erosion_pensions": erosion,
            "balance_commerciale": _balance(p, s, y[t], ctx.get("prix_bouclage", {}).get(t, 0.0), t)
                                   - ctx.get("facture_energie", {}).get(t, 0.0) / y[t] * 100
                                   + (ctx["importations_evitees"][t] / y[t] * 100 if "importations_evitees" in ctx else 0.0),
            "facture_energie": ctx.get("facture_energie", {}).get(t, 0.0), "solde_primaire": rec - primaire, "solde": solde, "dette": dette,
            "participations": part, "deficit": -maastricht * 100, "dette_pib": dette / y[t] * 100,
            "chomage": chom[t] + flux["chomage"] - (_okun(p, s, dy_r, y[t], e[t]) if retro else 0.0), "inflation": infl[t] * 100,
            # R3.2 (26/11/2026) : les emplois de la rétroaction des taux (même loi d'Okun que le chômage publié et
            # que les dépenses de chômage ci-dessus) sont aussi dans l'emploi publié ; avant, seul le chômage les voyait
            "emploi": emploi[t] + flux["emploi"] + emplois_taux,
            "emplois_canaux": {**canaux.get(t, {}), **({"Taux d'intérêt (bouclage)": emplois_taux} if retro else {})},
            "retraites_pib": bl["retraites"] / y[t] * 100, "sante_pib": bl["sante"] / y[t] * 100,
            "recettes_pib": rec / y[t] * 100, "depenses_primaires_pib": primaire / y[t] * 100,
            "dynamiques": flux["detail"],
        }
        # balance courante (phase E4) : balance commerciale moins les intérêts en plus versés aux non-résidents
        if "bouclage.non_residents" in p and p.val("macro.bouclage") and (mesures or ctx or dynamiques):
            dch = out[t]["charge_dette"] - _charge_statu_quo(p, s)[t]
            out[t]["balance_courante"] = out[t]["balance_commerciale"] - p.val("bouclage.non_residents") * dch / y[t] * 100
        else:
            out[t]["balance_courante"] = out[t]["balance_commerciale"]
        out[t]["deficit_avant_regle"] = sans_regle if regle is not None else out[t]["deficit"]
        out[t]["deficit_sans_regle"] = out[t]["deficit"]  # remplacé par le vrai scénario sans règle dans simuler
        if regle is not None:
            out[t]["regle"] = detail_regle
        etat.update({"maastricht": maastricht, "dette": dette, "pib_t": y[t], "compte": out[t]})
        for d in dynamiques:
            d.fin(t, etat)
        quasi = sum(d.quasi_dette() for d in dynamiques if hasattr(d, "quasi_dette"))
        # une dynamique dont la quasi-dette est déjà comptée dans la dette (emprunt aux ménages) ne l'ajoute pas deux fois
        hors = sum(d.quasi_dette() for d in dynamiques if hasattr(d, "quasi_dette") and not getattr(d, "quasi_dette_dans_dette", False))
        out[t]["quasi_dette"] = quasi
        out[t]["dette_et_quasi_dette_pib"] = (dette + hors) / y[t] * 100
        dette_prec = dette
    return out


_MIROIR = {"crise": "optimiste", "prudent": "median", "median": "prudent", "optimiste": "crise"}


def _retroaction_active(p: Parametres) -> bool:
    return bool(p.val("macro.bouclage")) and "bouclage.prime_demande" in p and p.val("macro.bouclage_prime_demande")


def _marche_statu_quo(p: Parametres, s: str) -> dict[int, float]:
    """Écart de taux de marché du statu quo (prime de dette, écart du scénario exclu), repère de la rétroaction."""
    cache = p.__dict__.setdefault("_cache", {})
    cle = ("marche_statu_quo", s)
    if cle not in cache:
        r = trajectoire(p, s)
        cache[cle] = {t: r[t]["ecart_marche"] for t in ANNEES}
        cache[("charge_statu_quo", s)] = {t: r[t]["charge_dette"] for t in ANNEES}
    return cache[cle]


def _charge_statu_quo(p: Parametres, s: str) -> dict[int, float]:
    _marche_statu_quo(p, s)
    return p.__dict__["_cache"][("charge_statu_quo", s)]


def _balance(p: Parametres, s: str, y_t: float, prix: float, t: int) -> float:
    """Balance commerciale en écart au statu quo (points de PIB, phase E4) : −alpha × écart de PIB (%) − beta × écart
    du niveau des prix (%), calés sur Mésange (bouclage.exterieur). Zéro pour le statu quo."""
    if "bouclage.exterieur" not in p or not p.val("macro.bouclage"):
        return 0.0
    from .statu_quo import pib
    e = p.val("bouclage.exterieur")
    return -e["alpha"] * (y_t / pib(p, s)[t] - 1) * 100 - e["beta"] * prix * 100


def ppa_par_emploi(p: Parametres, s: str) -> dict[int, float]:
    """Prime d'activité d'un emploi en plus (€ par an, roadmap 5.5) : table OpenFisca 2026 d'une personne seule au
    coût d'un emploi créé (emploi.cout_emploi_cree_smic × coût du SMIC), multipliée par le rapport de la famille des
    chômeurs à la personne seule (emploi.prime_activite_familles, outils/ppa_emplois.py, roadmap 2.4), indexée comme
    la prime du statu quo."""
    from . import statu_quo as sq
    cache = p.__dict__.setdefault("_cache", {})
    if ("ppa_emploi", s) in cache:
        return cache[("ppa_emploi", s)]
    from .systeme_actuel import _interp, _table_openfisca
    T = _table_openfisca()
    c = _interp(p.val("profils.smic_brut_mensuel_2026") * 12, T["brut"], T["cout_du_travail"]) * p.val("emploi.cout_emploi_cree_smic")
    # roadmap 2.4 : prime de la famille de qui prend l'emploi, rapportée à celle d'une personne seule
    v0 = _interp(c, T["cout_du_travail"], T["ppa"]) * p.val("emploi.prime_activite_familles")
    w = sq.salaires(p, s)
    r = sq.revalorisation(p, "prime_activite")
    pa = sq.prime_activite_relative(p, s) if r < 1 else {t: 1.0 for t in ANNEES}
    out = {t: v0 * pa[t] ** (1 - r) * (w[t] / w[2029]) ** r for t in ANNEES}
    cache[("ppa_emploi", s)] = out
    return out


def _okun(p: Parametres, s: str, dy: float, y_t: float, e_t: dict) -> float:
    """Points de chômage en moins pour un PIB en plus de dy (même loi d'Okun que la conjoncture des programmes)."""
    from .statu_quo import _v
    emplois = dy / y_t * _v(p, "macro.emplois_par_point_pib", s) * e_t["emploi"]
    return emplois / (e_t["emploi"] + e_t["chomeurs"]) * 100


def _appliquer_regle(regle: Regle, t: int, etat: dict, avant: float, pib_t: float, rec: float, bl: dict) -> dict:
    """Une année de la règle : déficit `avant` (fraction du PIB, + = déficit) ramené vers la cible."""
    ecart = max(0.0, avant - regle.cible)
    if regle.declenchee is None:
        regle.declenchee = 1.0 if ecart > 0 else 0.0
    auto = sum(a(t, etat, regle.declenchee) for a in regle.automatiques)
    actif = t <= regle.derniere_annee
    # quand le déficit sans règle est sous la cible, la marge absorbe d'abord le coût éventuel des automatiques
    reste = max(0.0, (avant - regle.cible) * pib_t - auto) if actif else 0.0
    bl = dict(bl)
    rec += auto
    utilise, gain, capacites, details = {}, auto, {}, {}
    # gain inscrit dans les comptes (recettes en plus, dépenses en moins) : diffère de `gain` quand un levier compte
    # pour la règle sans être écrit en solde (contribution empruntée aux ménages, 12/11/2026)
    gain_comptes = auto
    for lv in regle.leviers:
        cap = lv.capacite(t, etat)
        capacites[lv.nom] = cap
        x = max(0.0, min(reste / lv.rendement, cap)) if actif else 0.0
        reste -= x * lv.rendement
        gain += x * lv.rendement
        utilise[lv.nom] = x
        for poste, v in (lv.ecritures(t, x) if lv.ecritures else [("recettes", x * lv.rendement)]):
            if poste == "recettes":
                rec += v
                gain_comptes += v
            else:
                bl[poste] = bl.get(poste, 0.0) + v
                gain_comptes -= v
        if lv.appliquer:
            lv.appliquer(t, x, etat)
        if lv.detail:
            details[lv.nom] = lv.detail(t, x, etat)
    return {"avant": avant * 100, "automatiques": auto, "leviers": utilise, "capacites": capacites, "details": details, "gain": gain, "gain_comptes": gain_comptes,
            "reste_a_couvrir": reste, "ecart_cible": ecart * pib_t, "rec": rec, "bl": bl}


def baisse_ecart_taux(p: Parametres, s: str, res: dict[int, dict], ref: dict[int, dict]) -> dict[int, float] | None:
    """Baisse de l'écart de taux gagnée par le résultat, pour tout programme (DÉCISION d'Adrien du 12/11/2026).

    Critère absolu (phase A5, relecture neutre n° 2, point 6 ; DÉCISION d'Adrien du 12/11/2026, soir) : une année
    compte quand le ratio de dette publique baisse (dette / PIB sous celui de l'année d'avant), c'est-à-dire quand le
    solde dépasse celui qui stabilise la dette avec la croissance du scénario. Une année où la dette remonte en fait
    perdre une. Avant : il suffisait d'être sous le déficit du statu quo, qui diverge (une dette à 459 % du PIB
    gardait sa prime de crédibilité). La baisse du taux de la dette (macro.baisse_spread, par scénario : nulle en
    crise et au prudent) monte avec les années acquises, entière au bout de macro.annees_baisse_spread. L'année t ne
    voit que les années passées. `ref` (statu quo) n'est plus lu ; gardé pour l'appel. None : aucune baisse (barème
    nul ou dette jamais en baisse)."""
    bareme, duree = p.val("macro.baisse_spread", s), p.val("macro.annees_baisse_spread")
    if not bareme:
        return None
    acquises, jamais, out, prec = 0, True, {}, None
    for t in ANNEES:
        out[t] = -bareme * min(1.0, acquises / duree)
        r = res[t]["dette_pib"]
        if prec is not None:
            if r < prec - 1e-9:
                acquises, jamais = min(duree, acquises + 1), False
            else:
                acquises = max(0, acquises - 1)
        prec = r
    return None if jamais else out


def _deux_passes(p: Parametres, s: str, fabrique, ref: dict[int, dict]) -> dict[int, dict]:
    """Trajectoire d'un scénario, puis une seconde avec la baisse de l'écart de taux que son déficit a gagnée.
    fabrique() rend (mesures, contexte, dynamiques, règle), dynamiques et règle neuves à chaque appel."""
    res = trajectoire(p, s, *fabrique())
    sup = baisse_ecart_taux(p, s, res, ref)
    if sup is None:
        return res
    def passe(sup):
        mes, ctx, dyn, regle = fabrique()
        deja = (ctx or {}).get("taux_supplementaire") or {}
        return trajectoire(p, s, mes, {**(ctx or {}), "taux_supplementaire": {t: deja.get(t, 0.0) + sup[t] for t in ANNEES}}, dyn, regle)
    res = passe(sup)
    if p.val("macro.point_fixe_baisse_spread"):
        # R3.1 : recalculer tant que la baisse gagnée par la trajectoire diffère de celle qui l'a produite. La baisse
        # ne dépend que du nombre d'années où la dette recule : elle se stabilise en quelques passes (6 au plus au
        # 25/11/2026) ; au-delà de 10, la dernière passe est gardée et le nombre de passes le dit.
        passes = 2
        vus = [sup]
        while passes < 10:
            nouveau = baisse_ecart_taux(p, s, res, ref) or {t: 0.0 for t in ANNEES}
            if all(nouveau[t] == sup[t] for t in ANNEES):
                break
            if any(all(nouveau[t] == v[t] for t in ANNEES) for v in vus):
                # cycle (29/11/2026) : la baisse gagnée revient à une baisse déjà essayée ; on garde, année par
                # année, la plus petite baisse du cycle (côté prudent) et on s'arrête après une dernière passe
                cycle = vus[next(i for i, v in enumerate(vus) if all(nouveau[t] == v[t] for t in ANNEES)):]
                sup = {t: min(v[t] for v in cycle) if all(v[t] >= 0 for v in cycle) else max(v[t] for v in cycle)
                       for t in ANNEES}
                res = passe(sup)
                passes += 1
                for t in ANNEES:
                    res[t]["cycle_ecart_taux"] = len(cycle)
                break
            sup = nouveau
            vus.append(sup)
            res = passe(sup)
            passes += 1
        for t in ANNEES:
            res[t]["passes_ecart_taux"] = passes
    for t in ANNEES:
        res[t]["baisse_ecart_taux"] = -sup[t]
    return res


def hors_domaine(res: dict[str, dict[int, dict]], base: dict[str, dict[int, dict]] | None = None,
                 dette_pib_max: float = 250.0, ecart_pib_max: float = 0.10,
                 balance_max: float = 2.0) -> dict[str, dict]:
    """Garde-fou de lecture (roadmap du moteur 25/11/2026, R3.3) : première année, par scénario, où la trajectoire
    sort du domaine où le noyau reste une approximation défendable. Ne change aucun résultat.

    - dette au-delà de dette_pib_max % du PIB : ni la croissance ni les comportements ne réagissent à la dette dans le
      noyau (hors prime de dette bornée), la suite est une trajectoire mécanique ;
    - PIB qui s'écarte de plus de ecart_pib_max (en part) du statu quo `base` : au-delà des chocs pour lesquels les
      multiplicateurs et la balance commerciale linéaire sont calés (Mésange) ;
    - balance commerciale qui s'écarte de plus de balance_max points de PIB du statu quo (R3.4, 26/11/2026) : les
      variantes de Mésange qui calent `_balance` restent sous 1 point ; au-delà, l'approximation linéaire (surtout le
      terme de prix) est hors de son domaine. Signalée, pas bornée : la balance n'entre dans aucun autre calcul.
    Seuils par défaut à confirmer (250 %, 10 % et 2 points). Rend {scénario: {"dette": année ou None, "pib": année ou
    None, "balance": année ou None}}."""
    out = {}
    for s, v in res.items():
        dette = next((t for t in sorted(v) if v[t]["dette_pib"] > dette_pib_max), None)
        pib = None
        if base is not None and s in base:
            pib = next((t for t in sorted(v) if t in base[s]
                        and abs(v[t]["pib"] / base[s][t]["pib"] - 1) > ecart_pib_max), None)
        balance = next((t for t in sorted(v) if abs(v[t].get("balance_commerciale", 0.0)) > balance_max), None)
        out[s] = {"dette": dette, "pib": pib, "balance": balance}
    return out


CLES_SANS_REGLE = ("deficit", "dette", "dette_pib", "pib", "solde", "solde_primaire", "chomage", "quasi_dette",
                   "dette_et_quasi_dette_pib")


def simuler(p: Parametres | None = None, programme=None, scenarios=None, contrefactuel: bool = True) -> dict[str, dict[int, dict]]:
    """Les quatre scénarios d'un programme (statu quo si programme est None) ; `scenarios` : seulement ceux-là.

    Programme avec une règle de trajectoire : le scénario sans règle est recalculé en entier (mêmes mesures et même
    contexte, dynamiques neuves, aucune règle ; ou `programme.entrees_sans_regle` s'il existe), publié en
    `sans_regle` ; `deficit_sans_regle` est son déficit (relecture indépendante du 11/11/2026 : l'ancien « sans
    règle » gardait la dette et le PIB déjà modifiés par la règle des années précédentes). contrefactuel=False : pas
    de second passage (deficit_sans_regle vaut alors None pour ces programmes).

    Tout programme : baisse de l'écart de taux gagnée par le résultat (`baisse_ecart_taux`)."""
    from .statu_quo import SCENARIOS
    p = p or Parametres()
    programme = programme or ProgrammeVide()
    noms = [s for s in SCENARIOS if scenarios is None or s in scenarios]
    ref = {s: trajectoire(p, s) for s in noms}  # statu quo : repère de la baisse de l'écart de taux
    if hasattr(programme, "entrees"):
        def fabrique(s, source, avec_regle=True):
            def f():
                e = source(p, (s,))[s]
                return e.mesures, e.contexte, e.dynamiques, (e.regle if avec_regle else None)
            return f
        avec_regle = {s for s in noms if programme.entrees(p, (s,))[s].regle is not None}
        out = {s: _deux_passes(p, s, fabrique(s, programme.entrees), ref[s]) for s in noms}
        # le programme peut fournir ses entrées sans règle (ce qui dépend de la règle ailleurs que dans ses leviers
        # change aussi) ; sinon : mêmes entrées, dynamiques neuves, règle ignorée
        source = getattr(programme, "entrees_sans_regle", programme.entrees)
        for s in noms:
            if s in avec_regle:
                sans = _deux_passes(p, s, fabrique(s, source, avec_regle=False), ref[s]) if contrefactuel else None
                for t, c in out[s].items():
                    c["sans_regle"] = {k: sans[t][k] for k in CLES_SANS_REGLE} if sans else None
                    c["deficit_sans_regle"] = sans[t]["deficit"] if sans else None
        return out
    mes, ctx = programme.mesures(p), programme.contexte(p)
    return {s: _deux_passes(p, s, lambda s=s: (mes.get(s), ctx.get(s), (), None), ref[s]) for s in noms}


def resultats(p: Parametres | None = None, scenarios=None) -> dict[str, dict[int, dict]]:
    """Scénarios du programme de p.programme (dossier programmes/<nom>/) sur le noyau commun."""
    p = p or Parametres()
    return simuler(p, charger(p.programme), scenarios)  # type: ignore[arg-type]  # None : charger refuse


def bilan_mesures(programme, p: Parametres, s: str = "prudent", annees=(2029, 2037, 2050, 2073)) -> list[dict]:
    """Effet de chaque mesure sur le solde (Md€ ; + = améliore le solde), pour la restitution."""
    out = []
    for m in programme.mesures(p).get(s, []):
        if m.nature == "physique":
            continue
        signe = 1 if m.poste == "recettes" else (0 if m.poste == "participations" else -1)
        out.append({"nom": m.nom, "poste": m.poste, "nature": m.nature,
                    **{t: signe * m.valeurs.get(t, 0.0) for t in annees}})
    return out


if __name__ == "__main__":
    import sys
    from .statu_quo import SCENARIOS, simuler as simuler_sq
    nom = sys.argv[1] if len(sys.argv) > 1 else "statu_quo"
    p = Parametres()
    prog = charger(nom)
    res, sq = simuler(p, prog), simuler_sq(p)
    annees = (2029, 2037, 2050, 2073)
    print(f"{nom} contre le statu quo (prudent) — effet de chaque mesure sur le solde (Md€ de 2026, + = mieux)")
    for x in sorted(bilan_mesures(prog, p, annees=annees), key=lambda x: -abs(x[2050])):
        print(f"  {x['nature']:<12}" + "".join(f"{x[t]:9.1f}" for t in annees) + f"  {x['nom']}")
    print("Déficit (% du PIB) : programme / statu quo")
    for s in SCENARIOS:
        print(f"  {s:<10}" + "  ".join(f"{t} : {res[s][t]['deficit']:.2f} / {sq[s][t]['deficit']:.2f}" for t in annees[:3]))
