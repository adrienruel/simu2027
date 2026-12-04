"""Effets économiques communs des mesures : demande et offre, instrument par instrument (6 novembre 2026).

Demande (`poids_demande`) : le multiplicateur commun (macro.multiplicateur) vaut pour la dépense publique ; chaque
mesure entre dans l'impulsion budgétaire avec un poids selon ce qu'elle est (demande.poids : transferts ciblés,
pensions, impôts sur le travail, la consommation, les entreprises, le capital…), d'après les comparaisons de modèles
de la zone euro (Kilponen et al., 2015 ; Coenen et al., 2012).

Offre (`effets`) : effet durable d'un prélèvement ou d'un transfert sur le PIB, ajouté au multiplicateur, qui
s'efface :

- chaque mesure porte un instrument (Mesure.instrument) ; le canal additionne, année par année, le prélèvement en
  moins (recettes : −montant) ou le transfert aux actifs en moins, en points du PIB du statu quo ;
- **travail** : calculé cellule par cellule sur les distributions de salaires de 2026 (privé et public), au revenu
  net d'OpenFisca : la mesure est répartie entre cellules selon son incidence (Mesure.incidence : « proportionnel »
  aux prélèvements, « ir » à l'impôt sur le revenu, « bas » : montant égal par contribuable de l'impôt sur le revenu
  jusqu'à 2,5 SMIC, « haut » : impôt sur le revenu au-delà de 4 SMIC, « milieu » : prélèvements entre 1,6 et 3,5 SMIC
  (allègements), « plafond » : salaire au-delà du plafond de la Sécurité sociale, ou « openfisca:<réforme> » : réforme
  calculée par OpenFisca, offre (gain à travailler, personnes seules et neuf cas de couples) et demande (coût du
  travail) cellule par cellule ; « …@0,62 » : seule cette part du montant porte sur les revenus du travail) ; chaque cellule réagit au revenu net en plus
  avec l'élasticité de participation de sa tranche (plus forte en bas) et celle des heures ; effet sur le PIB = travail
  en plus pondéré par le coût × part du travail ;
- **entreprises** : même élasticité de l'investissement au coût du capital que les cohortes d'entreprises
  (macro.elasticite_invest) ; effet = part du capital × capital en plus ;
- **autres instruments** : élasticités de long terme de offre.* (coût du travail : Mésange ; capital des ménages,
  successions, consommation, transferts aux actifs) ;
- quand l'instrument joue pour le programme (baisse), l'élasticité du scénario ; quand il joue contre (hausse),
  celle du scénario miroir (crise ↔ optimiste, prudent ↔ médian) ;
- montée par ajustement partiel (offre.vitesse, ≈ 10 % de l'écart par an, profil de Mésange), à partir de 2027 ;
- recettes : le PIB en plus qui vient de l'emploi rapporte la part des recettes dans le PIB du statu quo ; celui qui
  vient de la productivité (PRODUCTIVITE, hors part d'emploi) rapporte le dividende de productivité du statu quo
  (statu_quo.dividende_productivite : les dépenses indexées sur les salaires montent aussi ; 12/11/2026) ;
- emplois : offre de travail et transferts : venus de l'inactivité (le chômage ne bouge pas) ; coût du travail,
  entreprises, consommation : pris sur le chômage.

Le canal ne remplace pas les effets propres déjà comptés par un programme (SMIC, assurance chômage de Tondelier,
postes publics) : ces mesures ne portent pas d'instrument.
"""
from __future__ import annotations

from . import statu_quo as sq
from .noyau import ANNEES, Mesure
from .parametres import Parametres

INSTRUMENTS = ("travail", "cout_travail", "capital_entreprises", "capital_menages", "successions", "consommation",
               "transferts_actifs", "investissement_public", "education", "recherche")
INCIDENCES = ("proportionnel", "ir", "bas", "haut", "milieu", "plafond")
# zones de salaire d'une baisse ou d'une hausse du coût du travail déclarée (chantier 2.1, 21/11/2026) : la mesure
# passe alors par la demande de travail cellule par cellule (offre.demande_travail, par tranche de salaire), au lieu de
# l'élasticité agrégée de Mésange (offre.elasticite_cout_travail), gardée pour les mesures sans zone
ZONES_COUT = ("smic", "milieu", "prive")
LIBELLES = {"travail": "prélèvements sur le travail", "cout_travail": "coût du travail",
            "capital_entreprises": "fiscalité des entreprises", "capital_menages": "fiscalité du capital des ménages",
            "successions": "successions", "consommation": "TVA et accises", "transferts_actifs": "transferts aux actifs",
            "investissement_public": "investissement public", "education": "éducation (capital humain)",
            "recherche": "recherche publique"}
# part de l'effet sur le PIB qui est de l'emploi (hors travail, calculé par cellule), et part de ces emplois qui vient
# de l'inactivité (le reste : chômage)
EMPLOI = {"travail": (None, 1.0), "cout_travail": (1.0, 0.0), "capital_entreprises": (0.3, 0.0),
          "capital_menages": (0.0, 0.0), "successions": (0.0, 0.0), "consommation": (0.5, 0.0),
          "transferts_actifs": (1.0, 1.0), "investissement_public": (0.5, 0.0), "education": (0.0, 0.0),
          "recherche": (0.0, 0.0)}
