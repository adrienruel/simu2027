# Contre-budget LFI 2026 : montants annoncés et indicateur ⚠ (03/12/2026)

**Source.** Groupe parlementaire La France insoumise, « Budget 2026 pour une bifurcation écologique et sociale » (24/10/2025, 68 pages). Transcription : `programmes/melenchon/contre_budget_2026-10-24.csv` (143 lignes chiffrées, Md€, page du document, mesure du modèle rapprochée).

**Pourquoi le document de 2026.** Le contre-budget pour 2027 n'est pas publié : la presse rapporte un « budget rectificatif » présenté le 14/10/2026 (106,4 Md€ de recettes, 81,7 Md€ de dépenses), dont le chiffrage officiel est annoncé pour début 2027. Adrien a décidé (03/12/2026) de s'en tenir au document de 2026. Les montants de presse (Zucman 15, ISF climatique 10, succession 20, flat tax 9…) ne sont pas repris : ils ne figurent dans aucun document que nous ayons lu, et ils diffèrent des lignes de 2026 (Zucman 20, ISF 15, héritage 10, flat tax 2,7).

**Contrôle de la transcription.** Recettes 183,5 Md€ (document : 183,6), pertes de recettes 4,5 (4,5), dépenses 167,8 (167,9). Les économies chiffrées ligne à ligne font 10,1 Md€ contre 15,4 au tableau : le reste (sortie progressive du nucléaire, neutralités) n'est pas détaillé dans le document. Test : `tests/test_melenchon.py::test_contre_budget_lfi_2026_transcrit_et_tags`.

## Mesures étiquetées (champ `annonce`, année 2026, page du document)

| Mesure du modèle | Annoncé (Md€) | Estimé, médian | Rapport | Indicateur |
|---|---|---|---|---|
| LFI-REC-05 ISF renforcé (p. 61) | 15 | 3,5 | 4,3 | rouge |
| LFI-REC-06 Taxe Zucman 2 % (p. 61) | 20 | 8,0 | 2,5 | orange |
| LFI-REC-07 Successions (p. 61) | 10 | 1,5 | 6,7 | rouge |
| LFI-REC-10 Impôt universel (« taxe Zucman sur les multinationales », p. 62) | 26 | 3,0 | 8,7 | rouge |
| LFI-REC-11 IS progressif (« IS majoré des très grandes entreprises », p. 62) | 5 | 0,5 | 10 | rouge |
| LFI-REC-14 Taxe sur les transactions financières et rachats d'actions (3 + 1, p. 62) | 4 | 2,0 | 2,0 | orange |
| LFI-REC-16 Nouvel impôt à la place de la CVAE (« CVAE rétablie », p. 63) | 11 | 7,0 | 1,6 | orange |
| LFI-REC-09 Autres niches fiscales (p. 62) | 3 | 2,0 | 1,5 | orange |
| LFI-REC-20 Heures supplémentaires (« socialisation », p. 62) | 3,3 | 2,2 | 1,5 | orange |
| LFI-REC-15 CIR (redimensionné, p. 62) | 3 | 7,3 | 0,4 | aucun |
| LFI-REC-17 Taxe d'habitation (p. 63) | 8 | 6,5 | 1,2 | aucun |
| LFI-REC-23 Niches de l'aérien (p. 62) | 3 | 2,3 | 1,3 | aucun |
| LFI-REC-24 Taxe kilométrique (p. 63) | 1,75 | 1,5 | 1,2 | aucun |

## Lectures et limites

- Les montants du document sont ceux de la première année d'un budget 2026 ; certaines lignes « monteraient en charge ». Le modèle compare à plein effet : le rapport est donc plutôt favorable à l'annonce, pas défavorable.
- Rapprochements discutables : l'« impôt universel » du programme est lu comme la « taxe Zucman sur les multinationales » du contre-budget (le document les lie, p. 60) ; l'IS progressif du programme comme l'« IS majoré » ; la CVAE « remplacée » du programme comme la CVAE « rétablie ». Un autre rapprochement changerait le rapport, pas le chiffre estimé.
- Non rapprochées (pas de ligne comparable dans le modèle, ou estimation composée) : flat tax (2,7 ; montant calculé par le moteur), impôt sur le revenu et CSG en 14 tranches (5,5 ; deux lignes du modèle), fraude (2 ; canal commun), exit tax (comptée dans Zucman), dividendes à 10 % (6), cotisations sociales (exonérations patronales 8, dividendes 15,5, surcotisation 6, +0,25 point 3,2), Dutreil (3,5), tonnage (0,8), CFE/TFPB (3,35 et 3,75), plafonds des redevances (3), versement mobilité (3), billets d'avion (1), redevances sur l'eau.
- Les dépenses annoncées ne sont pas comparées : l'indicateur ne vise que les économies et les recettes surestimées.
- Le contre-budget annonce aussi des effets macro (+2 points de PIB dès la fin de la première année, chômage −1 point, déficit réduit de 27 Md€ en 2026, modèle FR-BDF de la Banque de France). Ils ne sont pas repris ni vérifiés ici.

## Traçabilité

`annonce` ne sert qu'à l'indicateur (aucun calcul ne le lit) : il rejoint les champs documentaires de `outils/trace.py`. L'empreinte des paramètres du dépôt avant et après l'ajout est identique (995c250d15b55247 avec la nouvelle définition), les 116 sorties ont donc été ré-estampillées sans être recalculées, puis `outils.export_comparaison` a été relancé pour les colonnes `alerte`, `annonce_md` et `estime_md`. Seuil : le rapport est arrondi à 9 décimales avant comparaison (3,3 / 2,2 valait 1,4999…).
