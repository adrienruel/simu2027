# Écologie de droite : chiffrage sur le noyau commun (12/12/2026, barème révisé)

Programme de travail **non publié** : absent de `programmes/publies.yaml`, du comparateur et du site (test de garde
`tests/test_independance.py`). Texte chiffré : *Manifeste pour une écologie de droite*, version du 5 décembre 2026.
Code : `programmes/ecologie_de_droite/` (`parametres.yaml`, `mesures.yaml` : 78 mesures lues, `programme.py`,
`statique.py`). Relancer : `python -m moteur.noyau ecologie_de_droite`.

Mêmes règles que pour les autres programmes : seules les mesures sont reprises ; les neutralités affichées par le texte
(« prélèvement total constant », TVA « à rendement constant », IS « autant qu'aujourd'hui », pente de la santé) ne sont
pas reprises, le modèle calcule ce que les mesures rapportent ou coûtent ; une économie nommée sans chiffre est estimée
en fourchette. Taux long de 4,75 % (hypothèse centrale du comparateur).

## Barème de l'impôt unique : révision du 12/12/2026

Le premier passage (ébauche du texte telle qu'écrite) perdait **≈ 155 Md€** de recettes par rapport aux cotisations, à la
CSG, à la CRDS et à l'impôt sur le revenu qu'il remplace (déficit de 9,9 % du PIB en 2029 au médian). À la demande
d'Adrien, le barème est maintenant un paramètre (`ecologie_de_droite_calcul.impot_unique.bareme` : liste de [seuil bas en
euros de 2026, taux marginal], plafond de 63 % à respecter) et il est révisé pour que l'impôt unique rapporte autant que
ce qu'il remplace, comme le texte le promet.

| Tranche (coût employeur) | Ébauche du texte | Barème révisé |
|---|---|---|
| Jusqu'à 12 500 € | 0 % | 0 % |
| 12 500 à 24 000 € | 17,9 % | **51 %** |
| 24 000 à 40 000 € | 51 % | 51 % |
| 40 000 à 55 000 € | 57 % | 57 % |
| Au-delà de 55 000 € | 63 % | 63 % |

Un seul réglage change : la tranche à 17,9 %, qui fait tomber le taux moyen très en dessous des taux actuels, disparaît.
Écart statique de recettes : −155 Md€ avant, **−9 Md€** après (privé −62, agents publics −12 net : −96 de prélèvements mais +84 de coût employeur
aligné sur le privé, indépendants +7, pensions +58 : les pensions au barème sans abattement rapportent ≈ 58 Md€ de plus
qu'aujourd'hui).

Autres réglages possibles (statique, Md€ de recettes en plus ou en moins) : tranche de 12 500 à 24 000 € à 45 % et le
reste à 54 / 59 / 63 % : −21 ; à 51 % avec 54 / 59 / 63 % : +6 ; première tranche à 40 % mais exonération jusqu'à
10 100 € au lieu de 12 500 € (54 / 59 / 63 % au-delà) : 0. Imposition individuelle des couples (sans quotient) : +40
environ. Tous ces réglages passent par la liste `bareme` ; le noyau relit tout seul.

### Ce que le barème révisé change pour les ménages (statique, personne seule, euros de 2026 par an)

