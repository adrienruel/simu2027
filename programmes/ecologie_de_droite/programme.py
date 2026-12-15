"""Écologie de droite (manifeste d'Adrien, version du 5 décembre 2026), chiffré sur le noyau commun (12/12/2026).

Programme de travail NON PUBLIÉ (absent de programmes/publies.yaml). Mêmes règles que les autres programmes : seules
les mesures sont reprises, jamais les neutralités ni les économies annoncées ; une économie nommée sans chiffre est
estimée. Fiche : mesures.yaml ; rapport : docs/ecologie_de_droite.md.

- **mesures simples** (groupe ecologie_de_droite_mesures) : fiscalité du capital, successions, impôts de production,
  IS à 45 %, amortissement immédiat, TVA écologique au départ, santé, État, école, logement, collectivités ;
- **mesures calculées** (ci-dessous, avec statique.py sur la population synthétique) :
  1. impôt unique sur le coût employeur, les revenus des indépendants et les pensions (fin des cotisations, de la CSG,
     de la CRDS et de l'impôt sur le revenu), coût employeur public aligné sur le privé ;
  2. revenu universel d'inactivité (RUI) et prestations qu'il remplace ; chômage (barème commun) ;
  3. retraites : âge à 65 ans en 2030, gel des pensions au-dessus du minimum, bascule des nés en 1979 et après
     (socle à 67 ans, remboursement de 35 % des cotisations), épargne obligatoire versée à un fonds hors des APU ;
  4. hausse non compensée du prix du carbone après 2029 (recette et émissions).

    python -m moteur.noyau ecologie_de_droite
"""
from __future__ import annotations

import math
from functools import lru_cache

from moteur import statu_quo as sq
from moteur.noyau import ANNEES, Mesure
from moteur.programme_simple import ProgrammeSimple

from . import statique

TOUTES = (2027, 2028, *ANNEES)


@lru_cache(maxsize=16)
def _impot_unique(conjugal: bool, tranches: tuple) -> dict:
    return statique.impot_unique(conjugal=conjugal, tranches=tranches)


@lru_cache(maxsize=4)
def _rui(part_etudiants: float) -> dict:
    return statique.rui(recours=1.0, part_etudiants=part_etudiants)


def _parts_retraites(p, c: dict):
    """Parts de départ par génération et âge : statu quo, ancien système (65 ans pour 1965-1978, nés en 1979 et après
    sortis), et ensemble (nés en 1979 et après au socle à 67 ans)."""
    from moteur.ancien_systeme import _part, profil_generation
    base, age_legal = profil_generation(p)
    a_tp = int(p.val("ancien_systeme.age_taux_plein"))
    g65, gn = int(c["premiere_generation_65"]), int(c["premiere_generation_nouveau"])
    report_socle = float(c["age_socle"]) - p.val("ancien_systeme.age_legal_actuel")
    cache: dict = {}

    def decale(g: int, rep: float) -> dict:
        cle = (g, rep)
        if cle not in cache:
            r, al = base.profil(g), int(age_legal(g))
            cache[cle] = {b: (r[b] if b >= a_tp else min(r[b], _part(r, b, rep, al))) for b in r}
        return cache[cle]

    def ancien(g: int, b: int) -> float:
        if g >= gn:
            return 0.0
        if g >= g65:
            return decale(g, max(0.0, float(c["age_ancien"]) - age_legal(g)))[b]
        return base(g, b)

    def ensemble(g: int, b: int) -> float:
        if g >= gn:
            return decale(g, report_socle)[b]
        return ancien(g, b)
    return base, ancien, ensemble


