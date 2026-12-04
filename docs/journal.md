# Journal des décisions et des écarts

Les entrées du 28 au 30 octobre 2026 et celles qui ne concernaient que le programme de test retiré le 20/11/2026 ont été retirées le 02/12/2026 ; elles restent dans l'historique git.

## 4 novembre 2026 — Dépenses des ministères par règle

Demande d'Adrien du 30/10 : chaque mission suit sa règle (croissance et public servi, PIB, ou prix). Détail :
docs/ministeres.md. Mesures de l'ancien système classées en « retraites ». Prudent 2073 sans règle 5,17 → 4,53 %.

## 4 novembre 2026 — Scénario sans réforme (statu quo projeté)

Première étape de la feuille de route multi-programmes (demande d'Adrien). `moteur/statu_quo.py`, paramètres communs
`parametres/commun/statu_quo.yaml`, détail dans docs/statu_quo.md. Système actuel à législation constante (PLF 2027),
mêmes hypothèses communes que les programmes, aucun paramètre de programme (test avec un programme vide). Retraites de
toutes les générations, érosion relative calée sur le COR 2070 (0,46 % par an) ; contrôles hors calage : 2045 et
variantes de productivité du COR à 0,2 point près. Résultat (prudent) : déficit 5,6 % en 2029, 8,6 % en 2037, dette
au-dessus de 200 % vers 2045 (trajectoire divergente : déficit primaire de 2 % et taux au-dessus de la croissance).
Écart du programme (solde primaire sans sa règle) : +0,6 point en 2029, +2,8 en 2037, +2,1 en 2050 ; à confirmer par
le test « programme vide = statu quo » (étape 2). Aucun résultat du programme n'est changé.

DÉCISIONS d'Adrien (4 novembre 2026) : le statu quo garde le PLF 2027 comme point de départ provisoire (pas encore
voté ; à actualiser avec la loi votée) ; la trajectoire des dépenses de santé est gardée telle quelle.

## 4 novembre 2026 — Noyau commun : un programme = statu quo + mesures

`moteur/noyau.py` (demande d'Adrien, étape 2 de la feuille de route) : la comptabilité 2029-2073 de tous les
programmes passe par le même calcul (blocs du statu quo + mesures du programme, puis intérêts, dette, déficit). Le
statu quo est le programme vide.

## 4 novembre 2026 — Recettes du statu quo impôt par impôt ; périmètres alignés

Question d'Adrien : le statu quo refait-il toute la fiscalité actuelle ? Non (un agrégat) : désormais, recettes impôt
par impôt (niveau du PLF 2027, répartition de l'ancienne reconstitution des recettes de 2024, à 0,27 % de l'Insee), chacune avec son
assiette (masse salariale, pensions, PIB, décès).

DÉCISIONS d'Adrien (4 novembre 2026) : le fonds reste hors des administrations publiques ; priorité au chiffrage complet
du statu quo avant de refaire le programme (feuille de route dans docs/statu_quo.md). Premier contrôle : les
prélèvements sur les salaires calculés par OpenFisca recoupent la répartition des recettes (privé −0,6 %, public −2,8 %).

## 4 novembre 2026 — Statu quo : prélèvements sur les pensions par OpenFisca

`outils/openfisca_retraites.py` (table OpenFisca-France 176.1.10, législation 2026, personnes seules et couples) et
`statu_quo.prelevements_retraites` : 51,2 Md€ en 2029, comme la répartition des recettes (−0,1 %). Option
`statu_quo.baremes_retraites` (prix par défaut, législation constante ; salaires : −0,7 point de PIB de recettes en
2073), à trancher par Adrien.

## 4 novembre 2026 — Statu quo : TVA par source de revenu ; barèmes des retraités sur les prix

DÉCISION d'Adrien : `statu_quo.baremes_retraites` = prix (loi actuelle). `statu_quo.tva` : TVA des salariés et agents
(revenus OpenFisca), des retraités (pension nette OpenFisca, chaque année), des inactifs et étudiants, et non
déductible ; le calcul explique 91 % de la TVA de départ (calage 1,10). TVA 7,21 % du PIB en 2029, 7,34 % en 2073.

## 4 novembre 2026 — Statu quo : IS, impôts de production, CVAE en extinction

IS (70,3) et impôts de production (75,3, Md€ de 2024) séparés. Législation en vigueur : CVAE de 0,28 % (2027) à 0,09 %
(2029), supprimée en 2030 (≈ 3 Md€). Contribution exceptionnelle des grandes entreprises : versée en 2026, sans effet
après. Statu quo prudent 2029 : 5,6 % de déficit (inchangé à 0,1 point près).

## 4 novembre 2026 — Statu quo : prestations sourcées

Famille (34,7 Md€, REPSS 2023), aides au logement (16,7, compte du logement 2025), RSA (13,5, DREES et Sénat) et prime
d'activité (10,5, Sénat) remplacent les parts encadrées de la DREES (le reste de ces risques, action sociale et
crèches, passe dans « autres », qui suit les salaires). Prime d'activité à législation constante : barème OpenFisca
fixe face aux salaires qui montent (−52 % par personne en emploi en 2073). Statu quo prudent : 8,8 % en 2037.

## 4 novembre 2026 — Statu quo : dépenses de l'État, des collectivités et reste

Le bloc « autres » (377 Md€ en reste) est découpé : missions de l'État 2026 hors CAS Pensions et hors ce que d'autres
blocs comptent déjà (prime d'activité, AAH, aides au logement, régimes de retraite, transferts aux collectivités, part
de l'investissement), chacune selon la règle de moteur/depenses/ministeres.py (210 Md€) ; défense hors pensions et
contribution à l'UE, au PIB (88) ; collectivités hors RSA, autonomie et investissement (230) ; reste 106 Md€. Prudent :
8,9 % en 2037.

## 4 novembre 2026 — Statu quo : validation

Contrôles contre le COR (retraites, calage et hors calage), la Commission européenne (retraites 2070 : 13,6 % avec une
démographie plus ancienne, contre 15,3 %), le HCFP (dette fin 2028 125 %, intérêts 2029 102 Md€), la Cour des comptes
(déficit primaire et dette qui monte) ; tests ajoutés. Tableau de bord du statu quo publié.

DÉCISION d'Adrien (4 novembre 2026) : les prestations du statu quo (famille, logement, RSA, prime d'activité, AAH)
suivent les salaires, pas les prix. Prudent : solde primaire −5,1 % du PIB en 2060 (−4,3 sur les prix), déficit 19,4 %
en 2050 (18,1).

## 4 novembre 2026 — Statu quo : cellules de salariés (même méthode que le programme)

Question d'Adrien : le statu quo suit-il la méthode des cohortes ? Retraités : oui (génération par génération) ;
salariés : non jusqu'ici (nombre × salaire moyen). `statu_quo.cellules_salaries` : cellules par âge et tranche de
salaire comme moteur/cohortes.py, prélèvements et TVA par OpenFisca. Effet faible (prudent 2050 : 19,4 %, inchangé à
0,1 point ; optimiste +0,2 point), mais méthode identique des deux côtés.

## 4 novembre 2026 — Comparateur des programmes

- `outils/export_comparaison.py` : trajectoires, écarts au statu quo par grand poste (dont intérêts et effet du PIB
  sur les ratios, pour que la somme retrouve l'écart de déficit) et mesures, pour tous les programmes de
  `noyau.programmes_disponibles()` (statu quo + chaque dossier `programmes/<nom>/`). Un nouveau programme n'a qu'à
  définir `libelle`.
- Tableau de bord « Comparateur des programmes » (claude.ai) sur ces trois fichiers : relancer l'export et remplacer
  les fichiers à chaque nouveau chiffrage.

## 5 novembre 2026 — Relecture indépendante n° 3 (corrections)

Relecture par un agent sans historique du projet (constats complets : `docs/relecture.md`, section du 5 novembre).
Corrigé :
- **Prime de taux liée à la dette bornée et commune** (C1, I4). Sans borne, le statu quo atteignait 79 % de taux
  apparent et 14 000 % de dette/PIB en 2073 (prudent), et les programmes qui se désendettent obtenaient des taux réels
  négatifs. Désormais : prime bornée dans [−0,8 ; +4] points (`macro.prime_dette_bornes`) ; référence = dette/PIB du
  statu quo en 2029, commune à tous ; ratio = dette/PIB publiée de l'année précédente, calculé par le noyau seul (le
  contexte `pib_prime` fourni par le programme est supprimé) ; une dette négative compte pour zéro ; la baisse totale
  (prime + `baisse_spread` du programme) ne dépasse pas l'écart OAT − Bund. Même définition dans `macro.py` : le pont
  noyau = moteur du programme reste exact (test_noyau).
- **Défense comptée deux fois de 2026 à 2027** (I1) : le bloc part du PLF 2027 (63,4 Md€ hors pensions,
  `statu_quo.defense_2027_courants`) et non de 2026 ; la hausse vers la loi de programmation part de ce niveau
  (8,8 Md€ au lieu de 13,9). Le statu quo perd environ 5 Md€ de dépense fictive, que le programme comptait comme une
  économie en retirant « autres ».
- **TVA des transferts du statu quo** revalorisée comme les prestations (salaires) au lieu des prix.

Effet (déficit, % du PIB, prudent) : statu quo 2037 9,90 → 9,65, 2050 21,67 → 20,75.

Non corrigé, à trancher : `macro.part_pib_tendanciel_au_solde` (10 % du PIB en plus au solde, sans source : C2),
santé indexée sur le salaire par tête (I2), scénario de crise du statu quo meilleur que le prudent jusqu'en 2045 (I3),
architecture « mesures seules » pour les autres programmes (C3).

## 5 novembre 2026 — Décisions d'Adrien sur la relecture (points 1 à 4)

- **Santé (point 2) : surplus financé par les produits nocifs.** Le surplus de dépenses de santé au-delà d'une part
  constante du PIB est couvert, avec un an de décalage, par une accise supplémentaire sur le tabac, l'alcool et les
  produits sucrés et ultra-transformés (`moteur/sante.accise_produits_nocifs`, `sante_produits_nocifs.*`). La hausse
  de prix réduit le volume taxé (fuite hors réseau comprise) et la consommation ; la baisse de consommation réduit les
  soins avec délai. Plafonds de hausse de prix : tabac +100 %, alcool +50 %, sucrés +30 %. Prudent 2073 : surplus
  102 Md€, recette 47 Md€, soins évités 5 Md€, **50 Md€ non couverts** (les plafonds sont atteints vers 2058) ;
  médian : 12 Md€ non couverts.
- **Crise (point 3).** Productivité 0,4 % (bas des variantes du COR), chômage +2 points durables en trois ans
  (`chomage.hausse_crise`), taux de marché +0,5 point (`macro.ecart_taux_scenario`), pour le statu quo et les
  programmes. Test : déficit du statu quo rangé crise ≥ prudent ≥ médian ≥ optimiste chaque année.
- **Économies saisies (point 4).** Règle commune (`moteur/mesures.py`) : une économie saisie en montant n'est retenue
  qu'avec au moins deux sources indépendantes (colonne `sources`), jamais le programme ou une déclaration de candidat ;
  sinon elle compte pour zéro et est listée comme écartée. Taux de réalisation par scénario (crise 50 %, prudent 60 %,
  médian 80 %, optimiste 95 %). Aucune des 16 économies saisies du programme n'a encore ses sources : **22,5 Md€ à
  plein effet écartés** jusqu'au sourçage. Restent hors de la règle pour l'instant : les coupes de missions
  (`economies_missions.coupes`) et la décomposition des collectivités.

Déficit du programme (prudent) : 2037 3,01 → 3,18 % ; 2050 3,49 → 3,46 % ; 2073 3,24 → 3,08 %. Médian 2050 : 0,21 →
0,88 % ; optimiste 2050 : −1,75 → −0,81 %. Crise 2050 : 4,39 → 8,95 %.

## 5 novembre 2026 — Économies sourcées ou estimées, antidépresseurs

