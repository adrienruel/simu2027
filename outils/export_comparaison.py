"""Exporte la comparaison de tous les programmes chiffrés sur le noyau (sorties/comparaison_*.csv), pour le tableau
de bord de comparaison. Un nouveau programme (dossier programmes/<nom>/ avec programme.py) y entre sans rien changer
ici.

    python -m outils.export_comparaison

- comparaison_trajectoire.csv : déficit, dette, solde primaire, intérêts, recettes, dépenses primaires… par
  programme, scénario et année ;
- comparaison_ecarts.csv : écart avec le statu quo par grand poste (+ = améliore le solde), Md€ de 2026 et % du PIB ;
- comparaison_mesures.csv : chaque mesure, à quelques années (même signe), avec l'alerte de chiffrage annoncé surestimé
  (moteur/alertes.py) ;
- comparaison_annonces.csv : montants annoncés par les candidats (programmes/annonces.yaml, jamais repris) et ce que
  le modèle retient en 2032, par scénario.
"""
from __future__ import annotations

import csv

import yaml

from moteur import annonces as annonces_mod
from moteur import alertes, decomposition, migrations, noyau
from moteur import statu_quo as sq
from moteur.parametres import RACINE, Parametres

SCENARIOS = {"crise": "Crise", "prudent": "Prudent", "median": "Médian", "optimiste": "Optimiste"}
ANNEES_MESURES = (2029, 2032, 2037, 2045, 2050, 2060, 2073)
# grand poste de chaque mesure (poste du noyau → groupe affiché)
GROUPES = {
    "recettes": "Recettes", "retraites": "Retraites", "sante": "Santé",
    "chomage": "Prestations sociales", "famille": "Prestations sociales",
    "logement": "Prestations sociales", "pauvrete": "Prestations sociales",
    "aah_invalidite": "Prestations sociales",
    "etat_missions": "État et défense", "defense_ue": "État et défense",
    "collectivites": "Collectivités", "investissement": "Investissement", "autres": "Autres dépenses",
}
NATURES_CACHEES = ("detail", "controle", "physique")  # sommes nulles ou sans montant : rien à montrer


def groupe(m: noyau.Mesure) -> str:
    nom = m.nom.lower()
    if m.nature == "perimetre":  # ressources au périmètre : des recettes ; dépenses : leur poste
        if m.poste == "recettes":
            return "Recettes"
        return "Collectivités" if "collectivités" in nom else "Autres dépenses"
    if "investissement local" in nom:  # laissé dans les dépenses des collectivités
        return "Collectivités"
    if m.nature == "effet_macro":
        return "Effets économiques"
    if m.nature == "methode":
        return "Écarts de méthode"
    if m.poste == "participations":
        return "Participations (fonds)"
    if m.poste.startswith("nouveau:"):
        base = m.poste.split(":", 1)[1]
        return {"rui_aah": "Prestations sociales"}.get(base, GROUPES.get(base, "Autres dépenses"))
    return GROUPES.get(m.poste, "Autres dépenses")


def taux_emploi_18_66(p: Parametres, s: str, t: int, emploi: float, pop=None, chomage: float | None = None) -> float:
    """Personnes en emploi de 18 à 66 ans / population de 18 à 66 ans (%). Tranche qui contient le report de l'âge de
    départ à 67 ans ; l'emploi après 67 ans est celui du statu quo (taux par âge de l'année, demographie.taux_emploi_par_age), retiré de l'emploi.
    pop : population du programme cette année (migrations.population_programme), sinon celle du statu quo.
    chomage (%) : rend alors le taux d'activité (emploi et chômeurs de 18 à 66 ans / population)."""
    pop = pop if pop is not None else sq.population(p, s)[t]
    from moteur.demographie import taux_emploi_par_age
    taux = taux_emploi_par_age(p, t)
    apres = sum(pop[a] * taux.get(a, 0.0) for a in range(67, len(pop)))
    e = emploi - apres
    if chomage is not None:
        e = e / (1 - chomage / 100)
    return e / sum(pop[18:67]) * 100