Revenu disponible actuel (aides comprises : prime d'activité, aides au logement) contre revenu après impôt unique, le RUI
et les aides supprimées étant comptés.

| Cas | Actuel | Ébauche du texte | Barème révisé |
|---|---|---|---|
| Salarié au SMIC (brut 21 800 €) | 20 110 | +380 | **−2 840 (−14 %)** |
| Brut 26 000 € | 22 230 | +2 720 | −1 080 (−5 %) |
| Brut 32 000 € | 24 520 | +5 570 | +1 760 (+7 %) |
| Brut 40 000 € | 29 700 | +5 990 | +2 180 (+7 %) |
| Brut 60 000 € | 41 150 | +5 700 | +1 890 (+5 %) |
| Brut 100 000 € | 64 270 | +4 020 | +210 (0 %) |
| Retraité à 1 100 € par mois | 13 200 | −130 | −360 (−3 %) |
| Retraité à 1 500 € par mois | 17 230 | −210 | −2 030 (−12 %) |
| Retraité à 3 000 € par mois | 29 900 | −2 080 | −5 890 (−20 %) |
| Retraité à 4 500 € par mois | 41 110 | −5 310 | −9 120 (−22 %) |

Deux constats, qui ne dépendent pas du réglage retenu :
- **Les salariés au SMIC et juste au-dessus perdent** : ils perdent la prime d'activité et les aides au logement
  (≈ 2 800 € par an pour un célibataire), que l'impôt unique ne compense pas. Tout barème neutre en recettes laisse
  cette perte entre −2 700 et −2 800 € (essayé : première tranche à 30, 35, 40 ou 45 %, avec exonération de 6 100 à
  11 400 €). Le principe du texte (« un salarié à temps plein ne touche aucune aide ») n'est donc tenable que si les
  tranches basses sont financées autrement, en faisant payer les 24 000 à 55 000 € plus que les 63 % déjà prévus, ce que
  le plafond interdit.
- **Les retraités paient plus**, d'autant plus qu'ils ont une pension élevée : imposition au barème sans abattement, à la
  place de la CSG (au taux plein 8,3 %) et d'un impôt sur le revenu à abattement de 10 %. À 1 500 € par mois, −12 %. C'est
  ce qui équilibre le barème : sans les 58 Md€ sur les pensions, le déficit se creuse de ≈ 1 point de PIB.

## Deuxième révision du barème (12/12/2026, 14 h) : le salarié au SMIC et au salaire médian ne perdent rien

Demande d'Adrien : plus aucune perte pour le salarié médian, avec un déficit de l'optimiste à OAT 1 % qui peut aller
jusqu'à 2 % (lu : en 2032 et 2037, le déficit de 2029 ne peut pas descendre sous 5,7 % même au statu quo).
Pour que le SMIC ne perde pas les ≈ 2 800 € d'aides supprimées, le taux de la tranche basse doit rester sous ≈ 22 %
(jusqu'à 24 000 €). Le reste des recettes vient d'un taux de 63 % dès 24 000 €.

| Tranche (coût employeur) | Ébauche | 1re révision | **2e révision** |
|---|---|---|---|
| Jusqu'à 12 500 € | 0 % | 0 % | 0 % |
| 12 500 à 24 000 € | 17,9 % | 51 % | **20 %** |
| 24 000 à 40 000 € | 51 % | 51 % | **63 %** |
| 40 000 à 55 000 € | 57 % | 57 % | **63 %** |
| Au-delà de 55 000 € | 63 % | 63 % | **63 %** |

Écart statique de recettes : −91 Md€ (ébauche −156, 1re révision −9). Effet sur un célibataire (€ par an, aides comprises) :
SMIC +180 ; brut 26 000 € +1 740 ; 34 000 € +3 460 ; 60 000 € +2 630 ; 100 000 € +960. Retraités : 1 100 € par mois −140,
1 500 € −330, 2 500 € −2 520. Déficit (% du PIB) :

| Scénario | 2029 | 2032 | 2037 | 2050 |
|---|---|---|---|---|
| Optimiste, OAT 1 % | 6,6 | 1,6 | −1,4 | −5,9 |
| Optimiste, OAT 4,75 % | 6,6 | 3,2 | 1,4 | −3,5 |
| Médian, OAT 1 % | 8,2 | – | 2,2 | −1,6 |
| Médian, OAT 4,75 % | 8,2 | – | 6,2 | 4,6 |
| Prudent, OAT 1 % | 8,9 | – | 4,4 | 2,5 |

Au médian et au prudent, ce barème est moins soutenable que celui de la 1re révision (médian OAT 4,75 % : 6,2 % en 2037
contre 4,0 %, statu quo 7,1 %). D'autres barèmes essayés : 0 / 20 / 57 (24 à 40 k) / 63 : −113 Md€, optimiste OAT 1 %
2,1 % en 2032 et −1,0 % en 2037 ; 0 / 20 / 54 / 59 / 63 : −132 Md€.

## Résultats avec la 1re révision du barème (51 % dès 12 500 €)

Déficit et dette en % du PIB ; PIB et emploi : écart au statu quo.

| Scénario | Année | Déficit (statu quo) | Dette (statu quo) |
|---|---|---|---|
| Crise | 2029 / 2037 / 2050 | 8,1 / 11,5 / 16,9 (5,8 / 10,4 / 17,6) | 2050 : 317 (304) |
| Prudent | 2029 | 6,9 (5,8) | |
| Prudent | 2037 | 6,7 (8,2) | |
| Prudent | 2050 | 7,6 (12,5) | 184 (229) |
| Médian | 2029 | 6,2 (5,8) | |
| Médian | 2032 | 4,9 (6,5) | |
| Médian | 2037 | 4,0 (7,1) | |
| Médian | 2050 | 1,0 (8,8) | 111 (186) |
| Optimiste | 2037 / 2050 | −0,5 / −6,4 (6,3 / 7,2) | 2050 : 16 (162) |

Médian : PIB +2,8 % et emploi +628 000 en 2037 ; +7,8 % et +1,18 million en 2050. Prudent : +2,3 % et +532 000 en 2037.

Le programme devient **soutenable au prudent comme au médian** (sous le statu quo à partir de 2032) ; en crise, il reste
au-dessus du statu quo jusqu'en 2037 et le rejoint en 2050. Les variantes ci-dessous (déficit en 2037 / 2050) :

| Variante | Prudent | Médian |
|---|---|---|
| Barème révisé (central) | 6,7 / 7,6 | 4,0 / 1,0 |
| Ébauche du texte (barème non révisé) | 10,8 / 14,4 | 7,8 / 7,2 |
| Barème révisé, imposition individuelle (sans quotient) | 5,4 / 5,6 | 2,8 / −0,9 |

Effet sur le solde par bloc (Md€ de 2026, + = mieux), barème révisé, médian : impôt unique −17 en 2029 puis −25 en 2050 ;
RUI et prestations remplacées +13 puis +19 ; retraites +4, +35 (2037), +27 ; entreprises +6, −13, −14 ; TVA et carbone −1,
+21, +33 ; capital et successions −19, −13, −13 ; dépenses +10, +31, +35 ; effets économiques −7, +39 (2037), +124 (2050).
Total : −11 en 2029, +93 en 2037, +186 en 2050.

À lire avec prudence : **l'amélioration d'après 2029 vient pour plus de moitié d'effets économiques** (offre de travail,
multiplicateur, fonds de capitalisation dans la macro) qui extrapolent le calage du modèle, et le gel des pensions pèse
≈ 55 à 60 Md€ en 2037 (sans lui, le médian remonte de ≈ 1 point de PIB). Premier passage, avant révision du barème :
déficit de 9,9 % du PIB en 2029 au médian, 7,8 % en 2037, 7,2 % en 2050 (voir « Barème de l'impôt unique »).

## Gagnants et perdants : microsimulation statique des ménages (12/12/2026)

Script : `programmes/ecologie_de_droite/micro.py` (OpenFisca-France 177, population 2026, ménages hors étudiants). Résultats détaillés : `docs/ecologie_de_droite_micro/micro_gagnants_perdants.csv`. Seuil : gagnant ou perdant si le revenu disponible par unité de consommation varie de plus de 1 %.

Barème retenu (2e révision, 0 / 20 / 63 %) : 66 % de gagnants, 28 % de perdants, 6 % de neutres. Variation totale du revenu disponible : +68 Md€.

| Décile | Niveau de vie actuel (€/UC) | Δ moyen €/UC | Δ % | Gagnants % | Perdants % |
|---|---|---|---|---|---|
| D1 | 12 117 | +467 | +3,9 | 43 | 41 |
| D2 | 17 013 | +2 730 | +16,0 | 69 | 28 |
| D3 | 19 978 | +2 710 | +13,6 | 73 | 19 |
| D4 | 22 532 | +2 438 | +10,8 | 77 | 16 |
| D5 | 25 671 | +2 264 | +8,8 | 74 | 20 |
| D6 | 29 235 | +1 765 | +6,0 | 69 | 25 |
| D7 | 32 352 | +1 716 | +5,3 | 67 | 29 |
| D8 | 36 213 | +1 078 | +3,0 | 60 | 36 |
| D9 | 42 884 | +1 167 | +2,7 | 62 | 35 |
| D10 | 67 690 | +2 657 | +3,9 | 65 | 32 |

| Catégorie | Δ €/UC | Gagnants % | Perdants % |
|---|---|---|---|
| Retraités | -1 467 (-4,5 %) | 27 | 59 |
| Salariés du privé | +3 993 | 89 | 9 |
| Agents publics | +3 245 | 85 | 12 |
| Indépendants | +206 | 53 | 43 |
| Chômeurs et inactifs | +1 602 | 59 | 37 |
| Familles avec enfants | +3 072 | 78 | 19 |
| Familles monoparentales | -371 (-2,3 %) | 47 | 46 |

Comparaison : ébauche (0/17,9/51/57/63) 71 % de gagnants, 23 % de perdants, +133 Md€ ; 1re révision (51 % dès 12 500 €) 52 % de gagnants, 43 % de perdants, -10 Md€, retraités -12,4 %, familles monoparentales -6,0 %.

Lecture et limites :
- Les perdants des déciles 1 et 2 sont surtout des ménages qui perçoivent aujourd'hui RSA, prime d'activité ou aides au logement, remplacés par le RUI individuel de 800 €. Les ménages à un seul adulte avec loyer élevé ou plusieurs enfants perdent. La lecture individuelle du RUI (sans condition de ressources du ménage) est une hypothèse.
- Les retraités perdent en moyenne : gel des pensions et cotisation d'impôt unique sur les pensions. Les pensions hautes perdent le plus.
- Les indépendants et les ménages mixtes sont les plus sensibles à la mise à niveau du taux sur les indépendants.
- Calcul statique, à droits pleins (pas de non-recours), sans réaction de comportement, sans bourses, taxes locales, TVA écologique ni droits de succession. L'écart de +68 Md€ avec le -91 Md€ du calcul statique budgétaire vient de ces périmètres et du traitement des revenus du capital (flat tax à 12,8 %) : à ne pas additionner.
- La variation en % pour les chômeurs et inactifs est trompeuse (base de revenu très faible).

## Santé : transports sanitaires et cures thermales (14/12/2026)

Demande d'Adrien : ne plus rembourser les transports sanitaires hors urgence, ni les cures thermales. Les deux lignes
remplacent « transports partagés » et « cures moins remboursées » (`transports_sanitaires`, `cures`).

| Mesure | Assiette (Sécurité sociale) | Économie retenue, Md€ de 2026 (crise / prudent / médian / optimiste) |
|---|---|---|
| Transports sanitaires hors urgence | 6,40 Md€ en 2024, dont ≈ 5,4 hors urgence et hors garde | 2,2 / 3,0 / 3,8 / 4,3 (au lieu de 0,15 à 0,5) |
| Cures thermales | ≈ 260 M€ (soins ; 470 000 curistes) | 0,15 / 0,2 / 0,26 / 0,3 (au lieu de 0,05 à 0,2) |

Effet sur le déficit (médian) : −0,08 point de PIB en 2037 et −0,16 en 2050 ; prudent 2037 : 8,94 % (au lieu de 9,01).
Restent remboursés : transports demandés par le Samu (100 % depuis 2023), garde ambulancière (0,65 Md€), SMUR et
transferts entre établissements (payés par les hôpitaux). Ce qui pèse sur la fourchette : 91 % de la dépense concerne des
patients en ALD, cancer et dialyse en tête (35 %) ; une partie reviendrait en urgences requalifiées, en hospitalisations
ou en dérogations (patients couchés). Le coût, ≈ 4 Md€, passe aux patients et aux complémentaires ; il n'est pas dans la
microsimulation. Les cures : le PLFSS 2027 prévoit 65 % → 15 % (≈ 200 M€), reporté à l'avis de la HAS (juin 2027) ;
s'il passe, une partie de l'économie est déjà au statu quo.

Sources : Drees, Comptes de la santé 2024, fiche 13 ; Ifrap d'après la Cnam (part ALD) ; L'Officiel du thermalisme
(05/11/2026) ; Public Sénat (HCAAM et Cour des comptes, 270 M€ en 2023).

## Supplément familial de traitement supprimé (14/12/2026)

Demande d'Adrien (hors manifeste, à y ajouter) : le supplément familial de traitement (SFT) des agents publics est
supprimé pour tous (`sft_supprime`, EDD-ETA-12). Barème 2027 : 2,29 € par mois pour un enfant, 77,71 à 117,29 € pour
deux, 194,03 à 299,57 € pour trois, 138,66 à 217,82 € par enfant en plus. Coût pour l'État seul ≈ 1,3 Md€ (Cour des
comptes) à 1,5 Md€ (IGAS), chiffres anciens ; collectivités et hôpitaux non sourcés. Économie retenue : 1,0 / 1,3 / 1,6 /
2,0 Md€ (crise / prudent / médian / optimiste) ; après les prélèvements qui reviennent sur ces rémunérations, l'effet net
sur le solde est de ≈ 0,6 Md€. Déficit médian 2037 : 6,11 → 6,09 % du PIB. Les agents gardent la part enfant du RUI.

## Doublons avec le RUI supprimés (14/12/2026)

Demande d'Adrien : retirer ce qui fait doublon avec le programme. Deux lignes ajoutées, toutes deux remplacées par le RUI :

| Ligne | Économie (crise / prudent / médian / optimiste), Md€ | Source |
|---|---|---|
| EDD-EMP-09 : aide à l'embauche d'apprentis | 1,8 / 2,2 / 2,7 / 3,2 (3,5 Md€ versés en 2025) | ASP, Dares ; Cour des comptes (25/11/2026) |
| EDD-SOC-05 : prime de Noël des minima sociaux | 0,4 / 0,45 / 0,47 / 0,47 | MoneyVox (466,5 M€ en 2025) |

Effet sur le déficit médian : 6,09 → 6,01 % du PIB en 2037, 4,38 → 4,24 % en 2050. Non modélisé : le recul des contrats
d'apprentissage sans l'aide (le RUI du jeune et la part du RUI versée à l'employeur, EDD-EMP-04, le compensent en
partie). Écartées parce qu'elles contredisent le manifeste : sur-rémunérations des agents publics outre-mer et indemnité
temporaire de retraite (l'État s'engage à y dépenser « au moins autant qu'aujourd'hui »).

## Crédit d'impôt emploi à domicile gardé pour la garde d'enfants (15/12/2026)

Demande d'Adrien : garder le crédit d'impôt emploi à domicile pour la garde d'enfants. Le nouvel impôt unique n'a aucun
crédit, et le crédit était dans l'impôt sur le revenu net qu'il remplace : sans ligne dédiée, il disparaissait en entier
(7,2 Md€ en 2026). Rétabli pour la garde d'enfants et l'aide aux personnes âgées ou handicapées, soit 27 % du coût :
≈ 1,9 Md€ par an (`credit_emploi_domicile_garde`, EDD-SOC-06). Les ≈ 5,3 Md€ de services du quotidien ne sont pas
rétablis. Déficit médian 2037 : 6,01 → 6,06 % du PIB ; 2050 : 4,24 → 4,33 %. Le barème kilométrique (frais réels) n'a pas
d'équivalent dans l'impôt unique et n'est pas rétabli.

## Hypothèses fragiles, de la plus lourde à la plus légère

1. **Barème de l'impôt unique** (ébauche du texte : −155 Md€ statique ; barème révisé : −9 Md€ ; reste le point le plus sensible : un point de taux sur la tranche de 12 500 à 40 000 € vaut ≈ 8 Md€). Le texte dit que les seuils « seront calibrés avec le chiffrage » :
   ce chiffrage prend l'ébauche telle qu'écrite. Pour rapporter autant qu'aujourd'hui, le taux moyen sur le coût
   employeur des salariés du privé devrait rester vers 45 % ; l'ébauche le ramenait à 32 %. Lecture du quotient conjugal
   (deux parts par couple) : sans quotient, ≈ 40 Md€ de recettes en plus. Lecture « coût employeur inchangé, net en hausse » :
   si les employeurs baissaient le coût pour garder le net (« embaucher coûte moins cher »), la base serait plus petite et
   la perte plus grande.
2. **Effets d'offre et de demande extrapolés.** Le canal commun de l'offre de travail est calé sur des réformes de
   quelques Md€ ; il est appliqué ici à une baisse du coût du travail de l'ordre de 4 points de PIB (≈ 130 à 140 Md€). Le multiplicateur compte le déficit plus large comme une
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

## Économies de dépenses ajoutées le 15/12/2026

À la demande d'Adrien : produits de santé maîtrisés (1,9 Md€), MaPrimeRénov' supprimée de l'État (2,1 Md€ au niveau de 2027 ; le fonds la reprend, hors administrations publiques), revalorisations conventionnelles gelées (0,6), FCTVA réduit (0,3), CESE supprimé (0,03). Pass Culture gardé. Le déficit médian passe de 6,06 à 5,94 % du PIB en 2037 et de 4,33 à 4,11 % en 2050. Montants de la Cour des comptes (rapport du 9 novembre 2026), lus à travers des résumés (Ifrap, Aladom), pas dans le PDF.

## Partie verte du fonds et accise carbone sur les importations (15/12/2026)

- **Partie verte du fonds (EDD-FON-01)** : le fonds comble une part de l'écart entre les émissions du statu quo et le plafond des budgets carbone (décret n° 2026-636 du 16 juillet 2026 : 194 Mt par an pour 2034-2038, puis ligne droite vers 2050) : 0 % en crise, 10 % en prudent, 20 % au médian, 30 % en optimiste (choix d'Adrien), montée de 2035 à 2050, répartie entre transports (40 %), bâtiments (30 %) et industrie (30 %). Les six EPR2 sont déjà dans le statu quo : seul le supplément d'investissement compte. Les importations fossiles évitées (300 € par tonne, hypothèse non sourcée) ajoutent de la demande intérieure. Besoins d'investissement : +110 Md€ par an en brut, +63 en net d'ici 2030 (Trésor-Éco n° 342), sans ventilation par secteur.
- **Accise carbone sur les importations (EDD-TVA-03, commun)** : assiette de 50 % des 110 Mt d'émissions importées pour la demande finale (SDES 2024, hypothèse sur la part), réaction de 5 à 20 % de l'assiette selon le scénario (borne : fuites de carbone de 5 à 30 %, Trésor-Éco n° 280), dont la moitié relocalisée en France à l'intensité de ecologie.intensite_relocalisee. Recette non comptée (rendement constant). Même lecture pour Philippe, Retailleau et Le Pen, qui proposent un ajustement ou une taxe carbone aux frontières : sans autre effet que sur les émissions importées et la relocalisation. Mélenchon (taxe kilométrique aux frontières) reste comptée comme recette annoncée.
- **Effet** (médian, 2037, Écologie de droite) : émissions territoriales 3,97 t par habitant, empreinte 7,08 t (statu quo 7,14 t).
- **Conséquence à connaître** : la relocalisation ajoute des émissions sur le territoire. Pour Philippe en prudent, l'effet sur les émissions territoriales devient positif (+0,7 Mt) alors que l'empreinte baisse : le test des émissions le lit désormais sur l'empreinte.

