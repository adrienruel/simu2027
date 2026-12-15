"""Programme générique sur le noyau : mesures simples + mesures de la bibliothèque (6 novembre 2026).

Pour les programmes courts (peu de mesures chiffrables), un dossier programmes/<nom>/ suffit avec :
- parametres.yaml : groupe <nom>_mesures (même format que tondelier_mesures : id, libelle, poste, moteur, debut,
  plein, fin, montant par scénario, fp, postes) et les paramètres des mesures calculées ;
- mesures.yaml : fiche des mesures (citations, sources, statut) ;
- programme.py : une sous-classe de ProgrammeSimple qui ajoute ses mesures calculées (mesures_calculees).

Ce que fait la classe, comme le programme Tondelier :
- **mesures simples** : montant à l'économie de 2029 (Md€ de 2026), montée linéaire de debut à plein, puis ce qu'il
  suit (moteur : pib, fixe, pensions, recette:<impôt du statu quo>, bloc:<bloc du statu quo>) ; « fp » : dépense de
  rémunération publique, dont une part revient en prélèvements (57 %, OpenFisca) ; « postes » : la dépense paie des
  postes publics (créés si > 0, supprimés si < 0), au coût de emploi.cout_poste_public, avec l'éviction d'emplois
  privés commune (emploi_public.eviction_privee) ;
- **effet macroéconomique** : multiplicateur commun sur l'impulsion budgétaire nette des mesures, dissipé comme
  l'ajustement budgétaire du modèle ; recettes au taux de prélèvement du statu quo ; emploi par la loi d'Okun ;
- **emploi** : les emplois en plus ou en moins viennent du chômage ou y vont (pas d'effet sur l'activité) ; chaque
  emploi vaut au solde la cellule OpenFisca du salaire déclaré par son canal (prélèvements, TVA, allocation évitée ; roadmap 2.2) ;
- **2027 et 2028** : ce que les mesures coûtent ou rapportent ces années s'ajoute à la dette de fin 2028.

Règle des autres candidats : on ne reprend que les mesures ; aucune recette ni économie annoncée n'est saisie.

Canaux déclarés (12 novembre 2026, moteur/canaux_declares.py) : tout programme peut déclarer, dans le groupe
`<nom>_canaux` de ses paramètres, des effets hors du tronc commun (fraude à la TVA,
productivité, adoption de l'IA, niveau des élèves, baisse de l'écart de taux) et une règle de trajectoire, avec les
mêmes formules. Absent : zéro. Chaque valeur est sourcée et datée comme tout paramètre.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from . import offre
from . import statu_quo as sq
from .noyau import ANNEES, Mesure
from .parametres import Parametres

ANNEES_AVANT = (2027, 2028)
TOUTES = (*ANNEES_AVANT, *ANNEES)


from .miroir import MIROIR  # table unique (04/12/2026)


def generosite(p, s: str, liste: list, volume=()) -> dict | None:
    """Coût d'un chômeur du programme rapporté à celui du statu quo (roadmap 5.4, emploi.generosite_programme) :
    {année: (facteur du bloc chômage, facteur du bloc pauvreté)} = (bloc du statu quo + mesures de législation du
    programme sur ce bloc) / bloc du statu quo ; mesures marquées volume exclues ; jamais sous zéro."""
    if not p.val("emploi.generosite_programme"):
        return None
    bl = sq.blocs(p, s)
    out = {}
    for t in ANNEES:
        d = {"chomage": 0.0, "pauvrete": 0.0}
        for m in liste:
            if m.nature == "mesure" and m.poste in d and m.nom not in volume:
                d[m.poste] += m.valeurs.get(t, 0.0)
        out[t] = tuple(max(0.0, 1 + d[b] / bl[t][b]) for b in ("chomage", "pauvrete"))
    return out


def retour_incidence(p, s: str, liste: list, details_offre: dict, y: dict, part_rec: dict) -> list:
    """Mesure des prélèvements des ménages sur les salaires et dividendes de l'incidence (roadmap 5.6), sans ce que
    l'effet d'offre de l'instrument capital_entreprises rapporte déjà."""
    from . import incidence_entreprises as ie
    det = details_offre.get("capital_entreprises") or {}
    eff = det.get("effet_pib_pct", {})
    rec_offre = {t: eff.get(t, 0.0) / 100 * y[max(t, 2029)] * part_rec[t] for t in TOUTES}
    serie = ie.retour_budget(p, s, liste, rec_offre, TOUTES)
    if not any(serie.values()):
        return []
    return [Mesure("Incidence : prélèvements des ménages sur les salaires et dividendes (entreprises)", "recettes",
                   serie, nature="effet_macro")]


def multiplicateur(p, s: str, cout_net: dict, annees) -> dict:
    """PIB en plus (Md€) dû à l'impulsion budgétaire nette (cout_net : coût net cumulé des mesures, + = relance).

    Chaque impulsion annuelle agit avec le multiplicateur commun (macro.multiplicateur) et s'efface linéairement en
    macro.annees_effet_ajustement années. Comme l'éviction et le canal d'offre, le sens compte (décision d'Adrien du
    07/11/2026) : un resserrement prend les valeurs de son scénario, une relance celles du scénario miroir (crise ↔
    optimiste, prudent ↔ médian), pour que chaque scénario reste du même côté de la prudence quel que soit le sens.

    Phase E (14/11/2026) : avec macro.bouclage, forme bouclée calée sur Mésange (moteur/bouclage.reponse), où le
    multiplicateur du scénario est l'effet maximal."""
    from . import bouclage
    if bouclage.actif(p):
        return bouclage.reponse(p, s, cout_net, annees)["dpib"]
    par = {sc: (sq._v(p, "macro.multiplicateur", sc), sq._v(p, "macro.annees_effet_ajustement", sc))
           for sc in (s, MIROIR[s])}
    dpib, prec, impulsions = {}, 0.0, []
    for t in annees:
        i = cout_net[t] - prec
        prec = cout_net[t]
        impulsions.append((t, i, par[MIROIR[s]] if i > 0 else par[s]))
        dpib[t] = sum(m * i * max(0.0, 1 - (t - k) / d) for k, i, (m, d) in impulsions)
    return contrainte_capacite(p, s, dpib)