class EcologieDeDroite(ProgrammeSimple):
    nom = "ecologie_de_droite"
    libelle = "Écologie de droite (manifeste du 5/12/2026, non publié)"
    non_publie = True  # programme de travail : jamais dans programmes/publies.yaml ni dans le comparateur

    # ------------------------------------------------------------------ 1. impôt unique
    def _impot_unique(self, p, s, idx) -> list[Mesure]:
        c = self.v("calcul.impot_unique")
        d0 = int(c["debut"])
        tr = tuple((float(a), float(b)) for a, b in c.get("bareme", statique.BAREME))
        iu = _impot_unique(bool(c["conjugal"]), tr)
        rec = sq.recettes_par_impot(p, s)[2029]

        def ser(v, indice):
            return {2027: 0.0, 2028: 0.0, **{t: (v * idx[indice][t] if t >= d0 else 0.0) for t in ANNEES}}
        r_prive = iu["prive"]["nouveau"] / iu["prive"]["actuel"] - 1
        pu = iu["public"]
        # agents publics : l'administration paie le coût aligné sur le privé et reçoit l'impôt unique ; l'effet sur le
        # solde est l'écart des nets des agents, rapporté aux prélèvements actuels sur les rémunérations publiques
        r_public = ((pu["nouveau"] - pu["actuel"]) + (pu["cout_actuel"] - pu["cout_aligne"])) / pu["actuel"]
        r_ind = iu["independants"]["nouveau"] / iu["independants"]["actuel"] - 1
        r_ret = iu["retraites"]["nouveau"] / iu["retraites"]["actuel"] - 1
        lib = "EDD-FIS-01 — Impôt unique sur le coût employeur à la place des cotisations, de la CSG, de la CRDS et de l'impôt sur le revenu"
        return [
            Mesure(f"{lib} (salariés du privé)", "recettes", ser(r_prive * rec["salaires_prive"], "recette:salaires_prive"),
                   instrument="travail", incidence="proportionnel"),
            Mesure(f"{lib} (agents publics, coût employeur aligné sur le privé)", "recettes",
                   ser(r_public * rec["salaires_public"], "recette:salaires_public"), instrument="travail",
                   incidence="proportionnel"),
            Mesure(f"{lib} (indépendants)", "recettes", ser(r_ind * rec["independants"], "recette:independants"),
                   instrument="travail"),
            Mesure(f"{lib} (pensions au barème, sans abattement)", "recettes", ser(r_ret * rec["retraites"], "recette:retraites"),
                   demande="retraites"),
        ]

    # ------------------------------------------------------------------ 2. RUI
    def _rui(self, p, s, idx) -> list[Mesure]:
        c = self.v("calcul.rui", s)
        c = {k: (v[s] if isinstance(v, dict) and s in v else v) for k, v in c.items()}
        r = _rui(float(c["part_etudiants"]))["cout"]
        k = float(c["recours"]) * float(c["mensuel"]) / 800.0
        d0, d1 = int(c["debut"]), int(c["etudiants_plein"])
        e = sq.effectifs(p, s)
        bl = sq.blocs(p, s)

        def n(cle, t):
            return e[t][cle] / e[2026][cle]

        def m_et(t):
            return min(1.0, max(0.0, (t - d0 + 1) / (d1 - d0 + 1)))
        actifs = {t: (k * (r["sans_emploi"] + r["complement_actifs"]) * n("adultes", t) if t >= d0 else 0.0) for t in TOUTES}
        etud = {t: (k * r["etudiants"] * n("etudiants", t) * m_et(t) if t >= d0 else 0.0) for t in TOUTES}
        enf = {t: (r["enfants"] * n("enfants", t) if t >= d0 else 0.0) for t in TOUTES}
        rem = c["remplace"]
        out = [
            Mesure("EDD-SOC-01 — RUI de 800 € par mois : adultes sans emploi et complément des temps partiels", "pauvrete", actifs),
            Mesure("EDD-SOC-01 — RUI : étudiants selon les ressources des parents (bourses gardées par les inscrits de 2029)",
                   "pauvrete", etud),
            Mesure("EDD-SOC-01 — RUI : 15 % par enfant, 30 % pour un parent isolé", "famille", enf),
        ]
        noms = {"pauvrete": "RSA et prime d'activité supprimés", "chomage": "allocations chômage supprimées",
                "logement": "aides personnelles au logement supprimées",
                "famille": "allocations familiales, complément familial, allocations de rentrée et de soutien familial supprimés"}
        for b, lib in noms.items():
            out.append(Mesure(f"EDD-SOC-01 — {lib} (remplacés par le RUI)", b,
                              {t: (-float(rem[b]) * bl[t][b] if t >= d0 else 0.0) for t in ANNEES} | {2027: 0.0, 2028: 0.0}))
        out.append(Mesure("EDD-SOC-01 — bourses étudiantes supprimées (remplacées par le RUI)", "etat_missions",
                          {t: (-float(rem["bourses_md"]) * m_et(t) * n("etudiants", t) if t >= d0 else 0.0) for t in TOUTES}))
        # impôt et CSG perdus sur les allocations chômage (le RUI n'est pas imposé) : ≈ 6 % des allocations
        out.append(Mesure("EDD-SOC-01 — prélèvements perdus sur les allocations chômage supprimées", "recettes",
                          {t: (-0.06 * float(rem["chomage"]) * bl[t]["chomage"] if t >= d0 else 0.0) for t in ANNEES} | {2027: 0.0, 2028: 0.0}))
        return out

    # ------------------------------------------------------------------ 3. retraites
    def _retraites(self, p, s, idx) -> list[Mesure]:
        from moteur.bibliotheque import _calage, _pensions_et_retraites
        c = self.v("calcul.retraites", s)
        c = {k: (v[s] if isinstance(v, dict) and s in v else v) for k, v in c.items()}
        base, ancien, ensemble = _parts_retraites(p, c)
        (b0, n0), (b1, n1), (_b2, n2) = (_pensions_et_retraites(p, s, base), _pensions_et_retraites(p, s, ancien),
                                         _pensions_et_retraites(p, s, ensemble))
        kc = _calage(p, s, b0)
        eco = {t: kc * (b0[t] - b1[t]) for t in ANNEES}  # pensions de l'ancien système en moins (65 ans, nés ≥ 1979 sortis)
        n_socle = {t: max(0.0, n2[t] - n1[t]) for t in ANNEES}
        self.non_retraites = getattr(self, "non_retraites", {})
        self.non_retraites[(p.jeton, s)] = {"serie": {t: n0[t] - n2[t] for t in ANNEES}, "baisse": False}
        ti = float(c["taux_impot_unique_pensions"])
        pens = {t: sq.retraites(p, s)[t]["depenses"] for t in ANNEES}
        out = [
            Mesure("EDD-RET-01 — ancien système : âge légal à 65 ans en 2030, nés en 1979 et après sortis du système", "retraites",
                   {2027: 0.0, 2028: 0.0, **{t: -eco[t] for t in ANNEES}}),
            Mesure("EDD-RET-01 — impôt unique sur ces pensions en moins", "recettes",
                   {2027: 0.0, 2028: 0.0, **{t: -ti * eco[t] for t in ANNEES}}, demande="retraites"),
            Mesure(f"EDD-RET-04 — socle de {c['socle_mensuel']:.0f} € par mois à {c['age_socle']} ans (nés en 1979 et après), modulé par les revenus du capital",
                   "retraites", {2027: 0.0, 2028: 0.0, **{t: n_socle[t] * 12 * float(c["socle_mensuel"]) * float(c["modulation_capital"]) / 1e9
                                                         for t in ANNEES}}),
        ]
        # gel des pensions de l'ancien système au-dessus du minimum vieillesse, à partir de 2028 (perte de niveau qui
        # s'éteint avec les retraités, ≈ 18 ans, comme lisnard)
        infl = p.val("inflation.base")
        pi = {2027: infl["2027"], 2028: infl["2028"]}
        g0 = int(c["gel_debut"])

        def perte(t):
            return sum(pi.get(a, p.val("calendrier.inflation")) * math.exp(-(t - a) / 18) for a in range(g0, t + 1))
        gel = {t: -float(c["gel_part"]) * perte(t) * (pens[t] - eco[t]) for t in ANNEES}
        gel[2028] = -float(c["gel_part"]) * perte(2028) * pens[2029]
        gel[2027] = 0.0
        taux_prel = sq.recettes_par_impot(p, s)[2029]["retraites"] / pens[2029]
        out += [Mesure("EDD-RET-02 — pensions de l'ancien système au-dessus du minimum vieillesse gelées", "retraites", gel),
                Mesure("EDD-RET-02 — prélèvements sur les pensions gelées en moins", "recettes",
                       {t: (taux_prel if t < 2029 else ti) * v for t, v in gel.items()}, demande="retraites")]
        # remboursement de 35 % des cotisations retraite déjà versées, crédité au départ (≈ 67 ans) aux nés en 1979 et
        # après ; payé d'abord en participations de l'État (la dette ne monte pas), puis l'année même
        pop = sq.population(p, s)
        gn, a_s = int(c["premiere_generation_nouveau"]), int(c["age_socle"])
        rb, stock = {}, float(c["participations_md"])
        part = {}
        for t in ANNEES:
            g = t - a_s
            annees = max(0, 2028 - (g + int(c["entree_carriere"])) + 1) if g >= gn else 0
            v = (pop[t][a_s] * float(c["remboursement_taux"]) * float(c["taux_cotisation_vieillesse"])
                 * float(c["brut_moyen_carriere"]) * float(c["taux_emploi_carriere"]) * annees / 1e9)
            rb[t] = v
            pris = min(stock, v)
            part[t] = pris
            stock -= pris
        out += [Mesure("EDD-RET-05 — remboursement de 35 % des cotisations déjà versées, crédité au départ (nés en 1979 et après)",
                       "retraites", {2027: 0.0, 2028: 0.0, **rb}, demande="capital_menages"),
                Mesure("EDD-RET-05 — remboursement payé en participations de l'État (la dette ne monte pas)", "participations",
                       {2027: 0.0, 2028: 0.0, **part})]
        return out

    # ------------------------------------------------------------------ 3 bis. épargne obligatoire
    def _epargne(self, p, s, idx) -> list[Mesure]:
        c = self.v("calcul.epargne")
        d0 = int(c["debut"])
        ev = sq._v(p, "consommation.eviction_epargne_volontaire", s)
        i = idx["recette:salaires_prive"]
        vers = {t: (c["versements_moins_50_md"] + min(1.0, c["generations_couvertes_par_an"] * (t - d0))
                    * (c["versements_tous_md"] - c["versements_moins_50_md"])) * i[t] if t >= d0 else 0.0 for t in ANNEES}
        pp = float(c["part_publique"])
        return [
            Mesure("EDD-RET-06 — épargne obligatoire : part versée par la puissance publique (4 points sur 10, recettes non fiscales comprises)",
                   "etat_missions", {2027: 0.0, 2028: 0.0, **{t: pp * v for t, v in vers.items()}}, fonds="versement"),
            Mesure("EDD-RET-06 — investissements du fonds (part publique)", "recettes", {}, "physique",
                   physique={"fonds_investi_md": {t: pp * v for t, v in vers.items()}}),
            Mesure("EDD-RET-06 — investissements du fonds (part des salariés)", "recettes", {}, "physique",
                   physique={"fonds_investi_entrants_md": {t: (1 - pp) * v for t, v in vers.items()}}),
            Mesure("EDD-RET-06 — consommation en moins : épargne obligatoire des salariés", "recettes", {}, "physique",
                   physique={"demande_md": {t: -(1 - ev) * (1 - pp) * v for t, v in vers.items()}}),
        ]

    # ------------------------------------------------------------------ 4. prix du carbone après 2029
    def _carbone(self, p, s, idx) -> list[Mesure]:
        from moteur.ecologie import emissions as em
        c = self.v("calcul.carbone")
        pr = {int(a): v for a, v in c["prix"].items()}

        def prix(t):
            if t <= 2029:
                return pr[2029]
            if t <= 2030:
                return pr[2030]
            if t <= 2037:
                return pr[2030] + (pr[2037] - pr[2030]) * (t - 2030) / 7
            return pr[2037] + c["pente_apres_2037"] * (t - 2037)
        kg = p.val("ecologie.reponse_prix")["contenu_carbone_kg_par_euro"]
        p0 = pr[2029]
        r_tr = {t: c["ratio_carburants"] + (prix(t) - p0) * kg / 1000 for t in ANNEES}
        r_bat = {t: c["ratio_chauffage"] + (prix(t) - p0) * 1.7 / 1000 for t in ANNEES}
        r_el = {t: c["ratio_electricite"] for t in ANNEES}
        f_tr = em.reponse_ratio(p, r_tr, s, r_el)
        f_bat = em.reponse_ratio(p, r_bat, s, r_el)
        terr = em.territoriales(p, s)
        d_tr = {t: terr[t]["transports"] * (f_tr[t] - 1) for t in ANNEES}
        d_bat = {t: terr[t]["batiments"] * (f_bat[t] - 1) for t in ANNEES}
        rec = {2027: 0.0, 2028: 0.0}
        for t in ANNEES:
            avia = c["aerien_mt"] * max(0.3, 1 - 0.01 * (t - 2029))
            base_sq = terr[t]["transports"] + terr[t]["batiments"] + c["agriculture_couverte"] * terr[t]["agriculture"] + avia
            base_pg = base_sq + d_tr[t] + d_bat[t]
            rec[t] = (prix(t) * base_pg - p0 * base_sq) / 1000
        return [
            Mesure("EDD-TVA-02 — prix unique du carbone : hausse après 2029 non compensée (recette)", "recettes", rec,
                   instrument="consommation"),
            Mesure("EDD-TVA-02 — prix unique du carbone, électricité presque détaxée (émissions)", "recettes", {}, "physique",
                   physique={"emissions_mt:transports": d_tr, "emissions_mt:batiments": d_bat}, vert="favorable"),
        ]

    # ------------------------------------------------------------------ 4 bis. partie verte du fonds (électrification, industrie verte)
    def _fonds_vert(self, p, s, idx) -> list[Mesure]:
        """Part de l'écart entre les émissions du statu quo et le plafond des budgets carbone comblée par le fonds
        (hypothèse d'Adrien, 15/12/2026), répartie entre secteurs, plus l'importation fossile évitée en demande."""
        from moteur.ecologie import emissions as em
        c, part = self.v("calcul.fonds_vert", s), self.v("calcul.fonds_vert_part", s)
        terr, plafond = em.territoriales(p, s), em.snbc(p)
        d = {i: {} for i in c["secteurs"]}
        evite = {}
        for t in ANNEES:
            ecart = max(0.0, sum(terr[t].values()) - plafond.get(t, 0.0))
            rampe = min(1.0, max(0.0, (t - c["debut"] + 1) / (c["plein"] - c["debut"] + 1)))
            e = part * rampe * ecart
            evite[t] = e
            for i, w in c["secteurs"].items():
                d[i][t] = -e * w
        dem = {t: evite[t] * c["eur_par_t_fossile_evite"] / 1000 for t in ANNEES}
        return [
            Mesure("EDD-FON-01 — partie verte du fonds : électrification et décarbonation (émissions)", "recettes", {}, "physique",
                   physique={f"emissions_mt:{i}": v for i, v in d.items()}, vert="favorable"),
            Mesure("EDD-FON-01 — partie verte du fonds : importations fossiles évitées (demande)", "recettes", {}, "physique",
                   physique={"demande_md": dem}),
        ]

    def mesures_calculees(self, p, s, idx):
        out = (self._impot_unique(p, s, idx) + self._rui(p, s, idx) + self._retraites(p, s, idx)
               + self._epargne(p, s, idx) + self._carbone(p, s, idx) + self._fonds_vert(p, s, idx))
        canaux = {}
        e = sq.effectifs(p, s)
        h = -self.effet_ac(s)
        canaux["Allocation chômage remplacée par le RUI : emplois en plus"] = {
            t: h * min(1.0, (t - 2028) / 3) * (e[t]["emploi"] + e[t]["chomeurs"]) for t in ANNEES}
        perdus = {"crise": 60_000, "prudent": 50_000, "median": 40_000, "optimiste": 30_000}[s]
        canaux["Subventions à l'emploi supprimées : emplois aidés perdus"] = {t: -perdus * min(1.0, (t - 2028) / 2) for t in ANNEES}
        return out, canaux


def programme() -> EcologieDeDroite:
    return EcologieDeDroite()