from .miroir import MIROIR  # table unique (04/12/2026)
# instruments dont l'effet sur le PIB (hors part d'emploi, EMPLOI) passe par la productivité : le salaire moyen monte,
# et avec lui les dépenses indexées ; le solde n'en garde que le dividende de productivité du statu quo
PRODUCTIVITE = ("capital_entreprises", "capital_menages", "successions", "investissement_public", "education", "recherche")
TRANSFERTS_CIBLES = ("famille", "logement", "pauvrete", "chomage", "aah_invalidite")
# SMIC brut et plafond de la Sécurité sociale de 2026, annuels : paramètres sourcés (R2.4, 25/11/2026)
SMIC_BRUT_2026 = Parametres().val("profils.smic_brut_mensuel_2026") * 12
PLAFOND_SS_2026 = float(Parametres().val("profils.plafond_securite_sociale_mensuel_2026") * 12)


def actif(p: Parametres) -> bool:
    return bool(p.val("offre.actif"))


# ------------------------------------------------------------------------------------------------ demande
def cle_demande(m: Mesure) -> str:
    """Clé de demande.poids d'une mesure."""
    if m.demande:
        return m.demande
    if m.instrument:
        return m.instrument if m.instrument != "transferts_actifs" else "transferts_cibles"
    if m.poste == "recettes":
        return "autre_recette"
    if m.poste == "retraites":
        return "retraites"
    if m.poste in TRANSFERTS_CIBLES:
        return "transferts_cibles"
    return "depense"


def poids_demande(p: Parametres, m: Mesure) -> float:
    """Poids d'une mesure dans l'impulsion budgétaire (1 : dépense publique)."""
    return p.val("demande.poids")[cle_demande(m)]


# Clés dont l'impulsion passe d'abord par le revenu des ménages (premier tour) : le périmètre de la micro, pour caler la TVA
# induite (moteur/consommation.py, relecture du 04/12/2026). Hors dépense de l'État, éducation, recherche et capital des
# entreprises, que la micro ne voit pas.
CLES_MENAGES = ("transferts_cibles", "retraites", "travail", "cout_travail", "consommation", "capital_menages", "successions",
                "autre_recette")


def impulsion_menages(p: Parametres, mesures: list[Mesure], annees) -> dict[int, float]:
    """Impulsion de demande des seules mesures qui passent par le revenu des ménages (voir CLES_MENAGES)."""
    return impulsion(p, [m for m in mesures if m.nature == "physique" or cle_demande(m) in CLES_MENAGES], annees)


def impulsion(p: Parametres, mesures: list[Mesure], annees) -> dict[int, float]:
    """Coût net des mesures pondéré par leur poids de demande (Md€ ; + = relance)."""
    out = {t: 0.0 for t in annees}
    for m in mesures:
        # demande sans solde (cotisations de capitalisation obligatoire : épargne forcée des ménages, 03/12/2026) : Md€ de
        # consommation en moins (négatif), compté tel quel dans l'impulsion
        for t, v in (m.physique.get("demande_md") or {}).items():
            if t in out:
                out[t] += v
        if m.poste == "participations" or m.nature == "physique":
            continue
        k = poids_demande(p, m)
        for t in annees:
            v = m.valeurs.get(t, 0.0)
            out[t] += k * (-v if m.poste == "recettes" else v)
    return out


# ------------------------------------------------------------------------------------------------ offre : travail
def _cellules(p: Parametres) -> list[dict]:
    """Cellules de salariés de 2026 (privé et agents publics) : effectif, coût, brut, net (après IR), prélèvements,
    impôt sur le revenu (OpenFisca 2026)."""
    cache = p.__dict__.setdefault("_cache", {})
    if "offre_cellules" in cache:
        return cache["offre_cellules"]
    from .recettes.impot_salaires import effectifs_prive_2026, effectifs_public_2026
    from .systeme_actuel import _interp, _table_openfisca
    out = []
    for d, tables in ((effectifs_prive_2026(p), {"prive": 1.0}),
                      (effectifs_public_2026(p), p.val("statu_quo.versants_fonction_publique"))):
        for nom, wv in tables.items():
            prive = nom == "prive"
            T = _table_openfisca() if nom == "prive" else _table_openfisca(versant=nom)
            x = T["cout_du_travail"]
            for c, n in zip(d.milieux, d.effectifs):
                net = _interp(c, x, T["salaire_net"]) + _interp(c, x, T["impot_revenu_restant_a_payer"])
                if n <= 0 or net <= 0:
                    continue
                out.append({"n": n * wv, "cout": c, "brut": _interp(c, x, T["brut"]), "net": net, "prive": prive,
                            "prelevements": c - net, "ir": -_interp(c, x, T["impot_revenu_restant_a_payer"])})
    cache["offre_cellules"] = out
    return out


_TABLES_OFFRE: dict = {}


def _table_offre(nom: str) -> dict:
    """Table d'OpenFisca pour l'offre de travail (outils/openfisca_offre.py) : brut, coût, revenu disponible d'une
    personne seule et d'un couple (second apporteur). Lue une fois par processus : ne pas la modifier."""
    if nom not in _TABLES_OFFRE:
        _TABLES_OFFRE[nom] = _lire_table_offre(nom)
    return _TABLES_OFFRE[nom]


def _lire_table_offre(nom: str) -> dict:
    import csv
    from .distribution import DONNEES
    with (DONNEES / f"openfisca_offre_{nom}_2026.csv").open(encoding="utf-8") as f:
        lignes = sorted(({k: float(v) for k, v in l.items()} for l in csv.DictReader(f)), key=lambda l: l["brut"])
    return {k: [l[k] for l in lignes] for k in lignes[0]}


