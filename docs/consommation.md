# Consommation : volumes, TVA en retour et marges (roadmap 3.1)

Ajouté le 03/12/2026 (branche `consommation`). Code : `moteur/consommation.py` ; paramètres : `consommation_prix.*`
(`parametres/commun/economie.yaml`) ; tests : `tests/test_consommation.py`.

## Ce que fait le module
Une mesure marquée `prix:` change le prix payé par les ménages. Avant, le moteur ne chiffrait que le coût statique
(volumes fixes). Trois effets s'ajoutent, avec la même règle pour tous les programmes :

1. **Volume** : q = − élasticité × répercussion × (τ1 − τ0)/(1 + τ0). L'élasticité passe linéairement du court terme au
   long terme en `delai_annees` (5 ans).
2. **TVA en retour** : M × τ1/(τ1 − τ0) × q (M : montant statique, négatif pour une baisse ; nulle si le nouveau taux
   est 0). Ligne « TVA en retour : volumes achetés qui changent ».
3. **Marges des entreprises** : la part de la baisse non répercutée (1 − répercussion) reste aux entreprises, qui paient
   l'IS dessus (taux effectif d'`entreprises.retour_is_charges`). Ligne « impôt sur les sociétés : baisse de TVA gardée
   dans les marges ».
4. **Prix bloqué** (annotation `baisse_relative`, `part_fiscale_apres`) : la baisse du prix payé donne un volume en plus ;
   recette en plus = − M × élasticité × k (k : fiscalité par litre après le blocage rapportée au prix du statu quo).

Une hausse de prix prend l'élasticité du scénario miroir (règle commune : on reste prudent). Le chiffre d'affaires du
secteur (hors taxe) est donné par `consommation.chiffre_affaires`.

Pas d'effet de revenu ni d'emploi dans le module : le pouvoir d'achat gagné est déjà dans l'impulsion de demande
(instrument « consommation », `moteur/offre.py`).

## Sources et statut
- Élasticités de l'énergie : Labandeira, Labeaga et López-Otero (2017, *Energy Policy* 102, tableau 4) : −0,22 à court
  terme, −0,60 à −0,65 à long terme (HYPOTHESE encadrée).
- Répercussion : Benedek, De Mooij, Keen et Wingender (2015, FMI WP/15/214) : ≈ 100 % pour le taux normal, ≈ 30 % pour
  les taux réduits. Benzarti, Carloni, Harju et Kosonen (NBER WP 23849) trouvent des prix qui réagissent environ deux fois
  plus aux hausses qu'aux baisses : les deux études divergent sur l'asymétrie.
- Produits de première nécessité : pas de source vérifiée (HYPOTHESE, 0 en crise).
- Fiscalité par litre après le blocage (k = 0,37) : HYPOTHESE (≈ 0,65 € de taxes pour un prix de 1,75 €).

## Mesures annotées
RN-FIS-01 (TVA énergie à 5,5 %), RN-FIS-02 (TVA à 0 % sur les produits de base, τ0 moyen 7,9 % : 25 Md€ à 5,5 % et
5 Md€ à 20 %), PCF-FIS-06 (idem), PCF-FIS-07 (carburant bloqué à 1,50 €, baisse de 14,3 % du prix payé).
À faire : taxes spécifiques (accises, ZEM-FIS-01b), hausses de TVA (REC-40, RET-ENE-02b), puis le module entreprises.

## Résultats (médian, Md€ par an)
| Mesure | Coût statique 2029 | TVA en retour 2029 → 2040 | IS sur marges |
|---|---|---|---|
| RN-FIS-01 | −12,0 | +0,17 → +0,38 | 0 (répercussion 100 %) |
| RN-FIS-02 | −2,5 | 0 | +0,35 |
| PCF-FIS-06 | −2,0 | 0 | +0,28 |
| PCF-FIS-07 | −8,0 | +0,8 → +1,85 | 0 |

## Limites
- Les sorties publiées (comparaison_*.csv, micro, incertitude) ne sont pas régénérées : le calcul complet prend plusieurs
  heures. Tant que ce n'est pas fait, `tests/test_sorties.py` échoue sur la branche.
- La répercussion de 30 % rend l'impulsion de demande (qui compte tout le gain) un peu forte pour les taux zéro.
- La micro (OpenFisca) garde des volumes fixes : à aligner.

## Micro : TVA induite par le revenu disponible (03/12/2026)
`Base.tva_induite` (`outils/openfisca_mesures.py`) applique la fonction de consommation du moteur au niveau de vie de
chaque ménage (puis × unités de consommation) et prend la variation hors taxe au taux moyen de TVA. Colonne
`tva_induite_ensemble_md` dans `sorties/micro/<programme>_deciles.csv` (à la prochaine régénération de la micro).

