# Écologie de droite : premier chiffrage sur le noyau commun (12/12/2026)

Programme de travail **non publié** : absent de `programmes/publies.yaml`, du comparateur et du site (test de garde
`tests/test_independance.py`). Texte chiffré : *Manifeste pour une écologie de droite*, version du 5 décembre 2026.
Code : `programmes/ecologie_de_droite/` (`parametres.yaml`, `mesures.yaml` : 78 mesures lues, `programme.py`,
`statique.py`). Relancer : `python -m moteur.noyau ecologie_de_droite`.

Mêmes règles que pour les autres programmes : seules les mesures sont reprises ; les neutralités affichées par le texte
(« prélèvement total constant », TVA « à rendement constant », IS « autant qu'aujourd'hui », pente de la santé) ne sont
pas reprises, le modèle calcule ce que les mesures rapportent ou coûtent ; une économie nommée sans chiffre est estimée
en fourchette. Taux long de 4,75 % (hypothèse centrale du comparateur).

## En bref

1. **Le programme creuse fortement le déficit au départ** : 9,9 % du PIB en 2029 au médian, contre 5,8 % au statu
   quo (−4,1 points, ≈ −130 Md€). C'est le deuxième plus fort écart en 2029, derrière Mélenchon (−4,6 points).
2. **La cause principale est le barème de l'impôt unique.** Tel qu'il est écrit, il rapporte environ **170 Md€ de moins**
   que les cotisations, la CSG, la CRDS et l'impôt sur le revenu qu'il remplace (statique, population synthétique). Le
   texte compare ses taux *marginaux* (51 à 63 %) aux taux marginaux effectifs médians de l'Insee, mais la tranche à 0 %
   jusqu'à 12 500 € et celle à 17,9 % jusqu'à 24 000 € font tomber les taux *moyens* bien sous les taux actuels à tous
   les niveaux de revenu (gain net de 3 000 à 6 000 € par an et par salarié).
3. **Le solde se redresse ensuite** au médian (7,8 % en 2037 contre 7,1 % au statu quo, puis 7,2 % contre 8,8 % en
   2050) grâce au gel des pensions, aux départs à 65 puis 67 ans, à la hausse du prix du carbone et aux effets d'offre.
   Au prudent, il reste plus mauvais que le statu quo à tous les horizons (10,8 % contre 8,2 % en 2037 ; 14,4 % contre
   12,5 % en 2050).
4. **Plus de la moitié de l'amélioration après 2029 vient d'effets de comportement que le modèle extrapole loin de leur
   calage** (offre de travail sur une baisse de 6 points de PIB des prélèvements sur le travail, multiplicateur d'un
   déficit plus large, fonds de capitalisation dans la macro). Hors effets économiques, les mesures pèsent encore
   −117 Md€ en 2037 au médian.
5. Résultat très dispersé selon les scénarios : en 2037, déficit de 3,0 % (optimiste) à 16,7 % (crise).

## Résultats

Déficit et dette en % du PIB ; PIB et emploi : écart au statu quo.

| Scénario | Année | Déficit (statu quo) | Dette (statu quo) | PIB | Emploi |
|---|---|---|---|---|---|
| Crise | 2029 | 12,2 (5,8) | 132 (126) | +0,9 % | +204 000 |
| Crise | 2037 | 16,7 (10,4) | 224 (175) | +2,2 % | +511 000 |
| Crise | 2050 | 25,9 (17,6) | 426 (304) | +5,4 % | +895 000 |
| Prudent | 2029 | 10,6 (5,9) | 129 (126) | +2,2 % | +367 000 |
| Prudent | 2037 | 10,8 (8,2) | 174 (154) | +5,4 % | +1 122 000 |
| Prudent | 2050 | 14,4 (12,5) | 265 (229) | +9,1 % | +1 545 000 |
| Médian | 2029 | 9,9 (5,8) | 128 (126) | +2,0 % | +374 000 |
| Médian | 2032 | 7,9 (6,5) | 134 (132) | +5,0 % | +1 191 000 |
| Médian | 2037 | 7,8 (7,1) | 152 (144) | +6,2 % | +1 269 000 |
| Médian | 2050 | 7,2 (8,8) | 182 (186) | +11,3 % | +1 848 000 |
| Optimiste | 2037 | 3,0 (6,3) | 113 (135) | +10,4 % | +1 929 000 |
| Optimiste | 2050 | −1,2 (7,2) | 75 (162) | +16,6 % | +2 571 000 |