def lignes_ecologie(p: Parametres, lib: str, prog) -> list[dict]:
    """Émissions et empreinte d'un programme (statu quo si prog est None), par scénario et par année : le statu quo,
    l'effet de l'activité (publié à part, pas une politique climatique), l'effet des mesures, l'écart cumulé aux
    budgets carbone. Statut : « simule » pour tout ce que le modèle calcule."""
    from moteur.ecologie import emissions as em
    out = []
    mes = prog.mesures(p) if prog is not None else {}
    ctx = prog.contexte(p) if prog is not None else {}
    for s, nom_s in SCENARIOS.items():
        b = em.bilan(p, s, mes.get(s), ctx.get(s))
        cumul = em.ecart_snbc_cumule(b)
        for t in em.ANNEES_MODELE:
            x = b[t]
            out.append({"cle": f"{lib}|{nom_s}|{t}", "programme": lib, "scenario": nom_s, "annee": t,
                        "territoriales_mt": round(x["territoriales"], 2), "territoriales_hab_t": round(x["territoriales_hab"], 3),
                        "empreinte_mt": round(x["empreinte"], 2), "empreinte_hab_t": round(x["empreinte_hab"], 3),
                        "importees_mt": round(x["importees"], 2), "statu_quo_mt": round(x["statu_quo"], 2),
                        "effet_activite_mt": round(x["effet_activite"], 2), "effet_mesures_mt": round(x["effet_mesures"], 2),
                        "plafond_snbc_mt": round(x["plafond_snbc"], 1), "ecart_snbc_cumule_mt": round(cumul[t], 1),
                        **{f"secteur_{i}_mt": round(x["secteurs"][i], 2) for i in em.SECTEURS}, "statut": "simule"})
    return out


def _ecrire(nom: str, lignes: list[dict]) -> None:
    with (RACINE / "sorties" / nom).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)
    from outils import trace
    trace.enregistrer(nom, script="outils.export_comparaison")


