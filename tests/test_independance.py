"""Le comparateur ne garde rien du programme de test supprimé le 20/11/2026 (à refaire un jour sur le noyau commun
comme un programme ordinaire), et les sorties publiées se recalculent à l'identique."""
import csv
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest

from moteur import noyau
from moteur.parametres import RACINE, Parametres

# Nom du programme de test et notions qui n'appartenaient qu'à lui (02/12/2026 : plus aucune mention dans le dépôt,
# documentation et journal compris).
TRACES = re.compile(r"[ée]cologie[ _-]de[ _-]droite|EcologieDeDroite|\bRUI\b|imp[ôo]t[ _]unique", re.IGNORECASE)
SUFFIXES = {".py", ".yaml", ".yml", ".md", ".csv", ".json", ".jsonl", ".js", ".html", ".txt", ".bat", ".ini", ".toml"}


def test_aucun_programme_par_defaut():
    p = Parametres()
    assert p.programme is None
    assert not [c for c, f in p.origine.items() if "programmes" in Path(f).parts]


def test_plus_de_code_ni_de_sortie_du_programme_de_test():
    assert not (RACINE / "programmes" / "ecologie_de_droite").exists()
    assert not (RACINE / "sorties" / "ecologie_de_droite").exists()
    assert "ecologie_de_droite" not in noyau.programmes_disponibles(tous=True)


def test_aucune_mention_du_programme_de_test():
    trouves = []
    for f in RACINE.rglob("*"):
        if (not f.is_file() or f.suffix not in SUFFIXES or f == Path(__file__).resolve()
                or {".git", ".venv", "__pycache__", ".pytest_cache"} & set(f.relative_to(RACINE).parts)):
            continue
        for n, ligne in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if TRACES.search(ligne):
                trouves.append(f"{f.relative_to(RACINE)}:{n}")
    assert not trouves, trouves[:20]


SCRIPT = textwrap.dedent('''
    import json
    from moteur import parametres, noyau
    p = parametres.Parametres()
    out = {}
    for nom in noyau.programmes_disponibles():
        prog = noyau.charger(nom)
        res = noyau.simuler(p, None if nom == "statu_quo" else prog)
        out[getattr(prog, "libelle", nom)] = {s: {t: round(x["deficit"], 3) for t, x in v.items()} for s, v in res.items()}
    print(json.dumps(out, ensure_ascii=False))
''')

SCENARIOS = {"crise": "Crise", "prudent": "Prudent", "median": "Médian", "optimiste": "Optimiste"}


@pytest.mark.lent
def test_programmes_publies_se_recalculent_a_l_identique():
    """Égalité stricte voulue : même code et mêmes paramètres doivent redonner les sorties au millième près. Si
    sorties/comparaison_trajectoire.csv a été produite avec d'autres paramètres, test_sorties le signale déjà : le test
    est alors ignoré, avec la consigne de régénérer, plutôt que d'échouer sur le premier des écarts."""
    from outils import trace
    if "comparaison_trajectoire.csv" in trace.verifier()["parametres_changes"]:
        pytest.skip("sorties/comparaison_trajectoire.csv produite avec d'autres paramètres : "
                    "python -m outils.export_comparaison (voir test_sorties)")
    r = subprocess.run([sys.executable, "-c", SCRIPT], cwd=RACINE, capture_output=True, text=True, timeout=1800)
    assert r.returncode == 0, r.stderr[-2000:]
    import json
    calc = json.loads(r.stdout.strip().splitlines()[-1])
    publies = {}
    with (RACINE / "sorties" / "comparaison_trajectoire.csv").open(encoding="utf-8") as f:
        for x in csv.DictReader(f):
            publies[(x["programme"], x["scenario"], int(x["annee"]))] = float(x["deficit"])
    n = 0
    for lib, v in calc.items():
        for s, a in v.items():
            for t, d in a.items():
                assert d == publies[(lib, SCENARIOS[s], int(t))], (lib, s, t)
                n += 1
    assert n == len(publies)