def _cas_couples(p: Parametres) -> list[tuple[str, float]]:
    """Colonnes des neuf cas de couples des tables d'OpenFisca et leur poids (offre.couples_cas)."""
    from outils.openfisca_offre import CONJOINTS, ENFANTS, colonne_couple
    w = p.val("offre.couples_cas")
    return [(colonne_couple(c, e), wc * we) for c, wc in zip(CONJOINTS, w["conjoints"]) for e, we in zip(ENFANTS, w["enfants"])]


def _reactions_openfisca(nom: str, brut: float, cas_couples: list[tuple[str, float]]) -> dict:
    """Pour une réforme calculée par OpenFisca, au salaire brut donné : variations relatives du gain à travailler
    (participation) et du taux de revenu net marginal (heures), pour une personne seule et en moyenne sur les couples
    (second apporteur) ; prélèvements en moins (salaire net après impôt sur le revenu en plus, moins coût du travail en
    plus), prestations en plus, coût du travail en plus (relatif)."""
    from .systeme_actuel import _interp
    a, r = _table_offre("actuel"), _table_offre(nom)
    h = max(1000.0, 0.02 * brut)
    dc = _interp(brut + h, a["brut"], a["cout_du_travail"]) - _interp(brut, a["brut"], a["cout_du_travail"])

    def reaction(col):
        def disp(T, b):
            return _interp(b, T["brut"], T[col])
        g0, g1 = disp(a, brut) - disp(a, 0.0), disp(r, brut) - disp(r, 0.0)
        m0 = (disp(a, brut + h) - disp(a, brut)) / dc
        m1 = (disp(r, brut + h) - disp(r, brut)) / dc
        return {"participation": (g1 - g0) / g0 if g0 > 0 else 0.0, "heures": (m1 - m0) / m0 if m0 > 0 else 0.0,
                "disponible": disp(r, brut) - disp(a, brut)}
    out = {"seul": reaction("disponible_seul")}
    cp = {"participation": 0.0, "heures": 0.0}
    for col, w in cas_couples:
        x = reaction(f"disponible_{col}")
        cp["participation"] += w * x["participation"]
        cp["heures"] += w * x["heures"]
    out["couple"] = cp
    c0, c1 = _interp(brut, a["brut"], a["cout_du_travail"]), _interp(brut, r["brut"], r["cout_du_travail"])
    di = _interp(brut, r["brut"], r["net_apres_ir_seul"]) - _interp(brut, a["brut"], a["net_apres_ir_seul"])
    out["prelevements_en_moins"] = di - (c1 - c0)
    out["prestations_en_plus"] = out["seul"]["disponible"] - di
    out["cout_relatif"] = (c1 - c0) / c0 if c0 > 0 else 0.0
    return out


def statique_openfisca(p: Parametres, nom: str) -> dict:
    """Coût statique d'une réforme du travail calculée par OpenFisca, sur les cellules de salariés de 2026 (Md€,
    économie de 2026 placée en 2029) : prélèvements en moins (impôts et cotisations des salariés, cotisations
    patronales) et prestations en plus (prime d'activité, RSA, aides au logement), cas d'une personne seule comme le
    statu quo."""
    cache = p.__dict__.setdefault("_cache", {})
    if ("offre_statique", nom) not in cache:
        cc = _cas_couples(p)
        prl = pre = 0.0
        for x in _cellules(p):
            r = _reactions_openfisca(nom, x["brut"], cc)
            prl += x["n"] * r["prelevements_en_moins"]
            pre += x["n"] * r["prestations_en_plus"]
        cache[("offre_statique", nom)] = {"prelevements_en_moins": prl / 1e9, "prestations_en_plus": pre / 1e9,
                                          "impots_en_moins": prl / 1e9}
    return cache[("offre_statique", nom)]


def ir_salaries_menages(p: Parametres, nom: str = "actuel") -> dict:
    """Impôt sur le revenu des salariés (Md€) calculé sur les cellules de 2026 : en personnes seules, et avec la part
    des salariés en couple (impôt du couple attribué au prorata des salaires, moyenne des neuf cas). Sert à caler les
    mesures d'impôt sur le revenu (OpenFisca en personne seule le surestime)."""
    from .systeme_actuel import _interp
    from outils.openfisca_offre import CONJOINTS, ENFANTS, colonne_couple
    T = _table_offre(nom)
    pc, _ = p.val("offre.travail_couples", "prudent")
    w = p.val("offre.couples_cas")
    seul = mix = 0.0
    for x in _cellules(p):
        b = x["brut"]
        i_s = _interp(b, T["brut"], T["ir_seul"])
        i_c = sum(wc * we * _interp(b, T["brut"], T[f"ir_{colonne_couple(c, e)}"]) * b / (b + c)
                  for c, wc in zip(CONJOINTS, w["conjoints"]) for e, we in zip(ENFANTS, w["enfants"]))
        seul += x["n"] * i_s
        mix += x["n"] * ((1 - pc) * i_s + pc * i_c)
    return {"seuls": seul / 1e9, "menages": mix / 1e9}


def base_incidence(incidence: str, x: dict) -> float:
    """Assiette d'une cellule de salariés pour un prélèvement sur le travail de cette incidence (par personne) : une
    mesure de M euros d'incidence i change les prélèvements d'une personne de la cellule x de
    M × base_incidence(i, x) / Σ (effectif × base_incidence(i, cellule)). Sert au canal d'offre et à la valeur d'un
    emploi (moteur/emploi_valeur.py)."""
    if incidence == "proportionnel":
        return x["prelevements"]
    if incidence == "ir":
        return x["ir"]
    if incidence == "bas":
        return 1.0 if (x["ir"] > 0 and x["brut"] <= 2.5 * SMIC_BRUT_2026) else 0.0
    if incidence == "haut":
        return x["ir"] if x["brut"] > 4 * SMIC_BRUT_2026 else 0.0
    if incidence == "milieu":  # allègements entre 1,6 et 3,5 SMIC
        return x["prelevements"] if 1.6 * SMIC_BRUT_2026 < x["brut"] <= 3.5 * SMIC_BRUT_2026 else 0.0
    return max(0.0, x["brut"] - PLAFOND_SS_2026)  # cotisation au-dessus du plafond de la Sécurité sociale


