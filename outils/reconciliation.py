"""Réconciliation entreprises, ménages, macro et micro pour un programme (roadmap 3.1, 03/12/2026).

Un seul bilan, en Md€, pour une année et un scénario (2032, médian) :

A. Entreprises : ce que les impôts des entreprises changent, vu par la macro (montant laissé aux entreprises,
   moteur/incidence_entreprises.py) et par la micro (outils/entreprises_mesures.py : IS et impôts de production).
B. Des entreprises aux ménages : salaires, prix, actionnaires (même montant que A côté macro : contrôle d'identité).
C. Ménages, effet direct : gain de niveau de vie de la micro OpenFisca (sorties/micro/<programme>_deciles.csv).
D. TVA induite : sur l'effet direct (OpenFisca, exacte) + sur les flux venus des entreprises (par décile, fonction de
   consommation du moteur) ; comparée à la TVA implicite de la macro sur le même périmètre (part de la TVA dans les recettes ×
   multiplicateur des seules mesures qui passent par le revenu des ménages, 04/12/2026).

Les déciles de l'incidence sont des déciles de revenu avant impôts, ceux de la micro des déciles de niveau de vie : on
les superpose tels quels (limite documentée dans moteur/incidence_entreprises.py).

Usage : python -m outils.reconciliation [programme]   (écrit sorties/reconciliation_<programme>.csv)
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

from moteur import incidence_entreprises as ie
from moteur import noyau
from moteur import statu_quo as sq
from moteur.parametres import Parametres
from moteur.systeme_actuel import consommation_actuelle_ht

RACINE = Path(__file__).resolve().parents[1]
SCENARIO, ANNEE = "median", 2032
UC_PAR_DECILE = 47.68e6 / 10  # unités de consommation de la population synthétique (échelle OCDE modifiée)


def _lire(chemin: Path) -> list[dict]:
    with chemin.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def bilan(nom: str, tva_directe: float | None = None) -> list[dict]:
    p = Parametres(programme=nom)
    prog = noyau.charger(nom)
    s, t = SCENARIO, ANNEE
    lignes = []

    def ajout(bloc, poste, md, source, note=""):
        lignes.append({"programme": nom, "bloc": bloc, "poste": poste, "md": round(md, 2), "source": source, "note": note})

    # A. entreprises
    m = ie.montant_entreprises(p, prog, s).get(t, 0.0)
    ajout("A", "Laissé aux entreprises (impôts en moins)", m, "macro", "mesures de l'instrument capital_entreprises, avec retour d'IS")
    micro = [l for l in _lire(RACINE / "sorties" / "micro_entreprises.csv") if l["programme"] == nom]
    if micro:
        ajout("A", "Impôts des entreprises en moins, toutes mesures", -sum(float(l["micro_md"]) for l in micro), "micro entreprises",
              "IS et impôts de production de la population d'entreprises, législation à 2030")
    # B. incidence vers les ménages
    dec = [l for l in _lire(RACINE / "sorties" / "comparaison_incidence_entreprises.csv")
           if l["programme"] == nom and l["scenario"] == s and int(l["annee"]) == t]
    for canal in ("salaires_md", "prix_md", "actionnaires_md", "total_md"):
        ajout("B", f"Vers les ménages : {canal[:-3]}", sum(float(l[canal]) for l in dec), "incidence")
    # C. effet direct sur les ménages (micro)
    mic = _lire(RACINE / "sorties" / "micro" / f"{nom}_deciles.csv")
    gain = sum(float(l["variation_eur_an"]) * UC_PAR_DECILE for l in mic) / 1e9
    ajout("C", "Niveau de vie des ménages, effet direct", gain, "micro OpenFisca", "hors flux des entreprises")
    # D. TVA induite
    taux = p.val("systeme_actuel.taux_tva_moyen")
    d_inc = 0.0
    for l_m, l_i in zip(mic, dec):
        nv, flux = float(l_m["niveau_vie_avant"]), float(l_i["eur_par_uc"])
        d_inc += (consommation_actuelle_ht(nv + flux, p) - consommation_actuelle_ht(nv, p)) * UC_PAR_DECILE
    tva_inc = taux * d_inc / 1e9
    if tva_directe is not None:
        ajout("D", "TVA induite : effet direct", tva_directe, "micro OpenFisca (exacte)")
    ajout("D", "TVA induite : flux venus des entreprises", tva_inc, "micro, déciles superposés")
    if tva_directe is not None:
        ajout("D", "TVA induite : total micro", tva_directe + tva_inc, "micro")
    # TVA implicite de la macro sur le périmètre de la micro (relecture du 04/12/2026) : multiplicateur des seules mesures
    # qui passent par le revenu des ménages, sans la dépense de l'État ni l'offre ni le fonds
    from moteur import consommation as _conso
    _conso.BASES_MENAGES_ACTIVES = True
    prog.mesures(p)
    base = _conso.BASES_MENAGES.get((nom, p.jeton, s), {})
    macro = base.get(t, 0.0)
    part = sq.tva(p, s)[t]["total"] / sq.recettes(p, s)[t]
    ajout("D", "TVA implicite de la macro", macro * part, "macro", f"{macro:.1f} Md€ de recettes du multiplicateur des ménages × part de la TVA {part:.3f}")
    return lignes


def tva_directe_openfisca(nom: str) -> float:
    from outils import openfisca_mesures as om
    toutes = []
    for spec in om.specs()[nom].values():
        toutes += spec["operations"]
    b = om.Base(emploi=False)
    return b.tva_induite(b.reforme(toutes)["etat"])["tva_md"]


def main(nom: str = "lisnard") -> None:
    lignes = bilan(nom, tva_directe_openfisca(nom))
    for l in lignes:
        print(f"{l['bloc']}  {l['poste']:55s} {l['md']:+8.2f}  [{l['source']}]")
    with (RACINE / "sorties" / f"reconciliation_{nom}.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["programme", "bloc", "poste", "md", "source", "note"])
        w.writeheader()
        w.writerows(lignes)


if __name__ == "__main__":
    main(*(sys.argv[1:2] or ["lisnard"]))
