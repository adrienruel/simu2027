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
