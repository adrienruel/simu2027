"""Flux des entreprises vers les ménages de la micro (outils/flux_menages.py), sans OpenFisca."""
import numpy as np
import pytest

from outils import flux_menages as fm


def test_repartir_somme_au_montant():
    w = np.array([10.0, 20.0, 30.0])
    cle = np.array([1.0, 2.0, 3.0])
    x = fm.repartir(5.0, cle, w)
    assert (w * x).sum() == pytest.approx(5e9)
    assert x[2] / x[0] == pytest.approx(3.0)
    assert (fm.repartir(5.0, np.zeros(3), w) == 0).all()


def test_flux_par_menage_trois_canaux():
    w = np.array([1.0, 1.0])
    x = fm.flux_par_menage({"salaires": 1.0, "actionnaires": 2.0, "prix": 3.0}, np.array([1.0, 0.0]),
                           np.array([0.0, 1.0]), np.array([1.0, 1.0]), w)
    assert (w * x).sum() == pytest.approx(6e9)
    assert x[0] == pytest.approx(1e9 + 1.5e9) and x[1] == pytest.approx(2e9 + 1.5e9)


def test_deciles_et_tva():
    n = 100
    nv0 = np.linspace(8000, 60000, n)
    uc = np.full(n, 1.5)
    w = np.full(n, 1e5)
    pers = np.full(n, 2e5)
    d = fm.deciles(nv0, pers)
    assert sorted(set(d.tolist())) == list(range(10)) and abs(np.bincount(d) - 10).max() <= 1
    conso = lambda v: 7.0 * (v / 1.125) ** 0.79  # noqa: E731
    out = fm.tva_par_decile(nv0, nv0 + 1000.0, uc, w, pers, conso, 0.125)
    assert sum(l["personnes_millions"] for l in out) == pytest.approx(pers.sum() / 1e6)
    assert sum(l["uc_millions"] for l in out) == pytest.approx((w * uc).sum() / 1e6)
    assert all(l["tva_md"] > 0 for l in out)
    # le bas de l'échelle consomme une plus grande part d'un gain égal : TVA du 1er décile ≥ celle du dernier
    assert out[0]["tva_md"] >= out[-1]["tva_md"]
