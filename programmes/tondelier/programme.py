"""Programme de Marine Tondelier (Les Écologistes), chiffré mesure par mesure sur le noyau (5 novembre 2026).

Premier programme d'un autre candidat. Il se lit comme le statu quo + des mesures :

- **mesures simples** (programmes/tondelier/parametres.yaml, groupe tondelier_mesures) : un montant à l'économie de 2029,
  sa montée, et ce qu'il suit ensuite (PIB, pensions, successions, un bloc du statu quo…). Une dépense de
  rémunération publique (fp) rend une part en prélèvements (57 %, OpenFisca) ;
- **mesures calculées** : hausse des rémunérations publiques (parts de masse par catégorie), retour à 62 ans (pensions
  de toutes les générations avec le profil de départ à 62 ans, même calcul que le statu quo), SMIC à 2 000 € (moteur/bibliotheque.smic, règle commune ; agents publics comptés tant que la grille FP-02 ne les couvre pas ; table
  OpenFisca de 2026 lue au salaire relevé : allègements nominalisés ; prélèvements, prime d'activité, IS, emplois
  perdus), génération sans tabac (population de l'Insee) ;
- **effets macroéconomiques** : multiplicateur commun appliqué à l'impulsion budgétaire nette des mesures (même
  mécanique que l'ajustement budgétaire du modèle), emplois perdus du SMIC ;
- **2027 et 2028** : les mesures de ces années s'ajoutent à la dette de fin 2028 (contexte dette_depart).

Règle des autres candidats : on ne reprend que les mesures ; aucune recette ni économie annoncée par le parti n'est
saisie (15 Md€ sur les successions : comparaison seulement). Fiche des mesures et citations : mesures.yaml.

    python -m moteur.noyau tondelier
"""
from __future__ import annotations

from moteur import offre
from moteur import statu_quo as sq
from moteur.noyau import ANNEES, Mesure
from moteur.parametres import Parametres
from moteur.programme_simple import multiplicateur

ANNEES_AVANT = (2027, 2028)
VERSANTS = {"etat_civils": "etat_missions", "etat_militaires": "etat_missions", "territoriale": "collectivites",
            "hospitaliere": "sante"}
RECETTE_MOTEUR = {"successions": "successions", "tva": "tva", "capital": "capital_dividendes_ifi",
                  "is": "impot_sur_les_societes"}


def _parametres_programme() -> Parametres:
    return Parametres(programme="tondelier")