- **Les 16 économies saisies du programme** sont passées en « estimation » (`mesures_economies.csv`, colonnes
  `sources`, `methode`, `estimation_<scénario>`) : aucune n'avait deux sources indépendantes qui chiffrent la mesure
  telle qu'écrite ; chacune a maintenant ses sources pour les bases et une estimation propre par scénario (décision
  d'Adrien : « s'il n'y a pas de source, estimation prudente / médiane / optimiste »). Total à plein effet : crise
  9,7 Md€, prudent 12,3, médian 17,6, optimiste 22,5, contre 22,5 saisis. Écarts les plus nets : cabinets de conseil
  (0,05 Md€ en prudent contre 0,5 saisis : l'État y dépense environ 0,1 Md€ par an), aide médicale d'État (0 en
  prudent, d'après le rapport Évin-Stefanini), collectivités (5 au lieu de 8), effets sur les caisses de sécurité
  sociale et les achats. Les estimations portent déjà leur taux de réalisation.
- Les estimations du médian et de l'optimiste passent au solde par l'écart au prudent (`mesures.ecart_scenario`,
  canal « tendance_et_ecole » du moteur du programme).
- **Antidépresseurs** (décision d'Adrien) : reste à charge hors dépression modérée à sévère et prescription recentrée
  sur les recommandations de la HAS (2017). Estimation : crise −0,05 Md€, prudent 0, médian 0,1, optimiste 0,2. Le
  médicament coûte peu, les complémentaires reprennent une partie du reste à charge, et la baisse de l'usage dans la
  dépression légère suppose plus de psychothérapie ; un sous-traitement des dépressions modérées coûterait en arrêts de
  travail. Base de remboursement à sourcer (Medic'AM, classe N06A). Ligne au poste santé.
- Comparateur des programmes (claude.ai) mis à jour avec l'export du jour.

Déficit du programme (prudent) : 2037 3,01 % ; 2050 3,08 % ; 2073 2,67 %. Médian 2050 0,31 % ; crise 2050 7,65 %.

Corrigé en relançant les tests : le dividende de croissance est mesuré sans l'accise sur les produits nocifs (plafonnée,
donc non linéaire), qui rendait les effets des mesures non additifs (écart de 26 Md€ en 2050, 5,5 après) ; le choc de
chômage et de taux de la crise démarre après le point de départ commun de 2029.

## 5 novembre 2026 — Émissions et empreinte carbone (branche `ecologie-emissions`)

- Décision d'Adrien : la baisse des émissions suit l'activité, le progrès technique et la part importée
  (`moteur/ecologie/emissions.py`, `docs/ecologie.md`), au lieu du taux fixe de −1,9 % par an.
- **Erreur trouvée** : la recette carbone ne faisait répondre l'assiette au prix qu'à partir du prix de 2029 ; le saut
  depuis le prix du statu quo n'érodait jamais l'assiette. Recette et émissions partagent désormais la même équation
  (option `ecologie_options.emissions_activite`). Déficit publié du prudent : 2037 3,01 → 3,39 % ; 2050 3,08 → 3,72 %.
- Comparateur : `sorties/comparaison_ecologie.csv`.
- Décisions d'Adrien du 05/11/2026 (après-midi) : correction de la recette carbone validée et fusionnée dans `main` ;
  hypothèse de gaz en secours pendant la sortie du nucléaire de Tondelier validée ; les quatre mesures de Tondelier
  estimées à zéro faute de source (ferroviaire, agriculture, voitures de fonction, renouvelables) sont sourcées.

## 6 novembre 2026 (soir) — Programme Mélenchon (L'Avenir en commun, 5e édition)

- Livre de 224 pages transmis par Adrien et lu en entier ; fiche de 215 mesures, citations vérifiées page par page
  (`programmes/melenchon/mesures.yaml`, 0 erreur) ; chiffrage dans `parametres.yaml`, méthode et arbitrages dans
  `docs/melenchon.md`. Le livre ne chiffre rien : chaque montant est estimé par le modèle.
- Nouvelle brique `bibliotheque.baisse_age_legal_detail` : baisse de l'âge légal selon un calendrier de profils de
  départ (retrouve à l'euro près le retour à 62 ans de Tondelier, test).
- Résultat (prudent) : −4,7 points de PIB de solde en 2029, −9,7 en 2032, −11,6 en 2037 ; déficit 2037 28,1 % contre
  9,7 % au statu quo (optimiste : 18,9 contre 8,2).

## 7 novembre 2026 — Mélenchon : émissions et sensibilités

- Remarque d'Adrien : le résumé du comparateur était partisan et oubliait l'écologie. Résumé réécrit ; treize mesures
  écologiques chiffrées en tonnes (`melenchon_ecologie`) : −8,6 Mt en 2037 dans le prudent, −17 dans le médian, du
  même ordre que Tondelier.
- Sensibilités (`docs/melenchon.md`) : lectures ambiguës et hypothèses communes bougent le solde de 2037 d'un point
  au plus sur douze. Incohérence trouvée, à valider : le multiplicateur ne passe pas au scénario miroir pour une
  relance (l'éviction et l'offre le font). Piste des crèches écartée (Insee Analyses n° 55, 2020).
- Décision d'Adrien du 07/11/2026 : multiplicateur en miroir pour une relance, pour tous les programmes
  (`programme_simple.multiplicateur`, Tondelier compris) ; test `test_multiplicateur_en_miroir_pour_une_relance`.
  Effets surtout en crise et en optimiste (tableau dans `docs/melenchon.md`).

## 11 novembre 2026 — Phase 1 de la roadmap : fiabiliser

- **Régression complète** : 380 tests passent ; le seul échec (`test_chomeurs_seniors_ajoutes`, moteur d'Écologie
  de droite) est antérieur à ces corrections et corrigé dans le commit deec27a (chômeurs seniors stables après la
  montée en charge, avec l'âge légal réel des générations).
- **Contrôle COR 2045 : cause trouvée.** `ancien_systeme.pension_nouveaux_relative` = 0,935 (nouveaux retraités
  rapportés à la moyenne de tous les retraités, DREES) appliqué contre un stock de pensions uniforme : la pension
  moyenne baissait mécaniquement de 6,5 % pendant le remplacement du stock (2029-2050). Avec 1,0 (noria quasi nulle
  depuis 2017, DREES) et l'érosion recalée sur 2070 (0,36 → 0,595 %) : 2030 14,09 %, 2045 14,24 %, variantes de
  productivité inchangées, sans calage sur 2045. Tolérance du test ramenée de 0,4 à 0,15 point.
- **Seniors** : `seniors.part_concernee` 0,4 → 0,42, recalé sur le nouveau calcul (retour de 64 à 62 ans :
  ≈ 1,11 million de non-retraités à plein effet ; 0,42 en garde ≈ 470 000, comme l'étude d'impact de 2023). La
  proposition de la relecture (0,9 à 1) supposait des pensions recalées sur 0,47 million de retraités : non retenue.
- **Points du rapport appliqués** : postes de Philippe sur la règle commune (120 000 / 200 000 / 250 000 / 250 000,
  plafonnés aux 250 000 annoncés) ; enseignants de Glucksmann sur la même assiette que Philippe (35 Md€ bruts,
  coefficient 1,9 : 4,6 à 6,7 Md€ au lieu de 3,5 à 5) ; embauches d'Arthaud avec un `fp_taux` par versant (0,47
  hôpitaux et transports, CNRACL ; 0,50 éducation) au lieu de 0,57.

## 11 novembre 2026 — Phase 2 de la roadmap : combler les trous de chiffrage

- **Émissions des cinq derniers programmes** (Glucksmann, Attal, Philippe, Retailleau, Lisnard) : groupes
  `<nom>_ecologie`, lus par `ProgrammeSimple.mesures_ecologie` (Mélenchon y passe aussi, résultats inchangés).
  Tableau dans docs/ecologie.md.
- **Tonnes à zéro sourcées** : bâtiments publics de Tondelier et de Mélenchon, règle commune de 0,05 t par an pour
  1 000 € de rénovation.
- **Retailleau, capitalisation obligatoire** (RET-RET-02) : 1 % du brut des entrants depuis 2028, moitié salarié,
  moitié employeur, plafond de 40 € par mois ; fonds hors des administrations publiques ; au budget, la part des
  employeurs publics (0,2 Md€ en 2037) ; emplois perdus par le canal d'offre (≈ 5 600 en 2037, 20 000 en 2050).
- **Attal et Lisnard, caisses de retraite** : la lecture à droits inchangés, caisses compensées par l'État, est
  vérifiée et écrite ; la compensation est interne aux administrations publiques.
- **Tondelier, taxe sur les bouteilles en plastique** (REC-46), absente des paramètres : estimée à 0,1 / 0,15 /
  0,25 / 0,35 Md€ ; recette sans dépense affectée, donc sans coût à financer.
- **Éducation et recherche** : canal d'offre de long terme (docs/offre.md), instruments `education` et `recherche`
  sur les mesures concernées de huit programmes.

## 11 novembre 2026 — Phase 3 : candidats manquants, Rassemblement national

- Liste des candidats absents du comparateur : docs/candidats_manquants.md (votons-2027.fr ; programmes-2027.fr
  inaccessible depuis l'outil).
- **Le Pen (RN), chiffrage partiel** : `programmes/le_pen/`, docs/le_pen.md. Contre-budget du 6/10/2026 non publié :
  sources de seconde main. Aucune économie annoncée reprise ; obstacles juridiques documentés (Union européenne,
  priorité nationale). Prudent 2037 : déficit 13,0 % (statu quo 9,5 %), émissions +8 Mt.
- Comparateur : données de l'artifact non modifiables par l'outil tant qu'il est public ; fichiers téléversés.
- **Roussel (PCF)** : `programmes/roussel/`, docs/roussel.md. Programme 2027 non publié : discours de 2025-2026.
  Nouveau dans le noyau : PIB hors emploi (`pib_en_plus`) pour les heures perdues des 32 heures. Prudent 2037 :
  déficit 29,6 % (statu quo 9,5 %), solde primaire −9,1 points, PIB −4,5 %.

## 12 novembre 2026 (suite) — Canaux déclarés, ouverts à tous les programmes

Critique : un programme était seul à compter des effets propres hors du tronc commun (fraude à la TVA, productivité,
adoption de l'IA, niveau des élèves, baisse de l'écart de taux) et une règle de trajectoire.
DÉCISION d'Adrien : **ouvrir à tous**.

- `moteur/canaux_declares.py` : tout programme peut déclarer ces cinq canaux et une règle de trajectoire dans le
  groupe `<nom>_canaux` de son parametres.yaml. Canal absent : zéro. Nom de canal inconnu : erreur. Chaque valeur
  porte statut et source, comme tout paramètre.
- Le PIB en plus rapporte la part des recettes dans le PIB du statu quo (règle du canal d'offre commun) ; Écologie de
  droite garde son dividende de croissance calculé sur son propre budget (écart de convention à garder en tête).
- Règle de trajectoire déclarée : cible, dernière année, scénarios, leviers (capacité en part du PIB, sur les recettes
  ou sur un bloc de dépenses) ; c'est la règle du noyau. `ProgrammeSimple.entrees` et `Tondelier.entrees` la passent au
  noyau, qui publie alors le programme avec et sans règle.
- Ces effets sont publiés sous le nom « Canal déclaré : … » (nature « effet_macro »), hors multiplicateur.
- Aucun programme ne déclare de canal à ce jour : les résultats des autres candidats sont inchangés (testé). Chiffrer
  ces canaux pour chacun reste à faire, programme par programme, avec ses sources.
- Tests : `tests/test_canaux_declares.py` (sans canal rien ne change, canal inconnu refusé, chaque canal, règle
  déclarée avec scénario sans règle égal au programme sans la règle).

## 12 novembre 2026 (suite) — Canaux déclarés pour les autres programmes : barème commun (IA, école)

DÉCISION d'Adrien : ajouter les canaux pour tous les programmes. Règle appliquée, mécanique pour rester neutre : un
programme reçoit un canal dès qu'une de ses mesures porte sur le même objet, **à une valeur commune**, quelle que soit
l'ampleur de la mesure (statut HYPOTHÈSE, mesure citée dans la note du paramètre).

| Canal | Valeur (crise / prudent / médian / optimiste) | Programmes |
|---|---|---|
| Adoption de l'IA | 0 / 5 % / 10 % / 43 % du gain de l'IA | Attal, Glucksmann, Lisnard, Philippe, Retailleau, Zemmour |
| École (niveau des élèves) | 0 / 0 / 0 / 0,1 écart-type, à partir de 2045 | Arthaud, Attal, Glucksmann, Le Pen, Lisnard, Mélenchon, Philippe, Retailleau, Roussel, Tondelier |

Recettes en plus en 2050 : 0,6 Md€ au prudent, 5,3 au médian, 42,7 à l'optimiste (IA et école) ; école seule : 1,0 Md€
à l'optimiste en 2050, 25,5 en 2073. Rien dans le scénario de crise.

**Non déclarés, et pourquoi** :
- fraude : Le Pen, Mélenchon, Roussel, Tondelier et Zemmour ont déjà leur mesure de lutte contre la fraude, à
  l'estimation commune ; ajouter le canal la compterait deux fois. Les autres programmes n'ont pas de mesure ;
- baisse de l'écart de taux : annoncer une règle d'or (Attal, Bertrand, Le Pen, Philippe, Retailleau) ne suffit pas à
  la justifier quand le déficit simulé du programme reste au-dessus du statu quo ; il faut un critère sur le résultat,
  à décider ;
- règle de trajectoire : ces mêmes programmes annoncent une cible, mais pas les leviers (quel impôt, quelle dépense) ;
  les inventer reviendrait à saisir une économie annoncée, ce que la règle commune interdit.

Limite du barème : il ne distingue pas un plan de 200 Md€ d'une mesure non chiffrée. À affiner mesure par mesure.

## 12 novembre 2026 (suite) — Arbitrages d'Adrien sur l'équité entre programmes

Réponses d'Adrien aux huit questions ouvertes :
1. **Productivité** (arbitrage laissé à Claude) : aucun autre programme pour l'instant. Elle reste propre à Écologie de
   droite et signalée comme telle : dire quels programmes ont un ensemble de réformes structurelles qui la justifie
   est un jugement politique, sans critère mécanique. Le canal reste ouvert (`<nom>_canaux.productivite`).
2. **Baisse de l'écart de taux : sur le résultat, pour tous** (`noyau.baisse_ecart_taux`). Chaque année où le déficit du
   programme est sous celui du statu quo compte pour une année de crédibilité ; la baisse (macro.baisse_spread :
   0 en crise et au prudent, 20 points de base au médian, 40 à l'optimiste) est entière au bout de 8 années acquises.
   Deux passages par scénario (le premier donne les années acquises). Une année acquise ne se perd pas (limite).
   Au médian, 2073 : Bertrand, Philippe, Retailleau 20 pb, Tondelier 5 pb ; à l'optimiste : Attal, Bertrand, Lisnard,
   Philippe, Retailleau, Tondelier, Zemmour 40 pb. Aucune baisse : Arthaud, Glucksmann, Le Pen, Mélenchon, Roussel.
3. **Règle de trajectoire** : pas de règle pour un programme tant qu'il ne nomme pas ses leviers.
4. **Liste des programmes par canal** (IA, école) : Adrien donnera ses corrections.
5. **Seuil de la hausse de la déduction de l'IS** : inchangé (déficit de l'année avant les leviers de la règle).
6. **Registre par scénario** : plus tard.
7. **Statu quo après 2050** : laissé en l'état.
8. **Sorties du comparateur** : régénérées.

## 12 novembre 2026 (suite) — Gains de productivité : barème commun des réformes de structure

Demande d'Adrien : évaluer les gains de productivité « de la manière la plus juste », pour tous.

- Source unique : Égert et Gal (2017), OCDE, document de travail n° 1354 (cadre de quantification des réformes) :
  effet d'une réforme typique observée sur le PIB par habitant. Marchés de produits (ETCR −0,31) : +0,72 % à 5 ans,
  +1,02 % à 10 ans, +2,09 % à long terme. Protection de l'emploi (EPL −0,30) : +0,22 %, +0,57 %, +1,83 % (trois
  quarts retenus : part hors emploi). Les autres domaines du cadre passent déjà ailleurs (canal d'offre commun,
  mesures d'emploi, IS, retraites, SMIC, recherche, éducation). Ouverture commerciale (compétence européenne) et
  logement (absent du cadre) : non comptés.
- `moteur/reformes_structurelles.py` et `macro.reformes_structurelles` (paramètres communs) ; canal déclaré
  `reformes_structurelles` ({pmr, epl, debut}) ; grille 1 / 0,5 / 0,25, signe négatif pour réglementer ou nationaliser,
  plafond ±2. Scénarios : crise 0, prudent moitié de l'effet à 10 ans, médian effet à 10 ans puis moitié du chemin vers
  le long terme (atteint à 25 ans), optimiste complet ; scénario miroir pour une réglementation.
- Compteurs (pmr / epl) : Lisnard 1,75 / 1 ; Philippe 1,25 / 0 ; Attal 1 / 0,5 ;
  Zemmour 0,75 / 0 ; Retailleau 0,5 / 0,75 ; Bertrand 0 ; Le Pen −0,25 / 0 ; Glucksmann −0,5 / 0 ; Tondelier −1 / 0 ;
  Mélenchon −2 / −0,5 ; Roussel −2 / 0 ; Arthaud −2 / −2. Mesures citées dans la note de chaque paramètre.
- Point 4 (liste des canaux) : remarque d'Adrien vérifiée, Zemmour parle de l'école (ZEM-EDU-01, 02, 04) : canal école
  ajouté. Tous les programmes qui ont le canal IA ont maintenant le canal école.
- Test : `tests/test_canaux_declares.py::test_reformes_structurelles_bareme`.

## 12 novembre 2026 (suite) — Seconde relecture neutre : trois corrections

Rapport : docs/relecture_neutre_2_rapport.md. DÉCISIONS d'Adrien : appliquer la même règle à tous les programmes pour
les gains de productivité (point 1) ; restreindre le barème des réformes de structure au champ de l'OCDE (point 2).
Les autres points du rapport attendent ses arbitrages.

**1. Dividende de productivité commun** (`statu_quo.dividende_productivite`). Un PIB en plus dû à la productivité
rapportait la part des recettes dans le PIB (52 %), alors que dans le statu quo les dépenses indexées sur les salaires
montent avec lui. Calcul : productivité du statu quo relevée de 1 % en dix ans, écart de solde primaire rapporté à
l'écart de PIB : ≈ 25 % en 2030, 12,5 % en 2037, 10 % en 2050, presque rien en 2073 (même chose dans les quatre
scénarios). Appliqué à tous : canaux déclarés (réformes de structure, IA, école) et part hors emploi des instruments de
productivité du canal d'offre (capital des entreprises et des ménages, successions, investissement public, éducation,
recherche). Inchangés : les gains d'emploi et d'heures, le multiplicateur. Limite : un seul profil de gain pour tous.

**2. Barème restreint au champ de l'OCDE** (docs/reformes_structurelles.md). Marchés de produits : électricité, gaz,
télécommunications, poste, rail, aérien, fret routier ; protection de l'emploi : licenciement des contrats réguliers.
Normes, simplification, commande publique, banques, autoroutes, aéroports, audiovisuel, santé, logement, commerce :
hors champ pour tous. Compteurs (pmr / epl) : Arthaud −2 / −1 ; Roussel −1,5 / 0 ; Mélenchon −1 / −0,5 ; Tondelier
−1 / 0 ; Glucksmann, Le Pen −0,5 / 0 ; Attal −0,5 / 0,5 ; Bertrand, Philippe, Zemmour 0 / 0 ; Retailleau 0 / 0,5 ;
Lisnard 0 / 1. Lectures à confirmer par Adrien : listées dans la note.

**Déficit 2037 (% du PIB), avant → après**

| Programme | Prudent | Médian | Prudent 2050 |
|---|---|---|---|
| Statu quo | 9,50 | 8,37 | 20,57 |
| Bertrand | 9,20 → 9,20 | 7,33 → 7,32 | 19,69 → 19,68 |
| Philippe | 9,34 → 9,93 | 6,26 → 7,44 | 19,73 → 21,61 |
| Retailleau | 9,94 → 10,29 | 7,14 → 7,92 | 21,73 → 22,79 |
| Attal | 10,76 → 11,45 | 7,81 → 9,01 | 24,05 → 26,16 |
| Le Pen | 13,23 → 13,28 | 10,73 → 10,82 | 30,94 → 31,15 |
| Zemmour | 12,96 → 13,31 | 9,63 → 10,37 | 30,10 → 31,06 |
| Lisnard | 12,95 → 13,93 | 9,16 → 10,90 | 29,52 → 32,23 |
| Tondelier | 14,51 → 13,91 | 10,60 → 10,26 | 35,60 → 33,69 |
| Glucksmann | 14,62 → 14,35 | 11,85 → 11,83 | 34,78 → 33,94 |
| Arthaud | 19,92 → 18,06 | 14,05 → 13,21 | 50,66 → 44,53 |
| Mélenchon | 31,52 → 29,63 | 23,05 → 22,30 | 76,87 → 71,37 |
| Roussel | 31,99 → 30,51 | 23,40 → 22,72 | 88,02 → 83,60 |

**À faire** : les résumés « En bref » du comparateur citent encore les anciens chiffres (barème « de l'OCDE », écarts
de PIB) : à réécrire avec les nouvelles sorties.

## 12 novembre 2026 (suite) — Philippe : programme mis à jour sur son site

Lecture des 15 pages thématiques du site (mise à jour du 12/11/2026) : 32 mesures ajoutées à programmes/philippe/
mesures.yaml (123), 7 nouveaux paramètres et 5 paramètres précisés dans parametres.yaml. Détail, effet et points
ouverts : docs/programmes_novembre.md, section « Philippe : programme mis à jour le 12 novembre 2026 ».
Décisions d'Adrien du soir : capitalisation collective chiffrée en dépense (compensation annoncée non reprise), lecture
CSG des heures sup confirmée, allocation familiale unique chiffrée sans coût constant (même section).
Philippe, jours de carence : recalés sur la revue de dépenses IGF-Igas (juillet 2024, 289 M€ pour toute la fonction publique, 112 M€ pour l'État), répartis entre État, collectivités et hôpitaux, plus les arrêts évités dans le privé ; l'ancien paramètre (0,5 Md€ sur l'État seul) était trop haut.

## 12 novembre 2026 (suite) — Annonces des candidats contre le chiffrage retenu

Demande d'Adrien : rendre visible que la règle (on ne reprend jamais les montants annoncés) mesure ce qui est démontré,
pas ce qui est impossible. programmes/annonces.yaml liste les annonces (économies d'ensemble ou recettes de mesures
précises), lu seulement par outils/export_comparaison.py : sorties/comparaison_annonces.csv met en regard, en 2032 et
par scénario, l'annonce et ce que retient le modèle (économies nommées plus enveloppe, ou somme des lignes de la mesure),
l'écart en points de PIB et le déficit si l'annonce était tenue (statique). Aucun résultat du modèle ne change.
Comparateur : phrase de méthode dans l'en-tête et tableau « Ce qu'annoncent les candidats, ce que retient le modèle ».
Remarque d'Adrien : la colonne « déficit si l'annonce était tenue » était statique, sans les effets d'une dépense en
moins sur l'activité (TVA…). Remplacée par une variante complète (moteur/annonces.py, `variante_annonces = True`,
calculée seulement par l'export) : l'écart entre l'annonce et le retenu est ajouté comme des mesures ordinaires
(postes de l'enveloppe pour les économies d'ensemble, profil et instrument de la mesure pour les recettes), qui passent
par le multiplicateur, l'offre et les intérêts. Prudent, 2032 : environ trois quarts de l'écart brut améliorent
vraiment le déficit pour les économies ; un peu plus que l'écart pour les recettes sur le patrimoine (multiplicateur
faible, intérêts en moins). Les autres sorties sont inchangées.

## 12 novembre 2026 (soir) — Phase A de la roadmap : cohérence comptable

Branche `phase-a` : `main` + `arbitrages-equite` (seconde relecture neutre, fusionnée ici), puis les chantiers A1 à A6
et A8 de la roadmap « vers le meilleur moteur possible ». Décisions d'Adrien du 12/11 au soir : A2 (valeur de l'emploi
modulée selon la mesure, emplois des 32 heures au voisinage du SMIC, « le moteur doit simuler des cohortes »), A3
(postes publics au coût des facteurs), A5 (dette en baisse), A6 (rendement du fonds).

- **A1, productivité au noyau** (`statu_quo.dividende_programme`). Le dividende d'un gain de productivité n'est plus
  la moyenne d'un profil type : le noyau relève la productivité du statu quo du profil du programme (réformes, IA,
  école réunies), recalcule recettes et dépenses indexées, et rend (Δ recettes − Δ dépenses) / Δ PIB année par année.
  Canaux déclarés, part productivité du canal d'offre. Sur le profil type, on retrouve exactement l'ancien dividende
  (test).
- **A2, 32 heures** (`ProgrammeSimple.trente_deux_heures`). Les embauches de partage du travail ne rapportent plus que
  l'allocation de chômage évitée (`emploi.allocation_chomeur_evitee`, 9 000 €) : leur production est celle des heures
  rendues, déjà gardée dans le PIB avec ses recettes ; elles n'ajoutent plus de valeur ajoutée au PIB (canal « ** »).
  Les emplois perdus par le coût horaire valent la cellule OpenFisca de leur niveau de salaire
  (`ProgrammeSimple.valeur_emploi_cellule` : prélèvements, TVA, allocation), paramètre `cout_emplois_perdus` de la
  mesure, par défaut 1,3 SMIC (`emploi.cout_emploi_cree_smic`, emplois au voisinage du SMIC) : 20 650 €, la valeur
  d'un emploi des autres canaux (20 000 €). Le SMIC exact (16 200 €) aurait rendu les emplois perdus moins coûteux
  que partout ailleurs dans le modèle. Cohortes : la valeur d'un emploi suit désormais le salaire par emploi
  (`idx["salaire"]`) et non le PIB, qui comptait une seconde fois l'évolution du nombre d'emplois (tous les canaux
  d'emploi des programmes simples, emplois perdus du SMIC d'Arthaud, Glucksmann, Mélenchon, Roussel et Tondelier).
- **A3, postes publics dans le PIB** (`programme_simple.production_non_marchande`). La dépense des postes créés (ou
  supprimés) entre au PIB à son coût au rythme où le multiplicateur s'éteint (même durée, scénario miroir pour une
  hausse) : à long terme le PIB garde le coût des postes, comme en comptabilité nationale. Postes des mesures
  (`postes`), 32 heures dans la fonction publique, et Tondelier (qui ne retirait pas non plus du PIB les emplois privés
  évincés : corrigé avec la même valeur ajoutée que ses emplois perdus).
- **A4, `macro.elasticite_invest`** : 0,24 / 0,30 / 0,335 / 0,37 (crise → optimiste), ordonnée pour une baisse
  d'impôt ; une hausse prend le scénario miroir, dans le canal d'offre.
- **A5, baisse de l'écart de taux** (`noyau.baisse_ecart_taux`) : une année compte quand le ratio de dette baisse, une
  année où il remonte en fait perdre une. Effet : au médian, Bertrand, Philippe, Retailleau et Tondelier perdent la
  baisse qu'ils gagnaient sous le statu quo qui diverge.
- **A8, unités de l'enveloppe** : l'annonce est convertie en points de PIB de 2029 en un seul endroit
  (`unites.annonce_en_points_pib`), euros de 2027 ramenés en 2026, forme « niveau » ou « cumul » (Attal, Bertrand :
  `forme_annonce: cumul`). Plafond seulement : aucun chiffre ne change.

Déficit 2037 (prudent, avant → après la phase A, sorties de `arbitrages-equite` puis de `phase-a`) : Roussel 30,51 →
30,78 ; Arthaud 18,05 → 18,45 ; Mélenchon 29,63 → 29,55 (PIB relevé par les postes) ; Tondelier 13,91 → 13,97 ;
Philippe 10,87 (après sa mise à jour du 12/11) ; les autres à moins de 0,1 point.
Médian : Bertrand 7,32 → 7,67, Philippe 8,33, Retailleau 7,92 → 8,16 (baisse de l'écart de taux perdue).

Tests : `tests/test_coherence_phase_a.py` (un test par chantier) ; test de l'écart de taux adapté au critère absolu.

## 12 novembre 2026 (nuit) — Phase B de la roadmap : B1, B2, B3 (et B8)

Décisions d'Adrien (12/11, 22 h 17) : B1 et B2 validés.

- **B1, barème des réformes de structure** : les lectures (Arthaud EPL, Attal électricité, Tondelier, Le Pen) passent
  en DÉCISION ; tableau des compteurs dans `docs/reformes_structurelles.md`. Aucun chiffre ne change.
- **B8, licenciements d'Arthaud** : déjà réglé par B1 (interdiction des licenciements = 1 cran de protection de
  l'emploi, comme la grille).
- **B2, variante migratoire commune** (`moteur/migrations.py`, canal déclaré `solde_migratoire`). Un programme déclare
  des premiers titres de séjour en moins par an ; variation du solde = titres × part au solde (0,8 / 0,7 / 0,6 / 0,5)
  × réalisation (1 / 0,8 / 0,6 / 0,4), du prudent au plus fort. L'écart de population par âge (profil des immigrés,
  Insee Première n° 1849) passe dans le statu quo (`statu_quo.population`, `_choc_population`), qui recalcule emploi
  (taux d'emploi relatif des immigrés 0,87, Insee 2024), PIB, recettes par cellules et dépenses qui suivent la
  population ; la santé, qui ne dépend pas de la population dans le statu quo, suit ici un profil de dépense par âge
  (`demographie.sante_relative_age`, ordres de grandeur DREES, à remplacer par la table). Ces personnes sortent de la
  population active : elles ne font pas de chômeurs. Sens du résultat : 100 000 entrées nettes de moins par an coûtent
  ≈ 5,8 Md€ au solde en 2037 et 25 Md€ en 2050 au prudent (moins d'actifs ; les dépenses ne baissent qu'en partie,
  les pensions de ces personnes seraient venues après 2060). D'où l'ordre des scénarios (le prudent prend la baisse la
  plus forte).
  Lectures (titres en moins par an, sur 384 230 premiers titres en 2025, DGEF) : Zemmour 266 260 (tout sauf les
  étudiants), Lisnard 336 200 (titres divisés par huit), Philippe 192 100 (divisée par deux), Le Pen 137 400 (familial
  et moitié de l'humanitaire), Retailleau 128 100 (un tiers), Attal 52 300 (un quart du familial et de l'étudiant),
  Bertrand 38 400 (un dixième : niveau des quotas inconnu). À valider par Adrien. Les régularisations (gauche) ne
  changent pas la population : inchangées.
  Limites : enfants des personnes en plus ou en moins non comptés ; salaires au niveau moyen de leur âge (seul
  l'emploi est corrigé, ce qui grossit l'effet) ; défense et investissement suivent le PIB comme dans le statu quo.
- **B3, émissions de Zemmour** (`zemmour_ecologie`), mêmes règles que Le Pen, Arthaud et Retailleau : accise sur les
  carburants (6 Mt à plein effet au prudent), Anah, renouvelables, Ademe (estimation à sourcer) : +7,4 Mt en 2037 au
  prudent.

Déficit 2037 au prudent (après la phase A → après B) : Lisnard 14,00 → 14,77 ; Zemmour 13,36 → 13,96 ; Philippe
10,87 → 11,26 ; Le Pen 13,38 → 13,69 ; Retailleau 10,33 → 10,59 ; Attal 11,50 → 11,61 ; Bertrand 9,21 → 9,28 ; les
autres inchangés. Comparateur : l'écart d'emploi de ces programmes compte des personnes absentes, pas des chômeurs.

Restent dans la phase B : B4 (canal logement commun), B5 (fraude), B6 (IA et école proportionnelles à la mesure), B7
(grille commune des plafonds d'économies).

## 12 novembre 2026 (nuit, suite) — Limites de B2 levées ; B4, B5, B6

Demande d'Adrien (22 h 53) : régler les limites de B2, puis les chantiers sans décision.

- **B2, limites levées** (`moteur/migrations.py`, `statu_quo`) :
  - naissances des personnes en plus ou en moins : ICF du scénario × 1,26 (ICF des femmes nées à l'étranger 2,3
    contre 1,83, Insee Références 2023, fiche 1.8), calendrier par âge de la mère ;
  - salaire relatif 0,91 (salaire médian à temps complet des immigrés de 25 à 49 ans inférieur de 9 %, Insee
    Références 2023, fiche 4.4) : PIB (emploi en équivalent productif) et prélèvements (cellules au coût réduit) ;
  - santé par âge recalée sur la DREES (1 420 € entre 21 et 30 ans, 8 529 € au-delà de 80 ans, pour 2 903 € en
    moyenne) ; statut SOURCE ;
  - la défense ne suit plus la population ;
  - **défaut corrigé** : le statu quo rapporte emploi, PIB et recettes à 2029 ; un écart présent dès 2029 entrait
    dans la base et effaçait l'effet de 2028-2029. Les écarts commencent désormais en 2030.
  Effet de 100 000 entrées nettes de moins par an (prudent) : −5,4 Md€ en 2037, −18,7 Md€ en 2050 (−5,8 et −25
  avant : les enfants en moins coûtent aussi moins).
- **B5, fraude** (`moteur/fraude.py`, canal `fraude`, `fraude.bareme`) : agents de contrôle en plus × 1,1 M€ recouvré
  par agent (11,4 Md€ pour 10 377 ETPT en 2024) × rendement marginal 0,15 / 0,25 / 0,4 / 0,6, plafond 40 % des
  montants de 2024 ; coût des agents ajouté sauf s'il est déjà compté ; renforcement sans chiffre = 2 000 agents
  (rapport Feld, 2026). Tondelier 1 000 agents (programme, p. 63), Mélenchon 5 000, Roussel 8 000 (40 % des 20 000
  postes), Le Pen sans chiffre.
- **B6, IA et école** : l'adoption de l'IA est proportionnelle au budget engagé (`adoption_ia.budget` : barème entier
  pour 1 Md€ par an en plus, 0,25 Md€ pour une mesure sans montant) : Attal 1, Glucksmann 0,5, Philippe 0,4, Zemmour,
  Lisnard et Retailleau 0,25. Canal « école » retiré des dix programmes dont les mesures sont budgétaires : elles
  passent déjà par le canal d'offre de l'éducation, proportionnel à la dépense par élève (double compte). Gardé pour
  Zemmour (réformes d'organisation sans budget).
- **B4, logement** (canal `logement`, `logement_offre.bareme`, mêmes logements que la croisière d'Écologie de
  droite) : intensité × 25 000 / 37 500 / 50 000 / 100 000 logements par an, PIB des chantiers et recettes. Lectures :
  Retailleau +1, Lisnard +0,5, Attal +0,5, Philippe +0,25, Glucksmann −0,25, Mélenchon −0,5, Roussel −0,5. À valider.
- **Pas fait** :
  - B7 (plafonds communs des économies nommées) : demande un arbitrage (relecture n° 2, point 11 : capacité
    trop basse ou lignes trop hautes).

Déficit 2037 au prudent (avant → après) : Retailleau 10,59 → 10,46 ; Attal 11,61 → 11,54 ; Glucksmann 14,39 →
14,44 ; Mélenchon 29,55 → 29,63 ; les autres à moins de 0,05 point.

## 13/11/2026 (fin d'après-midi) — Phase G (performance), phase C3 (recoupements du statu quo)

- **Caches** : tables d'OpenFisca, tables d'offre, fichiers du système actuel lus une fois par processus ; probabilités
  des paires de déciles (copule) en cache. Résultats identiques au centième de milliardième.
- **Registre relevé de l'IA** : il reprend les années sous le seuil de la hausse de la déduction de l'IS du registre
  de base. Sa simulation imbriquée comptait l'IA deux fois (tendance relevée et registre de l'IA recalculé dedans).
- **C3** : `docs/recoupements.md` : retraites conformes au COR de juin 2026 (≤ 0,1 point), déficit conforme au FMI
  (≈ 6 % à moyen terme), dette 4,7 points au-dessus du FMI (point de départ plus récent), dans la fourchette de l'IGF.
- Attribution : la fraude se neutralise par le barème commun (`macro.fraude_controle/agents`), le logement par
  l'intensité du canal commun ; le permis rapide sort du registre ; libellés numérotés tolérés.
- **Tests** : la suite complète passe, `test_attribution` compris, en 11 min 24 s (objectif de la phase G : 15 min).

## 13/11/2026 (soir) — Phase C : C3 fini, C2, C5 commencé, C4 en attente

- **C3** (`docs/recoupements.md`) : retraites (COR 2026 ; Ageing Report 2024, écart expliqué par la fécondité),
  déficit (FMI), dette (FMI, IGF), charge de la dette (Cour des comptes : ≈ 100 Md€ et 3 % du PIB en 2029 ; moteur
  3,35 %), chômage (Banque de France : 8,0 % en 2028 ; moteur 8,3 %), santé (sous la moyenne de l'OCDE jusqu'en 2045,
  au-dessus de l'Ageing Report à long terme ; chiffre santé de la fiche France non trouvé).
- **C2** (`docs/reformes_structurelles.md`) : les six valeurs du barème des réformes de structure sont celles du
  tableau 4 d'Égert et Gal ; la décote de l'EPL (0,75) reste sans source, le texte suggérant plutôt une part hors
  emploi proche de 1.
- **C5** (`docs/backtests.md`, `outils/backtests.py`) : CICE retrouvé (89 000 emplois à 3 ans au médian, 100 000
  dans l'évaluation micro) ; âge légal cohérent mais calé ; restent les 35 heures et le PFU.
- **C4** : aucun chiffrage d'ensemble publié pour 2027 (l'Institut Montaigne l'annonce pour le premier trimestre
  2027 ; l'IFRAP publie un comparateur des propositions, sans chiffrage) : en attente.

## 13/11/2026 (nuit) — Phase C1 : hypothèses sans source classées par poids

- `outils/c1_inventaire.py` : +10 % sur chaque hypothèse sans source, écart de déficit 2037 et 2050 au prudent ;
  les programmes qui lisent leurs paramètres à part (Tondelier, programmes simples) sont perturbés par leur `pt` ;
  les années sont écartées. Résultats dans `docs/sources_c1.md`.
- Communs : quatre paramètres pèsent (productivité, durée de la dette, inflation 2026-2030, élasticité des moyens de
  l'enseignement) ; les trois premiers et le déflateur 2026 sont encadrés (COR, AFT, PLF 2027), le quatrième devient
  une décision à écrire.
- Tondelier, Mélenchon : chiffrages de mesures documentés, aucun au-dessus de 0,03 point pour 10 %.
- Aucune valeur changée : les résultats sont inchangés.

## 13/11/2026 (soir) — C1 : décisions d'Adrien appliquées

- Quatorze hypothèses sans source passent en DECISION, motif en tête de note (liste dans `docs/sources_c1.md`).
- Besoin de financement des collectivités : toutes les administrations publiques locales (17,8 Md€ en 2024, Insee),
  répartis entre les deux blocs ; apprentissage : 8 Md€ encadrés par le budget de l'alternance de France
  compétences (8,2 Md€ en 2026).

## 13/11/2026 (soir) — Plancher du chômage commun

- `moteur/emploi_canaux.plancher_chomage` : à moins d'un point au-dessus du chômage incompressible (3,5 %), les
  emplois en plus d'un programme ont des rendements décroissants, u* = plancher + marge × exp((u − plancher − marge)
  / marge) : même valeur et même pente au raccord, jamais sous le plancher. Les emplois manquants sont retirés des
  canaux positifs au prorata (sauf démographie), de l'emploi et du PIB ; les recettes des effets d'offre suivent.
  Nouveau paramètre `emploi.marge_plancher` (1 point, hypothèse).
- `test_chomage_calcule_chaque_annee` repasse ; `test_hypotheses_communes_sans_mesure_du_programme` admet l'élasticité
  des moyens de l'enseignement (décision de modèle de C1). Suite complète : 366 tests, 10 min 16 s.

## 13/11/2026 (nuit) — Creux du chômage de 2047, C5 fini

- **C5 fini** (`docs/backtests.md`) : 35 heures rejouées avec la mécanique commune des 32 heures (2,0 % de l'emploi
  privé au médian contre 2,2 % pour les 350 000 emplois de la Dares ; prudent 1,0 %, crise négatif ; partiellement
  indépendant) ; PFU : effet sur le PIB négligeable (≤ 0,02 %), comme les évaluations de France Stratégie.

## 14/11/2026 — Phase D : incertitude chiffrée

- `moteur/incertitude.py` réécrit : loi de chaque hypothèse (prudent = 10e centile, médian, optimiste = 90e centile,
  queues bornées par la crise et un pas de plus que l'optimiste), 642 jeux de scénarios tirés (communs et propres aux
  programmes, montants des mesures compris), corrélation par un facteur commun (`incertitude.correlation`, 0,5),
  tirages communs à tous les programmes (z fonction de la graine, du tirage et du nom), calcul dans le scénario
  médian avec règle de trajectoire, deux processus recyclés tous les 10 tirages, tirages écrits au fil de l'eau
  (reprise). Contrôle ρ = 1 au 10e centile : retrouve le prudent à quelques dixièmes.
- 1 000 tirages à ρ = 0,5, 200 à ρ = 0 et à ρ = 1 ; `docs/incertitude.md`, `sorties/comparaison_incertitude.csv`
  (`outils/export_incertitude.py`). Bertrand fait mieux que le statu quo dans presque tous les tirages ; Retailleau
  dans 70 %, Philippe 49 %, Attal 30 % ; les autres presque jamais.
- Robustesse : `anciennes_pensions.recette_nette` ne divise plus par zéro quand aucune personne seule ne paie d'impôt
  (tirage extrême) ; `restitution` lit le nouveau format.

## 14/11/2026 (matin) — Phase D : fourchette, section du comparateur

- Décision d'Adrien : la corrélation entre hypothèses n'a pas de source, on publie la fourchette entre ρ = 0 et ρ = 1
  (`incertitude.correlation` : [0, 1], DECISION) ; plus de calcul à ρ = 0,5. 600 tirages à chaque borne.
- Hypothèses qui pèsent : lues dans les tirages indépendants (ρ = 0), au-delà de 3 écarts types du hasard ; le
  rendement de la recherche (anomalie du calcul à ρ = 0,5) disparaît.
- Comparateur : section dédiée « Incertitude : la fourchette de chaque programme » (graphique des deux bornes par
  programme, tableau, année et grandeur au choix), sans toucher aux graphiques existants.

## 14/11/2026 — Phase E commencée : macro bouclée (E1 à E3, E4 partiel), branche `phase-e`

- `moteur/bouclage.py` : forme réduite annuelle commune (demande, courbe de Phillips, compétitivité-prix, règle de
  Taylor de la BCE au poids de la France dans la zone), calée sur les variantes de Mésange 2017
  (`outils/calibrer_bouclage.py`). `macro.multiplicateur` devient l'effet maximal (deuxième année). Remplace la forme
  linéaire du multiplicateur (`programme_simple.multiplicateur`) et de la production des postes publics (A3).
- Noyau : contextes `inflation_taux` (inflation suivie par les taux : statu quo + w·π) et `taux_marche` (BCE au-delà de
  Fisher, lissé au renouvellement de la dette) ; `taux_bce` publié.
- Prix par les coûts (`bouclage.prix_offre`) : une baisse de cotisations employeurs fait baisser les prix (Mésange).
  Poids de demande du coût du travail 0,4 → 0,13 (banc Mésange).
- Critère de sortie (`outils/banc_mesange.py`, `tests/test_bouclage.py`) : dépense publique à 7 % près ; cotisations
  employeurs à 30 % près ; investissement public manqué la première année (−35 %) ; choc pétrolier à faire (E4).
- Déficit 2037 au prudent : relances améliorées (Mélenchon 29,63 → 26,90, Tondelier 13,98 → 12,79), Écologie de
  droite 4,15 → 4,68. Statu quo inchangé. Détail et décisions à prendre : `docs/bouclage.md`. Option
  `macro.bouclage` (faux : ancien calcul à l'identique).

## 14/11/2026 (fin de matinée) — Phase E : décisions d'Adrien, prime de dette, pensions, balance commerciale

- Décisions d'Adrien (« go », 11 h 28) : les cinq propositions de la phase E validées telles quelles.
- E1 : l'écart de taux de marché au statu quo pèse sur le PIB (`bouclage.prime_demande`, variante de taux de Mésange),
  avec le plancher du chômage commun ; E2 : pensions revalorisées en retard sur les prix ; E4 : balance commerciale
  publiée (calée sur Mésange à 0,08 point près). Choc pétrolier : pas encore (termes de l'échange).
- Attribution : deux canaux de plus (taux et demande, pensions). Tests de mécanique isolés de la rétroaction
  (`test_canaux_declares`, `test_leviers`), comptes exacts mis à jour (`test_noyau`). Suite : 382 tests, 7 min 19 s.
- Déficit 2037 au prudent : Mélenchon 27,34, Tondelier 12,81 ; détail : `docs/bouclage.md`.

## 14/11/2026 (après-midi) — Phase E4 : facture énergétique, choc pétrolier

- `bouclage.facture_energie` : tonnes de CO2 fossile déclarées par les mesures (secteurs énergétiques) × 0,213 Md€ par
  Mt (SDES, Citepa) ; impulsion de demande au poids 0,46 (variante pétrole de Mésange) ; balance commerciale. Tondelier
  passe désormais ses effets physiques au bouclage (ils étaient ajoutés après).
- Banc : choc pétrolier à 30 % près à partir de la deuxième année. Suite : 384 tests, 7 min 41 s. Effet sur les
  déficits ≤ 0,02 point.

## 14/11/2026 (après-midi) — Phase E5 : stock de capital commun

- `moteur/capital.py` : la fiscalité des entreprises du canal d'offre commun passe par un stock de capital avec usure,
  dont chaque euro produit rendement net + usure. L'ancien calcul (PIB × part du capital × capital en plus) comptait
  2,2 fois plus (part du capital appliquée à tout le PIB au lieu de la valeur ajoutée des SNF). Baisse d'IS d'un point
  de PIB : +0,18 % de PIB à long terme (0,41 avant).
- Déficit 2037 au prudent : Lisnard +0,08, Philippe +0,04, Le Pen +0,04 ; Mélenchon −0,06, Tondelier −0,04. Option
  `macro.capital_commun`. Suite : 388 tests, 7 min 38 s.

## 14/11/2026 (après-midi) — Phase E finie : capital public, profils de Mésange, balance courante, emploi (E6)

- Capital public (`capital.capital_public`) : stock avec usure (4 %), effet productif en plus de la demande seulement
  (médian 0,06, Mésange) ; l'ancien canal (0,33 en médian) s'ajoutait à la demande bouclée (double compte).
  Investissement public : effet d'impact de l'accélérateur (`bouclage.investissement_impact`), banc à 6 % près.
- Profils de Mésange par instrument (`bouclage.profils_mesange`) : TVA, CSG, impôt sur le revenu, cotisations
  employeurs ; la forme unique sous-estimait de 40 à 50 % à moyen terme l'effet des impôts des ménages.
- Balance courante (`bouclage.non_residents`, 56 %). Emploi de conjoncture par les profils de Mésange
  (`bouclage.emplois_mesange`) au lieu de la loi d'Okun : retour à l'équilibre pour la dépense.
- `test_offre.test_interrupteur` passé sans les profils. Suite complète : verte. Récapitulatif et effet sur les
  14 trajectoires : `docs/bouclage.md` (réécrit).

## 14/11/2026 (soir) — Phase F1 : population synthétique et premier calage d'OpenFisca

- Décision d'Adrien : base micro = population synthétique calée sur des tableaux publics (remplaçable par l'ERFS).
  `outils/population_synthetique.py` : 20 000 ménages (≈ 43 000 personnes), 50 marges de calage atteintes à 1,3 %
  près ; paramètres dans `parametres/commun/microsimulation.yaml` (nouveau fichier commun).
- `outils/openfisca_population.py` : législation 2026, recours au RSA et à la prime d'activité (Drees 2026).
  Impôt sur le revenu 106,3 Md€ contre 104,0 au PLF (+ 2 %) ; prime d'activité − 9 %, prestations d'entretien
  − 11 %, aides au logement − 21 %, RSA − 44 %, AAH + 9 %. Critère de sortie atteint pour l'IR seulement ; diagnostic
  et pistes (calage sur les effectifs de bénéficiaires) dans `docs/microsimulation.md`.
- `tests/test_microsimulation.py` (5 tests, 37 s).

## 14/11/2026 (soir) — Taux d'emploi rapporté à la population du programme

- Remarque d'Adrien : Lisnard affichait un chômage bas (7,2 % en 2050) mais un taux d'emploi bas (66,3 %, statu quo
  70,1 %). Cause : le taux d'emploi publié (`taux_emploi_18_66`) divisait l'emploi du programme, qui perd les
  immigrés en moins, par la population du statu quo. Le cœur du moteur était cohérent (la variante migratoire
  recalcule déjà le statu quo année par année avec la population du programme) ; seul l'indicateur publié ne l'était pas.
- `migrations.population_programme` : population du programme année par année (projection, naissances, écart
  migratoire). Taux d'emploi et nouveau taux d'activité des 18-66 ans rapportés à elle ; colonne `population_millions`.
  Lisnard 2050 au prudent : taux d'emploi 72,5 %, activité 78,2 % (statu quo 70,1 et 76,3) ; Zemmour 71,9 ;
  Philippe 70,9 ; Le Pen 69,5.

## 14/11/2026 (soir) — Naissances : canal commun à tous les programmes

- Décision d'Adrien : l'effet des mesures sur les naissances s'applique à tous (`moteur/naissances.py`, option
  `demographie.naissances_communes`).
- Soutien monétaire moyen par enfant mineur (mesures du poste famille, ou `enfants: true` pour l'impôt : quotient
  familial déplafonné de Lisnard, crédit d'impôt par enfant de Mélenchon, exonération après une naissance et prêt à
  taux zéro de Philippe) × semi-élasticité commune (1 % pour 100 € par an en prudent) ; mesures d'accueil du jeune
  enfant (`enfants: garde` : Mélenchon, Glucksmann, Philippe, Retailleau) par les places (coût Onape) et l'effet des
  crèches. Aidants de Glucksmann et construction des places de Mélenchon exclus (`enfants: false`).
- La population recalculée (migrations.effets, avec la variante migratoire) porte prestations, école, santé, puis
  l'emploi après 18 ans ; `population_programme` la publie.
- Naissances au prudent : Philippe + 8,5 %, Mélenchon + 8,5 %, Tondelier + 6,5 %, Lisnard + 3,0 %, Glucksmann
  + 1,5 %, Zemmour − 1,6 %. Déficit 2037 : + 0,18 point pour Philippe et Mélenchon, + 0,13 Tondelier, + 0,06 Lisnard.

## 14/11/2026 (soir) — Phase F1 : calage sur les effectifs de bénéficiaires

- Décision d'Adrien : second calage des poids sur les effectifs publiés (Drees, Cnaf), OpenFisca dans la boucle
  (`openfisca_population.indicateurs`). Effectifs atteints ; écarts restants sur les montants moyens : IR + 1 %,
  prestations d'entretien − 8 %, aides au logement − 11 %, RSA − 15 % (cible corrigée : 12,4 Md€ d'allocations, Cnaf),
  prime d'activité + 13 %, AAH + 7 %.
- Recours : forme en puissance 0,2 du montant (écart nombre / montant du non-recours au RSA, Drees).

## 14/11/2026 (soir) — Phase F2-F3 : premier lot de mesures dans OpenFisca

- `programmes/micro_mesures.yaml` et `outils/openfisca_mesures.py` : 23 mesures de 8 programmes codées (impôt sur le
  revenu, CSG, quotient familial, APL, AF, ASF, AAH, RSA, garantie d'autonomie) ; effet statique sur la population
  contre le chiffrage du moteur, et variation du niveau de vie par décile (`sorties/micro_*.csv`).
- Écarts qui mettent en cause le moteur : tranche à 11 % ramenée à 9 % (− 9,3 contre − 4,5), ASF (base de 1,6 Md€
  contre 3,1 à la Cnaf), fin de l'abattement des retraités (+ 5,8 contre + 4,0). Écarts qui mettent en cause la micro :
  garantie au seuil de pauvreté (bas de distribution trop pauvre), capital (pas d'intérêts ni de plus-values).
- Bogue d'OpenFisca 177 trouvé et corrigé localement (`revenus_non_salarie_nets`).

## 14/11/2026 (soir) — Emploi par le gain à travailler (micro) ; Lisnard et Retailleau codés

- `openfisca_mesures` : contrefactuels « sans travail » et élasticités de participation par tranche de salaire ;
  emplois et effet sur le solde par mesure et par programme. Retailleau + 251 000 emplois (+ 3,0 Md€), Lisnard
  + 89 000, Tondelier − 240 000, Mélenchon − 1,05 million (garantie au seuil de pauvreté, taux marginal de 100 %).
  Le canal agrégé du moteur donne 10 à 40 fois moins. Pas encore dans les trajectoires (F4, à décider).
- Distribution de la population : pauvreté 15,4 % (Insee 15,4 %), D9/D1 3,53 (3,5) ; niveaux ≈ 12 % trop bas.
- Garantie de Mélenchon : ménages d'étudiants exclus (− 37 Md€ statique contre − 28 au moteur).

## 14/11/2026 (soir) — Phase F4 (premier pas) : emplois de la micro dans les trajectoires ; montants recalés

- Décision d'Adrien (« envoie tout ») : trois niveaux d'élasticité pour les transferts (`offre.participation_transferts`),
  emplois de la micro à la place du canal agrégé pour les transferts codés (`offre.micro_emploi`), sept montants
  recalés sur OpenFisca (tranche à 9 %, ASF, abattement des retraités, revenu d'incitation et plafonds d'aides).
- Déficit 2037 au prudent : Mélenchon 27,50 → 28,07 ; Tondelier 13,00 → 13,23 ; Bertrand 9,32 → 9,49 ; Le Pen
  13,18 → 13,28 ; Retailleau 10,39 → 10,22 ; Lisnard 14,24 → 14,21.

## 14/11/2026 (soir) — Nationalité dans la population ; conditions de nationalité et RSA limité dans le temps

- `microsimulation.nationalite` ; règles `condition_nationalite` et `rsa_duree` ; Zemmour (2 mesures), Le Pen,
  Retailleau, Lisnard, Philippe codés. Emplois entrés au prorata du montant du moteur (risque juridique compris).
- Déficit 2037 au prudent : Mélenchon 28,07 → 27,91 (emplois de la garantie au prorata : 28 / 37), autres ≤ 0,03.

## 14/11/2026 (soir) — Allocation unique de Philippe ; bilan de la micro

- `allocation_unique` : 350 € par mois et par famille, pleine jusqu'au 3e décile, nulle à la médiane, à la place des
  prestations familiales, sans perdant : − 8,1 Md€ (moteur − 7). Sans garantie : + 4,3 Md€. Lecture à valider.
- Part des arrivés récents (30 %) documentée (premiers titres de la DGEF). Bilan : `docs/microsimulation.md`.

## 14/11/2026 (nuit) — Vieillissement statique ; recettes d'IR et de CSG de la micro dans le moteur

- `outils/vieillissement.py` (un processus par programme, ou par année : mémoire) ; `moteur/micro.py` et option
  `microsimulation.recettes_vieillies` ; trois montants recalés (LIS-SOC-01, PCF-RET-03, PHI-FIS-02).
- Pauvreté par programme et par année dans `sorties/micro_vieillissement.csv`. Déficit 2037 au prudent : Philippe
  − 0,07 ; Roussel + 0,06 ; Lisnard + 0,03.

## 15/11/2026 (nuit) — Comparateur : pauvreté et déciles ; profil de salaire par âge ; population d'entreprises

- Profil de salaire par âge interpolé (le salaire des 25-29 ans dépassait celui des 30-34 ans) : IR moyen des foyers
  de 25-29 ans 1 996 → 1 431 €. Seuil du test des marges du calage à 0,35 (RSA des couples sans enfant + 30 %).
- Vérification de l'impôt des moins de 30 ans : les salariés de 18-24 ans gagnaient 23 200 € imposables par an en
  moyenne, plus du double du revenu salarial de l'Insee (10 170 € net en 2023). Le rang de salaire suit désormais le
  revenu salarial annuel par âge (`microsimulation.profil_revenu_salarial_age`, volume de travail compris) au lieu du
  salaire en EQTP : 19 800 € (reste élevé : apprentis et jobs d'étudiants, exonérés d'IR, ne sont pas distingués).
  IR des foyers de moins de 30 ans sous quatre Smic (RN-FIS-03) : 5,3 → 4,2 Md€ (Montaigne revalorisé : 4,1 sans
  plafond). IR total 105,5 → 103,6 Md€ (cible 104).
- `export_comparaison.redistribution()` : `sorties/comparaison_redistribution*.csv` (noms du comparateur) ; section
  « Pauvreté et inégalités » du comparateur (tableau par programme, barres par décile).
- `outils/population_entreprises.py` et `entreprises_secteurs_tailles.csv` (Ésane 2023) : voir `docs/microsimulation.md`.

## 15/11/2026 (matin) — Impôts des entreprises sur la population d'entreprises ; retour d'IS des impôts de production

- `outils/entreprises_mesures.py`, `programmes/micro_entreprises.yaml` (7 mesures), CA et capital par entreprise.
- Retour d'IS des impôts de production (règle commune, 0,25, mesures `deductible_is`). REC-33 recalé (− 1,0 → − 1,45).
- Déficit 2037 au prudent : Philippe 11,26 → 10,89 ; Lisnard 14,25 → 13,96 ; Le Pen 13,28 → 13,16 ; Retailleau
  10,23 → 10,17 ; Tondelier 13,21 → 13,30 (CVAE rétablie : moins d'IS ; taux réduit recalé) ; Mélenchon 27,90 → 27,97.

## 15/11/2026 (midi) — Retour d'IS étendu aux cotisations patronales ; taux corrigé ; CIR

- `entreprises.retour_is_charges` remplace `retour_is_impots_production` : 0,25 × 0,5 (part des marges, comme le SMIC)
  = 12,5 % au lieu de 25 % (le matin, la part passée dans les prix était oubliée). Étendu aux cotisations et
  exonérations patronales (9 mesures) et à la capitalisation de Retailleau ; le SMIC lit le même taux.
- REC-36 recalé sur le MESR (2,0 → 1,5) ; GLU-FIS-04 : recoupement noté, à trancher.
- Déficit 2037 au prudent (contre le 14/11) : Philippe 11,26 → 11,10 ; Lisnard 14,25 → 14,10 ; Le Pen 13,28 → 13,21 ;
  Retailleau 10,23 → 10,20 ; Tondelier 13,21 → 13,38 ; Mélenchon 27,90 → 27,93.
- GLU-FIS-04 : prudent 1,5 → 0,8 Md€ (ce qui se vérifie avec le MESR), crise 0,6, médian 1,5, optimiste 2,0 ; déficit
  2037 de Glucksmann au prudent 13,37 → 13,41.
- Déficits reportables : non modélisés, faute de données lisibles (stock de déficits et part des entreprises au
  plafond de 1 M€ + 50 % : tableaux Excel de la DGFiP, non lus ici).

## 15/11/2026 (après-midi) — Calage des entreprises sur l'IS de 2025 (DGFiP Statistiques n° 51)

- Pertes de l'année calées sur 111,3 Md€ (perte moyenne ≈ 106 000 €, contre ≈ 5 000 € avant) : taux effectif du retour
  d'IS 0,25 → 0,20 (retour sur le solde : 10 % de la variation d'une charge) ; le SMIC lit le même taux.
- Base du taux réduit 2025 (30,6 Md€), TPE à l'IS, bénéficiaires, IS 70,5 Md€ ; REC-33 − 1,45 → − 1,5.
- Déficit 2037 au prudent (contre le 14/11) : Philippe 11,13 ; Lisnard 14,13 ; Le Pen 13,22 ; Retailleau 10,20 ;
  Tondelier 13,34 ; Arthaud 16,95 → 16,88 (SMIC) ; Glucksmann 13,41 ; Mélenchon 27,92.

## 15/11/2026 (après-midi) — Employeurs sans IS ; impôts sur les salaires

- `retour_is_charges.part_employeurs_is` (0,9) : cotisations, SMIC, capitalisation de Retailleau ; lignes « masse
  salariale » de Lisnard et Philippe à 0,67 (taxe sur les salaires surtout hors IS, sauf banques et assurances).
- Déficit 2037 au prudent (contre le 14/11) : Philippe 11,15 ; Lisnard 14,14 ; Tondelier 13,32 ; Arthaud 16,85 ;
  Le Pen 13,22 ; Retailleau 10,20 ; Glucksmann 13,41 ; Mélenchon 27,92 ; Roussel 29,96.

## 15/11/2026 (début d'après-midi) — Déciles : impôts, CSG et SMIC codés

- Remarque d'Adrien : le D10 de Mélenchon gagnait (seules ses prestations étaient codées). Ajout du barème, de
  l'individualisation, de la garantie jeunes et du SMIC (Mélenchon), du barème et du SMIC (Roussel), du SMIC (Arthaud,
  Tondelier, Glucksmann), de la CSG (Zemmour, Glucksmann) et du « droit au brut » (Attal).
- Erreur : tranche à 9 % de Mélenchon et Roussel encore à − 4,5 / − 3,5 au lieu de − 9,3 : recalée.
- Déficit 2037 au prudent : Mélenchon 27,92 → 28,14 ; Roussel 29,96 → 30,28 (tranche à 9 % recalée).
- D10 en 2037 : Mélenchon − 460 € par an, Tondelier − 483, Zemmour + 3 034, Attal + 2 115.

## 15/11/2026 (après-midi) — Retraites dans la micro ; recours à l'Aspa

- Pensions (gel, sous-indexation, indexation sur les salaires) et Aspa codés pour Mélenchon, Roussel, Tondelier, Lisnard.
- Erreur : 14,7 Md€ d'Aspa versés dans la population (DREES : 754 460 allocataires, 4,1 Md€) ; recours calé sur la DREES
  (4,6 Md€). Micro entièrement recalculée.
- PCF-RET-05 (Aspa à 1 400 €) recalé sur la micro : 8,5 → 4,7 Md€ au prudent (cohérent avec Mélenchon, 3,7 à 1 337 €).
- Déficit 2037 au prudent : Mélenchon 28,14 → 28,04 ; Roussel 30,28 → 30,06. Pauvreté du statu quo en 2037 : 15,9 %
  (pensions indexées sur les prix, moins compensées par l'Aspa).

## 15/11/2026 (soir) — Variante « fonds dans les APU » commune à tous

- Règle d'Adrien : la variante du fonds s'applique à tous les programmes qui proposent une retraite par capitalisation
  avec un fonds. Module commun `moteur/fonds_apu.py`, champ `Mesure.fonds`.
- Conventions identiques pour tous :
  - ce que le fonds paie à la place de l'État redevient une dépense publique ;
  - l'argent public versé au fonds est consolidé (`fonds: versement`) ;
  - l'épargne obligatoire n'est pas une recette publique ;
  - publié et variante sont calculés de la même façon (deux passes, règle comprise).
- Fonds codés :
  - Philippe (PHI-RET-05, abondement de l'État) ;
  - Retailleau (RET-RET-02, part des employeurs publics).
- Lisnard : fonds déjà public, donc rien à changer.
- Bertrand, Zemmour, Le Pen et Attal : capitalisation non chiffrée, financement non décrit (décision ouverte).
- Déficit 2037, prudent, publié → fonds dans les APU :
  - Philippe 11,15 → 10,79 ;
  - Retailleau 10,20 → 10,19.

## 16/11/2026 (nuit) — Incertitude recalculée avec la macro bouclée

- 600 tirages par borne (ρ = 0 et ρ = 1), environ 47 minutes chacune ; résultats dans docs/incertitude.md.
- Médiane du déficit 2037 : statu quo 8,5 ; Retailleau 8,1 ; Philippe 8,6 ; Mélenchon 20,7.
- Part des tirages où le programme fait mieux que le statu quo en 2037 (ρ = 0 – ρ = 1) :
  - Retailleau 100 – 68 % ;
  - Philippe 38 – 46 % ;
  - Attal 12 – 35 % ;
  - Tondelier 0 – 12 %.
- Le multiplicateur pèse désormais pour Zemmour, Lisnard et Attal ; la contrainte de capacité pour Mélenchon.

## 16/11/2026 (matin) — Capitalisation obligatoire : règle commune, part salariale dans la micro

- Décision d'Adrien : les parts de capitalisation annoncées sans taux ni financement (Bertrand BER-RET-02, Zemmour
  ZEM-RET-01, Le Pen RN-RET-03) sont lues comme le seul dispositif détaillé, celui de Retailleau (1 % du brut des
  entrants depuis 2028, moitié salarié, moitié employeur) : `lectures_communes.capitalisation`,
  `bibliotheque.capitalisation_obligatoire` (Retailleau passe par la même fonction). Attal exclu (proposition des
  seules conventions de Renaissance, règle existante).
- Micro : formule « capitalisation » (`Base.capitalisation`) : part salariale retirée du revenu disponible des plus
  jeunes salariés en emploi, à hauteur des entrants couverts ; pas une recette publique (retirée du budget de la
  mesure). Retailleau 2037 : 0,85 Md€ versés dans la micro, contre 0,99 au moteur (salaires réels des jeunes, temps
  partiel compris, sous les 2 600 € du moteur).
- Déficit 2037 au prudent : Bertrand 9,49 → 9,50 ; Zemmour 13,63 → 13,64 ; Le Pen 13,22 → 13,23 ; Retailleau
  inchangé (10,20). Variante du fonds étendue à ces trois programmes.

## 16/11/2026 (fin d'après-midi) — Phase J1 : publier honnêtement ce que le modèle sait déjà

- **Écart de solde primaire au statu quo** : nouvelle colonne `ecart_solde_primaire_pib` de `comparaison_trajectoire.csv` (points de PIB, + = meilleur). Le comparateur classe désormais sa synthèse sur cet écart en 2037, et l'affiche aussi pour 2032. C'est la comparaison qui ne dépend pas de la boule de neige des intérêts.
- **Horizon** :
  - colonne `hors_plausibilite` (dette au-dessus de `publication.seuil_dette_plausible`, 200 % du PIB, `options.yaml`) ;
  - les valeurs de ces années sont en italique gris dans la synthèse ;
  - au prudent, tous les programmes et le statu quo dépassent ce seuil en 2050 ;
  - l'horizon des courbes (2060) n'a pas changé : décision D2 de la roadmap, ouverte.
- **Bandeau « À lire avant les chiffres »** en tête du comparateur :
  - le prudent n'est pas un scénario central ;
  - l'écart de solde primaire est la mesure robuste, et les niveaux d'après 2037 ne sont pas des prévisions ;
  - quatre programmes sont partiels ;
  - les fonds de capitalisation sont hors des administrations publiques ;
  - les déciles sont partiels.
- **Sorties tracées** :
  - `sorties/MANIFESTE.json`, écrit par `outils/trace.py`, appelé par chaque script qui écrit dans `sorties/`. Chaque entrée porte l'empreinte du fichier, le script, la date, le commit et l'empreinte des paramètres.
  - `tests/test_sorties.py` échoue si une sortie manque au manifeste, a été modifiée hors des scripts, ou a été produite avec d'autres paramètres que les paramètres actuels.
  - Les sorties non régénérées (micro, tirages de l'incertitude, inventaire C1, comparaison de la phase E) sont inscrites comme antérieures au manifeste, avec leur origine.
  - `statu_quo_validation.csv` n'a aucun script producteur : origine à retrouver.
- **Régénérées** :
  - export du comparateur (inchangé, hors les deux colonnes nouvelles) ;
  - `statu_quo.json` et `statu_quo_*.csv` (le prudent 2037 passe de 9,195 %, périmé, à 9,503 %) ;
  - variante du fonds, identique, calculée en 5 secondes et non 20 minutes.
- **Documentation** :
  - `docs/statu_quo.md` : indexation des prestations sur les salaires dans le tableau de départ, et tableau des résultats recalculé ;
  - en-tête de `docs/offre.md` ;
  - docstring de `moteur/statu_quo.py` (âge légal par génération) ;
  - `python -m moteur.statu_quo --ecart <programme>` compare désormais un programme nommé.

## 16/11/2026 (soir) — Phase J2 : équité entre les programmes comparés

- **Paramètres communs dédupliqués.** Le nouveau groupe `programme_commun` (`parametres/commun/economie.yaml`) reçoit quatorze paramètres jusque-là recopiés dans les fichiers des programmes :
  - coût d'un poste public, valeur d'un emploi, valeur ajoutée d'un emploi, multiplicateur actif ;
  - paramètres du SMIC (diffusion, élasticité, part prise sur les marges, valeur d'un emploi de chômeur, allègements) ;
  - profil de départ à 62 ans ;
  - élasticité du temps de travail ;
  - hausse du chômage à l'annulation des réformes de l'assurance chômage ;
  - calendrier des économies non détaillées.

  `ProgrammeSimple.v` (et `Tondelier.v`) lisent la valeur du programme, ou à défaut la valeur commune. `tests/test_economies.py` interdit à un programme de redéfinir une valeur commune.
- **Valeur ajoutée d'un emploi alignée.** Elle valait 60 000 € pour Bertrand et Zemmour, contre 35 000 € pour les neuf autres programmes (« coût moyen d'un emploi perdu par le SMIC × 1,25 »). Elle est maintenant de 35 000 € pour tous.
  - Déficit 2037 au prudent : Bertrand 9,504 → 9,506 % ; Zemmour 13,637 → 13,646 %.
  - Écart de solde primaire 2037 : Zemmour −2,427 → −2,430 point.
  - Aucun autre programme ne change (vérifié sur les sept fichiers du comparateur).
- **Barème commun de l'IA et de l'école** : `programme_commun.canaux_adoption_ia_part` et `canaux_ecole_niveau_eleves`, lus par `moteur/canaux_declares.py`. Il était recopié dans six programmes. Résultats inchangés.
- **Règle des économies vérifiée** (`outils/audit_economies.py`, `sorties/comparaison_economies.csv`) : 172 économies et recettes nommées dans les douze programmes.
  - Toutes croissent de la crise à l'optimiste.
  - Deux seulement sont identiques dans les quatre scénarios : la sous-indexation des hautes pensions de Tondelier (barème) et son malus au poids (0,3 Md€, à revoir).
  - Rapport prudent / optimiste par programme : de 0,47 à 0,68.
  - Deux montants n'ont ni source ni note : plafonnement des niches et superprofits de Tondelier. Dix autres ont une note sans source.
  - `tests/test_economies.py` empêche ces listes de s'allonger.
- **Tests de propriétés sur tous les programmes** (`tests/test_proprietes.py`, 36 cas) :
  - la somme des mesures et des effets explique l'écart de solde primaire au statu quo à 10⁻¹² Md€ près ;
  - ordre des scénarios chaque année de 2029 à 2073 ;
  - retirer la plus grosse mesure d'un programme déplace le solde dans le bon sens.
- **Poids des lectures** (`outils/poids_lectures.py`, `docs/lectures_poids.md`, `sorties/comparaison_lectures.csv`) : chaque canal déclaré est retiré à son tour. En 2037 au prudent, ce qui pèse le plus :
  - réformes de structure : Arthaud −0,66, Roussel −0,49, Mélenchon −0,42, Tondelier −0,26 point ;
  - solde migratoire : Lisnard −0,46, Zemmour −0,36, Philippe −0,24, Le Pen −0,19, Retailleau −0,15 ;
  - le reste est sous 0,1 point.

  Ces lectures sont à faire valider en priorité.
- **Incertitude** : les paramètres rangés dans `programme_commun` sont désormais tirés au même point pour tous les programmes (avant : un tirage par programme). Les tirages enregistrés sont antérieurs (manifeste) ; à refaire au prochain calcul.

## 16/11/2026 (nuit) — Phase K (roadmap, phase 3) : niveaux et incertitude défendables

- **3.1 Dynamique de la dette** (`docs/dette.md`).
  - Le noyau publie les composantes du taux apparent (`taux_base`, `taux_fisher`, `taux_bce`, `taux_prime`, `taux_scenario`) et la dette du début d'année. Aucun résultat publié ne change.
  - `moteur/decomposition.py` coupe un écart de déficit en six parts (primaire, taux, prime de dette, dette en plus, croissance, autres), sans résidu. Statu quo au prudent, de 2029 à 2037 : +3,59 points, dont +0,11 de primaire, +1,84 de taux, +0,53 de prime, +1,38 de dette en plus et −0,27 de croissance.
  - Variantes communes (`outils/variantes_dette.py`, `sorties/comparaison_variantes_dette.csv`) : sans prime de dette, taux long à 3,3 %, 2027-2028 projetées. Le classement de 2037 tient ; sans prime, l'écart de Roussel passe sous celui de Mélenchon, et celui de Zemmour sous ceux de Glucksmann et de Tondelier.
  - Décision D3 : `calendrier.croissance_2027_2028` vaut 0 par défaut (convention inchangée). Projeter 2027-2028 avec la croissance de la Banque de France (0,9 % puis 1,2 %) baisse les niveaux de 0,1 à 0,2 point en 2037 et les écarts au statu quo d'au plus 0,06 point.
- **3.2 Incertitude** (`docs/incertitude.md`).
  - Division par zéro corrigée à la source : les profils d'emploi de Mésange sont rapportés à un multiplicateur de référence fixe (`bouclage.multiplicateur_reference`, 1, le médian publié) au lieu de la colonne médiane tirée. Aucun tirage n'est plus écarté (avant : 2 et 5 sur 600), et l'emploi de conjoncture suit désormais le multiplicateur tiré. Le nombre de tirages écartés est publié.
  - Effets miroirs tirés : la colonne prudente des paramètres lus en sens inverse (`incertitude.MIROIR_CLES`) est tirée au point miroir. Contrôle ρ = 1 au 10e centile remis en test : écart au prudent publié en 2037 de −0,04 à −0,73 point selon le programme (avant : jusqu'à −1,36).
  - Variante « fonds dans les administrations publiques » tirée pour les cinq programmes à fonds (`sorties/comparaison_incertitude_fonds.csv`).
  - Monte Carlo recalculé (600 tirages par borne, 0 écarté) : médianes de 2037 déplacées de 0,1 point au plus ; fourchettes « ensemble » un peu plus larges. Philippe fait mieux que le statu quo dans 36 à 47 % des tirages, et dans 55 à 75 % avec son fonds compté dans les administrations publiques.
- **3.3 Validation externe** (`docs/backtests.md`).
  - Baisse de l'IS de 33,3 à 25 % : PIB +0,03 à +0,05 % à 10 ans. Compatible avec l'absence d'effet agrégé mesuré, mais test faible faute d'évaluation ex post chiffrée.
  - Assurance chômage 2019-2021 : les effets mesurés par la Dares donnent ≈ 0,13 point de chômage en moins. Les lectures des programmes au prudent (Lisnard 0,1 ; Attal et Philippe 0,2 ; Retailleau 0,3) sont du même ordre ; Attal, Philippe et Retailleau supposent 1,5 à 2,3 fois cet effet, défendable si leur réforme est plus large (à chiffrer).
  - Chiffrage tiers : l'Institut Montaigne publiera le sien au premier trimestre 2027 ; `outils/ecarts_tiers.py` le comparera mesure par mesure.
- **3.4 Sources vérifiables** (`docs/sourcage.md`).
  - Champs `url` et `page` pour le statut SOURCE ; `url` refusée sur les autres statuts.
  - `outils/sources_poids.py` classe les 173 paramètres sourcés par poids. 17 des 20 premiers ont une adresse et une page ; les trois autres sont nommés dans le test.
  - L'arriéré (166 paramètres) est listé dans `parametres/sources/sans_url.txt` ; un nouveau paramètre SOURCE sans url fait échouer `tests/test_sources.py`.
  - À vérifier : la charge d'intérêts de 91 Md€ en 2027 (`statu_quo.charge_interets_base`) est attribuée aux administrations publiques, mais une source l'attribue au seul budget de l'État.
  - Archivage des tableaux sources : pas fait (téléchargement impossible depuis l'environnement de travail).

## 18/11/2026 — Phase L (roadmap, phase 4) : modèle

- **4.1 Dépenses sensibles au chômage du programme** (`docs/depenses_chomage.md`).
  - Les blocs chômage et pauvreté suivent les chômeurs du programme, et non plus ceux du statu quo. Le prix est
    `emploi.allocation_chomeur_evitee`, partagé à 70/30 entre l'assurance chômage et le RSA.
  - L'allocation sort de la valeur d'un emploi des canaux, pour ne pas être comptée deux fois.
  - Restent comptés par leur propre mesure : les canaux en « * », les seniors et la démographie. Les postes publics
    sont toujours comptés.
  - Corrige trois défauts : la conjoncture, l'offre et les taux n'avaient pas d'allocation ; l'éviction était
    comptée, mais pas les postes publics eux-mêmes ; le plancher du chômage n'était pas suivi par l'allocation.
  - Déficit 2037 au prudent :
    - Arthaud 16,82 → 16,53 %, Roussel 30,06 → 29,76 %, Mélenchon 28,04 → 27,85 %, Tondelier 13,32 → 13,20 % ;
    - Lisnard 14,14 → 14,03 % ;
    - Retailleau 10,20 → 10,24 %, Le Pen 13,23 → 13,26 % ;
    - les autres bougent de moins de 0,07 point.
  - Nouveau paramètre DÉCISION `emploi.depenses_chomage_programme` (false : le calcul d'avant). Comptes publiés :
    `depenses_chomage_programme`. Tests : `tests/test_depenses_chomage.py`, identité de `tests/test_proprietes.py`
    complétée.
  - À décider : la prime d'activité des emplois en plus, et le coût moyen de la démographie (22 800 € par chômeur)
    contre le coût marginal du reste du modèle (9 000 €).
- **4.2 Micro** (`docs/microsimulation.md`).
  - Déciles publiés seulement si la micro couvre au moins 80 % du budget « ménages » du programme
    (`publication.seuil_couverture_deciles`, DÉCISION ; `outils/couverture_micro.py`,
    `sorties/comparaison_couverture_micro.csv`). Passent seulement Attal (84 %) et Zemmour (80 %).
  - Population synthétique : plus-values mobilières (15 Md€, France Stratégie) et apprentis (1 017 500, Dares ;
    grille légale de rémunération ; marge de calage), avec une graine séparée. Le code est vérifié sans OpenFisca.
    La population et la micro sont **à régénérer avec OpenFisca** sur le poste d'Adrien : l'environnement de travail
    n'a pas OpenFisca, et les installations y sont bloquées.
  - ERFS : demande d'accès au CASD à faire par Adrien.
- **4.3 Des entreprises aux revenus des ménages** (`docs/entreprises.md`, `moteur/incidence_entreprises.py`).
  - Premier lot : le montant laissé ou pris aux entreprises (instrument `capital_entreprises` et son retour d'IS)
    est partagé entre salaires (50 %, Fuest, Peichl et Siegloch 2018), prix (0) et actionnaires.
  - Il est réparti par décile de revenu initial par UC (`sorties/comparaison_incidence_entreprises.csv`), sans
    effet sur le solde (`retour_budget` : DÉCISION à prendre).
- **Sorties régénérées** : exports du comparateur, variantes de la dette, poids des lectures, économies, variante
  du fonds, statu quo, inventaire C1, poids des sources.
  - Monte Carlo recalculé de zéro : 600 tirages par borne, aucun écarté ; les anciens tirages ont été retirés, car
    la reprise les aurait gardés.
  - Philippe fait mieux que le statu quo dans 32 à 47 % des tirages (avant : 36 à 47 %). Avec son fonds compté dans
    les administrations publiques : 54 à 72 % (avant : 55 à 75 %). Ses agents non remplacés coûtent désormais leur
    allocation.
  - La micro (déciles, vieillissement) reste antérieure au manifeste.

## 18/11/2026 (soir) — Phase M (roadmap, phase 5) : décisions d'Adrien

- **5.3 Horizon** : les courbes restent à 2060. Les années où la dette dépasse 200 % du PIB restent en gris
  (rien à changer dans le code).
- **5.4 Coût d'un chômeur selon le programme** (`emploi.generosite_programme`, DÉCISION ;
  `docs/depenses_chomage.md`).
  - Facteur de générosité des blocs chômage et pauvreté : (statu quo + mesures de législation) / statu quo.
  - Il s'applique aux dépenses de chômage du programme, aux allocations des seniors et à la variante démographique.
  - Mesures `volume: true` exclues : garantie d'emploi de Mélenchon, sécurité d'emploi ou de formation de Roussel.
- **5.5 Prime d'activité des emplois en plus** (`emploi.prime_activite_emplois`, DÉCISION) : ≈ 2 140 € par emploi
  (table OpenFisca, personne seule, 1,3 SMIC), au bloc pauvreté.
- **5.6 Retour budgétaire de l'incidence des entreprises** (`entreprises.incidence_retour_budget`, DÉCISION ;
  `entreprises.retour_dividendes`, HYPOTHÈSE ; `docs/entreprises.md`).
  - Salaires au taux marginal de 62 %, moins ce que l'effet d'offre compte déjà.
  - Dividendes : 7,5 % de la part des actionnaires.
  - Avec le calendrier de la roadmap 7.3 : la part des salaires monte à la vitesse de l'offre.
- **5.7 Charge d'intérêts de 2027** : vérifiée. Les 91,2 Md€ sont ceux de toutes les administrations publiques ; ceux
  du seul État sont de 72,9 Md€ (programme 117). Le paramètre ne change pas, sa note est corrigée.
- **Effet cumulé de 5.4 à 5.6** (déficit 2037, prudent / médian) :

  | Programme | Prudent avant | Prudent après | Médian avant | Médian après |
  |---|---|---|---|---|
  | Lisnard | 14,03 | 13,87 | 10,78 | 10,69 |
  | Le Pen | 13,26 | 13,15 | 10,78 | 10,71 |
  | Philippe | 11,16 | 11,06 | 8,57 | 8,53 |
  | Retailleau | 10,24 | 10,19 | 8,17 | 8,14 |
  | Mélenchon | 27,85 | 27,95 | 20,45 | 20,57 |
  | Tondelier | 13,20 | 13,25 | 9,90 | 9,98 |

  Les autres bougent de 0,05 point au plus.
- **Restent à décider** : 5.1 (lectures des réformes de structure), 5.2 (solde migratoire), 5.8 (emploi spécifique
  jeune).
- **Tests** : `test_depenses_chomage` (générosité, prime d'activité, formule complète), `test_couverture_incidence`
  (retour sans double compte), décisions ajoutées à `test_programmes`.
- **Sorties régénérées** et Monte Carlo recalculé de zéro (600 tirages par borne).
  - Philippe fait mieux que le statu quo dans 39 à 47 % des tirages (avant la phase M : 32 à 47 %).
  - Avec son fonds compté dans les administrations publiques : 56 à 79 % (avant : 54 à 72 %).

## 18/11/2026 (nuit) — Phase N (roadmap, phases 8 et 9) : validation et publication

- **8.3 Backtest de l'assurance chômage** (`outils/backtests.ampleur_assurance_chomage`, `docs/backtests.md`).
  - Chaque réforme est rapportée à celle de 2019-2021 (2,3 Md€ d'économies, 0,13 point de chômage).
  - Les lectures d'Attal, Philippe et Retailleau sont proportionnées à l'ampleur de leurs réformes, à 15-25 % près.
  - Lisnard suppose 1,7 fois l'effet que justifie sa réforme : c'est la lecture à revoir en premier (≈ 0,07 point au
    lieu de 0,1).
- **8.1 Sources** : huit paramètres lourds ont maintenant une adresse et une page.
  - Retraites (COR, juin 2026), inflation (Banque de France, septembre 2026), dépense publique (RESF 2027),
    recettes non fiscales (Insee Première n° 2106), profil des salaires par âge (Insee, 2024).
  - Santé 2024 et scénarios de l'Assurance maladie (audition sur Charges et produits pour 2027), prestations
    familiales (REPSS Famille 2025).
  - L'arriéré passe de 166 à 158 paramètres.
  - Pas trouvé de source primaire en ligne pour le SMIC de Roussel (université d'été du 22/08/2026).
- **9.2 Veille des programmes** (`outils/veille_programmes.py`, `programmes/veille.yaml`, `tests/test_veille.py`).
  - Pages de programme et de recensement de chaque candidat. Le texte de la dernière lecture est gardé dans `veille/`.
  - Le rapport (`veille/rapport.md`) liste les lignes ajoutées et retirées depuis.
  - À lancer sur un poste qui a accès au web : le shell de l'environnement de travail n'y a pas accès.
- **9.3 Page publique** (`outils/page_comparateur.py`, `sorties/comparateur.html`, autonome) :
  - bandeau « À lire avant les chiffres » ;
  - synthèse classée sur l'écart de solde primaire en 2037, avec fourchettes et probabilités du Monte Carlo ;
  - courbes du déficit et de la dette jusqu'en 2060 (échelle limitée aux années plausibles, au-delà en gris) ;
  - mesures les plus lourdes du programme suivi ;
  - redistribution avec la couverture de la micro (déciles seulement au-dessus du seuil) ;
  - lectures à valider et paramètres sourcés avec leur lien.
- **Sorties régénérées** (les notes et adresses des paramètres changent leur empreinte ; aucun résultat ne change).
  Monte Carlo recalculé de zéro.
- **Pas fait ici** :
  - 9.1 (programmes partiels) : une recherche sur les programmes à mener ;
  - 8.2 : le chiffrage de l'Institut Montaigne est attendu au T1 2027 ;
  - 8.4 (relecture neutre n° 3) : à confier à un agent qui n'a pas vu le code ;
  - phase 6 et 7.2 : demandent OpenFisca ;
  - 7.4 et 7.5 : décisions de modèle.

## 19/11/2026 — phase O : la micro voit l'âge de départ du programme (branche `phase-o`)
- **Constat** : dans la population vieillie (`outils/vieillissement.py`), les retraités suivaient la série du COR du
  statu quo pour tous les programmes. Un programme qui change l'âge de départ n'avait ni plus ni moins de retraités
  dans la micro, alors que le moteur les compte (pensions, `offre.seniors`).
- **Correction** : `ecart_seniors` lit les personnes pas encore retraitées du programme (`non_retraites`, ou
  `_non_retraites` pour Tondelier) et les emplois des seniors (`offre.seniors`, même calcul que le moteur). Une
  seconde passe de calage porte les retraités (total et 60-69 ans) à la première passe plus cet écart, et l'emploi
  des 60-69 ans au même écart que le moteur ; l'emploi total ne change pas. Test : `tests/test_vieillissement_seniors.py`.
- **Neuf programmes recalculés** (Bertrand, Glucksmann, Le Pen, Lisnard, Mélenchon, Philippe, Roussel, Tondelier,
  Zemmour), puis export et suite (301 passés).
- **Effets** :
  - budget : seul Roussel bouge, +0,17 point de déficit 2037 au prudent (29,77 → 29,94 %) : la suppression de la CSG
    sur les pensions (PCF-RET-03) coûte 14 % de plus avec le retour à 60 ans ; les autres ≤ 0,002 point ;
  - pauvreté 2037 comparée au statu quo : Le Pen et Roussel −0,15 à −0,37 point de plus, Glucksmann −0,17, Tondelier
    −0,25 ; Philippe, Lisnard et Bertrand +0,10 à +0,18 (report de l'âge) ;
  - coût des mesures codées en 2037 : Mélenchon −58,4 → −50,1 Md€, Roussel −34,6 → −41,4 Md€, Tondelier +1,3 Md€.
    Écarts à rapprocher des montants du moteur (règle : quand la micro contredit le moteur, le montant est recalé).
- **Limites** :
  - le moteur retire des retraités toutes les personnes pas encore parties, mais n'en répartit que 42 %
    (`seniors.part_concernee`) entre emploi, chômage et minima. Le reste devient inactif dans le moteur ; dans la
    micro, le calage le prend surtout sur les inactifs de 60 à 69 ans ;
  - effets de bord du calage sur des marges libres (18-59 ans : inactifs −0,2 million, étudiants −0,1 million pour
    Le Pen en 2037) ;
  - la pension moyenne reste celle du statu quo.
- Les comparaisons des programmes autres que Le Pen sont faites contre les sorties du commit 048b97d ; seul Le Pen a
  été recalculé avant et après avec le même code.

## 19/11/2026 — Phase O : comparateur refait en onglets, démographie et ménages types

- **Comparateur** (`comparateur/`, `docs/comparateur.md`) : huit onglets (vue d'ensemble, comparer, économie, emploi,
  population, ménages types, écologie, fiabilité et méthode) au lieu d'une seule page ; données passées à 048b97d
  (phases L à N). Chiffres des résumés corrigés (déficits, soldes primaires, PIB, emploi d'Attal : environ 125 000
  emplois de plus en 2037, et non 30 000).
- **Démographie** (`outils/export_demographie.py`) : flux tirés de la population que calcule déjà le moteur, sans
  changement de modèle. Contrôle : population identique à `comparaison_trajectoire.csv`.
- **Ménages types** (`outils/export_menages_types.py`) : onze ménages, mêmes réformes OpenFisca que la population,
  recours complet. Totaux publiés avec la règle des déciles (au moins 80 % du budget « ménages » codé) : Attal et
  Zemmour seulement. Lisnard (11 %), Le Pen (15 %), Retailleau (27 %) et Glucksmann (29 %) ont les plus grosses
  mesures non codées.
- **À décider** : garder ce seuil pour les ménages types ou tout afficher avec un avertissement ; coder dans OpenFisca
  les grosses mesures qui manquent (baisse de CSG de Lisnard, retour à 62 ans).

## 19/11/2026 — phase P : emploi des seniors qui n'est plus figé, canal école par cohortes (branche `phase-p`)
- **Taux d'emploi par âge** (`demographie.taux_emploi_par_age`, demande d'Adrien) : jusqu'ici figés à 2025
  jusqu'en 2073. Les 55-59, 60-64 et 65-69 ans suivent désormais le rapport du taux d'activité projeté par l'Insee
  (projections de population active 2022-2070, figure 3, exercice de 2022 sans la réforme de 2023, suspendue par la
  LFSS 2026) à celui de 2025, à taux de chômage par âge inchangé. Les 15-24 et 25-54 ans, presque stables dans la
  projection, restent figés. Option `demographie.taux_emploi_tendance` (false : comme avant).
- **Effets (prudent)** :
  - statu quo : emploi +0,78 million en 2037 et +1,1 million en 2050 ; déficit 2037 de 9,50 à 9,07 % ; 2050 de
    20,57 à 18,55 % ; dette 2037 de 163 à 159 % ;
  - écarts de solde primaire au statu quo : au plus 0,16 point (Mélenchon, Roussel), classement inchangé ;
  - déficits 2037 de tous les programmes : −0,4 à −0,8 point.
- **Canal école** (`canaux_declares.part_cohortes_ecole`, option `demographie.ecole_cohortes`) : l'effet suit la
  part dans l'emploi des cohortes formées après la réforme (population × taux d'emploi par âge), au lieu d'une
  montée linéaire sur 40 ans. Part en 2060 : 31 % (linéaire : 40 %) ; 2073 : 60 % (72 %). Le canal ne compte qu'à
  l'optimiste et après 2045 : Zemmour 2073 +0,15 point ; les autres programmes ne bougent pas.
- **Recalage des retraites** : le seul paramètre calé sur le COR (`statu_quo.retraites_erosion_relative`) portait
  jusqu'ici l'écart d'emploi avec le COR, qui fait monter l'emploi des seniors (sa note le disait). Avec l'emploi de
  l'Insee, il est recalé de 0,595 à 0,453 % (15,3 % du PIB en 2070, comme le COR). Contrôles : 2030 14,06 % (COR
  14,1), 2045 13,99 % (COR 14,2 : tolérance portée à 0,25 point), productivité 0,4 % : 15,96 % (16,1), 1,0 % :
  14,72 % (14,5). Taux moyen des prélèvements sur les pensions à barèmes sur les prix : 12,0 → 13,0 % en 2073
  (tolérance du test portée à 1,5 point). Effet du recalage : statu quo 2037 9,07 → 9,09 %, 2050 18,55 → 18,78 %.
- Sorties régénérées : export, statu quo, audits, variantes, micro vieillie de tous les programmes, incertitude.

## 20/11/2026 — Phase Q : canal commun des naissances corrigé

Demande d'Adrien (« Philippe aide dès le premier enfant, pourquoi Mélenchon est si haut ? »). Trois défauts de
`moteur/naissances.py`, corrigés pour tous les programmes :
- **Congés indemnisés** comptés euro pour euro comme soutien par enfant, alors que l'indemnité remplace un salaire.
  Marqués `enfants: conge` (LFI-PRE-06, PRE-14, RET-SOC-02) et comptés pour `demographie.conge_part_soutien` = 0
  (DÉCISION) : aucune élasticité de la fécondité à la durée du congé n'est sourcée pour la France. Le temps partiel
  parental de Philippe (80 % travaillé, 100 % payé) reste un soutien : son coût est le gain net.
- **Places d'accueil** : toute dépense « garde » était divisée par le coût complet d'une place (19 450 €). La qualité
  des crèches de Mélenchon (gratuité, salaires, encadrement, PMI : 2,8 Md€) créait ≈ 145 000 places fictives ; ses
  500 000 places étaient à l'inverse sous-comptées (son chiffrage : ≈ 9 000 € publics par place). Désormais chaque
  mesure « garde » porte son `cout_place` public, obligatoire (Mélenchon 9 000 €, Glucksmann 12 000 €, Philippe
  14 600 € = 75 % de 19 450 €) ; la qualité de Mélenchon passe en `enfants: false` ; le crédit d'impôt garde de
  Retailleau, qui ne crée pas de place, devient un soutien monétaire (`enfants: true`).
- **Sens de l'effet** : la semi-élasticité est définie pour une baisse (crise 2 %, optimiste 0,5 %) ; une hausse du
  soutien la lisait telle quelle, si bien que la crise donnait le plus de naissances. Une hausse lit maintenant le
  scénario miroir (crise 0,5 %, optimiste 2 % ; prudent et médian inchangés à 1 %), une baisse de places aussi. Les
  deux paramètres sont ajoutés aux miroirs du Monte Carlo (`incertitude.MIROIR_CLES`).
- Effet sur les naissances au prudent (fécondité, statu quo 1,45) : Philippe 1,553 → 1,555 (+7,1 → +7,25 %),
  Mélenchon 1,574 → 1,523 (+8,5 → +5,0 %), Tondelier 1,544 → 1,482 (+6,5 → +2,2 %), Glucksmann 1,472 → 1,481,
  Retailleau 1,463 → 1,460. Les naissances de Philippe en 2037 (+3,4 %) restent sous sa fécondité : son solde
  migratoire plus bas retire des naissances (fécondité relative des immigrées 1,26).
- Effet sur les déficits de 2037 au prudent : Tondelier 12,77 → 12,68 %, Mélenchon 27,29 → 27,22 %, les autres à
  0,01 point près (plus de naissances coûte avant 2037 : prestations, école). En crise et en optimiste, jusqu'à
  0,28 point (Philippe en crise 15,25 → 14,97 %).
- Limites : soutien moyen par enfant, sans effet du rang ni du revenu ; gratuité des crèches sans effet prix.
- Sorties régénérées : micro vieillie de tous les programmes, export, démographie, statu quo, variantes, audits,
  ménages types, incertitude, page du comparateur.
## 20/11/2026 — Phase Q (roadmap de la simulation globale, phase 0) : socle remis à jour (branche `phase-q`)

Roadmap : `claude/Roadmap_simulation_globale_2026-11-20.md` (projet). Point de départ : `main` = b03ea64.

- **0.1 OpenFisca dans l'environnement de travail** : `pip install -r requirements-micro.txt` passe de nouveau
  (OpenFisca-France 177.0.0, OpenFisca-Core 46.0.4). Suite par défaut avec la micro : 304 passés, 0 ignoré, 11 min.
- **0.2 Micro régénérée.**
  - Population synthétique refaite avec OpenFisca : 1,019 million d'apprentis (âge moyen 20,8 ans, 13 200 € par an),
    plus-values 15,0 Md€ ; masses salariales et pensions inchangées à 0,1 % près.
  - Micro des douze programmes (≈ 2 h), micro vieillie (statu quo, douze programmes, Tondelier année par année ;
    ≈ 2 h 15), ménages types, micro des entreprises, puis toutes les sorties et le Monte Carlo de zéro (600 tirages
    par borne, 0 écarté, 2 h).
  - Effets : coût des hausses de SMIC un peu plus bas (apprentis payés à la grille légale : Arthaud 97,7 → 93,8 Md€,
    Mélenchon et Roussel 24,1 → 23,0 Md€ en OpenFisca) ; les mesures de capitalisation (16/11) entrent dans
    `micro_mesures.csv`. Budget : au plus 0,02 point de déficit 2037 au prudent (Tondelier) ; médianes du Monte Carlo
    à 0,013 point près. Pauvreté 2037 : ±0,25 point selon le programme (population retirée).
  - Manifeste : plus aucune sortie antérieure sauf `statu_quo_validation.csv`, qui n'a pas de script producteur.
- **0.4 Point de référence** : étiquette `ref-2026-11-20` (b03ea64), résultats gardés dans `reference/ref-2026-11-20/`,
  écarts par `python -m outils.ecarts_reference`.

## 21/11/2026 — banc d'essai et dépenses face à la croissance (branches `phase-banc`, `phase-indexation`)
- **Banc d'essai** (`outils/banc_essai.py`, `docs/banc_essai.md`) : dépense +1 point de PIB, TVA −1 point,
  productivité +1 %, âge 64 → 65 ans et variante de productivité du COR, comparés à Mésange, ThreeME (OFCE 2026-9),
  à la DG Trésor (COR, mars 2026) et au COR 2026. Constats :
  - dépense conforme (calage) ;
  - TVA : environ 0,2 point de moins rendu au solde (effet prix probable) ;
  - productivité : presque rien au solde à long terme, parce que toutes les dépenses suivaient le PIB ou les
    salaires l'année même ;
  - âge : 60 % de l'effet de la DG Trésor, faute d'un prix d'un emploi cohérent avec le PIB qu'il crée.
- **Correction 1** (demande d'Adrien : les budgets ne suivent plus la croissance) : `statu_quo._depenses_en_plus` et
  paramètres `indexation_programme`.
  - Pensions, chômage et prestations suivent leur règle.
  - Santé, missions, collectivités et autres : seule leur part salariale suit, avec un passage partiel et décalé.
  - Investissement et défense ne suivent pas.
  - Dividende au médian : 0,12 → 0,39 à dix ans, 0,01 → 0,28 en 2073.
  - Écart de solde primaire 2037 au prudent : Mélenchon −11,40 → −11,66, Tondelier −2,60 → −2,84, Arthaud
    −4,05 → −4,62, Lisnard −2,83 → −2,76.
  - Choix par défaut à valider : prestations sur les salaires, défense en cible de PIB du statu quo, passage des
    salaires publics 100 / 100 / 75 / 50 % en 3 / 5 / 7 / 10 ans.
- **À faire** : prix d'un emploi cohérent avec son salaire et son PIB (chantier 2.2) ; indexation du statu quo
  lui-même sourcée bloc par bloc (chantier 1.2) ; régénérer toutes les sorties.
- **Correction 2** : valeur d'un emploi au barème du programme (`moteur/emploi_valeur.py`) : manque à gagner en
  impôt selon l'incidence des mesures sur le travail et la consommation (au plus 0,03 point). L'allocation évitée
  suivait déjà la générosité de l'assurance chômage de chaque programme.
- **Correction 3** : impôts sur la marge d'un emploi (IS et impôts de production, taux implicite de 0,22 sur la part
  non salariale de la valeur ajoutée), au barème du programme.
- **Correction 4** : emploi des seniors. `seniors.part_concernee` passe de 0,42 à 0,7 / 0,75 / 0,8 / 0,8 : l'ancien
  calage appliquait deux fois le partage entre emploi et chômage. Pour 64 → 65 ans : 210 000 emplois au médian,
  comme la DG Trésor, et un solde de +0,39 point à 20 ans. Âge abaissé : Mélenchon −12,32, Roussel −9,79 en 2037 au
  prudent.

## 20/11/2026 — phase Q : formation supérieure, diplômés en plus par cohorte (branche `phase-formation`, rebasée sur `main` = 2151f03 le 21/11/2026)
- **Demande d'Adrien** : intégrer « 100 000 ingénieurs formés par an » (Philippe, PHI-NUM-03), y compris le cas où
  l'offre dépasse la demande, et suivre l'évolution des profils dans les cohortes de travailleurs. Point de départ :
  47 400 diplômés par an (IESF, 2024), retenu par Adrien.
- **Canal commun `formation_superieure`** (`moteur/qualifications.py`, `docs/formation.md`) :
  - flux de diplômés en plus après la durée des études ;
  - besoin de postes non pourvus (Institut Montaigne) en partie reporté ; excédent partagé entre départs à
    l'étranger et déclassement ;
  - cohortes vieillies (survie, emploi par âge) ;
  - gain de productivité au solde par le dividende ; entrée retardée des étudiants en plus ;
  - coût net dans les mesures du programme (multiplicateur, prélèvements « fp »).
  La dépense forfaitaire de Philippe (0,8 à 1,5 Md€, sans effet sur le PIB) est remplacée.
- **Effets** (calculés sur b03ea64, avant les corrections du noyau du 21/11 ; à refaire à la régénération) :
  Philippe, écart de solde primaire 2037 au prudent −1,015 → −1,013 point ; 2050 −1,696 → −1,687 ;
  optimiste 2073 +1,181 → +1,269. Autres programmes inchangés.
- **Profils** : `outils/profils_formation.py` (ingénieurs en activité du statu quo calés sur l'IESF, en plus,
  déclassés, partis, part dans l'emploi, par âge).
- Sorties régénérées : export, statu quo, variantes de la dette, démographie, ménages types, variante du fonds,
  audits, sources, page. À régénérer : micro vieillie (chiffres inchangés : le canal n'y entre pas) et incertitude.

## 21/11/2026 — arbitrages d'Adrien sur le statu quo (branche `phase-r`)
- **Prestations** (« ça dépend de la presta, tu fais les arbitrages ») : `statu_quo.indexation_prestations` =
  `par_prestation`, `statu_quo.revalorisation_prestations` = part de la hausse des salaires transmise.
  - Familles et logement : 0 (prix, comme la loi, sans plan de rattrapage).
  - RSA et prime d'activité : 0,3. Drees : de 1990 à 2023, le pouvoir d'achat du RSA a gagné 9 %, contre 33 % pour
    le SMIC.
  - AAH : 0,8 (+26 % sur la même période) ; pensions d'invalidité : 0 (prix).
  - Remplace la décision du 04/11 (toutes les prestations sur les salaires).
- **Défense** (« la directive européenne ; s'il n'y en a pas, en euros ») : il n'y a pas de règle européenne de
  niveau, la cible de 3,5 % du PIB est de l'OTAN. `statu_quo.defense_apres_lpm` = `euros` : niveau de la loi de
  programmation en 2030, puis constant en euros de 2026. La contribution à l'UE suit toujours le PIB (ressource RNB).
- **Salaires publics, formation supérieure** : réglages du 21/11 gardés (choix laissés à Claude).
- **Effet sur les dépenses du statu quo**, prudent : −0,36 point de PIB en 2037, −0,76 en 2050, −1,22 en 2073, dont
  la défense pour environ la moitié. Déficit du statu quo en 2037 : 8,69 % (9,10 % dans les sorties publiées, avant
  toutes les corrections du 21/11).

- **Roadmap 1.3, taux apparent** (`macro.taux_apparent_refinancement`) : il suit maintenant le refinancement (dette
  échue et dette nouvelle au taux du moment) au lieu d'une ligne droite vers 4 % en 6 ans. Recoupé avec la fiche
  France du Debt Sustainability Monitor 2025 de la Commission : intérêts 4,97 % du PIB en 2035 au médian (Commission
  5,0 ; avant 5,67), taux apparent 3,65 % (Commission 3,7). Déficit du statu quo en 2037 au prudent : 8,69 → 8,12 %.
  Écarts de solde primaire des programmes inchangés ; à long terme, les programmes qui creusent la dette paient plus
  vite le taux du moment (Mélenchon 2050 : 66,8 → 73,3 % de déficit). Détail dans `docs/recoupements.md`.

## 21/11/2026 — roadmap 2.1 : une seule voie d'emploi par mesure (branche `phase-r`)
- Décomposition sur trois mesures tests (prime d'activité, cotisations au SMIC, âge de départ) et règle contre le
  double compte : `docs/recoupements.md`, section « Roadmap 2.1 » ; test `tests/test_une_voie_emploi.py`.
- **Micro** (`outils/openfisca_mesures.py`) :
  - scénario miroir choisi sur le sens net de la mesure (avant : personne par personne ; +10 % et −10 % de prime
    d'activité perdaient tous deux ≈ 5 000 emplois au prudent) ;
  - au SMIC relevé, le gain à travailler en plus ne crée pas d'emploi (la demande, comptée par le coût horaire,
    commande).
  - `micro_emploi_2026.csv` recalculé (SMIC relevé : Arthaud +194 700 → +7 000 emplois au prudent ; Mélenchon et
    Roussel +49 700 → +1 500 ; Tondelier et Glucksmann ≈ +28 000 → +1 000).
- **Coût du travail par zone** (`offre.cout_travail_par_point`, `incidence: smic | milieu | prive`) : demande de
  travail cellule par cellule au lieu de l'élasticité uniforme de Mésange. Au SMIC : 22 000 à 29 000 emplois par Md€
  (Mésange : 9 600 à 14 400 ; Trésor-Éco n° 97 : 25 000 à 50 000). Zones déclarées : Philippe PHI-FIS-01b (`milieu`),
  Lisnard LIS-EMP-05 (`smic`).

## 21/11/2026 — fusion de `phase-r` dans `main` (accord d'Adrien), roadmap 1.1 et 1.2 (branche `phase-s`)
- `phase-r` fusionnée dans `main` (0ea9064).
- **1.1, dérive de l'impôt sur le revenu** : barème sur les prix (`statu_quo.baremes_salaires`, décision G3 à
  confirmer) ; élasticité de l'OCDE 1,73 (`statu_quo.elasticite_ir_salaires`). Recettes du statu quo +0,13 point de
  PIB en 2037 au prudent, +0,75 en 2073 ; déficit 2037 au prudent 8,12 → 7,95 %.
- **1.1, répartition par impôt** : bloquée, les tableaux 3.216 et 3.217 de l'Insee (2025) ne sont pas
  téléchargeables depuis l'environnement.
- **1.2** : blocs tous sourcés, indexations comparées au droit actuel (`docs/recoupements.md`) ; paramètre mort
  `statu_quo.defense_2026` retiré.
- `tests/test_coherence_phase_a.py` : l'écart de dividende entre profils est comparé en 2046 (2050 tombe sur le
  croisement des deux profils).
- **Roadmap 2.2** : valeur d'un emploi selon son salaire. Valeur au solde par la cellule OpenFisca de son salaire,
  valeur ajoutée = coût × `offre.travail_part_pib` / `emploi.part_travail_va`. Un canal déclare son salaire
  (« nom@niveau », 1,3 SMIC sinon). Les valeurs uniques de 20 000 et 35 000 € de `programme_commun` et
  `offre.valeur_ajoutee_emploi_micro` sont retirées. Écarts de solde primaire 2037 : moins de 0,07 point.
- **Roadmap 3.3, premier pas** : âge de départ dans la microsimulation (`age_depart`, sept mesures codées, même
  règle pour tous). Couverture du budget « ménages » : Bertrand 90 %, Roussel 76 %, Philippe 64 %, Glucksmann et
  Mélenchon 63 %, Le Pen 55 %, Tondelier 51 %. Paramètres `microsimulation.taux_remplacement_brut` (0,64) et
  `microsimulation.taux_are` (0,57). Reste : minimum de pension des carrières complètes (LFI-RET-03).
- **Roadmap 3.3, minimum de pension** : `population.pension_minimum`, carrière complète lue sur le montant
  (`microsimulation.plancher_carriere_complete`, 1 000 € brut) ; LFI-RET-03 codée (4,3 millions de retraités,
  ≈ 20 Md€ bruts, statique −17,3 Md€) ; couverture de Mélenchon 74 %.

## 22/11/2026 — roadmap 3.4 et 3.5 (branche `phase-s`)
- **Assurance chômage dans la micro** (`population.assurance_chomage`, montant du moteur au prorata des
  allocations) : huit mesures codées.
- **Double compte corrigé** : les mesures d'assurance chômage ne passent plus par l'élasticité agrégée des
  transferts ; leur emploi passe par le canal propre du programme.
- **Cotisations salariales et CSG rendues** : LIS-ECO-02, LIS-ECO-07, RET-ECO-06 codées.
- **Une seule voie** : une mesure qui passe par les prélèvements du travail garde cette voie pour ses lignes de
  prestations.
- Couverture du budget « ménages » : six programmes sur douze au-dessus de 80 %.
- **Roadmap 5.1** : variantes de FR-BDF (Banque de France, WP 1045, mai 2026) rejouées hors calage
  (`outils/variantes_frbdf.py`, `docs/backtests.md`, `tests/test_variantes_frbdf.py`). Signes tous retrouvés ;
  dépense conforme. Impôts directs et TVA : effets d'activité deux fois plus forts que FR-BDF entre 1 et 5 ans
  (calage sur Mésange), TVA rejointe à 10 ans. Prestations : poids des transferts ciblés. À ajouter à la
  régénération : `python -m outils.variantes_frbdf`. Décision possible G9 (fourchette Mésange – FR-BDF dans
  l'incertitude).
- **Roadmap 1.1, répartition des recettes** : `statu_quo.structure_impots` tirée des tableaux 3.216 et 3.217 de
  l'Insee (2025, fournis par Adrien) ; écarts des programmes ≤ 0,012 point.
- **Roadmap 3.1** : consommation par ménage (Budget de famille 2017, TF106) ; huit mesures sur les prix codées ;
  LIS-RET-02 ajoutée (3.3). Couverture : huit programmes au-dessus de 80 %.
- **Roadmap 6.1, premier pas** : `parametres/commun/lois.yaml` et `outils/poids_incertitude.py` (classement
  partiel, 37 cibles sur 78).

- **Roadmap 3.2** : patrimoine par ménage (Histoire de vie et Patrimoine 2020-2021, tranches de revenu disponible) ;
  dix mesures sur le patrimoine et les successions codées. ART-RET-01 codée (pensions calées sur le moteur).
  Couverture : dix programmes au-dessus de 80 %, critère de la phase 3 rempli.
- **Roadmap 2.4** : allocations évitées et prime d'activité d'un emploi en plus tirées de la micro
  (`outils/ppa_emplois.py`) : 10 660 € évités par chômeur (dont 785 € d'aides au logement, nouveau bloc), prime
  d'activité de la famille = 0,32 × celle d'une personne seule. Écarts 2037 : au plus 0,07 point.
- **Roadmap 6.1** : `outils/poids_incertitude.py` par lots dans des processus séparés, reprise sur
  `.cache/poids_incertitude_lignes.jsonl`.
- **Roadmap 2.3** : 15-24 et 25-54 ans selon la projection de l'Insee (figure 2) ; écarts 2037 ≤ 0,003 point.
  Devenir des seniors inchangé (sourcé ; `part_concernee` reste un calage sur la DG Trésor).
- **Roadmap 4.1** : population d'entreprises ramenée au champ d'Ésane (elle recevait les bénéfices de la finance :
  IS 67,7 → 57,0 Md€) et calée sur l'IS de 2025 par groupe de secteurs (DGFiP n° 51, tableau 1).
- **Roadmap 4.2** : 31 % des impôts des entreprises retombent sur les prix (Baker, Sun et Yannelis), répartis selon la
  consommation des déciles ; test salaires + prix + actionnaires = 100 %. Écarts 2037 ≤ 0,02 point.
- **Roadmap 4.3** : bénéfices déplacés par les groupes quand le taux de l'IS change (drapeau `taux_is` : LIS-FIS-03,
  LFI-REC-11) ; Lisnard +0,034 point en 2037.
- **Roadmap 5.2** : déjà couverte (chômage, RSA, aides au logement, prime d'activité, dépenses en volume) ; note dans
  `docs/recoupements.md`.
- **Roadmap 3.6** : population recalée sur les déciles de niveau de vie de l'ERFS 2024 (Insee Première n° 2117) et
  sur les masses des pensions, des indépendants et du chômage ; le calage sur les bénéficiaires tirait la
  distribution vers le bas. Médiane 24 670 → 27 600 € (Insee 27 820). Paramètres de la roadmap 2.4 recalculés.
- **Roadmap 6.1** : classement complet des 78 cibles (`sorties/poids_incertitude.csv`, 52 pèsent) ; lois en attente
  de l'arbitrage du centre.
- **Roadmap 7.1 à 7.3** : test de la bibliothèque commune (même mesure, même coût) ; fiches des 1 116 mesures et
  ordre de travail (`outils/priorites_mesures.py`, `docs/priorites.md`) : Mélenchon, Tondelier, Roussel, puis Philippe
  et Lisnard.
- **Roadmap 4.4** (entrepreneurs individuels à l'impôt sur le revenu) : pas fait ; aucune mesure des programmes ne le
  demande aujourd'hui, l'arbitrage entre dividendes et salaire passe par `dividendes.elasticite_taux_net`.
- **Roadmap 6.2** : corrélation historique productivité – emploi (Insee 1978-2025) de −0,3 à +0,1 selon la fenêtre :
  la borne ρ = 1 du Monte Carlo n'est pas soutenue ; taux manquants.
- **Roadmap 4.4** : `moteur/capital_dirigeants.py` : PFU chiffré par une règle commune (BER-FIS-02, LFI-REC-04,
  REC-20/21), redénomination salaire-dividendes (0, France Stratégie 2023), entrepreneurs individuels qui passent à
  l'IS quand il baisse (de Mooij et Nicodème 2008). Micro : indépendants au bénéfice réel (ils étaient en case 5TA,
  hors IR et CSG) ; population recalée ; IR de la population 123,5 Md€ contre 104 (à expliquer).
- **Derniers trous de la micro** : formules communes `cotisations_employeur`, `heures_supplementaires`,
  `jeunes_enfants` ; 25 mesures codées. Les douze programmes au-dessus de 80 % (de 87 à 100 %).
- **Écart d'impôt sur le revenu expliqué** : 15,5 Md€ de dépenses fiscales que la population n'a pas (emploi à
  domicile, heures supplémentaires, dons, travaux, garde : `microsimulation.niches_ir_non_modelisees`) et 4,2 Md€
  d'un ordre de calcul d'OpenFisca (CSG des pensions oubliée quand l'impôt est demandé en premier ; corrigé dans
  `openfisca_population.simulation`). Population recalée sur 119,5 Md€ ; 123,7 obtenus (+3,5 %).

## Recalcul complet et comparateur (23/11/2026)

- `phase-t` fusionnée dans `main` (bde08ec) ; toutes les sorties régénérées ; 354 tests passent.
- Écart aux résultats publiés le 20/11 (déficit 2037, prudent) : statu quo 9,1 → 7,9 % du PIB (intérêts −0,7 point,
  taux apparent de la roadmap 1.3 ; dépenses −0,4, défense en euros et prestations par prestation ; recettes +0,1).
  Emploi des seniors presque doublé (part concernée 0,7-0,8 au lieu de 0,42) ; dividende de productivité doublé
  (dépenses qui ne suivent que leurs règles de coût). Classement de l'écart de solde primaire presque inchangé.
- Point ouvert : pauvreté de la population vieillie ≈ 18,4 % (Insee 15,4 %) ; seul l'écart à la législation actuelle
  se lit. Mention ajoutée au comparateur.
- Comparateur en ligne : 18 jeux de données et textes des résumés mis à jour.

## Feuille de route du moteur, suite (26/11/2026, après-midi)

- Branches : tout le travail fusionné dans `main` (05df1fc) ; on travaille sur `roadmap` (décision d'Adrien).
- **R2.6** : ruff et mypy dans l'intégration continue ; `outils/photo.py` (photo au bit près). Aucun résultat change.
- **R3.2** : emplois de la rétroaction des taux comptés dans l'emploi publié (ils baissaient déjà le chômage publié et
  les dépenses de chômage). Déficit, dette et chômage inchangés ; emploi 2037 au prudent : Roussel −183 000,
  Mélenchon −131 000, Arthaud −60 000, Tondelier −26 000.
- **R3.4** : balance commerciale signalée par `noyau.hors_domaine` au-delà de 2 points de PIB.
- **R5, IR de la population** : +2,4 % expliqués (calage non convergent +1,7 ; mise à l'échelle du capital après le
  calage +0,8) ; correctif proposé, à faire avec la régénération.

## Régénération complète (26/11/2026, soir)

- Population du 26/11 (bornes des poids 0,1-10, capital au point fixe), puis toute la chaîne : micro des 12
  programmes (Tondelier et Mélenchon en trois parties, la mémoire manquant en un seul processus), vieillissement,
  exports et audits, classement des incertitudes (12 min au lieu d'une heure), Monte Carlo à 600 tirages (47 min
  pour les deux bornes), manifeste. Toutes les sorties sont à jour ; la suite de tests passe en entier.
- Écart de solde primaire 2037 au statu quo, prudent : Bertrand +0,06 ; Retailleau −0,42 ; Philippe −0,87 ;
  Attal −1,16 ; Zemmour −2,36 ; Le Pen −2,61 ; Lisnard −2,68 ; Glucksmann −2,98 ; Tondelier −3,25 ;
  Arthaud −4,71 ; Roussel −9,82 ; Mélenchon −12,31.
- Dette 2037 aux taux du statu quo, prudent (statu quo 154,3 % du PIB) : Bertrand 154,7 ; Retailleau 158,4 ;
  Philippe 162,5 ; Attal 163,7 ; Tondelier 170,5 ; Glucksmann 172,5 ; Lisnard 176,8 ; Le Pen 177,0 ;
  Zemmour 179,2 ; Arthaud 190,4 ; Mélenchon 232,7 ; Roussel 295,2.
- `outils.priorites_mesures` ajouté à la liste de régénération (ses trois fiches étaient périmées).

## Nouveau nucléaire, canal commun (27/11/2026)
- Demande d'Adrien : les EPR qui vont être livrés, avec le prix de l'électricité et la décarbonation, pour tous.
  Statu quo : six EPR2 (calendrier d'EDF, prêt bonifié, contrat pour différence) ; canal `nucleaire` pour les huit
  programmes qui en parlent. Détail et tableau : `docs/nucleaire.md`. Déficit du statu quo 2037 au prudent : +0,04
  point. Sorties à régénérer.

## Analyse indépendante du moteur (27/11/2026)
- Rapport : `docs/audits/analyse_independante_2026-11-27.md` (agent sans contexte, sur roadmap e796068).
- Corrigé tout de suite (erreurs de saisie) : Roussel, nationalisations comptées chaque année (−250 Md€ par an) au
  lieu d'un achat unique en 2029 : déficit 2037 au prudent 33,6 → 25,7 %, dette 333 → 248 % ; Attal, plan « France
  2040 » « en dix ans » sans fin : arrêté en 2037 (déficit 2050 23,7 → 23,4 %). Test : une participation doit avoir une
  fin.
- À arbitrer par Adrien : réaction des taux dans le PIB, effacement par l'inflation et prime du statu quo dans la
  « dette aux taux du statu quo » ; sources manquantes ; 42 annuités de Le Pen.
- Corrigé ensuite (27/11/2026, accord d'Adrien : « ok corrige ») :
  - **Calcul principal sans réaction des marchés** (C2, I2) : `macro.prime_dette` et `macro.baisse_spread` à zéro
    pour le statu quo et les programmes ; les valeurs d'avant vivent dans `macro.prime_dette_reaction` et
    `macro.baisse_spread_reaction`, pour la variante publiée « avec la réaction des marchés »
    (`moteur/reaction_marches.py`, colonnes `deficit_reaction_marches`, `dette_pib_reaction_marches` ; variante de
    `variantes_dette` « avec_reaction_marches », à la place de « sans prime de dette »). Statu quo, prudent : déficit
    2037 7,98 → 7,38 %, dette 2050 243,7 → 209,5 %.
  - **Dette aux taux du statu quo au taux réel du statu quo** (I1) : l'inflation propre au programme n'efface plus
    sa dette.
  - **Mélenchon** : garantie d'autonomie (LFI-PRE-01, LFI-PRE-02) indexée sur les salaires, comme le dit la note
    (avant : bloc pauvreté, à plat). **Attal** : année blanche constante en euros de 2026 (avant : indice du PIB).
    **Le Pen** : 42 annuités (RN-RET-04), barème de LFI-RET-02 au prorata d'une année sur trois.

## 27/11/2026 — Audit I4 : montants des mesures justifiés

- 25 mesures n'avaient ni source ni note (19 Tondelier, 5 Mélenchon, 1 Zemmour). Chacune reçoit une note : page et citation du programme, calcul quand il existe (7 500 infirmiers scolaires × 50 000 € ≈ 0,4 Md€ ; 200 inspecteurs du travail ≈ 0,01 Md€), sinon la mention que le programme ne chiffre pas et que le montant est une enveloppe retenue par le projet.
- Aucune valeur ne change ; l'empreinte des paramètres (champs documentaires exclus) reste b8f68c23d1c4da0f, donc la régénération en cours reste valable.
- Nouveau test `test_hypotheses_lourdes_justifiees` : une mesure HYPOTHESE de plus de 0,5 Md€ doit avoir une source ou une note (391 mesures contrôlées).

## 27/11/2026 — Audit I5 : deux baisses de CSG mal codées dans OpenFisca

- En comparant toutes les mesures à OpenFisca (`outils/controle_micro_macro.py`, y compris celles que le moteur calcule par une fonction), la suppression de la CSG d'activité de Zemmour (ZEM-FIS-01) ressort à −51,5 Md€ contre −87,4 au moteur, et la baisse de 15 Md€ de Glucksmann (GLU-FIS-01b) à −7,7 contre −12,2.
- Cause : les deux réformes changeaient `csg.activite.taux_global` et `csg.activite.deductible`, mais OpenFisca calcule la CSG des revenus d'activité (salariés et indépendants) sur `deductible` + `imposable` ; `taux_global` n'entre dans aucune de ces formules. La part non déductible (2,4 points sur 9,2) restait donc en place. Corrigé dans `programmes/micro_mesures.yaml` (part imposable à zéro pour Zemmour, −0,36 point pour Glucksmann). Les autres réformes de la CSG ne touchent que la part déductible, comme voulu.
- Effet : redistribution (déciles, pauvreté) de Zemmour et Glucksmann, et indices de la population vieillie de ces mesures. Pris dans la régénération en cours (la micro de ces deux programmes n'avait pas encore tourné). Bertrand et Lisnard, déjà calculés, sont relancés à la fin pour que leurs sorties portent l'empreinte des nouveaux paramètres (leurs mesures ne changent pas).

## 27/11/2026 (soir) — Régénération complète et comparateur

- Régénération : micro des 12 programmes (Bertrand et Lisnard relancés après la correction de la CSG), population vieillie, exports, Monte Carlo de 600 tirages, manifeste.
- Lecture principale sans réaction des marchés (décision d'Adrien du 27/11). Prudent 2037, déficit aux taux du statu quo : statu quo 7,4 % (7,9 % publié avant, avec la prime) ; Roussel 19,3 %, Mélenchon 22,5 %, Arthaud 13,3 %, Tondelier 11,2 %, Glucksmann 11,0 %, Le Pen 10,7 %, Lisnard 10,6 %, Zemmour 10,4 %, Attal 8,8 %, Philippe 8,5 %, Retailleau 7,9 %, Bertrand 7,3 %. Avec la réaction des marchés (variante) : statu quo 8,0 %, Roussel 25,7 %, Mélenchon 29,7 %.
- Sans la prime, le PIB des programmes très déficitaires ne paie plus le renchérissement du crédit : Mélenchon −2,9 → −2,2 % au statu quo en 2037, Roussel −6,0 → −5,0 % (Roussel compte aussi la correction des nationalisations).
- Comparateur : les libellés « avec la réaction des marchés » (accroche, tuiles, deux graphiques, synthèse, onglet Comparer) lisent les colonnes `deficit_reaction_marches` et `dette_pib_reaction_marches` ; la variante « sans prime » devient « avec la réaction des marchés » ; la décomposition dit que la prime est nulle dans le calcul publié ; la limite sur le nucléaire décrit le nouveau canal (EPR2) ; résumés recalés (déficits aux taux du statu quo).

## 27/11/2026 (nuit) — Décisions d'Adrien : BCE, point de départ, assurance chômage

- **BCE hors du calcul publié** (« c'est un comparateur de programmes ») : `bouclage.bce.active` faux. Comme dans Mésange, les effets sont chiffrés à taux constants ; le taux nominal ne suit plus l'inflation propre au programme.
- **Point de départ (D3)** : 2027 et 2028 projetées avec la croissance de la Banque de France (0,9 % et 1,2 %) dans le calcul publié ; l'ancienne convention devient la variante « économie de 2026 placée en 2029 ».
- **Assurance chômage** : barème commun sourcé par type de réforme (`docs/assurance_chomage.md`), à la place des valeurs propres à chaque programme. Au prudent : Philippe −0,30 point (contre −0,2), Attal −0,18 (−0,2), Retailleau −0,20 (−0,3), Lisnard −0,025 (−0,1) ; abrogations +0,6 (inchangé au prudent, +0,4 au médian au lieu de +0,45).
- **Prix de l'électricité vers l'activité** (décision d'Adrien) : le coût du système électrique du parc déclaré passe à la demande, au poids de la facture énergétique (`docs/nucleaire.md`).
- Ouvert : dans la variante « avec la réaction des marchés », le point fixe de la baisse de l'écart de taux n'est plus atteint pour l'optimiste de Retailleau (10 passes, dernière gardée). Sans effet sur le calcul publié.
- Validation FR-BDF : à taux constants (BCE hors du calcul), la consommation publique donne 0,80 point de PIB à 5 ans (Mésange 0,83, FR-BDF 0,61) ; l'écart à 25 % n'est plus tenu qu'à 1-3 ans.

## 28/11/2026 (matin) — Régénération complète et comparateur

- Régénération complète (micro des 12 programmes, population vieillie, exports, Monte Carlo de 600 tirages, manifeste) avec les décisions de la nuit : BCE hors du calcul, 2027-2028 projetées, barème commun de l'assurance chômage, prix de l'électricité vers l'activité, économies nommées. Suite de tests au vert (379).
- Prudent 2037, déficit aux taux du statu quo : statu quo 7,3 % ; Bertrand 7,2, Retailleau 7,8, Philippe 8,3, Attal 8,7, Zemmour 10,2, Lisnard 10,4, Le Pen 10,5, Glucksmann 10,7, Tondelier 11,0, Arthaud 13,0, Roussel 18,8, Mélenchon 21,9. Dette du statu quo aux taux du statu quo : 150 % du PIB.
- Comparateur : données envoyées ; tableau « Économies nommées et précédents » dans Fiabilité ; variante « économie de 2026 placée en 2029 » ; méthode sans réaction de la BCE ; résumés recalés.

## 28/11/2026 — Bertrand retiré, écarts micro/macro revus, arbitrages

- **Bertrand retiré du comparateur** (plus en campagne, décision d'Adrien) : hors de `programmes/publies.yaml`, de la variante des fonds et du Monte Carlo ; son dossier reste comme programme de test.
- **Écarts micro/macro revus un par un** :
  - Erreur de la micro : la hausse de la CSG du capital de Tondelier (REC-20/21) changeait `taux_deductible`, alors qu'OpenFisca calcule la CSG des revenus du capital sur `taux_global` (produits de placement) : sans effet jusqu'ici. Corrigé.
  - Règle commune du moteur : une mesure codée en montant sur les pensions change aussi les prélèvements sur ces pensions, au taux moyen du statu quo, comme les mesures de retraite calculées (`bibliotheque.prelevements_pensions`) ; sauf minimum vieillesse et petites pensions (`hors_prelevements`). Touche Arthaud, Glucksmann, Le Pen, Mélenchon, Philippe et Tondelier.
  - Pensions au-delà de 2 000 € : 65 % de la masse (DÉCISION d'Adrien ; 71 % dans la population, qui a un peu trop de hautes pensions ; avant, 35 à 45 %, encadrement non retrouvé chez la Drees). Économie de Lisnard (LIS-RET-01) presque doublée, Tondelier (RET-04) 3,5 → 7,0 Md€.
  - Garantie des jeunes de Mélenchon (LFI-PRE-02) recalée sur la micro : 13,7 Md€ au prudent (DÉCISION d'Adrien).
  - Expliqués et gardés : COT-02, REC-10 (Tondelier), PCF-PRE-01 (jeunes au foyer parental dans OpenFisca), RN-FAM-01 (ASF trop forte dans la population : 4,5 Md€ contre 3,3), ZEM-KNA-04 (statique ≈ médian), LIS-SOC-01 (gardé à 4,3 Md€, DÉCISION d'Adrien).
- **Arbitrages d'Adrien** : Le Pen 10 EPR (validé) ; G3 barème de l'IR sur les prix (confirmé) ; dégressivité de Retailleau à 1 Md€ ; seuil de 1 550 € d'ART-RET-01 ; G9 : fourchette Mésange – FR-BDF dans l'incertitude (`bouclage.echelle_profils_impots`, lu dans la colonne médiane : calcul publié inchangé).
- Régénération complète du 28/11 après-midi (sans Bertrand), suite de tests au vert. Contrôle micro/macro : arriéré vidé ; LIS-RET-01 (−13 %), RET-04 (−16 %), ART-RET-01 (−21 %), LFI-PRE-02 (0 %) sous 30 % ; REC-20/21 à +31 % (statique contre réponse des dividendes), expliqué.
- Prudent 2037, déficit aux taux du statu quo : statu quo 7,3 % ; Retailleau 7,8, Philippe 8,3, Attal 8,7, Zemmour 10,2, Lisnard 10,2, Le Pen 10,5, Glucksmann 10,7, Tondelier 10,9, Arthaud 13,0, Roussel 18,8, Mélenchon 21,9.

## 28/11/2026 (soir) — SMIC de Tondelier par la règle commune, ASF calée sur la masse

- **M6, SMIC de Tondelier** : son code propre est remplacé par `bibliotheque.smic`, comme Mélenchon et Arthaud. Privé identique au centime près. Les agents publics au SMIC (1,6 Md€ de coût à plein effet, 1,15 million d'agents), absents jusqu'ici, sont comptés seulement pour la part que la grille FP-02 (+10 % pour B et C, montée 2028-2032, plus haute que la hausse du SMIC de 7,7 %) ne couvre pas encore : 50 % en 2027, 74 % en 2028, 48 % en 2029, 22 % en 2030, rien ensuite (pas de double compte). Effet net ≈ +0,4 Md€ de dépense en 2028, nul à partir de 2031.
- **ASF dans la micro** : les familles monoparentales ont le bon nombre d'enfants (48/35/13/4 %, Insee 2020 : 47,6/35,5/12,0/4,9). L'écart de RN-FAM-01 venait du calage : l'ASF n'est pas payée pour tous les enfants d'une famille bénéficiaire (Cnaf 2024 : 3 120 M€ pour 909 000 familles, ≈ 1,44 enfant), et le tirage de 1 561 familles éligibles réalisait 4,5 Md€ pour 3,9 attendus. Tirage désormais calé sur la masse réalisée (3,47 Md€ en 2026 : 3 120 M€ × 1,037² × BMAF 2026/2024) ; 0,81 à 0,89 million de familles servies.
- Bertrand : dossier gardé comme programme de test (hors comparateur).

## 29/11/2026 (nuit) — Le médian devient le scénario de référence

- **DÉCISION d'Adrien (28/11 soir)** : le comparateur et les analyses regardent le scénario médian (avant : le prudent). `noyau.SCENARIO_REFERENCE = "median"` pour les sorties à un seul scénario : population vieillie (pauvreté, Gini, déciles), poids des lectures, inventaire C1, incidence des entreprises, couverture micro, contrôle micro/macro, page statique ; dans la micro, montants du moteur répartis entre ménages (successions, patrimoine, carburants, petite enfance…), seniors, salaires et emploi. Comparateur ouvert sur le médian, résumés réécrits au médian (prudent entre parenthèses).
- Contrôle micro/macro au médian (DÉCISION d'Adrien) : les écarts de montants répartis et des mesures de chômage disparaissent ; 7 nouveaux écarts expliqués ou proposés au recalage (conditions de résidence de Retailleau et Lisnard, allocation familiale unique de Philippe, garantie d'autonomie de Mélenchon : en attente de la réponse d'Adrien).
- Régénération complète (micro des 12 programmes, vieillissement, exports, Monte Carlo de 600 tirages) avec M6 et l'ASF calée sur la Cnaf. Une micro de Tondelier et de Mélenchon tuée par manque de mémoire (tests lancés en parallèle) a été relancée seule.
- Médian 2037, déficit aux taux du statu quo : statu quo 6,2 % ; Philippe 5,9, Retailleau 6,0, Attal 6,5, Lisnard 7,6, Zemmour 7,8, Tondelier 7,9, Le Pen 8,3, Glucksmann 8,7, Arthaud 9,5, Roussel 14,7, Mélenchon 16,6. Philippe et Retailleau passent sous le statu quo ; Tondelier passe devant Glucksmann sur le déficit et la dette, Glucksmann reste devant sur l'activité.
- consommation.exposant : url et page (Insee Première n° 1815, figures 1 et 4).

## 29/11/2026 (matin) — Décisions d'Adrien avant la prochaine régénération

- **Règle de la micro (DÉCISION)** : elle fait foi, au médian, pour les mesures qui appliquent un barème à des revenus calés (impôt sur le revenu, CSG, cotisations, prestations, minima) ; pour un attribut imputé (nationalité, patrimoine, durée au RSA) ou un montant réparti, le moteur fait foi et la micro sert de contrôle. Avant tout recalage : bootstrap des ménages (intervalle à 90 % par mesure ; une mesure trop bruitée garde le moteur) et masses de 2026 comparées aux comptes officiels. Quand la micro fait foi, les autres scénarios gardent leur écart relatif actuel au médian. Prestation nouvelle : recours complet.
- **Conditions de résidence** : RET-IMM-03 et LIS-ECO-03b calées sur l'étude d'impact de 2024 (0,5 / 1,0 / 1,5 / 2,0 Md€, plus l'export chez Lisnard) ; Le Pen garde un périmètre plus large sur la même base (à appliquer).
- **Monte Carlo (6.1)** : centre = colonne médiane ; la littérature donne les centiles 10 et 90 (lois à écrire : IA, tendance de productivité, réformes de structure, prime de dette).
- **Lectures validées (DÉCISION)** : réformes de structure de Mélenchon, Lisnard et Glucksmann ; solde migratoire de Lisnard et Zemmour ; fraude de Roussel (40 %) ; logement de Retailleau (1). Roussel : réformes de structure −1,0 (transports à 0). Attal : IA proportionnelle au budget, sans palier, avec une source du rendement (à faire).
- Bertrand gardé comme programme de test. Ordre : appliquer tout ça, régénérer, puis les 35 lectures légères.

## 29/11/2026 (soir) — Régénération après les décisions du matin

- Régénération complète avec la productivité tendancielle médiane à 0,7 % (DÉCISION), la micro ramenée aux masses officielles et les 9 recalages. Le conteneur a redémarré pendant le Monte Carlo (tirage 214 sur 600 de la série ρ = 1) : reprise sur les tirages déjà écrits (suite.sh ne les efface plus).
- Médian 2037, déficit aux taux du statu quo : statu quo 6,8 % (prudent 7,9) ; Retailleau 6,6, Philippe 6,6, Attal 7,2, Lisnard 8,2, Zemmour 8,3, Tondelier 8,4, Le Pen 8,9, Glucksmann 9,3, Arthaud 10,1, Roussel 15,0, Mélenchon 17,8. Classement inchangé à l'exception de Retailleau, qui passe à égalité avec Philippe ; Philippe et Retailleau restent sous le statu quo.
- Contrôle micro/macro : LIS-ECO-03b, RET-IMM-03, PHI-SOC-01 et LFI-PRE-01 recalés, leurs explications retirées de ecarts_micro_macro.yaml.
- fiabilite_micro.csv inscrit au manifeste (l'outil appelle maintenant trace.enregistrer) : coûts OpenFisca vérifiés identiques à ceux de la micro régénérée.
- Comparateur : 19 jeux de données remplacés ; résumés réécrits avec les chiffres médians du soir ; à l'ouverture, page d'accueil, scénario médian et programmes tirés au hasard (plus d'ordre alphabétique, plus de choix repris d'une visite précédente).

## 02/12/2026 — Monte Carlo : reprise versionnée ; plus aucune trace du programme de test

- **Reprise des tirages** (`moteur/incertitude.py`) : une signature (graine, rho, programmes, `trace.empreinte_calcul` : valeurs des paramètres, autres fichiers de `parametres/`, code du moteur et des programmes) est écrite à côté du fichier de tirages. Sans signature ou avec une autre signature, le fichier est recalculé en entier. Avant, la reprise complétait le fichier avec des tirages d'un ancien état du modèle, et le manifeste les réinscrivait avec l'empreinte des paramètres courants. Les tirages actuels n'ont pas de signature : le prochain `python -m moteur.incertitude` repart de zéro.
- **Rangs de Spearman** : rang moyen pour les ex æquo. À rho = 1, les coefficients de sensibilité bougent à la 4e décimale ; rien à rho = 0.
- **Programme de test** : plus aucune mention dans le dépôt (code, paramètres, tests, sorties, documentation, ce journal). Retirés du journal : les entrées du 28 au 30 octobre et celles qui ne concernaient que lui. Lanceur Windows refait pour le comparateur ; `docs/demographie.md`, `docs/entreprises.md` et `docs/ecologie.md` réduits à ce qui sert au comparateur ; groupe de mesures des prestations renommé « Prestations sociales » ; groupe de paramètres `successions` retiré (rien ne le lisait) ; les notes historiques des paramètres deviennent un champ documentaire. Test de garde : `tests/test_independance.py::test_aucune_mention_du_programme_de_test`.
- Photo du moteur identique au bit près (139 475 valeurs, dont 6 tirages). Sorties régénérées : `comparaison_ecarts.csv`, `comparaison_mesures.csv` et `comparateur.html` (libellé seulement), `c1_commun.json` (notes seulement). Empreinte des paramètres reportée au manifeste pour les autres sorties.
- **Ancien classeur de chiffrage** : plus aucune mention dans le dépôt. Les valeurs anciennes que rien ne lisait (champ `v235` des paramètres) sont retirées ; les notes anciennes deviennent le champ documentaire `note_historique` ; les renvois à des cellules du classeur sont remplacés par la source qu'ils désignaient ou retirés. `docs/sourcage.md` réduit à ses règles et aux sources vérifiables. Photo du moteur identique au bit près ; `sources_poids.csv`, `c1_commun.json` et `comparateur.html` régénérés (textes seulement). Le classeur reste lisible hors du dépôt, dans une Sheet de Claude (« Classeur de chiffrage v235 »).

## 02/12/2026 — Le Pen : contre-budget du 6 octobre intégré (branche `rn-contre-budget`, à arbitrer)

- **Source** : dossier de presse du RN (41 pages) reçu d'Adrien. 125 lignes chiffrées de 2027 à 2031 transcrites (`programmes/le_pen/contre_budget_2026-10-06.csv`), cinq sous-totaux du document retrouvés au dixième près.
- **Revue ligne par ligne** (`docs/le_pen_contre_budget.md`) : 31 crédibles, 17 plausibles, 29 surestimées, 12 très surestimées, 3 non crédibles, 7 sous-estimées, 6 sans effet sur le déficit (CEE, TURPE, biogaz, BTF, CNRACL, HLM), 5 obstacles juridiques, le reste calculé par le moteur, déjà compté ou hors période. 67 mesures nouvelles `RN-CB-xxx`, chacune avec son type pour les effets économiques (barème commun).
- **Mesures revues** : « 100 % Rénov' » devient une économie (prêt à la place de MaPrimeRénov'), composante carbone retirée (limitée à 2027 dans le document), successions (immobilier jusqu'à 300 000 €), Dutreil à part, prisons (30 000 places), TVA des produits essentiels.
- **Résultat** (effet sur le solde en 2032, Md€) : prudent −76,1 (avant −67,7), médian −46,2 (−50,6), optimiste −6,9 (−27,0). Le document affiche +140 Md€ nets en 2031.
- **Lectures à arbitrer** : priorité nationale, AAH (seuil de 50 ou 60 %), EDF, autoroutes, composante carbone, « 100 % Rénov' », mesures du PLF 2027 rejetées, mesures du programme absentes du document. Sorties non régénérées (après arbitrage).

## 02/12/2026 — Chiffrages annoncés surestimés signalés dans le comparateur (tous les programmes)

- Demande d'Adrien : marquer les mesures dont le chiffrage annoncé est surestimé (orange) ou très surestimé (rouge).
- **Donnée** : champ `annonce` ({md, annee, source}) dans la valeur de 120 mesures dont le candidat donne le montant : Le Pen 75 (contre-budget, année de l'effet annoncé le plus fort), Zemmour 23 (plan Knafo et parti), Retailleau 5, Philippe 2, Attal, Glucksmann, Lisnard, Roussel, Tondelier 1 chacun ; Mélenchon et Arthaud n'en chiffrent aucune.
- **Règle commune** (`alertes_annonces.seuils`, `moteur/alertes.py`, à valider) : économies et recettes seulement ; effet annoncé / effet estimé au médian, à plein effet ; surestimé ≥ 1,5, très surestimé ≥ 3 ou effet estimé nul ou contraire. Indicateur seulement : aucun chiffre ne change.
- **Comparateur** : colonnes `alerte`, `annonce_md`, `estime_md` dans `comparaison_mesures.csv` ; signe ⚠ orange ou rouge avant la mesure, info-bulle avec les deux montants, légende, filtre « Chiffrage annoncé ».
- Médian 2032 : Le Pen 26 très surestimées et 11 surestimées, Zemmour 5 et 15, Retailleau 4 surestimées, Philippe 2, Glucksmann et Tondelier 1, Roussel 1 très surestimée.

## 02/12/2026 — Le Pen : arbitrages d'Adrien et régénération complète des sorties

- **Décisions** : priorité nationale 0 à 6 Md€ ; AAH à 60 % (crise, prudent) et 50 % (médian, optimiste) ; EDF perte de 0,5 à 2,5 Md€ ; autoroutes reprises à l'échéance ; composante carbone retirée ; « 100 % Rénov' » en économie ; mesures du PLF 2027 rejetées non comptées ; seuils d'alerte 1,5 et 3 conservés ; « familles de travailleurs » (RN-CB-069, 5,3 Md€, contenu non publié) retirée (66 mesures nouvelles).
- **Régénération réelle** de toutes les sorties (Monte-Carlo 600 tirages par borne, micro de 11 programmes, ménages types, comparaison) ; Mélenchon et Tondelier calculés en 4 parties (mémoire). Fichiers orphelins `tondelier_20xx_vieillissement*` supprimés. Bertrand reste hors des sorties publiées.
- **Le Pen** (déficit 2037) : médian 8,6 % du PIB (statu quo 6,8), prudent 11,3 % (7,9) ; dette 2037 médian 159 %, prudent 179 % ; emploi 2037 médian −563 k, prudent −866 k.
- Tests : 382 passés ; vérification de traçabilité vide.

## 03/12/2026 — LFI : contre-budget 2026 transcrit, montants annoncés étiquetés

- Document lu en entier (68 pages) ; 143 lignes chiffrées transcrites (`programmes/melenchon/contre_budget_2026-10-24.csv`), totaux conformes au tableau d'équilibre (recettes 183,5 / 183,6 ; dépenses 167,8 / 167,9). Le contre-budget 2027 n'est pas trouvé : on s'en tient à celui de 2026 (décision d'Adrien).
- 13 mesures Mélenchon portent `annonce` : 4 en rouge (ISF, successions, impôt universel, IS progressif), 5 en orange (Zucman, TTF, CVAE, niches, heures supplémentaires), 4 sans alerte. Détail : `docs/lfi_contre_budget.md`.
- `annonce` devient un champ documentaire de la traçabilité (aucun calcul ne le lit ; empreinte vérifiée identique). Manifeste ré-estampillé, `export_comparaison` relancé. Seuil arrondi à 9 décimales : une alerte orange de plus chez Le Pen (RN-CB-032, rapport exactement 1,5).
- Test ajouté : `test_contre_budget_lfi_2026_transcrit_et_tags`.

## 03/12/2026 — Comparateur : mesures par onglet, alertes plus lisibles, refonte légère
- **Mesures dans les onglets** (Économie, Emploi, Population, Ménages types, Écologie) : chaque mesure de `comparaison_mesures.csv` est rangée dans un seul onglet, d'après son code (EMP, SAL, IMM, MIG, PRE, INV…) puis les mots de son libellé, sinon Économie. La Vue d'ensemble garde la liste complète (recherche, filtre ⚠).
- **Alertes** : orange `⚠`, rouge `⚠⚠` (couleurs plus tranchées). Résumé de Mélenchon : phrase sur les 13 montants annoncés (contre-budget LFI 2026) et les 9 lignes ⚠.
- **Refonte** : pastilles de programme aux couleurs des partis, onglets en pastilles, notes et résumé repliés (un clic pour lire la suite), tuiles plus grandes.
- Site statique `comparateur-2027.zip` régénéré avec les CSV du `main`.

## 03/12/2026 — Consommation : volumes, TVA en retour et marges (branche `consommation`)
Demande d'Adrien : la consommation avec les recettes fiscales en plus ou en moins, l'impact sur les entreprises
concernées, le blocage des prix ; les entreprises ensuite. Ajout de `moteur/consommation.py` et du bloc
`consommation_prix` (Labandeira et al. 2017 ; Benedek et al. 2015), annotation `prix:` de RN-FIS-01, RN-FIS-02, PCF-FIS-06
et PCF-FIS-07. Médian : +0,17 Md€ de TVA en retour en 2029 sur la TVA énergie du RN, +0,35 Md€ d'IS sur les marges de
RN-FIS-02, +0,8 Md€ de fiscalité sur les volumes en plus du carburant bloqué de Roussel. Sorties non régénérées (voir
docs/consommation.md). Tests : tests/test_consommation.py.

## 03/12/2026 (suite) — Régénération complète avec la consommation, la TVA calée sur la micro et la micro des entreprises
- Régénérés : Monte Carlo (600 tirages, deux corrélations), micro des ménages (Mélenchon et Tondelier en trois parties : mémoire),
  vieillissement, ménages types, incidence, contrôles micro/macro, couverture, fiabilité, entreprises, bilans, page publique.
- Nouveaux fichiers suivis : micro_entreprises_consommation.csv, micro_entreprises_comportement.csv, reconciliation_lisnard.csv ;
  colonnes `tva_induite_ensemble_md` dans les déciles de la micro.
- Tests : 219 passent après mise à jour de deux repères (Retailleau optimiste 2073 : 2,592 et 4,566 au lieu de 2,475 et 4,417, TVA
  calée ; url et page de la répercussion de la TVA, Benedek et al. 2015).
- Écriture des CSV réunis de la micro : union des champs (une colonne ajoutée faisait échouer la réunion).
- Branche `consommation-v2` : améliorations de la micro (poids par décile, flux des entreprises sur les ménages de la micro, facteur par
  année et scénario) codées et testées sans OpenFisca, à valider sur la micro (docs/consommation.md).

## 03/12/2026 (soir) — Fonds de capitalisation dans la macro de tous les programmes qui estiment des versements

- **Décision d'Adrien :** les programmes qui proposent une capitalisation et dont les versements au fonds sont estimés
  portent le fonds dans la macro : Philippe (PHI-RET-05, versement de l'État), Retailleau, Le Pen et Zemmour (lecture
  commune du 16/11, `capitalisation_obligatoire`), Lisnard (économie de la désindexation versée au fonds public).
  Exclus : Attal (capitalisation non chiffrée), Bertrand (hors comparateur, mais traité par la même règle).
- **Règle commune** (`moteur/capital.fonds_investi`, branchée dans `offre.effets` par la clé physique `fonds_investi_md`) :
  versements × (1 − éviction de l'épargne volontaire, `consommation.eviction_epargne_volontaire`) investis dans le capital
  des entreprises, usure `macro.usure_capital`, PIB en plus = capital × (rendement net + usure), avec le dividende de
  productivité des autres effets de capital. Aucun effet sur le solde ou la dette par le fonds lui-même : il reste hors
  administrations publiques (sauf Lisnard, fonds public) ; seul le PIB en plus rapporte des recettes.
- **Ordres de grandeur (médian, PIB en plus) :** Philippe 3,6 Md€ en 2037 et 7,2 en 2050 ; Retailleau, Le Pen et Zemmour
  1,0 et 4,1 ; Lisnard 12,7 et 13,4 (la désindexation rapporte 14 Md€ par an, tous investis).
- **Micro :** rien à changer pour le revenu disponible (la part salariale y est déjà). Les droits accumulés par les
  ménages (patrimoine par décile) restent à coder.
- Retailleau, optimiste 2073 : déficit 2,592 → 2,291 (4,566 → 4,198 sans le point fixe). À régénérer : sorties de Philippe,
  Retailleau, Le Pen, Zemmour, Lisnard, Monte Carlo, comparateur.

## 03/12/2026 (soir, suite) — Droits du fonds par décile (micro) et grille de productivité

- **Micro :** `outils/export_droits_fonds.py` → `sorties/micro_droits_fonds.csv` : droits accumulés par décile en 2037 et
  2050 (versements du moteur capitalisés au rendement net réel, 4,2 % au médian ; répartis selon les salariés du privé de
  chaque décile). Philippe : 22 Md€ au D5 et 31 Md€ au D10 en 2050 ; Retailleau, Le Pen, Zemmour : 10 et 14 Md€.
  Pas de revenu disponible changé (des droits, pas un revenu). Lisnard : fonds collectif public, pas de droits individuels.
- **Productivité (`macro.tendance`), décision d'Adrien du 03/12 après croisement des sources :** crise 0,4 %, prudent
  0,7 % (COR 2026), médian 1,0 % (moyenne sur 35 ans du COR, entre le COR et la Commission), optimiste 1,2 %
  (Ageing Report 2024 de la Commission, via la DG Trésor). Avant (29/11) : 0,4 / 0,4 / 0,7 / 1,0. Retailleau, médian :
  déficit 2037 6,58 → 6,03 % du PIB, 2073 18,3 → 13,5. Test du point fixe : l'optimiste de Retailleau (1,2 %) n'oscille
  plus, la garde contre les cycles ne s'exerce plus sur ce cas.
- Sorties régénérées vite : incidence des entreprises. Reste à régénérer : tout le reste (micro, Monte Carlo, comparateur).

- **Mesures de prix annotées (03/12/2026, soir) :** accise des carburants de Zemmour (ZEM-FIS-01b : prix −14,2 %, fiscalité sur
  les volumes en plus), TVA écologique de Tondelier (REC-40, hook ajouté à son pipeline) et TVA du solaire de Retailleau
  (RET-ENE-02b). Toutes les mesures de TVA et d'accise nommées passent maintenant par `moteur/consommation.py`. Zemmour, médian :
  +1,7 Md€ de fiscalité sur les volumes en 2030 (3,0 en 2037) contre −11,7 Md€ d'accise ; Tondelier : TVA en retour −0,02 Md€,
  IS −0,6 Md€ (marges qui absorbent 70 % de la hausse). Retailleau, optimiste 2073 : 0,178 (avant 0,176).

- **Relecture indépendante (Opus) des commits du jour, et suites (03/12/2026, soir) :**
  - **B1, décision d'Adrien : « modéliser les fonds ».** Lisnard : l'économie de la désindexation n'est plus comptée deux fois.
    Le fonds public achète des actifs (poste « participations » négatif : la dette brute ne baisse pas), touche le rendement
    financier de ses actifs (`fonds_capitalisation.rendement_financier`, médian 3,2 %, HYPOTHESE) en recette publique, et la
    macro n'investit dans le capital que la part qui devient de l'épargne nationale (poids de demande des retraites, 0,6 ; clé
    physique `fonds_investi_net_md`, sans éviction). PIB du fonds en plus : 9,1 Md€ en 2037, 9,8 en 2050 (avant : 12,8 et 13,9).
    Déficit médian de Lisnard : 7,37 → 7,57 % du PIB en 2037.
  - **B2 :** l'export du comparateur ne range plus les versements du fonds parmi les émissions.
  - **Restent à traiter (relecture) :** C1 (fonds de Philippe financé par le déficit : capital créé sans épargne), C2 (consommation
    en moins des cotisations obligatoires), C3 (même règle de rendement pour la macro et les droits par décile), C4 (élasticité du
    prix bloqué lue dans le mauvais scénario), C5 (part fiscale de Zemmour 0,379), C6 (poids de demande des lignes de prix),
    C7 (base hors taxe de la hausse de TVA). Test du point fixe à remplacer par un cas où les deux voies diffèrent.

- **Relecture, suite (03/12/2026, soir) : C4 à C7 corrigés.** C4 : un prix bloqué à la baisse prend l'élasticité de son propre scénario
  (avant : le miroir, donc le médian prenait celle du prudent et la crise celle de l'optimiste) ; volume positif quand le prix baisse,
  recette = M × k × volume / d (même résultat qu'avant au signe près : deux erreurs qui s'annulaient). Zemmour, crise : fiscalité
  sur les volumes 2,1 Md€ en 2037 (avant ≈ 2,5 de façon incohérente avec le scénario). C5 : part fiscale de la baisse d'accise de
  Zemmour 0,426 → 0,379 (accise 0,413 € + TVA 0,250 € sur un prix de 1,50 €). C6 : les lignes de volumes et de TVA en retour pèsent
  dans la demande comme la consommation (0,55), la ligne d'IS comme le capital des entreprises (0,3). C7 : la part non répercutée
  baisse la base hors taxe : marge absorbée (1 − rép.) × M / (1 + τ1) ; IS au taux effectif des employeurs soumis à l'IS ; nouvelle
  ligne « TVA : prix hors taxe qui baisse (ou monte) ». Tondelier, médian 2030 : IS −0,48 Md€, TVA −0,53 Md€ (avant IS −0,64).

- **Relecture, fin (03/12/2026, soir) : C1 écarté, C2 et C3 faits.**
  - **C1 écarté (décision d'Adrien) :** le fonds de Philippe garde 100 % de son versement en capital. Le candidat n'a pas annoncé
    qu'il serait financé par l'emprunt ; le coût de la dette passe par les intérêts et l'écart de taux, comme pour les autres
    investissements publics. À lire comme un effet haut : le modèle ne regarde pas si l'épargne qui alimente le fonds est nouvelle.
  - **C2 :** la capitalisation obligatoire (Retailleau, Le Pen, Zemmour) baisse la consommation de la part des cotisations
    privées qui ne remplace pas de l'épargne volontaire : clé physique `demande_md` (impulsion de demande, sans solde).
    Retailleau, médian : −0,5 Md€ de demande en 2030, −1,7 en 2037.
  - **C3 :** une seule règle de rendement : le fonds réinvestit son rendement financier (`fonds_capitalisation.rendement_financier`,
    3,2 % au médian) dans la macro (K = K × (1 + r) + versements, usure remplacée par la part brute du rendement), dans les droits par
    décile et dans le revenu du fonds de Lisnard. PIB du fonds en plus, médian, 2050 : Philippe 21,6 Md€ (avant 7,6), Retailleau,
    Le Pen, Zemmour 9,8 (avant 4,3), Lisnard 39 (avant 9,8). Effet haut, à signaler au comparateur. Retailleau, optimiste 2073 :
    déficit −0,415 (avant 0,179).

- **TVA calée sur la micro, recalculée (03/12/2026, soir) :** les effets macro ont changé (productivité 0,4 / 0,7 / 1,0 / 1,2 %, fonds dans la
  macro), donc la TVA implicite de la macro aussi ; `parametres/donnees/micro_tva_2026.csv` refait pour les 11 programmes (OpenFisca,
  environ une minute chacun). Facteurs : Retailleau 0,55 → 0,61 (micro +0,19, macro +0,31 Md€) ; Lisnard 1,47 → 1,39 ; Mélenchon
  0,64 → 0,63 ; Arthaud 1,37 ; Attal 1,54 ; Roussel 0,51 ; Philippe, Le Pen, Zemmour 2,00 (borné : micro 1,3 à 7,2 contre macro 0,2 à
  3,2) ; Glucksmann et Tondelier 0,50 (borné). Retailleau, optimiste 2073 : déficit −0,433.

## 04/12/2026 — Régénération complète

- Après : productivité 0,4 / 0,7 / 1,0 / 1,2 %, fonds de capitalisation dans la macro et la micro, mesures de prix annotées et corrigées,
  TVA calée sur la micro recalculée. Monte Carlo de 600 tirages, micro des 11 programmes (Mélenchon et Tondelier en parties),
  vieillissement, exports, droits du fonds, fiabilité de la micro, entreprises, réconciliation, comparateur, site et archive.
- Suite de tests : 397 passent.

- **04/12/2026 :** test du point fixe réécrit sur l'optimiste de Lisnard (4 passes, déficit 2073 de −1,18 sans point fixe, −1,38 avec) ;
  mention d'un effet haut pour les fonds de capitalisation dans la méthode du comparateur (`index.html`).
- **04/12/2026 :** carte « Droits accumulés dans le fonds de capitalisation » dans la vue Population du comparateur (barres par décile,
  `comparaison_droits_fonds.csv`, 2037 ou 2050 selon l'année choisie, scénario médian) ; message pour les programmes sans fonds chiffré.

## 04/12/2026 (soir) — Décisions d'Adrien et régénération complète

- **Médian symétrique :** `moteur/miroir.py` est la table unique (prudent ↔ médian, crise ↔ optimiste), importée par tous les modules (dix copies avant).
  Conséquence : le prudent et le médian lisent le même multiplicateur, et le Monte Carlo ne dépasse jamais 1,0 pour le multiplicateur.
  Limites non corrigées : cliquet du multiplicateur (le sien ou celui du miroir selon le signe de la variation) ; réaction des marchés non lissée.
- **OAT à 4,75 % constant** (`macro.taux_long_terme`) : Trading Economics (10/11/2026), pic Saxo à 5,07 % (21/10) ; prévisions : swaps BCE 2,72 % / 3,20 %,
  Pictet 5–6 %. Le niveau absolu des déficits dépend surtout de ce taux : variantes publiées à 1 %, 3 % et 4 % (`outils/variantes_dette.py`).
  Statu quo médian 2037 : déficit 3,2 % (1 %), 5,1 % (3 %), 6,2 % (4 %), 7,1 % (4,75 %).
- **Fonds de capitalisation, sortie du capital :** rentes versées de 64 ans à 20 ans de rente, rendement décroissant avec le capital
  (capital des SNF 2,2 fois le PIB, part du capital 0,32), trois types de flux (tous les salariés, nouveaux entrants, réserve publique de Lisnard).
- **TVA calée :** facteur micro/macro sur le périmètre ménages seuls, appliqué à la seule ligne des ménages ; hors de [0,5 ; 2], facteur 1 et écart publié
  (Arthaud, Attal, Lisnard, Mélenchon, Philippe, Retailleau, Zemmour). Le retour de TVA est net des achats déplacés (κ = τ/(1+τ), τ moyen 0,125).
- **Micro :** étudiants exclus du premier décile ; garantie de niveau de vie à 60 % de la médiane (LFI-PRE-01 : 37,1 Md€ au médian, 33,5 avant ;
  LFI-PRE-02 : 14,4) ; éviction des emplois garantis par la règle commune ({1,5 ; 1,0 ; 0,5 ; 0,25}) ; prestations vieillies comme le moteur
  (indice des salaires) ; Zemmour : carburants −40 centimes TTC (ZEM-FIS-01b, source Selectra/JDD 15/11).
- **Pauvreté de Le Pen** publiée avec la mention de couverture partielle (73 % du budget ménages codé, seuil 80 %).
- **Limites ouvertes :** Roussel (carburant bloqué), Zemmour (IFI, impôts de production à vérifier), seuils de l'Aspa, annonces du RN (RN-ETA-01/02),
  taux de réalisation d'Attal, écarts micro/macro des TVA (RN-FIS-02, PCF-FIS-06, REC-40, expliqués dans `ecarts_micro_macro.yaml`),
  économies annoncées non détaillées comptées à zéro (variante « si tenue » publiée).
- **Site :** encart sur le rôle des taux, ligne « si l'économie annoncée était tenue » dans Comparer, résumés « En bref » recalculés (déficit 2037 médian).
- Suite de tests : 399 tests.
- **Sélecteur de taux dans l'onglet Économie (04/12/2026) :** `outils/export_trajectoire_taux.py` écrit `comparaison_trajectoire_taux.csv` (trajectoires complètes
  par année au taux central 4,75 % et à 4 %, 3 %, 1 %, pour le statu quo et tous les programmes). Le sélecteur change les graphiques de finances publiques
  et le tableau de synthèse ; la décomposition du déficit et les autres onglets restent au taux central.
