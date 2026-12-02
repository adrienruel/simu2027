"""Profils de départ à la retraite du système actuel, génération par génération.

Part de chaque génération partie à la retraite à chaque âge, au statu quo (loi de 2023 et suspension de la LFSS
2026), et décalage de ce profil quand un programme change l'âge légal. Lu par le statu quo (statu_quo.retraites) et
par la bibliothèque commune (âge de départ d'un programme). Paramètres : groupe ancien_systeme de
parametres/commun/economie.yaml (nom historique : le « système actuel » des retraites).
"""
from __future__ import annotations

from .parametres import Parametres


def _part_age(p: Parametres) -> dict[int, float]:
    t = {int(a): v for a, v in p.val("ancien_systeme.part_retraites_age").items()}
    a_max = max(t)
    return {a: (t[a] if a in t else (1.0 if a > a_max else 0.0)) for a in range(0, 106)}


def _complet(t: dict) -> dict[int, float]:
    t = {int(a): v for a, v in t.items()}
    return {a: (t[a] if a in t else (1.0 if a > max(t) else 0.0)) for a in range(0, 106)}


def profil_generation(p: Parametres):
    """Part de la génération g partie à la retraite à l'âge b, au statu quo (loi de 2023 et suspension de la LFSS 2026) :
    profil à 62 ans (part_retraites_62) jusqu'à la génération 1960, profil à 64 ans (part_retraites_age) à partir de
    1969, mélange des deux selon l'âge légal de la génération entre les deux (age_legal_generation). Renvoie
    (part(g, b), age_legal(g))."""
    r64 = _part_age(p)
    r62 = _complet(p.val("ancien_systeme.part_retraites_62"))
    cal = {int(g): v for g, v in p.val("ancien_systeme.age_legal_generation").items()}
    g0, g1 = min(cal), max(cal)
    cache = {}

    def age_legal(g: int) -> float:
        return cal[min(max(g, g0), g1)]

    def profil(g: int) -> dict[int, float]:
        lam = (age_legal(g) - 62.0) / 2.0
        if lam not in cache:
            cache[lam] = {b: (1 - lam) * r62[b] + lam * r64[b] for b in r64}
        return cache[lam]

    def part(g: int, b: int) -> float:
        return profil(g)[b]
    part.profil = profil
    return part, age_legal


def _part(r: dict[int, float], b: int, report: float, age_legal: int) -> float:
    """Part de la génération partie à l'âge b, profil décalé de « report » années à partir de l'âge légal."""
    if b < age_legal or report <= 0:
        return r[b]
    x = b - report
    lo = int(x // 1)
    return r[max(lo, age_legal - 1)] + (r[lo + 1] - r[lo]) * (x - lo) if lo >= age_legal - 1 else r[age_legal - 1]