def poids_zone_cout(zone: str, x: dict) -> float:
    """Part du coût du travail d'une cellule (par personne) touchée par une mesure de coût du travail de cette zone :
    smic : profil des allègements généraux, entier jusqu'au SMIC et nul à 1,6 SMIC (décroissance linéaire) ;
    milieu : de 1,6 à 3,5 SMIC (bandeaux maladie et famille) ; prive : tout le privé, au prorata du coût.
    Agents publics exclus : l'employeur public n'embauche pas selon le coût."""
    if not x.get("prive", True):
        return 0.0
    b = x["brut"] / SMIC_BRUT_2026
    if zone == "smic":
        return x["cout"] * min(1.0, max(0.0, (1.6 - b) / 0.6))
    if zone == "milieu":
        return x["cout"] if 1.6 < b <= 3.5 else 0.0
    if zone == "prive":
        return x["cout"]
    raise ValueError(f"zone de coût du travail inconnue {zone} (zones : {', '.join(ZONES_COUT)})")


def cout_travail_par_point(p: Parametres, s: str, zone: str) -> dict:
    """Effet de long terme d'1 point de PIB (de 2029) de coût du travail en moins dans une zone de salaires : demande
    de travail de chaque cellule (élasticité de sa tranche, offre.demande_travail) × baisse relative de son coût ;
    % de PIB (travail en plus pondéré par son coût × part du travail) et emplois (pris sur le chômage)."""
    cel = _cellules(p)
    y29 = sq.pib(p, s)[2029]
    dem = sq._v(p, "offre.demande_travail", s)
    poids = [x["n"] * poids_zone_cout(zone, x) for x in cel]
    total = sum(poids)
    masse = sum(x["n"] * x["cout"] for x in cel)
    montant = 0.01 * y29 * 1e9
    travail = emplois = 0.0
    for x, w in zip(cel, poids):
        if not w:
            continue
        r = montant * w / total / x["n"] / x["cout"]  # coût du travail en moins, relatif
        b = x["brut"] / SMIC_BRUT_2026
        e = dem[0] if b <= 1.3 else (dem[1] if b <= 2.5 else dem[2])
        emplois += x["n"] * e * r
        travail += x["n"] * e * r * x["cout"]
    pct = sq._v(p, "offre.travail_part_pib", s) * travail / masse * 100
    return {"pib_pct": pct, "emplois": 0.0, "emplois_demande": emplois}


def travail_par_point(p: Parametres, s: str, incidence: str = "proportionnel") -> dict:
    """Effet de long terme d'1 point de PIB (de 2029) de prélèvement sur le travail en moins, réparti selon
    l'incidence : % de PIB et emplois (personnes) en plus."""
    if incidence.startswith("openfisca:"):
        return _travail_openfisca(p, s, incidence.split(":", 1)[1])
    if incidence not in INCIDENCES:
        raise ValueError(f"incidence inconnue {incidence}")
    cel = _cellules(p)
    y29 = sq.pib(p, s)[2029]
    poids = [x["n"] * base_incidence(incidence, x) for x in cel]
    total = sum(poids)
    ext = sq._v(p, "offre.travail_participation", s)
    hrs = sq._v(p, "offre.travail_heures", s)
    masse = sum(x["n"] * x["cout"] for x in cel)
    montant = 0.01 * y29 * 1e9
    travail, emplois = 0.0, 0.0
    for x, w in zip(cel, poids):
        if not w:
            continue
        r = montant * w / total / x["n"] / x["net"]  # revenu net en plus, relatif
        b = x["brut"] / SMIC_BRUT_2026
        e = ext[0] if b <= 1.3 else (ext[1] if b <= 2.5 else ext[2])
        emplois += x["n"] * e * r
        travail += x["n"] * (e + hrs) * r * x["cout"]
    pct = sq._v(p, "offre.travail_part_pib", s) * travail / masse * 100
    return {"pib_pct": pct, "emplois": emplois}


def _travail_openfisca(p: Parametres, s: str, nom: str) -> dict:
    """Effet de long terme d'une réforme du travail calculée par OpenFisca, ramené à 1 point de PIB de prélèvements en
    moins (statique) : offre (gain à travailler et taux marginal, personnes seules et couples) et demande (coût du
    travail, élasticité de sa tranche), cellule par cellule."""
    cel = _cellules(p)
    cc = _cas_couples(p)
    y29 = sq.pib(p, s)[2029]
    ext = sq._v(p, "offre.travail_participation", s)
    hrs = sq._v(p, "offre.travail_heures", s)
    dem = sq._v(p, "offre.demande_travail", s)
    pc, kc = sq._v(p, "offre.travail_couples", s)
    masse = sum(x["n"] * x["cout"] for x in cel)
    travail = emplois_offre = emplois_demande = 0.0
    for x in cel:
        r = _reactions_openfisca(nom, x["brut"], cc)
        b = x["brut"] / SMIC_BRUT_2026
        i = 0 if b <= 1.3 else (1 if b <= 2.5 else 2)
        part = (1 - pc) * ext[i] * r["seul"]["participation"] + pc * kc * ext[i] * r["couple"]["participation"]
        heures = hrs * ((1 - pc) * r["seul"]["heures"] + pc * r["couple"]["heures"])
        demande = -dem[i] * r["cout_relatif"]
        emplois_offre += x["n"] * part
        emplois_demande += x["n"] * demande
        travail += x["n"] * (part + heures + demande) * x["cout"]
    prl = statique_openfisca(p, nom)["prelevements_en_moins"]
    if abs(prl) < 1e-3:
        return {"pib_pct": 0.0, "emplois": 0.0, "emplois_demande": 0.0}
    points = prl * 1e9 / (0.01 * y29 * 1e9)
    pct = sq._v(p, "offre.travail_part_pib", s) * travail / masse * 100
    return {"pib_pct": pct / points, "emplois": emplois_offre / points, "emplois_demande": emplois_demande / points,
            "prelevements_en_moins_md": prl}


