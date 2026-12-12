"""Gagnants et perdants du programme « Écologie de droite » sur la population synthétique (OpenFisca, 2026).

Statique, législation de 2026, sans comportement. Revenu disponible des ménages après réforme = revenu disponible
actuel d'OpenFisca (prestations à droit plein, sans non-recours) corrigé de :
- prélèvements sur le travail supprimés (cotisations, CSG, CRDS : salaire net, retraite nette, chômage net et revenus
  de non-salariés nets d'OpenFisca remplacés par le coût employeur, la pension brute ou le revenu brut) ;
- impôt sur le revenu actuel supprimé (impot_revenu_restant_a_payer), remplacé par l'impôt unique du foyer fiscal
  (barème en paramètre, quotient conjugal, demi-part par enfant plafonnée) ;
- allocation chômage, RSA, prime d'activité, aides au logement, allocations familiales, complément familial, ARS et
  ASF supprimés, remplacés par le RUI ; AAH, PAJE et garde d'enfants gardées ; bourses non modélisées ;
- agents publics : coût employeur aligné sur le privé (même brut) ;
- revenus du capital : flat tax de 30 % à la place du PFU de 31,4 % (impôt sur le revenu 12,8 % déjà retiré avec
  l'impôt sur le revenu, prélèvements sociaux de 17,2 % gardés : on ajoute 12,8 % des dividendes, plus-values et loyers).

    PYTHONPATH=. python -m programmes.ecologie_de_droite.micro            # barèmes comparés, écrit docs/ecologie_de_droite_micro/
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

from outils import openfisca_population as op
from . import statique as st

RACINE = Path(__file__).resolve().parents[2]
SMIC_BRUT = st.SMIC_BRUT_ANNUEL
BAREMES = {
    "ebauche": ((0, 0), (12500, .179), (24000, .51), (40000, .57), (55000, .63)),
    "revision_1": ((0, 0), (12500, .51), (24000, .51), (40000, .57), (55000, .63)),
    "revision_2": ((0, 0), (12500, .20), (24000, .63)),
}


def _an(sim, var, entite_mois=True):
    d = sim.tax_benefit_system.variables[var].definition_period
    return sim.calculate_add(var, "2026") if d != "year" else sim.calculate(var, "2026")


def preparer():
    lignes = op.lire()
    sim, s = op.simulation(lignes)
    n = len(lignes)
    men, foy, fam = s["menage"], s["foyer"], s["famille"]
    nm, nf, nfa = s["n_menages"], s["n_foyers"], s["n_familles"]
    foy_men = np.zeros(nf, int)
    foy_men[foy] = men
    fam_men = np.zeros(nfa, int)
    fam_men[fam] = men
    rd = sim.calculate_add("revenu_disponible", "2026")
    ancien_net = sum(_an(sim, v) for v in ("salaire_net", "retraite_nette", "chomage_net", "revenus_non_salarie_nets"))
    irpp = -sim.calculate("impot_revenu_restant_a_payer", "2026")  # > 0 : impôt payé
    prest = sum(_an(sim, v) for v in ("rsa", "ppa", "aide_logement", "af", "cf", "ars", "asf"))
    col = lambda k: np.array([l[k] for l in lignes])  # noqa: E731
    statut, age, role = col("statut"), col("age"), col("role")
    brut, rev_ind, pens = col("salaire_brut"), col("revenu_independant"), col("pension_brute")
    cout = col("cout_employeur")
    public = statut == "agent_public"
    aligne = np.array([st._cout_prive_equivalent(b) if p else 0.0 for b, p in zip(brut, public)])
    base = np.where(public, aligne, np.where(brut > 0, cout, 0.0)) + rev_ind + pens
    capital = col("dividendes") + col("plus_values") + 0.85 * col("revenus_fonciers")
    poids = col("poids")
    type_men = np.array([l["type"] for l in lignes])
    return dict(lignes=lignes, s=s, sim=sim, n=n, men=men, foy=foy, fam=fam, nm=nm, nf=nf, foy_men=foy_men, fam_men=fam_men,
                rd=rd, ancien_net=ancien_net, irpp=irpp, prest=prest, statut=statut, age=age, role=role, brut=brut,
                rev_ind=rev_ind, base=base, capital=capital, poids=poids, type_men=type_men, public=public)


def rui_personne(d, recours: float = 1.0):
    statut, age, brut, rev_ind = d["statut"], d["age"], d["brut"], d["rev_ind"]
    handicap = np.array([l["handicap"] for l in d["lignes"]]) == 1
    annuel = 800.0 * 12 * recours
    r = np.zeros(d["n"])
    enf = (statut == "enfant") | (age < 18)
    r[enf] = np.where(d["type_men"][enf] == "monoparentale", 0.30, 0.15) * 800.0 * 12
    sans = np.isin(statut, ["chomeur", "inactif"]) & (age >= 18) & (age < 65) & ~(handicap & (statut == "inactif"))
    r[sans] = annuel
    r[(statut == "etudiant") & (age >= 18)] = 0.455 * annuel
    act = np.isin(statut, ["salarie_prive", "agent_public", "independant"]) & (age < 65)
    manque = np.clip(1 - (brut + rev_ind) / SMIC_BRUT, 0, None)
    r[act] = (manque * annuel)[act]
    return r


def revenu_apres(d, tranches, recours: float = 1.0):
    foy, men, nf, nm = d["foy"], d["men"], d["nf"], d["nm"]
    base_f = np.bincount(foy, weights=d["base"], minlength=nf)
    role_f = np.array(d["s"]["role_foyer"])
    adultes = np.bincount(foy, weights=np.isin(role_f, ["declarant_principal", "conjoint"]).astype(float), minlength=nf)
    enfants = np.bincount(foy, weights=(role_f == "personne_a_charge").astype(float), minlength=nf)
    iu = np.array([st.impot_foyer(b, max(1, int(a)), int(e), True, tranches) if b > 0 else 0.0
                   for b, a, e in zip(base_f, adultes, enfants)])
    iu_m = np.bincount(d["foy_men"], weights=iu, minlength=nm)
    irpp_m = np.bincount(d["foy_men"], weights=d["irpp"], minlength=nm)
    net_ancien_m = np.bincount(men, weights=d["ancien_net"], minlength=nm)
    base_m = np.bincount(men, weights=d["base"], minlength=nm)
    prest_m = np.bincount(d["fam_men"], weights=d["prest"], minlength=nm)
    cap_m = np.bincount(men, weights=d["capital"], minlength=nm)
    rui_m = np.bincount(men, weights=rui_personne(d, recours), minlength=nm)
    nouveau = d["rd"] - net_ancien_m + base_m - irpp_m * 0 - 0.0
    # rd contient déjà −irpp : on retire l'impôt actuel (+irpp), on met l'impôt unique (−iu)
    nouveau = d["rd"] - net_ancien_m + base_m + irpp_m - iu_m - prest_m + rui_m + 0.128 * cap_m
    return nouveau, iu_m, rui_m


def niveaux(d, rd):
    men = d["men"]
    age = d["age"]
    nm = d["nm"]
    adultes = np.bincount(men, weights=(age >= 14).astype(float), minlength=nm)
    enfants = np.bincount(men, weights=(age < 14).astype(float), minlength=nm)
    uc = 1 + 0.5 * np.maximum(adultes - 1, 0) + 0.3 * enfants
    return rd / uc, uc


def analyser(d, nom, tranches, ecrire=None):
    nouveau, iu_m, rui_m = revenu_apres(d, tranches)
    nv0, uc = niveaux(d, d["rd"])
    nv1, _ = niveaux(d, nouveau)
    men, poids = d["men"], d["poids"]
    pm = np.zeros(d["nm"])
    pm[men] = poids  # poids du ménage
    prem = np.zeros(d["nm"], int)
    prem[men[::-1]] = np.arange(d["n"])[::-1]  # première personne de chaque ménage
    ref_statut = d["statut"][prem]
    etu = ref_statut == "etudiant"
    nbp = np.bincount(men, minlength=d["nm"])  # personnes du ménage
    pw = pm * nbp  # poids en personnes
    ok = ~etu
    ordre = np.argsort(np.where(ok, nv0, np.inf))
    cum = np.cumsum(pw[ordre] * ok[ordre])
    tot = cum[-1]
    dec = np.zeros(d["nm"], int)
    dec[ordre] = np.minimum(9, (cum / tot * 10).astype(int))
    dec[~ok] = -1
    delta = nouveau - d["rd"]
    rel = (nv1 - nv0) / np.maximum(nv0, 1.0)
    sortie = []
    for k in range(10):
        m = dec == k
        w = pw[m]
        moy0 = np.average(nv0[m], weights=w)
        dmoy = np.average((nv1 - nv0)[m], weights=w)
        gagn = w[rel[m] > 0.01].sum() / w.sum()
        perd = w[rel[m] < -0.01].sum() / w.sum()
        sortie.append((k + 1, moy0, dmoy, 100 * dmoy / moy0, 100 * gagn, 100 * (1 - gagn - perd), 100 * perd))
    typ = {
        "Retraités (référence retraitée)": ref_statut == "retraite",
        "Salariés du privé, ménage à un ou deux actifs": np.isin(ref_statut, ["salarie_prive"]),
        "Agents publics": ref_statut == "agent_public",
        "Indépendants": ref_statut == "independant",
        "Chômeurs et inactifs": np.isin(ref_statut, ["chomeur", "inactif"]),
        "Familles avec enfants": np.isin(d["type_men"][prem], ["couple_avec_enfants", "monoparentale"]),
        "Familles monoparentales": d["type_men"][prem] == "monoparentale",
    }
    cat = []
    for lib, m in typ.items():
        m = m & ok
        w = pw[m]
        gagn = w[rel[m] > 0.01].sum() / w.sum()
        perd = w[rel[m] < -0.01].sum() / w.sum()
        cat.append((lib, w.sum() / 1e6, np.average(nv1[m] - nv0[m], weights=w), 100 * np.average(rel[m], weights=w), 100 * gagn, 100 * perd))
    glob = (100 * pw[ok & (rel > 0.01)].sum() / pw[ok].sum(), 100 * pw[ok & (rel < -0.01)].sum() / pw[ok].sum())
    masse = float((delta * pm).sum()) / 1e9
    print(f"\n=== {nom} : gagnants {glob[0]:.0f} % ({'>'} +1 %), perdants {glob[1]:.0f} % ; Δ revenu disponible total {masse:+.0f} Md€ ; IU {float((iu_m * pm).sum()) / 1e9:.0f} Md€ ; RUI {float((rui_m * pm).sum()) / 1e9:.0f} Md€")
    print("décile  niveau de vie actuel  Δ moyen €/UC  Δ %   gagnants %  neutres %  perdants %")
    for r in sortie:
        print(f"  D{r[0]:<3d} {r[1]:12.0f} {r[2]:+14.0f} {r[3]:+6.1f} {r[4]:10.0f} {r[5]:10.0f} {r[6]:11.0f}")
    print("catégorie                                         millions  Δ €/UC   Δ %   gagnants %  perdants %")
    for r in cat:
        print(f"  {r[0]:48s} {r[1]:6.1f} {r[2]:+8.0f} {r[3]:+6.1f} {r[4]:10.0f} {r[5]:10.0f}")
    if ecrire is not None:
        for r in sortie:
            ecrire.writerow([nom, "décile", f"D{r[0]}", round(r[1]), round(r[2]), round(r[3], 2), round(r[4], 1), round(r[5], 1), round(r[6], 1)])
        for r in cat:
            ecrire.writerow([nom, "catégorie", r[0], "", round(r[2]), round(r[3], 2), round(r[4], 1), "", round(r[5], 1)])
    return dict(decile=sortie, categorie=cat, glob=glob, masse=masse)


def main(noms=None):
    d = preparer()
    sortie = RACINE / "docs" / "ecologie_de_droite_micro"
    sortie.mkdir(parents=True, exist_ok=True)
    with (sortie / "micro_gagnants_perdants.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["bareme", "type", "groupe", "niveau_vie_actuel", "delta_moyen_eur_par_uc", "delta_pct", "gagnants_pct", "neutres_pct", "perdants_pct"])
        for nom in (noms or BAREMES):
            analyser(d, nom, BAREMES[nom], w)


if __name__ == "__main__":
    main(sys.argv[1:] or None)