## Arbitrages sur les niches (15/12/2026)

- Gardées : régime mère-fille et taxe au tonnage ; impôt sur le revenu (niches maintenues) ; épargne ; outre-mer ; agriculture (gagnante avec le barème carbone).
- Autres niches de l'IS : lues comme absorbées par la déduction immédiate des investissements (hypothèse, non chiffrée).
- TICPE : aucune exemption, tout bascule dans la TVA écologique.
- Niches du logement supprimées (EDD-LOG-03, ≈ 2,0 Md€ médian, source : Jaune « Logement » PLF 2026) ; Pinel gardé (droits acquis, 1,3 Md€ éteint).
- Régimes spéciaux (décision du 15/12/2026) : mêmes règles que la réforme générale, les nés avant 1979 gardent leur régime, les autres passent au socle universel. Aucune ligne ajoutée ; subvention d'équilibre 2026 ≈ 6 Md€ (SNCF 3,2, RATP 0,9, mines 0,8, marins 0,8 ; IEG hors mission) ; le modèle ne distingue pas ces régimes dans le bloc retraites (non vérifié).

## Impôt local des ménages (15/12/2026)

Décision d'Adrien : transfert neutre. Les collectivités fixent librement leur impôt local (≈ 5 % en moyenne, estimé d'après leurs besoins de dépenses) ; l'État prélève d'autant moins (fin des dotations et des fractions d'impôts, ≈ 100 Md€). Le barème de l'impôt unique du modèle est donc lu comme le total État + local : aucune ligne ajoutée, solde public, macro et ménages types inchangés. Limites : la répartition entre État et collectivités n'est pas affichée ; un taux local qui varie d'une commune à l'autre change la facture d'un ménage à revenu égal (non modélisé) ; la taxe foncière des ménages reste au statu quo (non remplacée explicitement).