Pour situer (médian 2037, comparateur publié) : statu quo 7,1 ; Philippe et Retailleau 7,0 ; Attal 7,7 ; **Écologie de
droite 7,8** ; Lisnard 8,6 ; Zemmour 9,2 ; Tondelier 9,3 ; Le Pen 9,4. En 2050 au médian, il serait le seul sous le
statu quo de plus d'un point (7,2 contre 8,8). Ces rangs dépendent beaucoup des effets d'offre : voir les fragilités.

### Effet sur le solde par bloc (Md€ de 2026, + = mieux)

| Bloc | Médian 2029 | 2032 | 2037 | 2050 | Prudent 2037 |
|---|---|---|---|---|---|
| Impôt unique (salariés, agents publics, indépendants, pensions) | −171 | −179 | −192 | −221 | −183 |
| RUI et prestations qu'il remplace | +13 | +11 | +14 | +19 | +9 |
| Retraites (65 puis 67 ans, gel, pensions hautes, socle, remboursement, épargne) | +4 | +20 | +35 | +27 | +36 |
| Entreprises (impôts de production, IS à 45 %, amortissement, intérêts) | +6 | −2 | −13 | −14 | −26 |
| TVA écologique et prix du carbone | −1 | +13 | +21 | +33 | +17 |
| Capital, patrimoine, successions (IFI, droits de mutation, flat tax…) | −19 | −13 | −13 | −13 | −20 |
| Dépenses (État, santé, école, logement, collectivités) | +10 | +26 | +31 | +35 | +20 |
| Effets économiques (offre, demande, emploi, seniors, démographie) | +27 | +72 | +98 | +191 | +81 |
| **Total** | **−131** | **−52** | **−19** | **+58** | **−66** |

Emplois en plus au médian en 2037 (+1,27 million) : conjoncture, c'est-à-dire impulsion budgétaire du déficit plus
large (+691 000), offre sur les prélèvements du travail (+269 000), seniors restés en emploi (+219 000), coût du travail
(+134 000), chômage indemnisé par le RUI (+85 000), postes publics supprimés (−185 000, dont 92 000 repris par le privé),
emplois aidés supprimés (−40 000).

### Variantes (déficit / dette en % du PIB)

| Variante | Prudent 2037 | Prudent 2050 | Médian 2037 | Médian 2050 |
|---|---|---|---|---|
| Central | 10,8 / 174 | 14,4 / 265 | 7,8 / 152 | 7,2 / 182 |
| Imposition individuelle (pas de quotient conjugal) | 9,3 / 165 | 12,0 / 235 | 6,5 / 144 | 5,1 / 157 |
| Sans gel des pensions | 12,1 / 179 | 16,9 / 288 | 8,9 / 156 | 9,3 / 202 |
| Part publique de l'épargne obligatoire nulle | 10,7 / 175 | 13,9 / 264 | 7,7 / 154 | 6,7 / 181 |
| RUI au niveau du RSA (651,69 €) | 10,5 / 172 | 13,8 / 258 | 7,5 / 150 | 6,7 / 176 |

Le gel des pensions est le pilier du redressement : sans lui, le programme reste au-dessus du statu quo au médian en
2050. Il coûte aux retraités de l'ancien système environ 14 % de pouvoir d'achat en 2037 (≈ 80 Md€ bruts par an).

## Hypothèses fragiles, de la plus lourde à la plus légère