def capital_entreprises_par_point(p: Parametres, s: str) -> float:
    """Effet de long terme sur le PIB (%) d'1 point de PIB d'impôt sur les entreprises en moins, avec l'élasticité de
    l'investissement au coût du capital des cohortes d'entreprises (macro.elasticite_invest)."""
    rec = sq.recettes_par_impot(p, s)[2029]
    y29 = sq.pib(p, s)[2029]
    tau, z = 0.25, p.val("is_investissement.valeur_actuelle_amortissements")
    dtau = tau / (rec["impot_sur_les_societes"] / y29 * 100)  # baisse du taux pour 1 point de PIB
    cc = (1 - tau * z) / (1 - tau)
    cc2 = (1 - (tau - dtau) * z) / (1 - (tau - dtau))
    dk = sq._v(p, "macro.elasticite_invest", s) * (1 - cc2 / cc)
    return p.val("offre.part_capital") * dk * 100


# ------------------------------------------------------------------------------------------------ offre : ensemble
_MICRO: dict | None = None


def micro_emploi() -> dict:
    """Emplois et effet sur le solde, par mesure et par scénario, calculés par la microsimulation (gain à travailler
    de chaque personne en emploi, OpenFisca sur la population synthétique : outils/openfisca_mesures.py) :
    {identifiant: {scénario: (emplois, budget Md€)}}."""
    global _MICRO
    if _MICRO is None:
        import csv
        from .parametres import RACINE
        _MICRO = {}
        f = RACINE / "parametres" / "donnees" / "micro_emploi_2026.csv"
        if f.exists():
            with f.open(encoding="utf-8") as g:
                for l in csv.DictReader(g):
                    _MICRO.setdefault(l["mesure"], {})[l["scenario"]] = (float(l["emplois"]), float(l["budget_md"]),
                                                                          float(l["statique_md"]))
    return _MICRO


def _micro(p: Parametres, s: str, groupes: dict, annees, vit: float) -> dict:
    """Phase F4 : emplois venus de l'inactivité par le gain à travailler (microsimulation) pour les transferts aux
    actifs codés dans OpenFisca, à la place de l'élasticité agrégée ; montée comme les autres effets d'offre, au
    profil de la mesure. Valeur pour le solde : prélèvements payés et aides évitées par emploi (micro), suivant les
    salaires ; PIB : valeur ajoutée par emploi."""
    table = micro_emploi()
    w = sq.salaires(p, s)
    from . import emploi_valeur
    va = emploi_valeur.valeur_ajoutee(p, s, 1.0)  # emplois venus de l'inactivité : surtout au SMIC (roadmap 2.2)
    emplois = {t: 0.0 for t in annees}
    budget = {t: 0.0 for t in annees}
    for ident, ms in groupes.items():
        e_s, b_s, statique = table[ident][s]
        tot = {t: sum(m.valeurs.get(t, 0.0) for m in ms) for t in annees}
        plein = sum(tot.get(t, 0.0) for t in range(2032, 2037)) / 5
        if abs(plein) < 1e-9:
            continue
        # part de la mesure appliquée dans ce scénario : montant du moteur (risque juridique, transition compris) /
        # effet statique de la micro (mesure appliquée en entier) ; 1 si la micro ne donne pas d'effet statique
        budget_moteur = sum((m.valeurs.get(t, 0.0) if m.poste == "recettes" else -m.valeurs.get(t, 0.0))
                            for m in ms for t in range(2032, 2037)) / 5
        k = max(0.0, min(1.5, budget_moteur / statique)) if abs(statique) > 0.05 else 1.0
        cumul = 0.0
        for t in annees:
            cumul += vit * (k * e_s * max(0.0, min(1.5, tot[t] / plein)) - cumul)
            emplois[t] += cumul
            budget[t] += (b_s / e_s * cumul if abs(e_s) > 100 else 0.0) * w[max(t, 2029)] / w[2029]
    return {"emplois": emplois, "budget": budget,
            "pib": {t: emplois[t] * va * w[max(t, 2029)] / w[2029] / 1e9 for t in annees}}


