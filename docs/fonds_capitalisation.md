# Fonds de capitalisation dans la macro et la micro (03/12/2026)

Décision d'Adrien : les programmes qui proposent une capitalisation et dont les versements au fonds sont estimés portent le fonds
dans la macro et dans la micro : Philippe (PHI-RET-05), Retailleau (RET-RET-02), Le Pen et Zemmour (lecture commune du 16/11),
Lisnard (fonds public amorcé par la désindexation). Exclus : Attal (capitalisation non chiffrée) ; Bertrand, hors comparateur, suit la
même règle. Les fonds restent hors du déficit (administrations publiques), sauf celui de Lisnard, public.

## Règle commune de la macro (`moteur/capital.fonds_investi`, branchée dans `moteur/offre.effets`)

- Versements investis dans le capital des entreprises, moins la part qui remplace de l'épargne volontaire
  (`consommation.eviction_epargne_volontaire`, Chetty et al. 2014).
- Le fonds réinvestit son rendement financier : K_t = K_(t−1) × (1 + r) + versements_t, avec r = `fonds_capitalisation.rendement_financier`
  (3,2 % au médian, HYPOTHESE). L'usure est remplacée par la part brute du rendement.
- PIB en plus = K × (rendement net du capital + usure), avec le dividende de productivité des autres effets de capital.
- Philippe : le versement de l'État garde 100 % de son effet en capital ; le candidat n'a pas annoncé qu'il serait financé par l'emprunt, et
  le coût de la dette passe par les intérêts et l'écart de taux (décision d'Adrien).
- Les cotisations obligatoires du privé (Retailleau, Le Pen, Zemmour) baissent aussi la consommation de la part qui ne remplace pas de
  l'épargne volontaire (clé physique `demande_md`, demande sans solde).

## Lisnard : fonds public

L'économie de la désindexation alimente un fonds public qui achète des actifs : la dette brute ne baisse pas (poste « participations »
négatif), le fonds touche son rendement financier (recette publique, réinvestie), et la macro n'investit que la part qui devient
de l'épargne nationale, le poids de demande des retraites (0,6).

## Micro

`outils/export_droits_fonds.py` → `sorties/micro_droits_fonds.csv` : droits accumulés par décile en 2037 et 2050 (versements capitalisés à
la même règle de rendement, répartis selon les salariés du privé de chaque décile). Pas de revenu disponible changé : des droits, pas un
revenu de l'année. Lisnard n'a pas de droits individuels (fonds collectif).

## Ordres de grandeur (médian, PIB en plus en 2050)

Philippe 21,6 Md€ ; Retailleau, Le Pen, Zemmour 9,8 ; Lisnard 39. À présenter comme un effet haut, puisque le rendement réinvesti
s'accumule sur trente ans et que le modèle ne regarde pas si l'épargne qui alimente le fonds est nouvelle ou déplacée.

## Limites connues (relecture indépendante du 03/12)

Pas de part investie à l'étranger ; tout le PIB du fonds compté en productivité (le dividende au solde est probablement surestimé) ;
`tva_calee_micro` multiplie aussi la ligne d'offre du fonds, et le facteur de Retailleau a été calé avant le fonds
(`parametres/donnees/micro_tva_2026.csv` à régénérer) ; droits répartis sur tous les salariés du privé, alors que Retailleau, Le Pen et
Zemmour ne couvrent que les entrants.

## Sortie du capital et rendement décroissant (04/12/2026)

Le capital n'est plus un stock qui s'accumule seul : les rentes sont versées à partir de 64 ans, sur 20 ans (`fonds_capitalisation.liquidation`,
HYPOTHÈSE) ; le fonds des « tous les salariés » (Philippe) liquide ses lots de 1 à 44 ans, ceux des nouveaux entrants (Retailleau, Le Pen, Zemmour)
44 ans après la première cotisation ; la réserve de Lisnard, publique, n'a pas de sortie. Le rendement baisse avec le capital accumulé :
f = (1 + K / (capital des SNF × PIB))^(part du capital − 1), avec un capital des SNF à 2,2 fois le PIB (Insee Première n°2135) et une part du capital
de 0,32 (taux de marge des SNF, Insee). Les droits par décile sont les droits acquis avant sorties et rendements décroissants.
