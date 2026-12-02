# C1 — Hypothèses sans source, classées par poids (13/11/2026)

Méthode (`outils/c1_inventaire.py`) : chaque paramètre au statut HYPOTHESE sans champ `source` est augmenté de
10 % (sous-champ par sous-champ), et on lit l'écart de déficit en 2037 et 2050 (points de PIB, scénario prudent, sans
règle de trajectoire). Les paramètres communs sont testés sur le statu quo, ceux d'un programme sur ce programme.
Les années (`debut`, `plein`, valeurs entières entre 1990 et 2100) sont écartées : +10 % n'a pas de sens pour elles.
Résultats bruts : `sorties/c1_<commun|tondelier|melenchon>.json`.

Règle de la roadmap : un paramètre qui pèse se source ; s'il n'y a pas de source, il devient une décision écrite
(statut DECISION, à valider par Adrien). Une valeur choisie à l'intérieur d'une fourchette publiée garde le statut
HYPOTHESE avec un champ `source: "Encadrement : …"`, comme le reste du dépôt.

## Paramètres communs (77 variantes, 71 sans effet mesurable)

| Paramètre | Valeur | +10 % : déficit 2037 / 2050 | Suite donnée |
|---|---|---|---|
| `macro.tendance` | 0,4 / 0,7 / 1 / 1 % | −0,11 / −0,69 | Encadré : COR, rapport de juin 2026 (0,4 / 0,7 / 1,0 %) |
| `macro.annees_taux_long_terme` | 6 ans | −0,04 / −0,14 | Encadré : durée de vie moyenne de la dette négociable 8 ans et 184 jours fin 2025 (AFT) ; 6 ans reste prudent |
| `budget_etat.inflation_2026_2030` | 7,4 % | −0,02 / −0,08 | Encadré : 1,8 % en 2027 au PLF 2027 ; 1,018⁴ = 1,074 |
| `ministeres.elasticite_eleves_etudiants` | 0,5 | −0,01 / −0,06 | **Décision à écrire** (pas de source : choix prudent déjà motivé dans la note) |
| `unites.deflateur_2026` | 1,5 % | ≈ 0 | Encadré : déflateur du PIB 2026 prévu à 1,5 % (prévisions de septembre 2026) |
| `budget_etat.cas_pensions_2026` | 50,4 Md€ | ≈ 0 | Sans enjeu |

Hors ces six, aucun paramètre commun sans source ne déplace le déficit de plus de 0,001 point.

## Tondelier et Mélenchon

Tous leurs paramètres sans source sont des chiffrages de mesures, dont la note donne le calcul. Aucun ne déplace le
déficit de plus de 0,03 point pour 10 % : Tondelier, 3 au-dessus de 0,01 point (le plus lourd, la part de la marge
absorbée par la hausse du SMIC, +0,01 / +0,03) ; Mélenchon, 10 au-dessus de 0,01 point (le plus lourd, le grand âge,
+0,02 / +0,05). Rien à ajouter : c'est de l'estimation documentée, pas une hypothèse cachée.

## Suite donnée (13/11/2026, soir, décisions d'Adrien)

- Les paramètres « à écrire en décisions » passent au statut DECISION, le motif en tête de leur note
  (« DÉCISION du 13/11/2026 (C1) : … »).
- Collectivités : périmètre de toutes les administrations publiques locales, celui du déficit au sens de Maastricht.
  17,8 Md€ en 2024 (Insee Première n° 2106), répartis entre les deux blocs : 6,521 et 11,279
  (statut SOURCE).
- Apprentissage : les 8 Md€ sont le coût de la formation des apprentis, repris par l'Éducation nationale dans le
  programme. Le bon repère est donc le budget de l'alternance de France compétences : 8,2 Md€ en 2026 (budget
  initial), dont 6,9 Md€ pour les contrats d'apprentissage ; 7,3 Md€ pour l'apprentissage au budget rectificatif.
  La valeur reste à 8 Md€, avec cet encadrement. Les aides à l'embauche (2,0 Md€ en 2027) et la rémunération des
  apprentis n'en font pas partie.