def effets(p: Parametres, s: str, mesures: list[Mesure], annees_avant=(2027, 2028)) -> dict:
    """Effets d'offre d'une liste de mesures dans le scénario s.

    Renvoie dpib {année: Md€}, recettes (Mesure, effet_macro), emplois {canal: {année: personnes}}, actifs en plus
    {année: personnes} (emplois venus de l'inactivité), et le détail par instrument (points de PIB, effet sur le PIB)."""
    y = sq.pib(p, s)
    rec = sq.recettes(p, s)
    e = sq.effectifs(p, s)
    annees = (*annees_avant, *ANNEES)
    cles = {}
    groupes_micro = {}
    table = micro_emploi() if p.val("offre.micro_emploi") else {}
    # une mesure dont une ligne passe par les prélèvements du travail (cellules) garde cette voie : ses lignes de
    # prestations (prime d'activité en moins…) ne repassent pas par la micro (une seule voie, roadmap 2.1)
    par_travail = {m.nom.split(" — ", 1)[0] for m in mesures if m.instrument in ("travail", "cout_travail")}
    for m in mesures:
        instrument = m.instrument or ("investissement_public" if (m.poste == "investissement" and m.nature == "mesure") else "")
        ident = m.nom.split(" — ", 1)[0]
        # transferts codés dans OpenFisca (avec ou sans instrument déclaré) : emplois par la microsimulation (F4)
        if ident in table and ident not in par_travail and m.nature == "mesure" and m.poste != "chomage" and (instrument == "transferts_actifs" or (
                not instrument and m.poste in ("famille", "pauvrete", "logement", "aah_invalidite"))):
            groupes_micro.setdefault(ident, []).append(m)
            continue
        if not instrument:
            continue
        if instrument == "transferts_actifs" and m.poste == "chomage":
            # roadmap 3.4 (22/11/2026) : l'assurance chômage a son propre canal d'emploi (durée et montant des
            # allocations, déclaré par le programme) ; l'élasticité agrégée des transferts la comptait une seconde fois
            continue
        if instrument not in INSTRUMENTS:
            raise ValueError(f"Mesure « {m.nom} » : instrument inconnu {instrument}")
        inc = (m.incidence or "proportionnel") if instrument == "travail" else (
            (m.incidence or "") if instrument == "cout_travail" else "")
        part = 1.0
        if "@" in inc:  # « réforme@part » : seule cette part du montant porte sur les revenus du travail
            inc, x = inc.split("@", 1)
            part = float(x)
        cle = (instrument, inc)
        cles.setdefault(cle, {t: 0.0 for t in annees})
        # recette en plus ou transfert en plus : contre l'offre (points < 0) ; investissement public en plus : pour
        signe = 1.0 if instrument in ("investissement_public", "education", "recherche") else -1.0
        for t in annees:
            cles[cle][t] += signe * part * m.valeurs.get(t, 0.0) / y[max(t, 2029)] * 100
    vit = sq._v(p, "offre.vitesse", s)
    out = {"dpib": {t: 0.0 for t in annees}, "emplois": {}, "actifs": {t: 0.0 for t in ANNEES}, "detail": {}}
    # PIB en plus qui vient de la productivité (capital, éducation, recherche ; hors part d'emploi) : il rapporte au
    # solde le dividende de productivité du statu quo, pas la part des recettes (relecture neutre n° 2, point 1)
    dpib_productivite = {t: 0.0 for t in annees}
    for (i, inc), pts in cles.items():
        if not any(pts.values()):
            continue
        el = {}

        def elasticite(sc):
            if i == "travail":
                x = travail_par_point(p, sc, inc)
                return x["pib_pct"], x["emplois"], x.get("emplois_demande", 0.0)
            if i == "cout_travail" and inc:
                x = cout_travail_par_point(p, sc, inc)
                return x["pib_pct"], x["emplois"], x["emplois_demande"]
            if i == "capital_entreprises":
                return capital_entreprises_par_point(p, sc), None
            return sq._v(p, f"offre.elasticite_{i}", sc), None
        effet, emp, emp_d, cumul, cumul_e, cumul_d = {}, {}, {}, 0.0, 0.0, 0.0
        if i in ("education", "recherche"):
            # dépense publique d'éducation ou de recherche en plus : effet durable de long terme, sans emploi direct
            effet = (education if i == "education" else recherche)(p, s, pts, annees)
            for t in annees:
                out["dpib"][t] += effet[t] / 100 * y[max(t, 2029)]
                dpib_productivite[t] += effet[t] / 100 * y[max(t, 2029)]
            out["detail"][i] = {"points_pib": pts, "effet_pib_pct": effet}
            continue
        if i == "capital_entreprises" and p.val("macro.capital_commun"):
            # phase E5 (14/11/2026) : stock de capital commun (moteur/capital.py), usure et valeur d'un euro de capital
            # communes à tous, au lieu de part du capital × PIB
            from . import capital
            r = capital.effet_fiscal(p, s, pts, annees)
            effet = r["effet_pib_pct"]
            part_emploi, _ = EMPLOI[i]
            for t in annees:
                out["dpib"][t] += r["pib"][t]
                dpib_productivite[t] += (1 - part_emploi) * r["pib"][t]
            serie = {t: part_emploi * effet[t] / 100 * e[t]["emploi"] for t in ANNEES}
            canal = f"Offre : {LIBELLES[i]}"
            prec = out["emplois"].get(canal, {t: 0.0 for t in ANNEES})
            out["emplois"][canal] = {t: prec[t] + serie[t] for t in ANNEES}
            out["detail"][i] = {"points_pib": pts, "effet_pib_pct": effet, "capital_md": r["capital"]}
            continue
        if i == "investissement_public" and p.val("macro.capital_commun") and p.val("macro.bouclage"):
            # phase E5 : stock de capital public, effet productif en plus de la demande bouclée (moteur/capital.py)
            from . import capital
            effet = capital.capital_public(p, s, pts, annees)["effet_pib_pct"]
            part_emploi, _ = EMPLOI[i]
            for t in annees:
                out["dpib"][t] += effet[t] / 100 * y[max(t, 2029)]
                dpib_productivite[t] += (1 - part_emploi) * effet[t] / 100 * y[max(t, 2029)]
            serie = {t: part_emploi * effet[t] / 100 * e[t]["emploi"] for t in ANNEES}
            canal = f"Offre : {LIBELLES[i]}"
            prec = out["emplois"].get(canal, {t: 0.0 for t in ANNEES})
            out["emplois"][canal] = {t: prec[t] + serie[t] for t in ANNEES}
            out["detail"][i] = {"points_pib": pts, "effet_pib_pct": effet}
            continue
        el = {sc: elasticite(sc) for sc in {s, MIROIR[s]}}
        par_cellules = i == "travail" or (i == "cout_travail" and bool(inc))
        for t in annees:
            sc = s if pts[t] >= 0 else MIROIR[s]
            cumul += vit * (el[sc][0] * pts[t] - cumul)
            effet[t] = cumul
            if par_cellules:
                cumul_e += vit * (el[sc][1] * pts[t] - cumul_e)
                cumul_d += vit * (el[sc][2] * pts[t] - cumul_d)
                emp[t], emp_d[t] = cumul_e, cumul_d
        part_emploi, part_inactifs = EMPLOI[i]
        for t in annees:
            out["dpib"][t] += effet[t] / 100 * y[max(t, 2029)]
            if i in PRODUCTIVITE:
                dpib_productivite[t] += (1 - (part_emploi or 0.0)) * effet[t] / 100 * y[max(t, 2029)]
        if par_cellules:
            serie = {t: emp[t] * e[t]["emploi"] / e[2029]["emploi"] for t in ANNEES} if i == "travail" else None
            dem = {t: emp_d[t] * e[t]["emploi"] / e[2029]["emploi"] for t in ANNEES}
            if any(abs(v) > 1 for v in dem.values()):
                canal = f"Offre : coût du travail ({inc.split(':', 1)[-1]})"
                prec = out["emplois"].get(canal, {t: 0.0 for t in ANNEES})
                out["emplois"][canal] = {t: prec[t] + dem[t] for t in ANNEES}  # pris sur le chômage
        elif part_emploi:
            serie = {t: part_emploi * effet[t] / 100 * e[t]["emploi"] for t in ANNEES}
        else:
            serie = None
        nom = LIBELLES[i] + (f" ({inc})" if inc and inc != "proportionnel" else "")
        if serie:
            canal = f"Offre : {nom}"
            prec = out["emplois"].get(canal, {t: 0.0 for t in ANNEES})
            out["emplois"][canal] = {t: prec[t] + serie[t] for t in ANNEES}
            for t in ANNEES:
                out["actifs"][t] += part_inactifs * serie[t]
        out["detail"][f"{i}:{inc}" if inc else i] = {"points_pib": pts, "effet_pib_pct": effet}
    # fonds de capitalisation (03/12/2026) : versements déclarés par les mesures (physique « fonds_investi_md »)
    # investis dans le capital des entreprises ; PIB en plus au rendement du capital, avec son dividende de productivité
    flux_fonds = {t: 0.0 for t in annees}      # tous les salariés cotisent (Philippe)
    flux_entrants = {t: 0.0 for t in annees}   # seuls les nouveaux entrants cotisent (Retailleau, Le Pen, Zemmour)
    flux_net = {t: 0.0 for t in annees}  # déjà net d'éviction (fonds public financé par une économie de dépense)
    for m in mesures:
        for cle, cible in (("fonds_investi_md", flux_fonds), ("fonds_investi_entrants_md", flux_entrants),
                           ("fonds_investi_net_md", flux_net)):
            for t, v in (m.physique.get(cle) or {}).items():
                if t in cible:
                    cible[t] += v
    if any(flux_fonds.values()) or any(flux_entrants.values()) or any(flux_net.values()):
        from . import capital
        r_f = capital.fonds_investi(p, s, flux_fonds, annees, flux_net, flux_entrants)
        for t in annees:
            out["dpib"][t] += r_f["pib"][t]
            dpib_productivite[t] += r_f["pib"][t]
        if any(flux_net.values()):
            # fonds public : son rendement est déjà une recette du fonds (revenu des actifs) : le dividende de productivité ne
            # le compte pas une seconde fois (relecture du 04/12/2026) ; l'usure du capital n'est pas un revenu non plus
            r0 = sq._v(p, "fonds_capitalisation.rendement_financier", s)
            usure = sq._v(p, "macro.usure_capital", s)
            for t in annees:
                dpib_productivite[t] -= (r0 + usure) * r_f["reserve"][t]
        out["detail"]["fonds_investi"] = {"flux_md": r_f["flux"], "capital_md": r_f["capital"], "pib_md": r_f["pib"],
                                          "pensions_md": r_f["pensions"]}
    part_rec = {t: rec[max(t, 2029)] / y[max(t, 2029)] for t in annees}
    div = sq.dividende_programme(p, s, {t: dpib_productivite[t] for t in ANNEES})  # profil du programme (A1)
    valeurs = {t: (out["dpib"][t] - dpib_productivite[t]) * part_rec[t] + dpib_productivite[t] * div[max(t, 2029)]
               for t in annees}
    if groupes_micro:
        mi = _micro(p, s, groupes_micro, annees, vit)
        canal = "Offre : gain à travailler (microsimulation)"
        out["emplois"][canal] = {t: mi["emplois"][t] for t in ANNEES}
        for t in ANNEES:
            out["actifs"][t] += mi["emplois"][t]  # venus de l'inactivité
        for t in annees:
            out["dpib"][t] += mi["pib"][t]
            valeurs[t] += mi["budget"][t]  # prélèvements et aides évitées, calculés par la micro (pas la part des recettes)
        out["detail"]["micro_emploi"] = mi
    out["mesure"] = Mesure("Effet d'offre : impôts et transferts, effet durable sur le PIB (canal commun)", "recettes",
                           valeurs, nature="effet_macro")
    return out


