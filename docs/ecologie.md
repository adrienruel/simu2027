# Émissions et empreinte carbone (5 novembre 2026)

Code : `moteur/ecologie/emissions.py` ; paramètres : `parametres/commun/ecologie.yaml` ; option
`ecologie_options.emissions_activite` ; tests : `tests/test_ecologie.py`. Conception d'ensemble (six
familles d'indicateurs) : `claude/Ecologie_indicateurs.md` (projet).

Décision d'Adrien du 05/11/2026 : la baisse des émissions dépend de l'activité économique, du progrès technique et de
la part de l'économie importée, au lieu d'un taux fixe (`carbone.baisse_tendancielle_emissions`, −1,9 % par an).

## Le modèle

**Émissions territoriales, par secteur** (Citepa, Secten 2026 : 359 Mt hors UTCATF en 2025) :

    émissions = émissions 2025 × population × (revenu par habitant)^élasticité × intensité

- élasticité au revenu par secteur (hypothèse) : industrie 1, énergie 0,7, transports 0,5, déchets 0,3, bâtiments
  0,2, agriculture 0 ;
- intensité : −2,2 % par an dans le prudent, soit −1,9 % par an d'émissions avec la croissance du prudent, le rythme
  de 2024-2025 ; crise −1,8 %, médian −2,5 %, optimiste −2,8 % ; prudent pour tous avant 2029 ;
- l'activité est celle du statu quo ou celle d'un programme (son PIB) : la différence est l'**effet de l'activité**,
  publié à part. Une récession baisse les émissions ; ce n'est pas une politique climatique.

**Empreinte** (SDES, 2024 : 563 Mt, dont 284 importées) = part domestique (279 Mt en 2024, suit les émissions
territoriales) + émissions importées (suivent le PIB, la part importée — stable dans le statu quo, commune à tous —
et l'intensité des pays fournisseurs, −1 % par an dans le prudent). Une **relocalisation** (`relocalisation_mt`)
retire des émissions importées et en ajoute moins à l'industrie (70 % dans le prudent).

**Réponse au prix du carbone** (transports et bâtiments, périmètre de l'ETS2) : facteur de long terme
(1 + 0,35 × (prix du programme / prix du statu quo − 1))^−0,6, atteint par ajustement partiel (35 % de l'écart
refermé chaque année, rapport court terme / long terme de la méta-analyse de Labandeira et al., 2017). Prix du
statu quo : composante carbone gelée (37 € de 2026) + ETS2 à partir de 2028 (54 €).

**Budgets carbone** : décret n° 2026-636 (SNBC-3) : 342 Mt par an en 2024-2028, 262 en 2029-2033, 194 en 2034-2038,
puis ligne droite jusqu'à 80 Mt en 2050 (hypothèse, SNBC-2).

## Tondelier : effets en tonnes (05/11/2026)

`programmes/tondelier/parametres.yaml`, groupe `tondelier_ecologie` : dix mesures, chacune estimée par scénario avec
sa méthode et ses sources (Anah, DGAC, évaluation du Deutschlandticket, ADEME pour le fonds chaleur, T&E pour les
voitures de fonction, SNCF pour le report modal, The Shift Project pour l'agriculture, RTE pour la sortie du
nucléaire). Profil commun : `moteur/ecologie/emissions.profil` (montée, extinction quand le statu quo rattrape la
mesure, réduction au rythme de la décarbonation du statu quo). Hypothèse de gaz fossile en secours pendant la sortie
du nucléaire (+4 Mt dans le prudent vers 2047) validée par Adrien.

## Comparateur

`outils/export_comparaison.py` écrit `sorties/comparaison_ecologie.csv` : émissions territoriales et empreinte
(totales et par habitant), émissions importées, statu quo, effet de l'activité, effet des mesures, plafond SNBC,
dépassement cumulé depuis 2029, émissions par secteur ; statut « simule ».

## Limites

- Intensité commune à tous les secteurs, faute de série sectorielle sourcée ; à remplacer par les tendances de
  Secten par secteur.
- Industrie et énergie (ETS1) : pas de réponse à un prix national.
- Puits de carbone, sols, énergie importée, air, investissement climat : étapes suivantes (`claude/Ecologie_indicateurs.md`).
- La population par habitant est celle du statu quo (l'effet d'un programme sur les naissances n'y est pas).

## Tondelier : mesures oubliées (05/11/2026, question d'Adrien)

**Fonds vert** renforcé (rénovation des bâtiments publics ; zéro dans le prudent
faute de tonnes publiées) et **plan vélo** (Cnam et al., 2025 : 250 000 t de potentiel). Non chiffrés faute de
montant : fonds souverain « livret industrie » et « France Verte 2040 ». Biodiversité (1 Md€) : effet sur les puits de
carbone, pas encore modélisé.


## Importations : elles suivent la consommation des ménages (05/11/2026, décision d'Adrien)

Les émissions importées suivaient le PIB. Elles suivent désormais la consommation des ménages : écart de PIB avec le
statu quo, moins ce qui ne va pas à la consommation (contexte `pib_hors_consommation`, commun à tous les programmes).
Tondelier : son écart de PIB (multiplicateur)
est compté en entier comme consommation, faute de décomposition ; sa part d'investissement public le surestime un peu.
Les émissions territoriales, elles, suivent toujours le PIB (la production émet, qu'elle soit consommée ou investie).

## Phase 2 : les cinq derniers programmes (11/11/2026)

Même méthode que Tondelier (`emissions.profil`), lue pour tous les programmes simples par
`ProgrammeSimple.mesures_ecologie` (groupe `<nom>_ecologie` ; Mélenchon y passe aussi). Règle de prudence : dans le
prudent, l'effet favorable au climat est le plus faible et l'effet défavorable le plus fort.

| Programme | Mesures en tonnes | Effet des mesures, 2037 (prudent / médian, Mt) |
|---|---|---|
| Glucksmann | MaPrimeRénov' (+1,2 Md€), écoles, Ticket climat, transport rural, niches des transports, fonds chaleur, agriculture | −2,1 / −4,2 |
| Philippe | Électrique d'occasion, fret ferroviaire, capture du carbone | −1,2 / −1,9 |
| Attal | Rénovation, leasing et E85, aides au carburant (+) | −0,1 / −0,2 |
| Retailleau | MaPrimeRénov' supprimée, passoires de nouveau louables, fin du soutien aux renouvelables | +2,2 / +1,3 |
| Lisnard | Fin du soutien aux renouvelables, ZFE supprimées, bonus-malus au lieu des interdictions de louer | +1,7 / +0,9 |

Les nouveaux réacteurs (Attal, Philippe, Retailleau, Lisnard, Glucksmann) n'ont pas d'effet compté avant 2050 : ils
arrivent tard et l'électricité est déjà décarbonée à ≈ 95 % ; leur effet passe par l'électrification, que le modèle
ne relie pas encore à l'offre électrique. Les objectifs sans moyens (loi Climat de Glucksmann, plan « Messmer II »
d'Attal, sortie du gaz et du pétrole) ne sont pas comptés.

**Tonnes laissées à zéro, sourcées** : rénovation des bâtiments publics (Fonds vert de Tondelier, bâti scolaire de
Mélenchon) sur une règle commune, ≈ 0,05 t évitée par an pour 1 000 € (Banque des territoires, ADEME), au lieu de zéro
en prudent et du rendement du fonds chaleur (0,42 t) en médian : Tondelier −0,18 Mt en prudent (au lieu de 0) et
−0,3 en médian (au lieu de −3) ; Mélenchon −0,53 et −0,88 (au lieu de 0 et −1,5).