def main() -> None:
    p = Parametres()
    base = sq.simuler(p)
    # variante « avec la réaction des marchés » (27/11/2026, moteur/reaction_marches.py) : prime de dette et baisse de
    # l'écart de taux ; le calcul principal n'en a pas
    from moteur import reaction_marches
    p_r = reaction_marches.parametres(p)
    base_r = sq.simuler(p_r)
    traj, ecarts, mesures, ecologie, emploi_canaux, ecologie_mesures, annonces = [], [], [], [], [], [], []
    variantes = {}
    liste_annonces = yaml.safe_load((RACINE / "programmes" / "annonces.yaml").read_text(encoding="utf-8"))["annonces"]
    for nom in noyau.programmes_disponibles():
        prog = noyau.charger(nom)
        lib = getattr(prog, "libelle", nom)
        res = base if nom == "statu_quo" else noyau.simuler(p, prog)
        res_r = base_r if nom == "statu_quo" else noyau.simuler(p_r, prog)
        tout = prog.mesures(p)
        alertes_prog = {} if nom == "statu_quo" else alertes.par_mesure(p, prog)
        if nom != "statu_quo" and any(x["programme"] == nom for x in liste_annonces):
            var = noyau.charger(nom)
            var.variante_annonces = True
            variantes[nom] = noyau.simuler(p, var)
        pop_prog = {s: migrations.population_programme(prog, p, s) for s in res}
        for s, v in res.items():
            # dette et déficit aux taux du statu quo (26/11/2026) : la dette que crée le solde primaire, sans la prime
            # de dette ni l'écart de taux propres au programme (moteur/decomposition.aux_taux_statu_quo)
            tsq = decomposition.aux_taux_statu_quo(v, base[s])
            vr = res_r[s]
            for t, x in v.items():
                traj.append({"programme": lib, "scenario": SCENARIOS[s], "annee": t,
                             "deficit": round(x["deficit"], 3), "dette_pib": round(x["dette_pib"], 2),
                             # programme avec une règle de trajectoire : scénario complet sans la règle, et dette
                             # augmentée des créances que la règle crée envers les ménages (relecture du 11/11/2026)
                             "deficit_sans_regle": round((x.get("sans_regle") or x)["deficit"], 3),
                             "dette_pib_sans_regle": round((x.get("sans_regle") or x)["dette_pib"], 2),
                             "dette_et_quasi_dette_pib": round(x.get("dette_et_quasi_dette_pib", x["dette_pib"]), 2),
                             # baisse de l'écart de taux gagnée par le résultat (points de base ; règle commune)
                             "baisse_ecart_taux_pb": round(x.get("baisse_ecart_taux", 0.0) * 1e4, 1),
                             "solde_primaire_pib": round(x["solde_primaire"] / x["pib"] * 100, 3),
                             "interets_pib": round(x["charge_dette"] / x["pib"] * 100, 3),
                             "recettes_pib": round(x["recettes_pib"], 3),
                             "depenses_primaires_pib": round(x["depenses_primaires_pib"], 3),
                             "retraites_pib": round(x["retraites_pib"], 3), "chomage": round(x["chomage"], 3),
                             "pib_md": round(x["pib"], 1),
                             "emploi_millions": round(x["emploi"] / 1e6, 4),
                             "ecart_emploi_milliers": round((x["emploi"] - base[s][t]["emploi"]) / 1e3, 1),
                             "population_millions": round(sum(pop_prog[s][t]) / 1e6, 3),
                             "taux_emploi_18_66": round(taux_emploi_18_66(p, s, t, x["emploi"], pop_prog[s][t]), 3),
                             "taux_activite_18_66": round(taux_emploi_18_66(p, s, t, x["emploi"], pop_prog[s][t], x["chomage"]), 3),
                             # PIB en plus (%) qu'il faudrait pour que le solde primaire rejoigne celui du statu quo,
                             # au taux de prélèvement du statu quo (négatif : le programme a de la marge)
                             "pib_pour_equilibrer_pct": round(0.0 if nom == "statu_quo" else
                                                              -(x["solde_primaire"] - base[s][t]["solde_primaire"]) / x["pib"] * 100
                                                              / (base[s][t]["recettes"] / base[s][t]["pib"]), 3),
                             # écart de solde primaire au statu quo (points de PIB, + = meilleur) : la mesure robuste,
                             # qui ne dépend pas de la boule de neige des intérêts (roadmap du comparateur, 1.1)
                             "ecart_solde_primaire_pib": round((x["solde_primaire"] / x["pib"]
                                                                - base[s][t]["solde_primaire"] / base[s][t]["pib"]) * 100, 3),
                             "deficit_taux_sq": round(tsq[t]["deficit"], 3),
                             "dette_pib_taux_sq": round(tsq[t]["dette_pib"], 2),
                             # dette aux taux du statu quo, en écart à celle du statu quo (points de PIB, + = plus de dette)
                             "ecart_dette_pib_taux_sq": round(tsq[t]["dette_pib"] - base[s][t]["dette_pib"], 2),
                             # variante « avec la réaction des marchés » (prime de dette, baisse de l'écart de taux)
                             "deficit_reaction_marches": round(vr[t]["deficit"], 3),
                             "dette_pib_reaction_marches": round(vr[t]["dette_pib"], 2),
                             # au-delà de ce ratio de dette, la trajectoire n'a plus valeur de prévision
                             "hors_plausibilite": int(x["dette_pib"] > p.val("publication.seuil_dette_plausible"))})
                for canal, n in x["emplois_canaux"].items():
                    emploi_canaux.append({"cle": f"{lib}|{SCENARIOS[s]}|{t}|{canal}", "programme": lib, "scenario": SCENARIOS[s],
                                          "annee": t, "canal": canal, "emplois_milliers": round(n / 1e3, 1)})
            if nom == "statu_quo":
                continue
            ms = [m for m in tout.get(s, []) if m.nature not in NATURES_CACHEES]
            signe = lambda m: 1 if m.poste == "recettes" else (0 if m.poste == "participations" else -1)  # noqa: E731
            for t in v:
                y = v[t]["pib"]
                par = {}
                for m in ms:
                    par[groupe(m)] = par.get(groupe(m), 0.0) + signe(m) * m.valeurs.get(t, 0.0)
                # intérêts : ce que la trajectoire du programme change à la charge de la dette
                par["Intérêts de la dette"] = base[s][t]["charge_dette"] - v[t]["charge_dette"]
                par.pop("Participations (fonds)", None)
                # le reste de l'écart de déficit : ratios rapportés à un PIB différent, inflation sur la dette
                reste = (base[s][t]["deficit"] - v[t]["deficit"]) - sum(par.values()) / y * 100
                par["Effet du PIB sur les ratios"] = reste * y / 100
                for g, val in par.items():
                    ecarts.append({"cle": f"{lib}|{SCENARIOS[s]}|{t}|{g}", "programme": lib, "scenario": SCENARIOS[s], "annee": t, "groupe": g,
                                   "md": round(val, 2), "part_pib": round(val / y * 100, 3)})
            # annonces des candidats contre ce que retient le modèle (comparaison seulement) ; « si tenue » :
            # variante complète du programme avec l'écart ajouté en mesures (moteur/annonces.py), effets économiques
            # compris (multiplicateur, offre, intérêts)
            t_a = annonces_mod.ANNEE
            for k, a in enumerate(x for x in liste_annonces if x["programme"] == nom):
                det = getattr(prog, "enveloppe_detail", {}).get((p.jeton, s))
                modele = annonces_mod.retenu(a, ms, det)
                y = v[t_a]["pib"]
                vt = variantes[nom][s][t_a]
                annonces.append({"cle": f"{lib}|{SCENARIOS[s]}|{k}", "programme": lib, "scenario": SCENARIOS[s],
                                 "annee": t_a, "annonce": a["libelle"], "type": a["type"],
                                 "annonce_md": round(float(a["montant"]), 1), "modele_md": round(modele, 1),
                                 "ecart_md": round(float(a["montant"]) - modele, 1),
                                 "ecart_pib": round((float(a["montant"]) - modele) / y * 100, 3),
                                 "deficit": round(v[t_a]["deficit"], 3),
                                 "deficit_si_tenue": round(vt["deficit"], 3),
                                 "effet_net_pib": round(v[t_a]["deficit"] - vt["deficit"], 3),
                                 "deficit_2037": round(v[2037]["deficit"], 3),
                                 "deficit_2037_si_tenue": round(variantes[nom][s][2037]["deficit"], 3),
                                 "source": a["source"]})
            for i, m in enumerate(ms):
                if signe(m) == 0:
                    continue
                for t in ANNEES_MESURES:
                    val = signe(m) * m.valeurs.get(t, 0.0)
                    al = alertes_prog.get(m.nom, {})
                    mesures.append({"cle": f"{lib}|{SCENARIOS[s]}|{t}|{i}", "programme": lib, "scenario": SCENARIOS[s], "annee": t, "groupe": groupe(m),
                                    "mesure": m.nom, "nature": m.nature, "md": round(val, 2),
                                    "part_pib": round(val / v[t]["pib"] * 100, 3),
                                    # chiffrage annoncé surestimé (moteur/alertes.py, 02/12/2026) : indicateur seulement
                                    "alerte": al.get("alerte", ""), "annonce_md": al.get("annonce_md", ""),
                                    "estime_md": al.get("estime_md", "")})
        ecologie.extend(lignes_ecologie(p, lib, None if nom == "statu_quo" else prog))
        if nom != "statu_quo":
            for s_, liste in tout.items():
                for i, m in enumerate(liste):
                    for k, serie in (m.physique or {}).items():
                        if k.startswith("facture_md:") or k in ("fonds_investi_md", "fonds_investi_net_md", "demande_md"):  # Md€ (prix de l'électricité, fonds), pas des tonnes
                            continue
                        for t in ANNEES_MESURES:
                            ecologie_mesures.append({"cle": f"{lib}|{SCENARIOS[s_]}|{t}|{i}|{k}", "programme": lib, "scenario": SCENARIOS[s_],
                                                     "annee": t, "mesure": m.nom.replace(" (émissions)", ""),
                                                     "secteur": k.split(":", 1)[-1] if k.startswith("emissions_mt:") else "importations",
                                                     "mt": round(serie.get(t, 0.0), 3)})
    _ecrire("comparaison_trajectoire.csv", traj)
    _ecrire("comparaison_ecologie.csv", ecologie)
    _ecrire("comparaison_emploi_canaux.csv", emploi_canaux)
    _ecrire("comparaison_ecologie_mesures.csv", ecologie_mesures)
    _ecrire("comparaison_ecarts.csv", ecarts)
    _ecrire("comparaison_mesures.csv", mesures)
    _ecrire("comparaison_annonces.csv", annonces)
    print("Écrit : sorties/comparaison_trajectoire.csv, comparaison_ecarts.csv, comparaison_mesures.csv, comparaison_ecologie.csv, comparaison_emploi_canaux.csv, comparaison_ecologie_mesures.csv, comparaison_annonces.csv")


