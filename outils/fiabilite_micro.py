"""Fiabilité de la micro, mesure par mesure (décision d'Adrien du 29/11/2026).

Classe chaque mesure de programmes/micro_mesures.yaml :
- « bareme » : un barème appliqué à des revenus calés (impôts, cotisations, prestations, minima, SMIC) : la micro fait
  foi au médian si elle passe le test ;
- « impute » : la mesure dépend d'un attribut que la population n'a pas et qui est tiré par hypothèse (nationalité,
  durée au RSA, âge de départ et statut des seniors) : le moteur fait foi, la micro contrôle ;
- « reparti » : la micro répartit un montant du moteur (patrimoine, consommation, cotisations employeur, heures
  supplémentaires, jeunes enfants, assurance chômage, pensions calées) : rien à tester.

Pour un barème, le coût statique de la mesure est la somme pondérée, ménage par ménage, de l'effet sur le budget
public. Le bootstrap tire les ménages avec remise (poids gardés) et donne l'intervalle à 90 % de ce coût. Les poids
étant calés sur des marges (niveaux de vie, masses), un tirage sans recalage surestime un peu le bruit : le test est
prudent. Écrit sorties/fiabilite_micro.csv.

    python -m outils.fiabilite_micro <programme>[@k/n] …   (un processus par programme, comme la micro)
    python -m outils.fiabilite_micro --reunir
"""
from __future__ import annotations

import csv
import sys
from pathlib import Path

import numpy as np

RACINE = Path(__file__).resolve().parents[1]
CACHE = RACINE / ".cache" / "fiabilite_micro"
SORTIE = RACINE / "sorties" / "fiabilite_micro.csv"
TIRAGES = 400
SEUIL = 0.10  # demi-largeur relative de l'intervalle à 90 % au-delà de laquelle la mesure garde le moteur

REPARTI = {"patrimoine", "consommation", "cotisations_employeur", "heures_supplementaires", "jeunes_enfants",
           "capitalisation"}
IMPUTE = {"condition_nationalite", "rsa_duree"}  # + age_depart et pension_minimum (carrières lues sur le montant)


def classe(spec: dict) -> str:
    c = "bareme"
    for o in spec["operations"]:
        k = next(iter(o))
        if k == "formule":
            n = o["formule"]["nom"]
            if n in REPARTI or "montant_md" in o["formule"]:
                return "reparti"
            if n in IMPUTE:
                c = "impute"
        elif k == "population":
            y = o["population"]
            if "assurance_chomage" in y or ("pensions" in y and "programme" in y["pensions"]):
                return "reparti"
            if "age_depart" in y or "pension_minimum" in y:
                c = "impute"
    return c


def _ecrire(chemin: Path, lignes: list[dict]) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]))
        w.writeheader()
        w.writerows(lignes)


def calculer(arg: str) -> None:
    from outils import openfisca_mesures as om
    nom, _, q = arg.partition("@")
    k_n = tuple(int(x) for x in q.split("/")) if q else None
    mesures = om.specs()[nom]
    base = None
    rng = np.random.default_rng(2911)
    lignes = []
    for rang, (ident, spec) in enumerate(mesures.items()):
        if k_n and rang % k_n[1] != k_n[0]:
            continue
        c = classe(spec)
        ligne = {"programme": nom, "mesure": ident, "classe": c, "openfisca_md": "", "p05_md": "", "p95_md": "",
                 "demi_largeur_pct": "", "menages_touches": "", "fiable": ""}
        if c == "bareme":
            base = base or om.Base(emploi=False)
            r = base.reforme(spec["operations"])
            e1, e0 = r["etat"], base.etat0
            d = (e1["cout_m"] - e0["cout_m"]) - (e1["pub_m"] - e0["pub_m"]) - (e1["rd"] - e0["rd"])
            w = base.wm
            tot = float((w * d).sum()) / 1e9
            n = len(w)
            stats = np.array([float((w[i] * d[i]).sum()) / 1e9 for i in (rng.integers(0, n, n) for _ in range(TIRAGES))])
            p05, p95 = np.percentile(stats, [5, 95])
            dl = (p95 - p05) / 2 / abs(tot) if abs(tot) > 0.05 else float("nan")
            ligne.update(openfisca_md=round(r["budget"], 3), p05_md=round(p05, 3), p95_md=round(p95, 3),
                         demi_largeur_pct=round(dl * 100, 1) if dl == dl else "",
                         menages_touches=int((np.abs(d) > 1.0).sum()),
                         fiable=("oui" if dl <= SEUIL else "non") if dl == dl else "trop petit")
            print(f"{nom} {ident} {r['budget']:+.2f} [{p05:+.2f} ; {p95:+.2f}] {ligne['fiable']}", flush=True)
        lignes.append(ligne)
    if lignes:
        _ecrire(CACHE / f"{nom}{'_part' + str(k_n[0]) if k_n else ''}.csv", lignes)


def reunir() -> None:
    lignes = []
    for f in sorted(CACHE.glob("*.csv")):
        with f.open(encoding="utf-8") as g:
            lignes += list(csv.DictReader(g))
    lignes.sort(key=lambda l: (l["programme"], l["mesure"]))
    _ecrire(SORTIE, lignes)
    from outils import trace
    trace.enregistrer(SORTIE, "outils.fiabilite_micro --reunir")
    print(f"{SORTIE} : {len(lignes)} mesures")


if __name__ == "__main__":
    if sys.argv[1:] == ["--reunir"]:
        reunir()
    else:
        for a in sys.argv[1:]:
            calculer(a)
