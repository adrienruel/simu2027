"""Le programme « Écologie de droite », supprimé le 20/11/2026 puis refait le 12/12/2026 sur le noyau commun comme un
programme ordinaire (programmes/ecologie_de_droite/), reste NON PUBLIÉ : absent de programmes/publies.yaml, du
comparateur, des sorties publiées et du reste du dépôt ; et les sorties publiées se recalculent à l'identique."""
import csv
import re
import subprocess
import sys
import textwrap
from pathlib import Path

import pytest
import yaml

from moteur import noyau
from moteur.parametres import RACINE, Parametres

# Nom du programme et notions qui n'appartiennent qu'à lui : permis seulement dans son dossier et dans son rapport.
TRACES = re.compile(r"[ée]cologie[ _-]de[ _-]droite|EcologieDeDroite|\bRUI\b|imp[ôo]t[ _]unique", re.IGNORECASE)
SUFFIXES = {".py", ".yaml", ".yml", ".md", ".csv", ".json", ".jsonl", ".js", ".html", ".txt", ".bat", ".ini", ".toml"}
PERMIS = (Path("programmes") / "ecologie_de_droite", Path("docs") / "ecologie_de_droite.md")


def test_aucun_programme_par_defaut():
    p = Parametres()
    assert p.programme is None
    assert not [c for c, f in p.origine.items() if "programmes" in Path(f).parts]


def test_programme_non_publie():
    publies = yaml.safe_load((RACINE / "programmes" / "publies.yaml").read_text(encoding="utf-8"))["publies"]
    assert "ecologie_de_droite" not in publies
    assert "ecologie_de_droite" not in noyau.programmes_disponibles()
    assert not (RACINE / "sorties" / "ecologie_de_droite").exists()


def test_aucune_mention_hors_du_programme():
    trouves = []
    for f in RACINE.rglob("*"):
        if (not f.is_file() or f.suffix not in SUFFIXES or f == Path(__file__).resolve()
                or {".git", ".venv", "__pycache__", ".pytest_cache"} & set(f.relative_to(RACINE).parts)):
            continue
        rel = f.relative_to(RACINE)
        if any(rel == x or x in rel.parents for x in PERMIS):
            continue
        for n, ligne in enumerate(f.read_text(encoding="utf-8", errors="ignore").splitlines(), 1):
            if TRACES.search(ligne):
                trouves.append(f"{rel}:{n}")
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