Premier rapprochement (médian ; micro : année 2026, statique ; macro : 2032, lignes « effet macro » et « effet d'offre »
× part de la TVA dans les recettes, 13,5 %) :

| Programme | TVA induite micro (Md€) | TVA implicite macro (Md€) |
|---|---|---|
| Mélenchon | 7,9 | 10,2 |
| Zemmour | 7,2 | 3,3 |
| Arthaud | 6,8 | 4,7 |
| Lisnard | 5,7 | 5,1 |
| Roussel | 4,5 | 7,9 |
| Attal | 2,4 | 1,6 |
| Le Pen | 1,7 | 0,9 |
| Glucksmann | 1,5 | 4,7 |
| Philippe | 0,5 | 0,1 |
| Retailleau | −0,3 | 0,3 |
| Tondelier | −1,0 | 3,9 |

Écarts de plus de 2 Md€ : Zemmour, Roussel, Glucksmann, Tondelier (le moteur compte une TVA positive, la micro une
TVA négative ou faible). Les deux mesures ne couvrent pas le même périmètre (la macro mêle demande et offre). Bertrand non calculé.

## Micro des entreprises, premier lot (03/12/2026)
`python -m outils.entreprises_consommation [programme …]` → `sorties/micro_entreprises_consommation.csv` : pour chaque
mesure `prix:`, variation en 2032 (médian) du chiffre d'affaires hors taxe, de l'excédent brut et de l'IS par secteur
(Ésane) et par taille (MIC, PME, GE/ETI) de la population d'entreprises. Le chiffre d'affaires est réparti selon
`consommation_prix.repartition_secteurs` (HYPOTHESE) puis au prorata du chiffre d'affaires ; l'EBE suit le taux d'EBE de
la cellule, plus les marges gardées quand la baisse de TVA n'est pas répercutée ; l'IS suit le taux marginal.

Exemples (Md€, 2032, médian) : RN-FIS-01 : +5,6 de chiffre d'affaires, dont 2,8 dans la grande industrie et les ETI de
l'énergie, +0,5 d'EBE, +0,07 d'IS. RN-FIS-02 : +1,8 d'EBE (la part non répercutée), +0,37 d'IS, dont 0,27 dans les GE/ETI :
le macro donnait +0,35 (même ordre). PCF-FIS-07 : pas de chiffre d'affaires calculé (prix bloqué).
Limites : pas d'emploi (compté par le canal de demande), pas d'investissement (deuxième lot), énergie en partie importée
(valeur ajoutée nationale surestimée), correspondance produits/secteurs approchée.

## Micro des entreprises, deuxième lot : investissement (03/12/2026)
`python -m outils.entreprises_comportement [programme]` → `sorties/micro_entreprises_comportement.csv`. Pour les mesures
d'impôt sur les bénéfices, chaque entreprise voit son coût du capital (1 − τz)/(1 − τ) baisser selon son taux marginal
(réduit, normal, ou zéro si déficitaire) et investit en plus : élasticité du moteur (`macro.elasticite_invest`) ×
coefficient de taille (élasticités relatives de `entreprises_tailles.csv`, normalisées à 1 en moyenne) × baisse du coût.
Lisnard, IS à 20 % (médian, par an à plein effet) : micro +1,75 Md€ d'investissement contre +2,13 Md€ pour le moteur
(−18 %) : le moteur applique le taux normal à toute la baisse, alors que beaucoup d'entreprises sont au taux réduit ou
déficitaires. 72 % de l'investissement en plus vient des grandes entreprises et des ETI.

## Réconciliation entreprises, ménages, macro et micro (03/12/2026)
`python -m outils.reconciliation [programme]` → `sorties/reconciliation_<programme>.csv` (2032, médian, Md€).
Lisnard :