1. **Barème de l'impôt unique** (−170 Md€ statique). Le texte dit que les seuils « seront calibrés avec le chiffrage » :
   ce chiffrage prend l'ébauche telle qu'écrite. Pour rapporter autant qu'aujourd'hui, le taux moyen sur le coût
   employeur des salariés du privé devrait rester vers 45 % ; l'ébauche le ramène à 32 %. Lecture du quotient conjugal
   (deux parts par couple) : sans quotient, 40 Md€ de perte en moins. Lecture « coût employeur inchangé, net en hausse » :
   si les employeurs baissaient le coût pour garder le net (« embaucher coûte moins cher »), la base serait plus petite et
   la perte plus grande.
2. **Effets d'offre et de demande extrapolés.** Le canal commun de l'offre de travail est calé sur des réformes de
   quelques Md€ ; il est appliqué ici à une baisse de ≈ 190 Md€. Le multiplicateur compte le déficit plus large comme une
   relance (+690 000 emplois en 2037) : un programme moins financé « gagne » ainsi de l'activité. Le fonds de
   capitalisation dans la macro est signalé comme un « effet haut » dans tout le comparateur (+48 Md€ de PIB en 2037).
3. **Gel des pensions** : l'économie (≈ 55 à 60 Md€ nets des prélèvements en 2037) suppose un gel tenu vingt ans sans rattrapage ; les sous-indexations
   de 2018-2019 n'ont tenu que deux ans.
4. **IS à 45 % et amortissement immédiat** : base de calcul simple (taux × base inchangée), bénéfices déplacés par la
   semi-élasticité commune, calée sur des écarts de taux plus faibles. Taux le plus élevé d'Europe : risque de départs
   de sièges et de bénéfices au-delà de la règle commune.
5. **Successions** (+3 à +16 Md€) : flux transmis connus à ±20 %, comportement d'évitement inconnu ; la suppression de
   tout abattement fait payer 20 % dès le premier euro.
6. **TVA écologique à rendement constant** : neutre au médian par définition de la mesure ; le simulateur ne peut pas
   vérifier que les taux du tableau (alimentation à 0 %, électricité à 5,5 %, carburants à 98 %…) bouclent. Une partie
   demande une révision des directives européennes (unanimité).