class Tondelier:
    nom = "tondelier"
    libelle = "Tondelier (Les Écologistes)"

    def __init__(self) -> None:
        self.pt = _parametres_programme()
        self._cache: dict = {}

    # ------------------------------------------------------------------ outils
    def effet_ac(self, s: str) -> float:
        """Barème commun de l'assurance chômage (moteur/bibliotheque.effet_assurance_chomage), comme ProgrammeSimple."""
        from moteur import bibliotheque as bib
        return bib.effet_assurance_chomage(self.pt, s, self.v("chomage.reforme"))

    def v(self, cle: str, s: str = "prudent"):
        # valeur du programme, ou à défaut la valeur commune à tous (programme_commun, phase J2 du 16/11/2026)
        k = f"tondelier_{cle}"
        if k not in self.pt and "programme_commun." + cle.replace(".", "_") in self.pt:
            k = "programme_commun." + cle.replace(".", "_")
        return self.pt.val(k, s)

    def _indices(self, p: Parametres, s: str) -> dict:
        y = sq.pib(p, s)
        rec = sq.recettes_par_impot(p, s)
        bl = sq.blocs(p, s)
        ret = sq.retraites(p, s)
        idx = {"pib": {t: y[t] / y[2029] for t in ANNEES}, "fixe": {t: 1.0 for t in ANNEES},
               "pensions": {t: ret[t]["depenses"] / ret[2029]["depenses"] for t in ANNEES}}
        for m, imp in RECETTE_MOTEUR.items():
            idx[m] = {t: rec[t][imp] / rec[2029][imp] for t in ANNEES}
        for b in sq.BLOCS:
            idx[f"bloc:{b}"] = {t: bl[t][b] / bl[2029][b] for t in ANNEES}
        return idx

    @staticmethod
    def _profil(x: dict, t: int) -> float:
        """Montant de l'année t (avant indice) : montée linéaire de debut à plein (de « depart » si donné), fin."""
        debut, plein, fin = x["debut"], x["plein"], x.get("fin")
        if t < debut or (fin is not None and t > fin):
            return 0.0
        m = x["_montant"]
        if "depart" in x:
            if t >= plein:
                v = m
            else:
                v = x["depart"] + (m - x["depart"]) * (t - debut) / max(1, plein - debut)
        else:
            v = m * min(1.0, (t - debut + 1) / (plein - debut + 1))
        if "apres_2032" in x and t > 2032:
            v = x["apres_2032"]
        if "hausse_2060" in x and t > plein:
            v = m + (x["hausse_2060"] - m) * min(1.0, (t - plein) / (2060 - plein))
        if x.get("moteur") == "decroit_4" and t > plein:
            v = m * 0.96 ** (t - plein)
        return v

    def _serie(self, x: dict, idx: dict) -> dict[int, float]:
        mot = x["moteur"]
        i = idx["fixe"] if mot == "decroit_4" else idx[mot]
        out = {t: self._profil(x, t) for t in ANNEES_AVANT}
        out.update({t: self._profil(x, t) * i[t] for t in ANNEES})
        return out

    def part_prelevements_fp(self, p: Parametres) -> float:
        a = sq.prelevements_activite(p)["public"]
        return (a["prelevements"] + a["impot_revenu"]) / a["cout"]

    # ------------------------------------------------------------------ mesures calculées
    def remunerations_publiques(self, p: Parametres) -> dict:
        """FP-02 : hausse de coût (Md€ de 2026, 2029) et sa répartition entre versants."""
        pm = self.v("fp.parts_masse")
        hausse = (pm["categorie_C"] * 0.10 + pm["categorie_B"] * 0.10 + pm["categorie_A_enseignants"] * 0.15
                  + pm["categorie_A_autres"] * 0.5 * 0.10)
        cout = sq.prelevements_activite(p)["public"]["cout"]
        return {"taux": hausse, "montant": cout * hausse,
                "versants": p.val("statu_quo.versants_fonction_publique")}

    def pensions_62(self, p: Parametres, s: str) -> dict[int, float]:
        """Pensions en plus avec le retour à 62 ans (Md€ de 2026) : moteur/bibliotheque.baisse_age_legal_detail (même
        calcul que Glucksmann et Mélenchon depuis la relecture neutre du 11/11/2026 : âge légal réel des générations au
        statu quo, suspension de la LFSS 2026 comprise, calage sur la masse de droit direct)."""
        from moteur import bibliotheque as bib
        det = bib.baisse_age_legal_detail(p, s, {self.v("retraites.annee_retour"): self.v("retraites.profil_62_ans")})
        # personnes pas encore retraitées en moins, pour l'emploi des seniors (offre.seniors)
        self._non_retraites = getattr(self, "_non_retraites", {})
        self._non_retraites[(p.jeton, s)] = {t: -v for t, v in det["retraites_en_plus"].items()}
        return det["pensions"]

    def smic(self, p: Parametres) -> dict:
        """SMIC à 2 000 € brut (Md€ de 2026 à l'économie de 2029, effet plein) : moteur/bibliotheque.smic, la règle
        commune (Mélenchon, Arthaud). Table OpenFisca de 2026 lue au salaire relevé : les allègements restent au
        barème de 2026 (nominalisés, p. 67). Clés du privé au premier niveau (emplois perdus × élasticité dans le
        programme), agents publics sous « public » (M6, 28/11/2026 : avant, code propre sans les agents publics)."""
        from moteur import bibliotheque as bib
        infl27 = p.val("inflation.base")["2027"]
        r = bib.smic(p, self.v("smic.smic_programme") / (1 + infl27), self.v("smic.diffusion_jusqu_a"),
                     self.v("smic.part_marge_absorbee"), self.v("smic.valeur_emploi_chomeur"),
                     smic_brut_mensuel_2026=self.v("smic.smic_brut_mensuel_2026"))
        out = {k: v for k, v in r["prive"].items() if k != "chocs"}
        out.update(public=r["public"], hausse_brut_smic=r["hausse_brut_smic"], hausse_cout_smic=r["hausse_cout_smic"])
        return out

    def part_smic_public_hors_grille(self, t: int, hausse_smic: float) -> float:
        """Part de la hausse du SMIC des agents publics que FP-02 (+10 % pour les catégories B et C, montée de 2028 à
        2032) ne couvre pas encore l'année t : max(0, 1 − 10 % × montée(t) / hausse du SMIC), SMIC à moitié en 2027.
        Les agents touchés par le SMIC sont en catégorie C ou B : la grille, plus haute à plein effet, les rattrape
        (pas de double compte)."""
        x = {"debut": 2028, "plein": 2032, "_montant": 1.0, "moteur": "bloc:autres"}
        couvert = 0.10 * (self._profil(x, t) if t >= 2028 else 0.0) / hausse_smic
        return max(0.0, 1.0 - couvert) * (0.5 if t == 2027 else 1.0)

    def tabac(self, p: Parametres, s: str) -> dict[int, float]:
        """Part des adultes nés en 2014 ou après (génération sans tabac)."""
        g0 = self.v("tabac.premiere_generation")
        pop = sq.population(p, s)
        out = {}
        for t in ANNEES:
            v = pop[t]
            adultes = sum(v[18:])
            jeunes = sum(v[a] for a in range(18, len(v)) if t - a >= g0)
            out[t] = jeunes / adultes
        return out

    # ------------------------------------------------------------------ assemblage
    def emploi_mesures(self, p: Parametres, s: str, liste: list, e: dict, valeur_emploi: dict[int, float], ip: dict) -> dict:
        """Effets sur l'emploi et le chômage des mesures qui en ont (groupe tondelier_emploi), par année :
        emplois par canal (contre le statu quo), chômeurs en plus (+) ou en moins (−), actifs en plus, et mesures
        budgétaires de ces effets (effet_macro), au prix d'un emploi de la règle commune (valeur_emploi, € de 2026
        par emploi et par année : ProgrammeSimple, emploi_valeur ; 26/11/2026, avant : prix d'un emploi au SMIC perdu)."""
        w = sq.salaires(p, s)
        cout = self.v("emploi.cout_poste_public")
        parts = self.v("emploi.postes")
        ev = sq._v(p, "emploi_public.eviction_privee", s)
        postes = {t: 0.0 for t in ANNEES}
        cout_postes = {t: 0.0 for t in (2027, 2028, *ANNEES)}  # dépense des postes (Md€), PIB non marchand (A3)
        for m in liste:
            if m.note in parts:
                for t in cout_postes:
                    cout_postes[t] += parts[m.note] * m.valeurs.get(t, 0.0)
                for t in ANNEES:
                    postes[t] += parts[m.note] * m.valeurs.get(t, 0.0) * 1e9 / (cout * w[t] / w[2029])
        g = self.v("emploi.garantie_emploi")
        rec = g["recours"][s]
        tz = {t: g["eligibles"] * rec * (1 - ev) * min(1.0, max(0.0, (t - g["debut"] + 1) / (g["plein"] - g["debut"] + 1)))
              for t in ANNEES}
        pts = self.effet_ac(s)
        actifs_sq = {t: e[t]["emploi"] + e[t]["chomeurs"] for t in ANNEES}
        ac = {t: pts * actifs_sq[t] * min(1.0, max(0.0, (t - 2027) / 3)) for t in ANNEES}
        canaux = {t: {"Postes publics créés": postes[t], "Éviction d'emplois privés par les postes publics": -ev * postes[t],
                      "Garantie d'emploi à 55 ans (Territoires zéro chômeur)": tz[t],
                      "Assurance chômage : réformes abrogées": -ac[t]} for t in ANNEES}
        net_pub = {t: (1 - ev) * postes[t] for t in ANNEES}
        chomeurs = {t: -net_pub[t] - g["part_venant_du_chomage"] * tz[t] + ac[t] for t in ANNEES}
        actifs = {t: (1 - g["part_venant_du_chomage"]) * tz[t] for t in ANNEES}
        mesures = [
            Mesure("Emploi : chômeurs en plus quand les réformes de l'assurance chômage sont abrogées", "recettes",
                   {t: -ac[t] * valeur_emploi[t] / 1e9 * ip[t] for t in ANNEES}, nature="effet_macro"),
            Mesure("Emploi : emplois privés évincés par les postes publics", "recettes",
                   {t: -ev * postes[t] * valeur_emploi[t] / 1e9 * ip[t] for t in ANNEES}, nature="effet_macro"),
        ]
        return {"canaux": canaux, "chomeurs": chomeurs, "actifs": actifs, "mesures": mesures, "cout_postes": cout_postes,
                "evinces": {t: ev * postes[t] for t in ANNEES}}

    def ecologie(self, p: Parametres, s: str) -> list[Mesure]:
        """Effets physiques des mesures écologiques (groupe tondelier_ecologie) : une mesure sans montant chacune,
        dont le coût est déjà dans les mesures budgétaires."""
        from moteur.ecologie import emissions as em
        out = []
        for nom, par in self.pt.items():
            if not nom.startswith("tondelier_ecologie."):
                continue
            x = par.valeur
            serie = em.profil(p, s, x)
            out.append(Mesure(f"{x['id']} — {x['libelle']} (émissions)", "recettes", {}, "physique",
                              physique={f"emissions_mt:{x['secteur']}": serie},
                              vert="defavorable" if max(serie.values()) > 0 else "favorable"))
        return out

    def _calcul(self, p: Parametres) -> dict:
        cle = p.jeton
        if cle in self._cache:
            return self._cache[cle]
        part_fp = self.part_prelevements_fp(p)
        fp2 = self.remunerations_publiques(p)
        smic = self.smic(p)
        mes_s, ctx_s, details = {}, {}, {}
        for s in sq.SCENARIOS:
            idx = self._indices(p, s)
            liste: list[Mesure] = []
            # mesures simples
            for nom, par in self.pt.items():
                if not nom.startswith("tondelier_mesures."):
                    continue
                x = dict(par.valeur)
                if x.get("montant") == "auto":
                    continue
                if "pfu" in x:  # roadmap 4.4 : règle commune (moteur/capital_dirigeants.py)
                    from moteur.capital_dirigeants import recette_pfu
                    x["_montant"] = recette_pfu(p, s, **x["pfu"])["total"]
                else:
                    x["_montant"] = x["montant"][s]
                serie = self._serie(x, idx)
                # phase F4 : profil dans le temps donné par la population vieillie du programme (moteur/micro.py)
                from moteur import micro as _micro
                serie = {t: v * _micro.indice(p, self.nom, x["id"], t) for t, v in serie.items()}
                liste.append(Mesure(f"{x['id']} — {x['libelle']}", x["poste"], serie, note=nom.split(".")[1],
                                    instrument=x.get("instrument", ""), incidence=x.get("incidence", ""),
                                    enfants=x.get("enfants")))
                from moteur import bibliotheque as _bib
                liste.extend(_bib.prelevements_pensions(p, s, x, serie, nom.split(".")[1]))
                if x.get("prix"):
                    # roadmap 3.1 (03/12/2026) : volumes achetés, TVA en retour et marges, règle commune du moteur
                    from moteur import consommation as _conso
                    liste.extend(_conso.suites(p, s, x, serie, nom.split(".")[1]))
                if x.get("deductible_is"):
                    rc = p.val("entreprises.retour_is_charges")
                    part = 1.0 if x["deductible_is"] is True else float(x["deductible_is"])
                    r_is = rc["taux_is_effectif"] * rc["part_marge"] * part
                    liste.append(Mesure(f"{x['id']} — impôt sur les sociétés : charges déductibles des entreprises", "recettes",
                                        {t: -r_is * v for t, v in serie.items()}, note=nom.split(".")[1]))
                if x.get("fp"):
                    liste.append(Mesure(f"{x['id']} — prélèvements sur ces rémunérations", "recettes",
                                        {t: x.get("fp_taux", part_fp) * v for t, v in serie.items()}, nature="mesure",
                                        note=nom.split(".")[1]))
            # FP-02 : rémunérations publiques, par versant, et pensions des fonctionnaires
            ia = idx["bloc:autres"]
            x = {"debut": 2028, "plein": 2032, "_montant": fp2["montant"], "moteur": "bloc:autres"}
            for versant, poste in VERSANTS.items():
                part = fp2["versants"][versant]
                if poste == "etat_missions" and versant == "etat_militaires":
                    continue
                if versant == "etat_civils":
                    part += fp2["versants"]["etat_militaires"]
                serie = {t: self._profil(x, t) * part * (ia[t] if t >= 2029 else 1.0) for t in (*ANNEES_AVANT, *ANNEES)}
                liste.append(Mesure(f"FP-02 — rémunérations publiques +{fp2['taux']*100:.1f} % ({poste})", poste, serie))
                liste.append(Mesure(f"FP-02 — prélèvements sur ces rémunérations ({poste})", "recettes",
                                    {t: part_fp * v for t, v in serie.items()}))
            pens = self.v("fp.pensions_fonction_publique")
            liste.append(Mesure("FP-02 — pensions des fonctionnaires (départs après la hausse)", "retraites",
                                {t: pens * fp2["taux"] * min(1.0, max(0.0, (t - 2028) / 35)) * (idx["pensions"][t] if t >= 2029 else 1.0)
                                 for t in (*ANNEES_AVANT, *ANNEES)}))
            # RET-01 : retour à 62 ans
            p62 = self.pensions_62(p, s)
            serie = {2027: 0.0, 2028: 0.5 * p62[2029], **p62}
            liste.append(Mesure("RET-01 — retour à 62 ans", "retraites", serie))
            taux_prel_ret = sq.recettes_par_impot(p, s)[2029]["retraites"] / sq.retraites(p, s)[2029]["depenses"]
            liste.append(Mesure("RET-01 — prélèvements sur les pensions en plus", "recettes",
                                {t: taux_prel_ret * v for t, v in serie.items()}))
            # COT-04 : la CSG +1 point sur les salaires fait monter la prime d'activité et les aides (OpenFisca)
            st = offre.statique_openfisca(p, "csg_activite_plus1")
            x = dict(self.pt.val("tondelier_mesures.csg_un_point"))
            x["_montant"] = st["prestations_en_plus"]
            liste.append(Mesure("COT-04 — prime d'activité, RSA et aides au logement en plus (salaire net plus bas)",
                                "pauvrete", self._serie(x, idx)))
            # REC-45 bis : génération sans tabac
            tb = self.tabac(p, s)
            acc = self.v("tabac.accises_tabac")
            liste.append(Mesure("REC-45 — génération sans tabac (nés en 2014 et après)", "recettes",
                                {**{t: 0.0 for t in ANNEES_AVANT}, **{t: -acc * tb[t] * idx["pib"][t] for t in ANNEES}}))
            # PRE-01 : SMIC à 2 000 €
            montee = {2027: 0.5, 2028: 1.0}
            ip = idx["pib"]
            w_ = sq.salaires(p, s)
            ws = {t: w_[t] / w_[2029] for t in ANNEES}  # valeur d'un emploi : salaire par emploi (phase A2)

            def ser(v, montee_=montee):
                return {**{t: v * montee_[t] for t in ANNEES_AVANT}, **{t: v * ip[t] for t in ANNEES}}
            liste.append(Mesure("PRE-01 — SMIC à 2 000 € : prélèvements sur les hausses de salaire", "recettes", ser(smic["prelevements"])))
            liste.append(Mesure("PRE-01 — SMIC à 2 000 € : TVA sur les revenus en plus", "recettes", ser(smic["tva"])))
            liste.append(Mesure("PRE-01 — SMIC à 2 000 € : prime d'activité et aides en moins", "pauvrete", ser(smic["aides"])))
            liste.append(Mesure("PRE-01 — SMIC à 2 000 € : IS sur les marges réduites", "recettes", ser(smic["is"])))
            # agents publics (règle commune, bibliotheque.smic) : seulement la part que FP-02 ne couvre pas encore
            pu = smic["public"]
            fpub = {t: self.part_smic_public_hors_grille(t, smic["hausse_brut_smic"]) * (ip[t] if t >= 2029 else 1.0) for t in (*ANNEES_AVANT, *ANNEES)}
            for versant, poste in VERSANTS.items():
                if versant == "etat_militaires":
                    continue
                part = fp2["versants"][versant] + (fp2["versants"]["etat_militaires"] if versant == "etat_civils" else 0.0)
                liste.append(Mesure(f"PRE-01 — SMIC à 2 000 € : rémunérations publiques avant la grille FP-02 ({poste})",
                                    poste, {t: pu["hausse_cout"] * part * v for t, v in fpub.items()}))
            liste.append(Mesure("PRE-01 — SMIC à 2 000 € : prélèvements et TVA sur les rémunérations publiques", "recettes",
                                {t: (pu["prelevements"] + pu["tva"]) * v for t, v in fpub.items()}))
            liste.append(Mesure("PRE-01 — SMIC à 2 000 € : aides en moins (agents publics)", "pauvrete",
                                {t: pu["aides"] * v for t, v in fpub.items()}))
            el = self.v("smic.elasticite_emploi", s)
            emplois = -el * smic["emplois_ponderes"]  # emplois perdus (> 0)
            montee_emploi = {2027: 1 / 3, 2028: 2 / 3}
            perte = emplois * smic["perte_par_emploi"] / 1e9
            pe = {**{t: -perte * montee_emploi[t] for t in ANNEES_AVANT},
                  **{t: -perte * min(1.0, (t - 2026) / 3) * ws[t] for t in ANNEES}}
            liste.append(Mesure(f"PRE-01 — SMIC à 2 000 € : emplois perdus ({emplois/1e3:.0f} 000)", "recettes", pe, nature="effet_macro"))
            # effet macroéconomique : impulsion budgétaire nette
            annees = (*ANNEES_AVANT, *ANNEES)
            # chaque mesure pondérée selon ce qu'elle est (demande par instrument, moteur/offre.poids_demande)
            if getattr(self, "variante_annonces", False):
                # variante « annonce tenue » (moteur/annonces.py) : jamais dans le chiffrage publié
                from moteur import annonces as ann
                liste.extend(ann.mesures_tenues("tondelier", p, s, liste, None))
            # règles communes de l'emploi (26/11/2026, alignement sur ProgrammeSimple) : valeur d'un emploi au barème
            # du programme (prélèvements, TVA, impôts sur l'excédent), calculée sur les mesures de ce moment-là, et
            # valeur ajoutée d'un emploi selon son salaire
            from moteur import emploi_valeur
            from moteur.programme_simple import ProgrammeSimple
            dep_chom = p.val("emploi.depenses_chomage_programme")
            niveau = p.val("emploi.cout_emploi_cree_smic")
            alloc = 0.0 if dep_chom else p.val("emploi.allocation_chomeur_evitee")
            valeur = ProgrammeSimple.valeur_emploi_cellule(p, niveau)
            if dep_chom:
                valeur -= p.val("emploi.allocation_chomeur_evitee")
            va = emploi_valeur.valeur_ajoutee(p, s, niveau)
            f_emp = emploi_valeur.facteur(p, s, liste, niveau)
            exc = emploi_valeur.excedent(p, s, liste, niveau, va)
            v_emp = {t: (valeur - alloc) * f_emp[t] + alloc + exc[t] for t in ANNEES}
            cout_net = offre.impulsion(p, liste, annees)
            y = sq.pib(p, s)
            rec_sq = sq.recettes(p, s)
            from moteur import bouclage
            rep = bouclage.reponse(p, s, cout_net, annees, liste, liste + self.ecologie(p, s)) if bouclage.actif(p) and self.v("macro.multiplicateur_actif") else None
            dpib = rep["dpib"] if rep else multiplicateur(p, s, cout_net, annees)
            part_rec = {t: rec_sq[t] / y[t] for t in ANNEES}
            part_rec.update({t: part_rec[2029] for t in ANNEES_AVANT})
            from moteur import consommation as _conso
            dpib_menages = {}
            if _conso.calage_tva_micro() or _conso.BASES_MENAGES_ACTIVES:  # TVA calée sur la micro (04/12/2026)
                dpib_menages = _conso.base_menages(p, s, list(liste), bool(self.v("macro.multiplicateur_actif")))
                _conso.BASES_MENAGES[(self.nom, p.jeton, s)] = {t: v * part_rec[t] for t, v in dpib_menages.items() if t in part_rec}
            if self.v("macro.multiplicateur_actif"):
                liste.append(Mesure("Effet macro : multiplicateur sur l'impulsion budgétaire des mesures", "recettes",
                                    {t: dpib[t] * part_rec[t] for t in annees}, nature="effet_macro"))
            # PIB : multiplicateur et emplois perdus, à la valeur ajoutée d'un emploi de la règle commune
            # (emploi_valeur.valeur_ajoutee ; avant le 26/11/2026 : coût de l'emploi perdu × 1,25)
            va_emploi = va
            pib_emplois = {t: -emplois * min(1.0, (t - 2026) / 3) * va_emploi / 1e9 * ws[t] for t in ANNEES}
            pib = {t: y[t] + (dpib[t] if self.v("macro.multiplicateur_actif") else 0.0) + pib_emplois[t] for t in ANNEES}
            e = sq.effectifs(p, s)
            # conjoncture : l'impulsion budgétaire change l'emploi comme l'ajustement du modèle (macro.emplois_par_point_pib
            # emplois pour 1 % de PIB)
            k_emp = sq._v(p, "macro.emplois_par_point_pib", s)
            # phase E6 : emploi de conjoncture bouclé (profils de Mésange) ; sinon Okun
            conj = ({t: rep["emplois"][t] for t in ANNEES} if rep else
                    {t: (dpib[t] if self.v("macro.multiplicateur_actif") else 0.0) / y[t] * k_emp * e[t]["emploi"] for t in ANNEES})
            chom = {t: (e[t]["chomeurs"] + emplois * min(1.0, (t - 2026) / 3) - conj[t]) / (e[t]["emploi"] + e[t]["chomeurs"]) * 100 for t in ANNEES}
            # emploi : postes publics, garantie d'emploi, assurance chômage (tondelier_emploi)
            # phase L (4.1) : l'allocation évitée des chômeurs de l'assurance chômage et de l'éviction passe dans les
            # blocs chômage et pauvreté (noyau) ; les emplois perdus du SMIC gardent la leur (budget compté par la mesure)
            em = self.emploi_mesures(p, s, liste, e, v_emp, ws)
            liste.extend(em["mesures"])
            # phase A3 (12/11/2026), même règle que ProgrammeSimple : les postes publics entrent au PIB à leur coût une
            # fois le multiplicateur éteint ; les emplois privés évincés en sortent à leur valeur ajoutée
            from moteur.programme_simple import production_non_marchande
            npm = (production_non_marchande(p, s, em["cout_postes"], annees) if self.v("macro.multiplicateur_actif")
                   else em["cout_postes"])
            # emplois des canaux (garantie d'emploi, assurance chômage, éviction) : valeur ajoutée au PIB, comme
            # ProgrammeSimple (26/11/2026 ; avant : seule l'éviction comptait)
            for t in ANNEES:
                hors = sum(v for k, v in em["canaux"][t].items() if not k.startswith("Postes publics"))
                pib[t] += npm[t] + hors * va_emploi / 1e9 * ws[t]
            chom = {t: chom[t] + em["chomeurs"][t] / (e[t]["emploi"] + e[t]["chomeurs"] + em["actifs"][t]) * 100
                    for t in ANNEES}
            # canal d'offre commun (moteur/offre.py) : effet durable des impôts et des transferts
            canaux_offre, actifs_offre = {}, {t: 0.0 for t in ANNEES}
            m_offre = None
            if offre.actif(p):
                of = offre.effets(p, s, liste)
                m_offre = of["mesure"]
                liste.append(of["mesure"])
                for t in ANNEES:
                    pib[t] += of["dpib"][t]
                canaux_offre, actifs_offre = of["emplois"], of["actifs"]
                for t in ANNEES:
                    d = sum(v[t] for v in canaux_offre.values())
                    act = e[t]["emploi"] + e[t]["chomeurs"] + em["actifs"][t]
                    chom_t = chom[t] / 100 * act - (d - actifs_offre[t])
                    chom[t] = chom_t / (act + actifs_offre[t]) * 100
                details_offre = of["detail"]
            else:
                details_offre = {}
            # emploi des seniors : retour à 62 ans, moins de personnes en emploi et au chômage (offre.seniors, scénario
            # miroir : un âge abaissé fait perdre des emplois)
            sen = offre.seniors(p, s, self._non_retraites[(p.jeton, s)], baisse_age=True,
                                facteur_prelevements=emploi_valeur.facteur(p, s, liste, "moyen"),
                                excedent=emploi_valeur.excedent(p, s, liste, "moyen", p.val("seniors.valeur_ajoutee_emploi")))
            liste.extend(sen["mesures"])
            for t in ANNEES:
                pib[t] += sen["pib"][t]
                act = e[t]["emploi"] + e[t]["chomeurs"] + em["actifs"][t] + actifs_offre[t]
                chom[t] = (chom[t] / 100 * act + sen["chomeurs"][t]) / (act + sen["actifs"][t]) * 100
            # roadmap 5.4 et 5.6, mêmes règles que ProgrammeSimple : générosité des allocations du programme, et
            # prélèvements des ménages sur les revenus de l'incidence des entreprises
            from moteur.programme_simple import generosite, retour_incidence
            gen = generosite(p, s, liste)
            if gen is not None:
                for m in liste:
                    if m.nom.startswith("Seniors : allocations chômage"):
                        m.valeurs = {t: v * gen.get(t, (1.0, 1.0))[0] for t, v in m.valeurs.items()}
            if p.val("entreprises.incidence_retour_budget"):
                liste.extend(retour_incidence(p, s, liste, details_offre, y, part_rec))
            # 03/12/2026 : TVA de la consommation, calée sur la micro (même règle que ProgrammeSimple)
            from moteur import consommation as _conso
            if _conso.calage_tva_micro():
                _tva, _rec = sq.tva(p, s), sq.recettes(p, s)
                liste.extend(_conso.tva_calee_micro(p, s, self.nom, dpib_menages, part_rec,
                                                    lambda t: _tva[max(t, 2029)]["total"] / _rec[max(t, 2029)]))
            # dette de fin 2028 : mesures de 2027 et 2028 (recettes et dépenses), effet macro compris
            avant = sum(-(m.valeurs.get(t, 0.0)) if m.poste == "recettes" else m.valeurs.get(t, 0.0)
                        for m in liste for t in ANNEES_AVANT if m.poste != "participations")
            perdus = {t: emplois * min(1.0, (t - 2026) / 3) for t in ANNEES}
            ctx_s[s] = {"pib": pib, "chomage": chom, "dette_depart": sq.dette_fin_2028(p) + avant,
                        "emploi": {t: e[t]["emploi"] - perdus[t] + conj[t] + sum(em["canaux"][t].values())
                                   + sum(v[t] for v in canaux_offre.values()) + sen["emplois"][t] for t in ANNEES},
                        "emplois_canaux": {t: {"SMIC à 2 000 € : emplois perdus": -perdus[t],
                                               "Conjoncture (impulsion budgétaire)": conj[t], **em["canaux"][t],
                                               **{c: v[t] for c, v in canaux_offre.items()},
                                               "Seniors : emploi (âge de la retraite)": sen["emplois"][t]} for t in ANNEES}}
            # plancher du chômage (règle commune du 13/11/2026, appliquée à Tondelier le 26/11/2026)
            from moteur.emploi_canaux import plancher_chomage
            k_pl = plancher_chomage(p, ctx_s[s], {t: va * ws[t] / 1e9 for t in ANNEES})
            if m_offre is not None:
                for t, k in k_pl.items():
                    if k < 1 and t in m_offre.valeurs:
                        m_offre.valeurs[t] *= k
            if dep_chom:
                # même règle que ProgrammeSimple.chomeurs_depenses : ni les canaux dont la mesure compte le budget
                # (SMIC, garantie d'emploi), ni les seniors, ni la démographie
                from moteur.programme_simple import ProgrammeSimple
                budget = {"SMIC à 2 000 € : emplois perdus", "Garantie d'emploi à 55 ans (Territoires zéro chômeur)"}
                ctx_s[s]["chomeurs_depenses"] = ProgrammeSimple.chomeurs_depenses(
                    ctx_s[s]["emplois_canaux"], actifs_offre, budget)
                if gen is not None:
                    ctx_s[s]["generosite_chomage"] = gen
            liste.extend(self.ecologie(p, s))
            # canaux déclarés par le programme (ouverts à tous : moteur/canaux_declares.py)
            from moteur import canaux_declares
            decl = canaux_declares.effets(self, p, s, mesures_programme=liste)
            if gen is not None:
                for m in decl["mesures"]:
                    if m.nom.startswith("Démographie : ") and m.poste in ("chomage", "pauvrete"):
                        k = 0 if m.poste == "chomage" else 1
                        m.valeurs = {t: v * gen.get(t, (1.0, 1.0))[k] for t, v in m.valeurs.items()}
            liste.extend(decl["mesures"])
            for t in ANNEES:
                ctx_s[s]["pib"][t] += decl["pib"][t]
                # naissances (canal commun) : adultes en plus après 2048, en emploi et au chômage aux taux moyens
                ctx_s[s]["emploi"][t] += decl["emplois"][t]
                if decl["emplois"][t]:
                    ctx_s[s]["emplois_canaux"][t][decl["canal_demographie"]] = decl["emplois"][t]
            if decl["taux_supplementaire"]:
                ctx_s[s]["taux_supplementaire"] = decl["taux_supplementaire"]
            ctx_s[s].update(bouclage.contexte(p, s, rep))  # phase E : inflation et taux bouclés
            mes_s[s] = liste
            details[s] = {"emplois_perdus_smic": emplois, "avant_2029": avant, "dpib": dpib, "offre": details_offre}
        res = {"mesures": mes_s, "contexte": ctx_s, "details": details, "smic": smic, "fp2": fp2, "part_fp": part_fp}
        self._cache[cle] = res
        return res

    def entrees(self, p: Parametres, scenarios=None) -> dict:
        """Entrées du noyau, avec la règle de trajectoire si le programme en déclare une (canaux déclarés)."""
        from moteur import canaux_declares
        from moteur.noyau import Entree
        c = self._calcul(p)
        return {s: Entree(c["mesures"][s], c["contexte"][s], [], canaux_declares.regle(self, p, s))
                for s in sq.SCENARIOS if scenarios is None or s in scenarios}

    def mesures(self, p: Parametres) -> dict[str, list[Mesure]]:
        return self._calcul(p)["mesures"]

    def contexte(self, p: Parametres) -> dict[str, dict]:
        return self._calcul(p)["contexte"]


def programme() -> Tondelier:
    return Tondelier()