| Bloc | Poste | Md€ |
|---|---|---|
| A | Impôts des entreprises en moins, vu par la macro (instrument capital_entreprises, avec retour d'IS) | 23,6 |
| A | Idem, vu par la micro (toutes mesures) | 34,3 |
| B | Vers les ménages : salaires / prix / actionnaires (total) | 3,1 / 7,3 / 13,1 (23,6) |
| C | Gain de niveau de vie direct des ménages (micro OpenFisca) | 90,6 |
| D | TVA induite par l'effet direct (micro) | 5,7 |
| D | TVA induite par les flux venus des entreprises (déciles superposés) | 1,7 |
| D | TVA induite totale (micro) | 7,4 |
| D | TVA implicite de la macro | 5,1 |

Lecture : l'écart de 10,6 Md€ en A vient du classement : −13,7 Md€ d'impôts de production assis sur la masse salariale
(LIS-FIS-01) sont à l'instrument « cout_travail » (effet par l'emploi, pas par l'incidence), et l'IS à 20 % vaut −8,3 Md€
dans le moteur (part variable de 0 à 5 points laissée aux collectivités) contre −13,2 Md€ en micro (part locale non
comptée). L'identité B = A (macro) tient. En D, la macro compte 2,4 Md€ de TVA de moins que la micro (−32 %).

## TVA de la consommation, calée sur la micro (03/12/2026, dans le moteur)
Décision d'Adrien du 03/12/2026 : le moteur garde la dynamique de la macro et prend le niveau de la TVA induite à la micro
(pas de moyenne des deux : voir l'échange du jour, effets de bord d'une moyenne).
- `outils/micro_tva.py` → `parametres/donnees/micro_tva_2026.csv` : par programme, TVA induite micro (effet direct OpenFisca
  + flux venus des entreprises) ÷ TVA implicite de la macro (part de la TVA dans les recettes × effets macro), médian 2032,
  facteur borné à [0,5 ; 2].
- `moteur/consommation.tva_calee_micro` ajoute la ligne « Effet macro : TVA de la consommation, calée sur la micro » =
  (facteur − 1) × TVA implicite des lignes d'effet macro et d'offre. Le PIB ne change pas ; seule la TVA est recalée.
  Appliquée par ProgrammeSimple et par Tondelier. Les programmes sans entrée (Bertrand) n'ont pas de ligne.

| Programme | TVA micro | TVA macro | Facteur | Solde 2037 (médian, % du PIB) |
|---|---|---|---|---|
| Arthaud | 6,5 | 4,7 | 1,38 | |
| Attal | 2,5 | 1,6 | 1,55 | |
| Glucksmann | 1,2 | 4,7 | 0,50 (borné) | |
| Le Pen | 2,4 | 0,9 | 2,00 (borné) | −8,58 → −8,52 |
| Lisnard | 7,4 | 5,1 | 1,47 | −8,25 → −8,14 |
| Mélenchon | 6,6 | 10,2 | 0,64 | −17,10 → −17,22 |
| Philippe | 1,2 | 0,1 | 2,00 (borné) | |
| Retailleau | 0,2 | 0,3 | 0,55 | |
| Roussel | 4,1 | 7,9 | 0,52 | |
| Tondelier | −1,8 | 3,9 | 0,50 (borné) | −8,19 → −8,23 |
| Zemmour | 7,2 | 3,3 | 2,00 (borné) | −8,47 → −8,29 |

Limites : le facteur est calé à 2032 au médian et appliqué à tous les scénarios et toutes les années ; les bornes cachent
de forts désaccords (Tondelier : la micro voit une TVA négative, la macro positive ; Zemmour et Le Pen : micro 2 à 2,5 fois
plus haute) ; la micro superpose des déciles de revenu et de niveau de vie.
Sorties à régénérer (comparateur, Monte Carlo, micro, manifeste) : plusieurs heures, pas encore lancé.

## Améliorations de la micro (branche `consommation-v2`, 03/12/2026)
Faites pendant la première régénération complète, sans OpenFisca (mémoire occupée) : codées et testées sur des données
synthétiques (`tests/test_flux_menages.py`, `tests/test_consommation.py`), à valider sur OpenFisca après la régénération.

| # | Point | État |
|---|---|---|
| 1 | Poids par décile (personnes, unités de consommation) | Fait : colonnes `personnes_millions` et `uc_millions` dans les déciles de la micro ; `Base.deciles_tva` les utilise |
| 2 | Déciles incohérents (revenu / niveau de vie) | Fait en code : `outils/flux_menages.py` et `Base.flux_entreprises` répartissent salaires, dividendes et consommation sur les ménages de la micro puis les classent par niveau de vie ; à lancer |
| 3 | Consommation par décile et par poste (BDF 2017) | À faire : la courbe de consommation reste un coefficient et un exposant ; les clés BDF servent déjà à répartir le gain des mesures de prix |
| 4 | Épargne et prix dans la micro | À préciser : la fonction de consommation contient déjà une épargne implicite (exposant 0,79 : 50 à 80 % du gain consommé selon le décile) ; il manque le volume des mesures de prix dans la micro |
| 5 | Population d'entreprises sur données individuelles | À faire (données non disponibles) |
| 6 | Emploi et salaires dans la micro des entreprises | À faire |
| 7 | TVA induite année par année | Fait côté moteur : `micro_tva_annees.csv` (programme, scénario, année, facteur), prioritaire sur le facteur constant ; à produire avec la micro vieillie |
| 8 | Facteur de calage borné, constant | Fait côté moteur (voir 7) ; le fichier annuel n'est pas encore produit |