7. **RUI** : lu individuel, sans condition de ressources du ménage (le texte n'en pose que pour les étudiants), versé aux
   4,9 millions d'adultes sans emploi dont 2,4 millions d'inactifs (beaucoup vivent en couple avec un actif). Recours de
   85 à 100 %. Son effet sur l'offre de travail (800 € sans emploi, sans limite de durée) n'est pas modélisé.
8. **Bascule des retraites (après 2046)** : socle versé à tous les nés en 1979 et après à 67 ans, modulation par les
   revenus du capital de 5 à 15 %, remboursement de 35 % des cotisations (≈ 36 Md€ en 2050, payé d'abord en actions de
   l'État, mais compté dans le déficit comme le texte le reconnaît).
9. **Économies de l'État et des collectivités** : chacune estimée en fourchette (règle de réalisation de la RGPP).

## Ce que le simulateur ne sait pas modéliser (ou que ce chiffrage n'a pas fait)

- **Le classement du fonds souverain** : sous tutelle du ministère et garanti par l'État, il risque d'être classé dans
  les administrations publiques (comme le FRR) ; la variante commune `outils/variante_fonds_apu.py` n'a pas été lancée
  sur ce programme.
- **La reprise par le fonds des ≈ 40 Md€ d'investissements de l'État financés par l'emprunt** : non chiffrée. Les
  investissements qui ont une recette (EDF, RTE, Enedis, autoroutes) sont déjà hors des comptes publics ; le rail y est.
- **La redistribution** : la microsimulation (OpenFisca, ménages types, déciles) n'a pas été lancée (OpenFisca n'est pas
  installé dans cet environnement, et ces mesures ne sont pas codées dans `outils/openfisca_mesures.py`). Perdants
  probables à vérifier : retraités au-dessus du minimum (gel), locataires du parc social (loyers libres), petits héritiers
  (20 % sans abattement), familles nombreuses aisées (fin des allocations familiales, demi-part plafonnée), chômeurs
  indemnisés au-dessus de 800 €, salariés à temps plein au SMIC qui perdent la prime d'activité.
- **La pente des dépenses de santé** (0,9 % par an) et son garde-fou automatique (hausse de l'accise santé) : objectif
  non repris ; l'assiette tabac, alcool et sucre ne pourrait pas couvrir un dépassement de plusieurs Md€ par an.
- **L'accise carbone sur les importations hors de l'Union** : lue dans l'enveloppe constante ; elle relève de la politique
  commerciale de l'Union. L'empreinte carbone monte (+12 Mt en 2037 au médian) parce que l'activité monte, alors que les
  émissions territoriales baissent (−7,5 Mt).
- **Les réformes sans canal commun** : école (bac national, sélection, carte scolaire, dotation par élève), professions
  réglementées, ouverture des commerces, dérogations aux minima de branche, alternance, expulsions, décence thermique.
- **Pénibilité et carrières longues** (départ jusqu'à deux ans plus tôt) : non modélisées, socle à 67 ans pour tous.
- **SMIC sur la règle commune d'indexation**, fin des dotations et impôts locaux nouveaux (laissés au choix des
  collectivités, donc comptés à zéro).

## Contradictions et lectures à trancher (Adrien)

- « Personne ne perd de droits déjà acquis » et, en même temps, remboursement de 35 % seulement des cotisations déjà
  versées : lu comme une perte des droits de l'ancien système contre le remboursement.
- « Le salaire net ne baisse pas » et « la facture de l'entreprise moyenne est la même » : avec le barème écrit, le net
  monte nettement ; il faudrait soit un barème plus lourd, soit des coûts employeur qui baissent (autre lecture, plus
  coûteuse pour le budget).
- Épargne obligatoire « neutre pour le budget comme pour le salarié » alors que 4 points sur 10 viennent de recettes de
  l'État : lu comme une dépense publique (14 à 27 Md€ par an).
- Couples « imposés ensemble » : quotient conjugal ou simple déclaration commune ?
- RUI : individuel ou sous condition de ressources du ménage ?

## Méthode

- **Impôt unique** (`statique.impot_unique`) : barème appliqué, foyer par foyer de la population synthétique de 2026
  (43 000 individus), au coût employeur du privé, au coût employeur aligné sur le privé des agents publics (même brut),
  aux revenus des indépendants et aux pensions ; prélèvements actuels lus sur les tables OpenFisca 2026 du dépôt
  (personne seule, comme `statu_quo.prelevements_activite`). Le rapport nouveau / actuel est appliqué aux recettes du
  statu quo (salaires du privé, rémunérations publiques, indépendants, pensions). Agents publics : effet sur le solde =
  écart des nets (l'administration paie un coût plus bas et reçoit l'impôt unique).
- **RUI** (`statique.rui`) : 800 € par mois aux 18-64 ans sans emploi (hors allocataires de l'AAH), complément des actifs
  au prorata de l'écart au SMIC brut à temps plein, étudiants à 45,5 % en moyenne, 15 % ou 30 % par enfant ; constant en
  euros de 2026, nombre de bénéficiaires selon la population. Prestations remplacées : blocs du statu quo.
- **Retraites** : profils de départ par génération du statu quo (`ancien_systeme`), 65 ans pour les générations 1965 à
  1978, nés en 1979 et après sortis de l'ancien système et au socle à 67 ans ; emploi des seniors par le canal commun.
- **Carbone** : prix de 269 € en 2029, 315 en 2030, 393 en 2037, puis même pente ; carburants et chauffage par
  `ecologie.reponse_prix` (élasticité 0,6, électricité moins chère) ; recette = prix × émissions du programme − 269 ×
  émissions du statu quo.
- Tout le reste : mesures simples du noyau, avec les suites communes (IS sur les charges déductibles, bénéfices déplacés,
  prélèvements sur les rémunérations et les postes publics, multiplicateur, offre).

Ce chiffrage est un premier passage : les fourchettes sans source sont à relire mesure par mesure, comme pour les autres
programmes, et la microsimulation reste à faire.