def redistribution() -> None:
    """Pauvreté, inégalités et déciles de la microsimulation (vieillissement statique, scénario médian),
    avec les noms affichés du comparateur. Ne relance aucun calcul : lit sorties/micro_vieillissement*.csv."""
    noms = {}
    for nom in noyau.programmes_disponibles():
        noms[nom] = getattr(noyau.charger(nom), "libelle", nom)
    src = RACINE / "sorties"
    if not (src / "micro_vieillissement.csv").exists():
        return
    import yaml
    specs = yaml.safe_load((RACINE / "programmes" / "micro_mesures.yaml").read_text(encoding="utf-8"))
    # phase 4.2 : déciles publiés seulement si la micro couvre publication.seuil_couverture_deciles du budget
    # « ménages » du programme (outils/couverture_micro.py) ; pauvreté et Gini publiés avec leur couverture
    from outils import couverture_micro
    cov = couverture_micro.toutes()
    lignes, deciles = [], []
    with (src / "micro_vieillissement.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["programme"] not in noms:
                continue
            lib = noms[r["programme"]]
            x = {"cle": f"{lib}|{r['annee']}", "programme": lib, "annee": int(r["annee"]),
                 "mesures_codees": ", ".join(specs.get(r["programme"], {}))}
            # statu quo : ses valeurs sont dans les colonnes _sq ; pour un programme, les colonnes _sq
            # donnent la législation actuelle sur la population du programme (effet des seules mesures)
            for k in ("pauvrete_pct", "gini", "d9_d1", "mediane", "budget_mesures_md"):
                v = r[k] if r[k] != "" else r.get(k + "_sq", "")
                x[k] = float(v) if v != "" else 0.0
            for k in ("pauvrete_pct", "gini", "d9_d1", "mediane"):
                x[k + "_sq"] = float(r[k + "_sq"])
            c = cov.get(r["programme"])
            x["couverture_menages_pct"] = round(c["part_codee"] * 100, 1) if c else 100.0
            x["deciles_publies"] = int(c["deciles_publies"]) if c else 1
            lignes.append(x)
    with (src / "micro_vieillissement_deciles.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["programme"] not in noms or r["programme"] == "statu_quo":
                continue
            if not cov[r["programme"]]["deciles_publies"]:
                continue
            lib = noms[r["programme"]]
            deciles.append({"cle": f"{lib}|{r['annee']}|{r['decile']}", "programme": lib, "annee": int(r["annee"]),
                            "decile": int(r["decile"]), "niveau_vie_avant": float(r["niveau_vie_avant"]),
                            "variation_eur_an": float(r["variation_eur_an"]), "variation_pct": float(r["variation_pct"]),
                            "gagnants_pct": float(r["gagnants_pct"]), "perdants_pct": float(r["perdants_pct"])})
    _ecrire("comparaison_redistribution.csv", lignes)
    _ecrire("comparaison_redistribution_deciles.csv", deciles)


if __name__ == "__main__":
    main()
    redistribution()
