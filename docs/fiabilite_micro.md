# Fiabilité de la micro et règle de recalage (29/11/2026)

Décisions d'Adrien du 29/11/2026. Outil : `outils/fiabilite_micro.py` (sortie `sorties/fiabilite_micro.csv`).

## Classement des mesures de la micro (115 mesures)

- **Barème** (46) : un barème appliqué à des revenus calés (impôt sur le revenu, CSG, cotisations, prestations,
  minima, SMIC). La micro fait foi au médian si elle passe le test.
- **Attribut imputé** (13, plus le minimum de pension) : nationalité, durée au RSA, âge de départ et statut des
  seniors, carrière lue sur le montant de la pension. Le moteur fait foi ; la micro contrôle.
- **Montant réparti** (56) : la micro répartit un montant du moteur (patrimoine, consommation, cotisations
  employeur, heures supplémentaires, jeunes enfants, assurance chômage, pensions calées). Rien à tester.

## Test

Bootstrap des ménages (400 tirages avec remise, poids gardés) : intervalle à 90 % du coût statique de chaque barème.
Sans recalage des poids, le bruit est un peu surestimé (test prudent). Seuil : demi-largeur de 10 %. 36 barèmes
passent, 9 sont trop bruités (moins de 1 600 ménages touchés, souvent quelques centaines), 1 est trop petit.

## Masses de 2026

Micro contre comptes : RSA 10,7 Md€ (13,5), aides au logement 14,9 (16,7), prime d'activité 11,5 (10,5), AAH 15,0
(14,6), impôt sur le revenu 120,6 (104 : niches absentes de la population). Chaque composante d'une mesure est
multipliée par masse officielle / masse micro avant la comparaison. Ce calage rapproche la micro du moteur pour la
garantie d'autonomie de Tondelier (4,8 → 6,1 Md€, moteur 6,0), l'APL +10 % (1,5 → 1,6, moteur 1,7) et les mesures
d'impôt sur le revenu (LFI-REC-01, PHI-FIS-02, REC-13, REC-20/21).

## Hiérarchie

Chiffrage officiel publié (Voies et moyens, étude d'impact, Drees) > micro corrigée des masses > moteur. Restent au
moteur ou à l'officiel : LIS-SOC-01 (Voies et moyens), RET-04 de Tondelier (part de la Drees), COT-04 (périmètre),
PCF-FIS-03 (lecture), les conditions de résidence (étude d'impact), LFI-RET-03 (carrières imputées), LFI-RET-04 (la
micro suppose un recours complet à l'ASPA, prestation existante).

## Recalés au médian (autres scénarios à la même proportion)

LFI-PRE-01 33,5 Md€ (recours complet, décision d'Adrien), LFI-PRE-02 13,7, LFI-REC-02 5,7, PHI-SOC-01 7,7,
PCF-LOG-02 0,8, PCF-RET-03 24,8, PRE-12 3,0, PRE-13 3,8, REC-11 8,8.