# ------------------------------------------------------------------------------------------------ long terme
def recherche(p: Parametres, s: str, pts: dict[int, float], annees) -> dict[int, float]:
    """Effet durable de la recherche publique en plus (% du PIB, phase 2 du 11/11/2026) : la dépense en plus forme
    un stock de connaissances (amorti de `depreciation` par an) qui rapporte, après `delai` ans, `rendement` par an
    de PIB. Une baisse prend le scénario miroir. pts : dépense en points de PIB du statu quo."""
    c = p.val("offre.recherche")
    y = sq.pib(p, s)
    d, k = c["depreciation"], int(c["delai"])
    stock, out = 0.0, {}
    for t in annees:
        v = pts.get(t - k, 0.0)
        stock = (1 - d) * stock + v / 100 * y[max(t - k, 2029)]
        sc = s if stock >= 0 else MIROIR[s]
        out[t] = c["rendement"][sc] * stock / y[max(t, 2029)] * 100
    return out


def education(p: Parametres, s: str, pts: dict[int, float], annees) -> dict[int, float]:
    """Effet durable de la dépense d'éducation en plus (% du PIB, phase 2 du 11/11/2026), par le capital humain des
    générations scolarisées pendant la hausse : `gain_par_10pct` de salaire pour 10 % de dépense par élève en plus,
    en moyenne sur les années d'école (Jackson et Mackevicius, 2021 ; Jackson, Johnson et Persico, 2016). Effet sur le
    PIB = part du travail × gain moyen des actifs, à mesure que ces générations entrent sur le marché du travail.
    Une baisse prend le scénario miroir."""
    c = p.val("offre.education")
    y = sq.pib(p, s)
    a0, a1 = c["age_scolaire"]
    b0, b1 = c["age_actif"]
    # part de dépense en plus par élève : dépense en plus / dépense publique d'éducation (qui suit le PIB)
    sigma = {t: pts.get(t, 0.0) / 100 * y[2029] / c["base_md"] for t in annees}
    out = {}
    for t in annees:
        tot = 0.0
        for a in range(b0, b1 + 1):
            ecole = [sigma.get(t - a + x, 0.0) for x in range(a0, a1 + 1)]
            m = sum(ecole) / len(ecole)
            sc = s if m >= 0 else MIROIR[s]
            tot += c["gain_par_10pct"][sc] / 100 * m / 0.10
        out[t] = c["part_travail"] * tot / (b1 - b0 + 1) * 100
    return out