def production_non_marchande(p, s: str, cout: dict, annees) -> dict:
    """PIB des postes publics créés (ou supprimés) une fois le multiplicateur éteint (phase A3, relecture neutre n° 2,
    point 7 ; DÉCISION d'Adrien du 12/11/2026) : en comptabilité nationale, la production non marchande vaut son coût
    (Insee, au coût des facteurs). cout : dépense de ces postes (Md€, + = créés). Chaque variation de la dépense passe
    d'abord par le multiplicateur (multiplicateur(), qui s'efface en macro.annees_effet_ajustement ans) ; la part qui
    en est sortie entre au PIB à son coût : Σ ΔS_k × min(1, (t − k) / d), même durée d que le multiplicateur (scénario
    miroir pour une hausse, comme lui). À long terme, le PIB garde le coût des postes, ni plus ni moins."""
    from . import bouclage
    if bouclage.actif(p):
        # forme bouclée : la part sortie du multiplicateur après son effet maximal (bouclage.forme_production_non_marchande)
        out, prec, chocs = {}, 0.0, []
        for i_t, t in enumerate(annees):
            i = cout.get(t, 0.0) - prec
            prec = cout.get(t, 0.0)
            chocs.append((i_t, i))
            out[t] = sum(i * bouclage.forme_production_non_marchande(p, i_t - j) for j, i in chocs)
        return out
    d = {sc: sq._v(p, "macro.annees_effet_ajustement", sc) for sc in (s, MIROIR[s])}
    out, prec, chocs = {}, 0.0, []
    for t in annees:
        i = cout.get(t, 0.0) - prec
        prec = cout.get(t, 0.0)
        chocs.append((t, i, d[MIROIR[s]] if i > 0 else d[s]))
        out[t] = sum(i * min(1.0, (t - k) / dk) for k, i, dk in chocs)
    return out


def contrainte_capacite(p, s: str, dpib: dict) -> dict:
    """Relance qui bute sur l'offre (décision d'Adrien du 07/11/2026) : au-delà de capacite.seuil_pib points de PIB,
    seule la part capacite.effet_au_dela du PIB en plus dû au multiplicateur passe dans le PIB (le reste fuit vers les
    prix et les importations). Ne touche pas un PIB en moins (resserrement)."""
    y = sq.pib(p, s)
    seuil, k = sq._v(p, "capacite.seuil_pib", s), sq._v(p, "capacite.effet_au_dela", s)
    out = {}
    for t, v in dpib.items():
        lim = seuil / 100 * y[max(t, 2029)]
        out[t] = v if v <= lim else lim + k * (v - lim)
    return out


@dataclass
class _Scenario:
    """État d'un scénario pendant ProgrammeSimple._calcul, passé d'une étape à la suivante (R2.1, 25/11/2026)."""
    p: Parametres
    s: str
    idx: dict
    w: dict
    liste: list = field(default_factory=list)
    dpib_menages: dict = field(default_factory=dict)  # PIB en plus par le revenu des ménages seuls (calage de la TVA, 04/12/2026)
    volume: set = field(default_factory=set)
    crees: dict = field(default_factory=lambda: {t: 0.0 for t in ANNEES})
    supprimes: dict = field(default_factory=lambda: {t: 0.0 for t in ANNEES})
    # dépense des postes publics (Md€), pour le PIB non marchand (A3)
    cout_postes: dict = field(default_factory=lambda: {t: 0.0 for t in TOUTES})
    canaux_calc: dict = field(default_factory=dict)
    canaux: dict = field(default_factory=lambda: {t: {} for t in ANNEES})
    niveaux_canaux: dict = field(default_factory=dict)
    sans_va: set = field(default_factory=set)
    budget_compte: set = field(default_factory=set)
    dep_chom: bool = False
    niveau: object = None
    y: dict | None = None
    actif: bool = False
    rep: dict | None = None
    dpib: dict | None = None
    part_rec: dict | None = None
    e: dict | None = None
    actifs: dict | None = None
    actifs_bloc: dict | None = None
    d_offre: dict | None = None
    m_offre: object = None
    details_offre: dict | None = None
    d_seniors: dict | None = None
    ctx: dict | None = None
    details: dict | None = None