# ------------------------------------------------------------------------------------------------ seniors
def seniors(p: Parametres, s: str, non_retraites: dict[int, float], baisse_age: bool = False,
            facteur_prelevements: dict[int, float] | None = None, excedent: dict[int, float] | None = None) -> dict:
    """Personnes de plus (ou de moins) qui ne sont pas encore retraitées quand l'âge de la retraite change : une part
    reste en emploi, une part au chômage, le reste inactif (seniors.devenir). Renvoie les emplois, les chômeurs, les
    actifs en plus, les mesures budgétaires (prélèvements, allocations, autres prestations) et la valeur ajoutée (Md€).
    facteur_prelevements : prélèvements d'un emploi au barème du programme, rapportés au statu quo (emploi_valeur) ;
    excedent : impôts sur la part non salariale de la valeur ajoutée d'un emploi (€ de 2026, emploi_valeur.excedent)."""
    sc = MIROIR[s] if baisse_age else s
    pe, pc = sq._v(p, "seniors.devenir", sc)
    k_c = sq._v(p, "seniors.part_concernee", sc)  # recalée le 21/11/2026 sur l'étude d'impact, la DG Trésor et l'IPP
    non_retraites = {t: k_c * v for t, v in non_retraites.items()}
    w = sq.salaires(p, s)
    k = {t: w[t] / w[2029] for t in ANNEES}
    em = {t: pe * non_retraites[t] for t in ANNEES}
    ch = {t: pc * non_retraites[t] for t in ANNEES}
    ina = {t: (1 - pe - pc) * non_retraites[t] for t in ANNEES}
    v, a, c, va = (p.val("seniors.valeur_emploi"), p.val("seniors.allocation_chomage"), p.val("seniors.cout_inactif"),
                   p.val("seniors.valeur_ajoutee_emploi"))
    mesures = [
        Mesure("Seniors : prélèvements des emplois en plus (âge de la retraite)", "recettes",
               {t: em[t] * v * k[t] * (facteur_prelevements or {}).get(t, 1.0) / 1e9 for t in ANNEES}, nature="effet_macro"),
        Mesure("Seniors : IS et impôts de production sur la valeur ajoutée des emplois en plus (âge de la retraite)",
               "recettes", {t: em[t] * (excedent or {}).get(t, 0.0) * k[t] / 1e9 for t in ANNEES}, nature="effet_macro"),
        Mesure("Seniors : allocations chômage en plus (âge de la retraite)", "chomage",
               {t: ch[t] * a * k[t] / 1e9 for t in ANNEES}, nature="effet_macro"),
        Mesure("Seniors : invalidité et minima sociaux en plus (âge de la retraite)", "aah_invalidite",
               {t: ina[t] * c * k[t] / 1e9 for t in ANNEES}, nature="effet_macro"),
    ]
    return {"emplois": em, "chomeurs": ch, "actifs": {t: em[t] + ch[t] for t in ANNEES}, "mesures": mesures,
            "pib": {t: em[t] * va * k[t] / 1e9 for t in ANNEES}}