class ProgrammeSimple:
    nom = ""
    libelle = ""

    def __init__(self) -> None:
        self.pt = Parametres(programme=self.nom)
        self._cache: dict = {}

    # ------------------------------------------------------------------ outils
    def _cle(self, cle: str) -> str:
        """Clé du programme (« <nom>_<groupe>.<nom> »), ou à défaut la valeur commune à tous les programmes
        (« programme_commun.<groupe>_<nom> », parametres/commun/economie.yaml, phase J2 du 16/11/2026)."""
        k = f"{self.nom}_{cle}"
        if k in self.pt:
            return k
        commun = "programme_commun." + cle.replace(".", "_")
        return commun if commun in self.pt else k

    def v(self, cle: str, s: str = "prudent"):
        return self.pt[self._cle(cle)].pour(s)

    def a(self, cle: str) -> bool:
        return self._cle(cle) in self.pt

    def effet_ac(self, s: str) -> float:
        """Variation du taux de chômage structurel de la réforme de l'assurance chômage du programme (négative = baisse),
        par le barème commun (moteur/bibliotheque.effet_assurance_chomage) et la déclaration `<nom>_chomage.reforme`."""
        from . import bibliotheque as bib
        return bib.effet_assurance_chomage(self.pt, s, self.v("chomage.reforme"))

    def indices(self, p: Parametres, s: str) -> dict:
        y = sq.pib(p, s)
        rec = sq.recettes_par_impot(p, s)
        bl = sq.blocs(p, s)
        ret = sq.retraites(p, s)
        w = sq.salaires(p, s)
        # « salaire » : salaire moyen par emploi (1 en 2029). Sert à indexer la valeur d'UN emploi : le nombre
        # d'emplois porte déjà l'évolution de l'emploi (phase A2 du 12/11/2026 ; l'indice du PIB la comptait deux fois)
        idx = {"pib": {t: y[t] / y[2029] for t in ANNEES}, "fixe": {t: 1.0 for t in ANNEES},
               "salaire": {t: w[t] / w[2029] for t in ANNEES},
               "pensions": {t: ret[t]["depenses"] / ret[2029]["depenses"] for t in ANNEES}}
        for imp in rec[2029]:
            idx[f"recette:{imp}"] = {t: rec[t][imp] / rec[2029][imp] if rec[2029][imp] else 1.0 for t in ANNEES}
        for b in sq.BLOCS:
            idx[f"bloc:{b}"] = {t: bl[t][b] / bl[2029][b] for t in ANNEES}
        return idx

    @staticmethod
    def profil(x: dict, t: int) -> float:
        """Montant de l'année t avant indice : montée linéaire de debut à plein, puis fin.

        Deux conventions, voulues (relecture du 25/11/2026, R2.5) : sans « depart », la montée compte l'année de début
        comme un pas (debut : m / (n + 1), plein : m, n = plein − debut) ; avec « depart », depart est le montant écrit
        de l'année de début (8 mesures, toutes non nulles : chiffrage annoncé de la première année), puis ligne droite
        jusqu'à m en plein."""
        debut, plein, fin = x["debut"], x["plein"], x.get("fin")
        if t < debut or (fin is not None and t > fin):
            return 0.0
        m = x["_montant"]
        if "depart" in x and t < plein:
            return x["depart"] + (m - x["depart"]) * (t - debut) / max(1, plein - debut)
        return m * min(1.0, (t - debut + 1) / (plein - debut + 1))

    def serie(self, x: dict, idx: dict) -> dict[int, float]:
        i = idx[x["moteur"]]
        out = {t: self.profil(x, t) for t in ANNEES_AVANT}
        out.update({t: self.profil(x, t) * i[t] for t in ANNEES})
        return out

    def part_prelevements_fp(self, p: Parametres) -> float:
        a = sq.prelevements_activite(p)["public"]
        return (a["prelevements"] + a["impot_revenu"]) / a["cout"]

    def mesures_formation(self, p: Parametres, s: str, part_fp: float) -> list[Mesure]:
        """Coût du canal commun « formation_superieure » (phase Q, moteur/qualifications.py) : places en plus × coût
        net × part publique, en dépense de l'État ; une part revient en prélèvements sur les rémunérations, comme une
        mesure « fp ». Le gain (PIB) est dans les canaux déclarés."""
        cle = f"{self.nom}_canaux.formation_superieure"
        if cle not in self.pt:
            return []
        from . import qualifications
        x = self.pt[cle].valeur
        c = qualifications.cout(p, s, x, TOUTES)
        lib = x.get("libelle", f"{x['objectif']:,.0f} diplômés ({x['filiere']}) par an".replace(",", " "))
        ident = x.get("id", "")
        nom = f"{ident} — {lib}" if ident else f"Formation supérieure : {lib}"
        return [Mesure(nom, "etat_missions", c, note="formation_superieure"),
                Mesure(f"{nom}, prélèvements sur ces rémunérations", "recettes", {t: part_fp * v for t, v in c.items()},
                       note="formation_superieure")]

    # ------------------------------------------------------------------ économies annoncées sans mesures
    def enveloppe_economies(self, p: Parametres, s: str, idx: dict, liste: list[Mesure]) -> list[Mesure]:
        """Économies annoncées mais non détaillées, déduites du programme domaine par domaine (décision d'Adrien du
        11/11/2026), jamais du chiffre du candidat.

        Pour chaque domaine de dépense (enveloppe_economies.domaines : État, opérateurs, collectivités, santé,
        prestations), capacité d'économie en fin de quinquennat tirée des précédents (Md€ de 2026, par scénario) ×
        intensité que le programme lui donne (<nom>_enveloppe.intensite : 0 si le domaine n'est pas visé ou est
        protégé, 0,5 s'il est cité, 1 s'il est une cible principale), moins les économies déjà nommées et chiffrées
        dans ce domaine (pas de double compte, plancher à 0). Le total ne dépasse pas l'annonce du candidat
        (<nom>_enveloppe.annonce), qui ne sert que de plafond. Montée de debut à plein."""
        if f"{self.nom}_enveloppe.intensite" not in self.pt:
            return []
        dom = p.val("enveloppe_economies.domaines")
        inten = self.v("enveloppe.intensite")
        d0, d1 = int(self.v("enveloppe.debut")), int(self.v("enveloppe.plein"))
        y = sq.pib(p, s)
        # plafond : annonce en points de PIB de 2029 (forme « niveau » ou « cumul », euros convertis), moteur/unites
        from .unites import annonce_en_points_pib
        par_a = self.pt[f"{self.nom}_enveloppe.annonce"]
        forme = self.v("enveloppe.forme_annonce") if self.a("enveloppe.forme_annonce") else "niveau"
        annonce_pts = annonce_en_points_pib(p, par_a.pour(s), par_a.annee_euros, forme, y[2029],
                                            {t: min(1.0, max(0.0, (t - d0 + 1) / (d1 - d0 + 1))) for t in range(2028, 2033)})
        # économies déjà nommées par poste (dépenses en moins à l'année pleine, hors effets économiques)
        nommees: dict[str, float] = {}
        for m in liste:
            if m.poste != "recettes" and m.nature != "effet_macro":
                nommees[m.poste] = nommees.get(m.poste, 0.0) - min(0.0, m.valeurs.get(d1, 0.0))
        # domaines regroupés par ensemble de postes (État et opérateurs partagent le poste etat_missions)
        groupes: dict[tuple, list[str]] = {}
        for nom_d, d in dom.items():
            groupes.setdefault(tuple(sorted(d["postes"])), []).append(nom_d)
        retenu, detail = {}, {}
        for postes, noms in groupes.items():
            cap = {n: dom[n]["capacite"][s] * inten.get(n, 0.0) for n in noms}
            deja = sum(nommees.get(x, 0.0) for x in postes)
            reste = max(0.0, sum(cap.values()) - deja)
            for n in noms:
                retenu[n] = reste * cap[n] / sum(cap.values()) if sum(cap.values()) > 0 else 0.0
            detail[" + ".join(noms)] = {"capacite": sum(cap.values()), "deja_nommees": deja, "retenu": reste}
        total = sum(retenu.values())
        # comparaison en points de PIB de 2029 (capacités et économies nommées : Md€ de 2026 à l'économie de 2029)
        pts = 100 / y[2029]
        k = (min(1.0, max(0.0, annonce_pts - sum(nommees.values()) * pts) / (total * pts)) if total > 0 else 0.0)
        self.enveloppe_detail = getattr(self, "enveloppe_detail", {})
        self.enveloppe_detail[(p.jeton, s)] = {"domaines": detail, "nommees": sum(nommees.values()),
                                              "retenu": total * k, "plafond_annonce": total > 0 and k < 1.0}

        def mont(t):
            return min(1.0, max(0.0, (t - d0 + 1) / (d1 - d0 + 1)))
        out = []
        for n, v in retenu.items():
            if v * k <= 0:
                continue
            postes = dom[n]["postes"]
            for poste, part in postes.items():
                w = -v * k * part
                out.append(Mesure(f"Économies annoncées non détaillées : {dom[n]['libelle']} ({poste})", poste,
                                  {**{t: w * mont(t) for t in ANNEES_AVANT},
                                   **{t: w * mont(t) * y[t] / y[d1] for t in ANNEES}}, note="enveloppe"))
        return out

    # ------------------------------------------------------------------ émissions
    def mesures_ecologie(self, p: Parametres, s: str) -> list[Mesure]:
        """Effets physiques des mesures (groupe <nom>_ecologie, Mt CO2e par an, négatif = évitées), même méthode que
        Tondelier (moteur/ecologie/emissions.profil) : une mesure sans montant chacune, dont le coût est déjà dans les
        mesures budgétaires. Commun à tous les programmes simples depuis le 11/11/2026 (phase 2 de la roadmap)."""
        from .ecologie import emissions as em
        out = []
        prefixe = f"{self.nom}_ecologie."
        for nom, par in self.pt.items():
            if not nom.startswith(prefixe):
                continue
            x = par.valeur
            if nom == prefixe + "accise_importations":
                ph = em.accise_importations(p, s, x)
                out.append(Mesure(f"{x['id']} — {x['libelle']} (émissions importées et relocalisation)", "recettes", {}, "physique",
                                  physique=ph, vert="favorable"))
                continue
            serie = em.profil(p, s, x)
            out.append(Mesure(f"{x['id']} — {x['libelle']} (émissions)", "recettes", {}, "physique",
                              physique={f"emissions_mt:{x['secteur']}": serie},
                              vert="defavorable" if max(serie.values()) > 0 else "favorable"))
        return out

    # ------------------------------------------------------------------ 32 heures (privé)
    def trente_deux_heures(self, p: Parametres, s: str, idx: dict, c: dict, el_t: float, prefixe: str,
                           canaux: dict) -> list[Mesure]:
        """Passage aux 32 heures sans perte de salaire pour c["emplois_concernes"] salariés du privé (11/11/2026).

        Heures par salarié −(1 − 32/35) ; coût horaire + (35/32 − 1) × (1 − gain de productivité) : emplois perdus
        (élasticité el_t) ; une part des heures est rendue par des embauches de partage du travail ; le reste est de la
        production marchande en moins (self.pib_en_plus), avec ses recettes. Montée de c["debut"] à c["plein"]."""
        e = sq.effectifs(p, s)
        y = sq.pib(p, s)
        rec = sq.recettes(p, s)
        baisse = 1 - c["heures_cible"] / c["heures_actuelles"]
        gp, ge = c["gain_productivite"][s], c["part_embauches"][s]
        n = c["emplois_concernes"]
        part = n / c["emplois_prive"]

        def m(t):
            return min(1.0, max(0.0, (t - c["debut"] + 1) / (c["plein"] - c["debut"] + 1)))
        k = 1 + (c["heures_actuelles"] / c["heures_cible"] - 1) * (1 - gp)
        perdus = n * (1 - k ** el_t)
        embauches = n * baisse * ge
        r = {t: e[t]["emploi"] / e[2029]["emploi"] for t in ANNEES}
        # phase A2 (relecture neutre n° 2, point 4 ; décision d'Adrien du 12/11/2026) :
        # - embauches : leur production est celle des heures rendues, déjà gardée dans le PIB (1 − gp − ge, plus bas)
        #   avec ses recettes ; elles ne rapportent en plus que l'allocation de chômage évitée, et leur valeur ajoutée
        #   n'est pas ajoutée une seconde fois au PIB (canal « ** ») ;
        # - emplois perdus par le coût horaire : valeur de la cellule du niveau de salaire touché
        #   (c["cout_emplois_perdus"], multiple du coût du SMIC). Par défaut emploi.cout_emploi_cree_smic (1,3) : les
        #   emplois perdus par un coût horaire en hausse sont surtout au voisinage du SMIC (élasticité la plus forte),
        #   cellules de 1 à 1,6 SMIC ; ≈ 20 600 €, la valeur d'un emploi des autres canaux (emploi.valeur_emploi,
        #   20 000 €), pour qu'un emploi vaille la même chose partout (critère « cohérent » de la roadmap).
        ws = idx["salaire"]
        niveau = c.get("cout_emplois_perdus", p.val("emploi.cout_emploi_cree_smic"))
        v_perdu = self.valeur_emploi_cellule(p, niveau)
        alloc = p.val("emploi.allocation_chomeur_evitee")
        n_perdus = {t: -perdus * m(t) * r[t] for t in ANNEES}
        n_emb = {t: embauches * m(t) * r[t] for t in ANNEES}
        canaux[f"*{prefixe} : emplois perdus par le coût horaire"] = n_perdus
        canaux[f"**{prefixe} : embauches de partage du travail"] = n_emb
        d = {t: -y[t] * c["part_marchande"] * part * baisse * (1 - gp - ge) * m(t) for t in ANNEES}
        d28 = -y[2029] * c["part_marchande"] * part * baisse * (1 - gp - ge) * m(2028)
        self.ajouter_pib(p, s, d)
        part_rec = {t: rec[t] / y[t] for t in ANNEES}
        return [
            Mesure(f"{prefixe} : production et recettes en moins (heures non compensées)", "recettes",
                   {2027: 0.0, 2028: d28 * part_rec[2029], **{t: d[t] * part_rec[t] for t in ANNEES}},
                   nature="effet_macro"),
            Mesure(f"{prefixe} : allocations de chômage évitées par les embauches de partage du travail", "recettes",
                   {2027: 0.0, 2028: embauches * m(2028) * alloc / 1e9,
                    **{t: n_emb[t] * alloc * ws[t] / 1e9 for t in ANNEES}}, nature="effet_macro"),
            Mesure(f"{prefixe} : emplois perdus par le coût horaire (prélèvements, TVA, allocation)", "recettes",
                   {2027: 0.0, 2028: -perdus * m(2028) * v_perdu / 1e9,
                    **{t: n_perdus[t] * v_perdu * ws[t] / 1e9 for t in ANNEES}}, nature="effet_macro"),
        ]

    def heures_fonction_publique(self, p: Parametres, s: str, idx: dict, c: dict, prefixe: str,
                                 canaux: dict) -> list[Mesure]:
        """Même baisse d'heures dans la fonction publique (11/11/2026, repris de Roussel) : embauches pour garder le
        service, c["part_compensee_fp"] des heures perdues, avec leurs prélèvements et la même éviction que les autres
        postes publics créés (emploi_public.eviction_privee)."""
        versant_poste = {"etat_civils": "etat_missions", "etat_militaires": "defense_ue", "territoriale": "collectivites",
                         "hospitaliere": "sante"}
        ip = idx["pib"]
        versants = p.val("statu_quo.versants_fonction_publique")
        tot = sum(versants.values())
        cout_public = sq.prelevements_activite(p)["public"]["cout"]
        part_fp = self.part_prelevements_fp(p)

        def m(t):
            return min(1.0, max(0.0, (t - c["debut"] + 1) / (c["plein"] - c["debut"] + 1)))
        hausse = cout_public * (c["heures_actuelles"] / c["heures_cible"] - 1) * c["part_compensee_fp"][s]
        out = [Mesure(f"{prefixe} dans la fonction publique : embauches ({versant_poste[v]})", versant_poste[v],
                      {2027: 0.0, 2028: hausse * part / tot * m(2028),
                       **{t: hausse * part / tot * m(t) * ip[t] for t in ANNEES}}) for v, part in versants.items()]
        out.append(Mesure(f"{prefixe} dans la fonction publique : prélèvements sur ces embauches", "recettes",
                          {2027: 0.0, 2028: part_fp * hausse * m(2028),
                           **{t: part_fp * hausse * m(t) * ip[t] for t in ANNEES}}))
        self.cout_postes_calcules = getattr(self, "cout_postes_calcules", {})
        prec = self.cout_postes_calcules.get((p.jeton, s), {})
        self.cout_postes_calcules[(p.jeton, s)] = {t: prec.get(t, 0.0) + hausse * m(t) * (ip[t] if t in ip else 1.0)
                                                 for t in TOUTES}
        n_fp = hausse * 1e9 / self.v("emploi.cout_poste_public")
        canaux[f"*Postes publics : {prefixe} dans la fonction publique"] = {t: n_fp * m(t) for t in ANNEES}
        ev = sq._v(p, "emploi_public.eviction_privee", s)
        canaux[f"{prefixe} : emplois privés évincés par les embauches publiques"] = {t: -ev * n_fp * m(t) for t in ANNEES}
        return out

    def ajouter_pib(self, p: Parametres, s: str, d: dict) -> None:
        """Production en plus ou en moins hors des canaux d'emploi (Md€ par année), lue dans le calcul du PIB."""
        self.pib_en_plus = getattr(self, "pib_en_plus", {})
        prec = self.pib_en_plus.get((p.jeton, s), {})
        self.pib_en_plus[(p.jeton, s)] = {t: prec.get(t, 0.0) + d.get(t, 0.0) for t in ANNEES}

    @staticmethod
    def valeur_emploi_cellule(p: Parametres, multiple_smic: float = 1.0) -> float:
        """Valeur au solde d'un emploi du privé (€ de 2026 par an), lue sur la cellule de salariés du niveau de coût de
        la mesure (phase A2, décision d'Adrien du 12/11/2026 : une valeur par mesure, selon le salaire des emplois
        touchés) : prélèvements (cotisations, CSG, CRDS, impôt sur le revenu, barème OpenFisca 2026), TVA sur le
        revenu dépensé, et allocation de chômage évitée (emploi.allocation_chomeur_evitee). Même convention que
        bibliotheque.smic (perte d'un emploi). multiple_smic : coût employeur en multiple de celui du SMIC (1 : SMIC ;
        « moyen » : coût moyen du privé), comme emploi.cout_par_canal. À indexer sur idx["salaire"]."""
        cache = p.__dict__.setdefault("_cache", {})
        cle = ("valeur_emploi_cellule", multiple_smic)
        if cle in cache:
            return cache[cle]
        from .systeme_actuel import _interp, _table_openfisca
        T = _table_openfisca()
        brut, cout = T["brut"], T["cout_du_travail"]
        c_smic = _interp(p.val("profils.smic_brut_mensuel_2026") * 12, brut, cout)  # SMIC brut de 2026, comme bibliotheque.smic
        if multiple_smic == "moyen":
            from .recettes.impot_salaires import effectifs_prive_2026
            d = effectifs_prive_2026(p)
            c = sum(m * n for m, n in zip(d.milieux, d.effectifs)) / sum(d.effectifs)
        else:
            c = c_smic * float(multiple_smic)
        dispo = _interp(c, cout, T["salaire_net"]) + _interp(c, cout, T["impot_revenu_restant_a_payer"])
        v = (c - dispo) + p.val("systeme_actuel.taux_tva_moyen") * dispo + p.val("emploi.allocation_chomeur_evitee")
        cache[cle] = v
        return v

    @staticmethod
    def chomeurs_depenses(canaux: dict, actifs: dict, budget_compte=()) -> dict[int, float]:
        """Chômeurs en plus (+) ou en moins (−) qui changent les dépenses sensibles au chômage (phase L, roadmap 4.1) :
        emplois de tous les canaux, après le plancher du chômage, moins les actifs en plus (offre, personnes retirées
        de la population active), sauf les canaux dont la mesure compte déjà le budget (nom en « * »), les seniors
        (seniors.allocation_chomage) et la démographie (règle du statu quo sur la population du programme)."""
        exclus = ("Seniors", "Démographie")
        # postes publics : leur mesure paie la rémunération et en reprend les prélèvements, jamais l'allocation évitée
        # (même règle que les « Postes publics créés ou supprimés », sans « * »)
        budget = {c for c in budget_compte if not c.startswith("Postes publics")}
        return {t: -(sum(v for c, v in canaux[t].items() if c not in budget and not c.startswith(exclus))
                     - actifs[t]) for t in ANNEES}

    # ------------------------------------------------------------------ à compléter par chaque programme
    def mesures_calculees(self, p: Parametres, s: str, idx: dict) -> tuple[list[Mesure], dict[str, dict[int, float]]]:
        """Mesures de la bibliothèque (montants) et emplois qu'elles changent ({canal: {année: emplois}}), hors
        effets budgétaires de ces emplois, ajoutés par la classe au prix d'un emploi du salaire du canal (« nom@niveau », 1,3 SMIC sinon ; sauf canal dont le nom
        commence par « * » : effet budgétaire déjà compté par la mesure). Un programme qui change l'âge de la retraite
        range les personnes pas encore retraitées en plus dans self.non_retraites[(p.jeton, s)] = {"serie": {année:
        personnes}, "baisse": bool} : la classe en tire l'emploi des seniors (offre.seniors)."""
        return [], {}

    # ------------------------------------------------------------------ assemblage
    def _calcul(self, p: Parametres) -> dict:
        """Mesures, contexte et détails de chaque scénario, en cinq étapes (R2.1, 25/11/2026 : découpage sans
        changement de calcul ; même ordre, mêmes opérations). Chaque étape lit et complète un _Scenario."""
        cle = p.jeton
        if cle in self._cache:
            return self._cache[cle]
        part_fp = self.part_prelevements_fp(p)
        mes_s, ctx_s, details = {}, {}, {}
        for s in sq.SCENARIOS:
            c = _Scenario(p=p, s=s, idx=self.indices(p, s), w=sq.salaires(p, s))
            self._etape_mesures(c, part_fp)
            self._etape_emploi(c)
            self._etape_demande(c)
            self._etape_offre_seniors(c)
            self._etape_pib_contexte(c)
            mes_s[s], ctx_s[s], details[s] = c.liste, c.ctx, c.details
        res = {"mesures": mes_s, "contexte": ctx_s, "details": details}
        self._cache[cle] = res
        return res

    def _etape_mesures(self, c: "_Scenario", part_fp: float) -> None:
        """1. Mesures du registre (avec leurs suites communes : IS, PFU, prélèvements des rémunérations, postes
        publics), mesures calculées, formation, écologie, enveloppe d'économies, variante des annonces."""
        p, s, idx, w = c.p, c.s, c.idx, c.w
        liste = c.liste
        crees, supprimes, cout_postes = c.crees, c.supprimes, c.cout_postes
        cout_poste = self.v("emploi.cout_poste_public")
        prefixe = f"{self.nom}_mesures."
        for nom, par in self.pt.items():
            if not nom.startswith(prefixe):
                continue
            x = dict(par.valeur)
            if "pfu" in x:
                # roadmap 4.4 (22/11/2026) : impôt sur les dividendes et les intérêts chiffré par la règle commune
                from moteur.capital_dirigeants import recette_pfu
                x["_montant"] = recette_pfu(p, s, **x["pfu"])["total"]
            else:
                x["_montant"] = x["montant"][s] if isinstance(x["montant"], dict) else x["montant"]
            serie = self.serie(x, idx)
            # phase F4 : profil dans le temps donné par la population vieillie du programme (moteur/micro.py)
            from moteur import micro as _micro
            serie = {t: v * _micro.indice(p, self.nom, x["id"], t) for t, v in serie.items()}
            court = nom.split(".")[1]
            if x.get("volume"):  # allocataires en moins, pas une allocation plus basse (roadmap 5.4)
                c.volume.add(f"{x['id']} — {x['libelle']}")
            liste.append(Mesure(f"{x['id']} — {x['libelle']}", x["poste"], serie, note=court,
                                instrument=x.get("instrument", ""), incidence=x.get("incidence", ""),
                                enfants=x.get("enfants"), fonds=x.get("fonds", ""),
                                cout_place=x.get("cout_place", 0.0), demande=x.get("demande", "")))
            if x.get("fonds") == "versement":
                # fonds de capitalisation alimenté par l'État (Philippe) : versements investis dans le capital (03/12/2026)
                liste.append(Mesure(f"{x['id']} — investissements du fonds de capitalisation (capital en plus)", "recettes",
                                    {}, "physique", note=court, physique={"fonds_investi_md": dict(serie)}))
            from moteur import bibliotheque as _bib
            liste.extend(_bib.prelevements_pensions(p, s, x, serie, court))
            if x.get("deductible_is"):
                # impôts de production déductibles du bénéfice : l'IS bouge en sens inverse (règle commune)
                rc = p.val("entreprises.retour_is_charges")
                part = 1.0 if x["deductible_is"] is True else float(x["deductible_is"])
                r_is = rc["taux_is_effectif"] * rc["part_marge"] * part
                liste.append(Mesure(f"{x['id']} — impôt sur les sociétés : charges déductibles des entreprises", "recettes",
                                    {t: -r_is * v for t, v in serie.items()}, note=court))
            if x.get("prix"):
                # roadmap 3.1 (03/12/2026) : volumes achetés, TVA en retour et marges des entreprises, règle commune
                from moteur import consommation as _conso
                liste.extend(_conso.suites(p, s, x, serie, court))
            if x.get("taux_is"):
                # roadmap 4.3 (22/11/2026) : taux de l'IS changé ; les bénéfices des groupes multinationaux se
                # déplacent (semi-élasticité de la base au taux, Beer, de Mooij et Liu, 2018), règle commune.
                # Base des groupes = part_grandes_entreprises × base ; recette perdue ou regagnée = taux × base
                # déplacée = − semi × taux × part × montant statique. Une baisse prend le scénario miroir.
                sc = MIROIR[s] if x["_montant"] < 0 else s
                r_tr = (p.val("macro.semi_elasticite_transfert", sc) * p.val("macro.taux_reference_is", s)
                        * p.val("macro.part_grandes_entreprises", s))
                liste.append(Mesure(f"{x['id']} — impôt sur les sociétés : bénéfices déplacés par les groupes", "recettes",
                                    {t: -r_tr * v for t, v in serie.items()}, note=court))
                # roadmap 4.4 : entrepreneurs individuels qui passent à l'IS (ou en sortent), règle commune
                from moteur.capital_dirigeants import facteur_ei_vers_is
                k_ei = facteur_ei_vers_is(p, s, x["_montant"])
                liste.append(Mesure(f"{x['id']} — entrepreneurs individuels qui changent de forme (IR ou IS)", "recettes",
                                    {t: k_ei * v for t, v in serie.items()}, note=court))
            if x.get("fp"):
                # fp_taux : part revenant en prélèvements propre à la mesure (emplois payés au SMIC : ni CAS
                # pensions ni impôt sur le revenu, ≈ 0,39 ; relecture neutre du 11/11/2026)
                taux = x.get("fp_taux", part_fp)
                liste.append(Mesure(f"{x['id']} — prélèvements sur ces rémunérations", "recettes",
                                    {t: taux * v for t, v in serie.items()}, note=court))
            if x.get("postes"):
                for t, v in serie.items():
                    cout_postes[t] = cout_postes.get(t, 0.0) + v
                cible = crees if x["_montant"] >= 0 else supprimes
                for t in ANNEES:
                    cible[t] += serie[t] * 1e9 / (x.get("cout_poste", cout_poste) * w[t] / w[2029])
        calc, c.canaux_calc = self.mesures_calculees(p, s, idx)
        for t, v in getattr(self, "cout_postes_calcules", {}).get((p.jeton, s), {}).items():
            cout_postes[t] = cout_postes.get(t, 0.0) + v
        liste.extend(calc)
        liste.extend(self.mesures_formation(p, s, part_fp))
        liste.extend(self.mesures_ecologie(p, s))
        liste.extend(self.enveloppe_economies(p, s, idx, liste))
        if getattr(self, "variante_annonces", False):
            # variante « annonce tenue » (moteur/annonces.py) : jamais dans le chiffrage publié
            from . import annonces as ann
            env = f"{self.nom}_enveloppe.intensite" in self.pt
            liste.extend(ann.mesures_tenues(
                self.nom, p, s, liste, getattr(self, "enveloppe_detail", {}).get((p.jeton, s)),
                self.v("enveloppe.intensite") if env else None,
                int(self.v("enveloppe.debut")) if env else 2028, int(self.v("enveloppe.plein")) if env else 2032))

    def _etape_emploi(self, c: "_Scenario") -> None:
        """2. Emplois : postes publics et leur éviction, canaux des mesures calculées, au prix d'un emploi du salaire
        de chaque canal."""
        p, s, idx, liste = c.p, c.s, c.idx, c.liste
        # éviction : prise au scénario du même côté de la prudence, pour chaque sens. Créer des postes publics :
        # l'éviction forte est prudente ; en supprimer : c'est la reprise faible par le privé qui l'est (scénario miroir)
        miroir = MIROIR
        ev_c = sq._v(p, "emploi_public.eviction_privee", s)
        ev_s = sq._v(p, "emploi_public.eviction_privee", miroir[s])
        # phase L (4.1) : l'allocation évitée passe des recettes (valeur d'un emploi) aux blocs chômage et pauvreté,
        # sur les chômeurs du programme (noyau, contexte « chomeurs_depenses »)
        dep_chom = c.dep_chom = p.val("emploi.depenses_chomage_programme")
        alloc = 0.0 if dep_chom else p.val("emploi.allocation_chomeur_evitee")
        # roadmap 2.2 (21/11/2026) : valeur d'un emploi selon son salaire (cellule OpenFisca du niveau déclaré par
        # le canal, « nom@niveau » ; par défaut emploi.cout_emploi_cree_smic) ; 21/11/2026 : prélèvements et TVA au
        # barème du programme (moteur/emploi_valeur.py), l'allocation évitée suit la générosité du programme ; plus
        # les impôts sur la part non salariale de la valeur ajoutée (les canaux « * » et « ** » comptent leur
        # budget eux-mêmes et ne passent pas ici). Valeur calculée au premier appel de chaque niveau, sur les mesures
        # de `liste` à ce moment-là (l'ordre des appels compte).
        from . import emploi_valeur
        niveau = c.niveau = p.val("emploi.cout_emploi_cree_smic")
        _v_emp: dict = {}

        def v_emp_de(niv):
            if niv not in _v_emp:
                valeur = self.valeur_emploi_cellule(p, niv)
                if dep_chom:
                    valeur -= p.val("emploi.allocation_chomeur_evitee")
                f_emp = emploi_valeur.facteur(p, s, liste, niv)
                exc = emploi_valeur.excedent(p, s, liste, niv, emploi_valeur.valeur_ajoutee(p, s, niv))
                _v_emp[niv] = {t: (valeur - alloc) * f_emp[t] + alloc + exc[t] for t in ANNEES}
            return _v_emp[niv]
        v_emp = v_emp_de(niveau)
        canaux = c.canaux
        crees, supprimes = c.crees, c.supprimes
        postes = {t: crees[t] + supprimes[t] for t in ANNEES}
        evince = {t: -(ev_c * crees[t] + ev_s * supprimes[t]) for t in ANNEES}
        if any(postes.values()):
            for t in ANNEES:
                canaux[t]["Postes publics créés ou supprimés"] = postes[t]
                canaux[t]["Éviction d'emplois privés par les postes publics"] = evince[t]
            liste.append(Mesure("Emploi : emplois privés évincés (ou libérés) par les postes publics", "recettes",
                                {t: evince[t] * v_emp[t] * idx["salaire"][t] / 1e9 for t in ANNEES}, nature="effet_macro"))
        # « * » : effet budgétaire déjà compté par la mesure ; « ** » : production aussi déjà comptée (pas de
        # valeur ajoutée en plus dans le PIB, ex. embauches de partage du travail)
        c.budget_compte = {emploi_valeur.niveau_canal(k, niveau)[0].lstrip("*") for k in c.canaux_calc if k.startswith("*")}
        for canal_decl, serie in c.canaux_calc.items():
            canal, niv = emploi_valeur.niveau_canal(canal_decl, niveau)
            c.niveaux_canaux[canal.lstrip("*")] = niv
            for t in ANNEES:
                canaux[t][canal.lstrip("*")] = serie.get(t, 0.0)
            if canal.startswith("**"):
                c.sans_va.add(canal.lstrip("*"))
            if not canal.startswith("*"):
                vn = v_emp_de(niv)
                liste.append(Mesure(f"Emploi : {canal}", "recettes",
                                    {t: serie.get(t, 0.0) * vn[t] * idx["salaire"][t] / 1e9 for t in ANNEES}, nature="effet_macro"))

    def _etape_demande(self, c: "_Scenario") -> None:
        """3. Demande : impulsion budgétaire nette des mesures, multiplicateur (ou bouclage), emploi de conjoncture."""
        p, s, liste, canaux = c.p, c.s, c.liste, c.canaux
        # effet macroéconomique : impulsion budgétaire nette, chaque mesure pondérée selon ce qu'elle est (demande
        # par instrument, moteur/offre.poids_demande : 1 pour la dépense publique)
        cout_net = offre.impulsion(p, liste, TOUTES)
        y = c.y = sq.pib(p, s)
        rec_sq = sq.recettes(p, s)
        actif = c.actif = self.v("macro.multiplicateur_actif")
        from . import bouclage
        rep = c.rep = bouclage.reponse(p, s, cout_net, TOUTES, liste) if actif and bouclage.actif(p) else None
        dpib = c.dpib = (rep["dpib"] if rep else multiplicateur(p, s, cout_net, TOUTES)) if actif else {t: 0.0 for t in TOUTES}
        part_rec = c.part_rec = {t: rec_sq[t] / y[t] for t in ANNEES}
        part_rec.update({t: part_rec[2029] for t in ANNEES_AVANT})
        # TVA calée sur la micro (04/12/2026) : multiplicateur des seules mesures qui passent par le revenu des ménages
        from moteur import consommation as _conso
        if _conso.calage_tva_micro() or _conso.BASES_MENAGES_ACTIVES:
            c.dpib_menages = _conso.base_menages(p, s, list(liste), actif)
            _conso.BASES_MENAGES[(self.nom, p.jeton, s)] = {t: v * part_rec[t] for t, v in c.dpib_menages.items() if t in part_rec}
        if actif:
            liste.append(Mesure("Effet macro : multiplicateur sur l'impulsion budgétaire des mesures", "recettes",
                                {t: dpib[t] * part_rec[t] for t in TOUTES}, nature="effet_macro"))
        e = c.e = sq.effectifs(p, s)
        k_emp = sq._v(p, "macro.emplois_par_point_pib", s)
        # phase E6 : emploi de conjoncture bouclé (profils de Mésange, retour au chômage d'équilibre) ; sinon Okun
        conj = ({t: rep["emplois"][t] for t in ANNEES} if rep else
                {t: dpib[t] / y[t] * k_emp * e[t]["emploi"] for t in ANNEES})
        for t in ANNEES:
            canaux[t]["Conjoncture (impulsion budgétaire)"] = conj[t]

    def _etape_offre_seniors(self, c: "_Scenario") -> None:
        """4. Offre (effet durable des impôts et des transferts), emploi des seniors, actifs retirés par une mesure."""
        p, s, liste, canaux = c.p, c.s, c.liste, c.canaux
        from . import emploi_valeur
        # canal d'offre commun (moteur/offre.py) : effet durable des impôts et des transferts
        actifs = {t: 0.0 for t in ANNEES}
        c.d_offre = {t: 0.0 for t in TOUTES}
        c.m_offre = None
        if offre.actif(p):
            of = offre.effets(p, s, liste)
            c.m_offre = of["mesure"]
            liste.append(c.m_offre)
            c.d_offre = of["dpib"]
            actifs = of["actifs"]
            for canal, serie in of["emplois"].items():
                for t in ANNEES:
                    canaux[t][canal] = serie[t]
            c.details_offre = of["detail"]
        else:
            c.details_offre = {}
        c.actifs = actifs
        c.actifs_bloc = {t: actifs[t] for t in ANNEES}  # actifs de l'offre (sans les seniors, comptés par leur mesure)
        # emploi des seniors quand l'âge de la retraite change (offre.seniors) : emplois, chômeurs, inactifs
        c.d_seniors = {t: 0.0 for t in ANNEES}
        nr = getattr(self, "non_retraites", {}).get((p.jeton, s))
        if nr is not None:
            sen = offre.seniors(p, s, nr["serie"], baisse_age=nr["baisse"],
                                facteur_prelevements=emploi_valeur.facteur(p, s, liste, "moyen"),
                                excedent=emploi_valeur.excedent(p, s, liste, "moyen", p.val("seniors.valeur_ajoutee_emploi")))
            liste.extend(sen["mesures"])
            c.d_seniors = sen["pib"]
            for t in ANNEES:
                canaux[t]["Seniors : emploi (âge de la retraite)"] = sen["emplois"][t]
                actifs[t] += sen["actifs"][t]
        # personnes retirées de la population active par une mesure calculée (ex. service civique obligatoire) :
        # leurs emplois perdus ne font pas de chômeurs
        for t, v in getattr(self, "actifs_en_plus", {}).get((p.jeton, s), {}).items():
            actifs[t] += v
            c.actifs_bloc[t] += v

    def _etape_pib_contexte(self, c: "_Scenario") -> None:
        """5. PIB (multiplicateur, offre, seniors, valeur ajoutée des emplois, canaux déclarés, production non
        marchande), générosité du chômage, chômage, plancher, contexte du noyau et détails publiés."""
        p, s, idx, liste, canaux, actifs, e, y = c.p, c.s, c.idx, c.liste, c.canaux, c.actifs, c.e, c.y
        from . import bouclage, emploi_valeur
        niveau = c.niveau
        # PIB : multiplicateur, offre, et valeur ajoutée des emplois en plus ou en moins hors conjoncture et offre
        # (les postes publics : par leur dépense et le multiplicateur, puis à leur coût, production_non_marchande)
        # valeur ajoutée de chaque emploi selon le salaire déclaré par son canal (roadmap 2.2)
        va = emploi_valeur.valeur_ajoutee(p, s, niveau)
        hors_conj_va = {t: sum(v * emploi_valeur.valeur_ajoutee(p, s, c.niveaux_canaux.get(k, niveau))
                               for k, v in canaux[t].items()
                               if not k.startswith(("Conjoncture", "Postes publics", "Offre", "Seniors"))
                               and k not in c.sans_va)
                        for t in ANNEES}
        # PIB en plus ou en moins hors emploi (ex. heures travaillées en moins par salarié, 32 heures) : rangé par une
        # mesure calculée dans self.pib_en_plus[(p.jeton, s)] = {année: Md€}, avec sa mesure de recettes (11/11/2026)
        d_autre = getattr(self, "pib_en_plus", {}).get((p.jeton, s), {})
        # canaux déclarés par le programme (ouverts à tous : moteur/canaux_declares.py)
        from . import canaux_declares
        decl = canaux_declares.effets(self, p, s, mesures_programme=liste)
        # roadmap 5.4 : coût d'un chômeur selon la générosité du programme, appliqué à tout ce qui suit le nombre
        # de chômeurs (allocations des seniors, variante démographique ; dépenses de chômage dans le noyau)
        gen = generosite(p, s, liste, c.volume)
        if gen is not None:
            for m in [*liste, *decl["mesures"]]:
                if m.nom.startswith(("Seniors : allocations chômage", "Démographie : ")) and m.poste in ("chomage", "pauvrete"):
                    k = 0 if m.poste == "chomage" else 1
                    m.valeurs = {t: v * gen.get(t, (1.0, 1.0))[k] for t, v in m.valeurs.items()}
        liste.extend(decl["mesures"])
        # roadmap 5.6 : prélèvements des ménages sur les revenus que l'incidence des entreprises leur apporte
        if p.val("entreprises.incidence_retour_budget"):
            liste.extend(retour_incidence(p, s, liste, c.details_offre, y, c.part_rec))
        # 03/12/2026 : TVA de la consommation induite, niveau de la micro (moteur/consommation.py)
        from moteur import consommation as _conso
        if _conso.calage_tva_micro():
            _tva, _rec = sq.tva(p, s), sq.recettes(p, s)
            liste.extend(_conso.tva_calee_micro(p, s, self.nom, c.dpib_menages, c.part_rec,
                                                lambda t: _tva[max(t, 2029)]["total"] / _rec[max(t, 2029)]))
        # postes publics : leur production entre au PIB à leur coût quand le multiplicateur s'est éteint (A3)
        cout_postes = c.cout_postes
        d_npm = production_non_marchande(p, s, cout_postes, TOUTES) if c.actif else {t: cout_postes[t] for t in TOUTES}
        details_npm = d_npm
        pib = {t: y[t] + c.dpib[t] + c.d_offre[t] + c.d_seniors[t] + d_autre.get(t, 0.0) + decl["pib"][t] + d_npm[t]
               + hors_conj_va[t] * idx["salaire"][t] / 1e9 for t in ANNEES}
        # variante migratoire (phase B2) et naissances : personnes en emploi en plus ou en moins, hors du chômage
        if any(decl.get("emplois", {}).values()):
            for t in ANNEES:
                canaux[t][decl.get("canal_demographie", "Démographie : solde migratoire")] = decl["emplois"][t]
                actifs[t] += decl["actifs"][t]
        demploi = {t: sum(canaux[t].values()) for t in ANNEES}
        chom = {t: (e[t]["chomeurs"] - (demploi[t] - actifs[t])) / (e[t]["emploi"] + e[t]["chomeurs"] + actifs[t]) * 100
                for t in ANNEES}
        avant = sum(-(m.valeurs.get(t, 0.0)) if m.poste == "recettes" else m.valeurs.get(t, 0.0)
                    for m in liste for t in ANNEES_AVANT if m.poste != "participations")
        ctx = c.ctx = {"pib": pib, "chomage": chom, "dette_depart": sq.dette_fin_2028(p) + avant,
                       "emploi": {t: e[t]["emploi"] + demploi[t] for t in ANNEES}, "emplois_canaux": canaux}
        # plancher du chômage (13/11/2026) : rendements décroissants des emplois en plus près du chômage
        # incompressible ; les recettes de l'effet d'offre suivent les emplois retenus
        from .emploi_canaux import plancher_chomage
        k_pl = plancher_chomage(p, ctx, {t: va * idx["salaire"][t] / 1e9 for t in ANNEES})
        if c.m_offre is not None:
            for t, k in k_pl.items():
                if k < 1 and t in c.m_offre.valeurs:
                    c.m_offre.valeurs[t] *= k
        demploi = {t: ctx["emploi"][t] - e[t]["emploi"] for t in ANNEES}
        if c.dep_chom:
            ctx["chomeurs_depenses"] = self.chomeurs_depenses(canaux, c.actifs_bloc, c.budget_compte)
            if gen is not None:
                ctx["generosite_chomage"] = gen
        if decl["taux_supplementaire"]:
            ctx["taux_supplementaire"] = decl["taux_supplementaire"]
        # phase E : inflation et taux bouclés (moteur/bouclage.py)
        ctx.update(bouclage.contexte(p, s, c.rep))
        c.details = {"avant_2029": avant, "dpib": c.dpib, "emplois": demploi, "offre": c.details_offre,
                     "pib_non_marchand": details_npm,
                     "dpib_offre": c.d_offre, "bouclage": c.rep}

    def entrees(self, p: Parametres, scenarios=None) -> dict:
        """Entrées du noyau : mesures, contexte et, si le programme en déclare une, sa règle de trajectoire (objet
        neuf à chaque appel)."""
        from . import canaux_declares
        from .noyau import Entree
        c = self._calcul(p)
        return {s: Entree(c["mesures"][s], c["contexte"][s], [], canaux_declares.regle(self, p, s))
                for s in sq.SCENARIOS if scenarios is None or s in scenarios}

    def mesures(self, p: Parametres) -> dict[str, list[Mesure]]:
        return self._calcul(p)["mesures"]

    def contexte(self, p: Parametres) -> dict[str, dict]:
        return self._calcul(p)["contexte"]
