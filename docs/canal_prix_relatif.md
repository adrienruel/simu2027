# Canal commun du prix relatif des importations (spécification, 12 décembre 2026)

**Statut : spécification seule, rien n'est codé.** Ce document décrit le canal avant tout développement. Aucun fichier
de `moteur/`, `parametres/`, `programmes/` ou `sorties/` n'est modifié par cette branche. Les questions de la
section 8 sont à trancher par Adrien avant de coder.

## 1. Principe

Une mesure change le prix relatif entre un produit fabriqué en France et le même produit importé. Les ménages, les
entreprises et l'État substituent l'un à l'autre : la demande adressée aux producteurs français change, donc le PIB,
l'emploi, les recettes et la balance commerciale.

Le canal est **commun** au moteur, sur le modèle des canaux existants (offre, demande, capital) : il est déclaré par
les mesures via leur `instrument`, sans code propre à un programme. Une mesure sans instrument concerné ne change rien.

## 2. Ce que le moteur fait déjà (à ne pas compter deux fois)

| Mécanisme existant | Où | Conséquence pour le canal |
|---|---|---|
| Balance commerciale = −0,31 × écart de PIB − 0,29 × écart de prix (Mésange), **publiée seulement** | `noyau._balance`, `bouclage.exterieur` | Le terme de prix couvre déjà les prix **intérieurs** qui montent ou baissent (TVA, coût du travail) |
| Compétitivité-prix sur le PIB : `q_t = q_{t-1} + π_t`, coefficient `c` | `bouclage.forme`, `moteur/bouclage.py` | Une baisse des coûts de production qui fait baisser les prix français améliore déjà le PIB par ce terme |
| Offre : coût du travail, impôts sur les entreprises | `moteur/offre.py` (`cout_travail`, `capital_entreprises`) | Les baisses d'impôts de production ont déjà un effet d'offre et de prix |
| Facture énergétique : 0,213 Md€ par Mt de CO2 fossile déclarée | `bouclage.energie_importee` | Les importations d'énergie évitées sont déjà comptées |
| Émissions importées, relocalisation (`importees_mt`, `relocalisation_mt`) | `moteur/ecologie/emissions.py` | Le canal peut fournir ces tonnes au lieu d'une saisie à la main |

Conséquence de conception : le canal ne porte que ce que le moteur ne voit pas aujourd'hui, c'est-à-dire **un écart
de prix entre importé et français créé directement par une mesure à la frontière ou sur l'origine du produit**. Les
baisses d'impôts de production passent déjà par le prix intérieur (voir question Q1).

## 3. Instruments

Un nouvel instrument par famille de mesure, déclaré dans `Mesure.instrument` (liste `offre.INSTRUMENTS` étendue, ou
liste propre au canal, à décider au codage) :

| Instrument | Choc de prix relatif (importé / français) | Champ |
|---|---|---|
| `frontiere_carbone` | Hausse du prix des importations hors UE = teneur carbone de la catégorie × (prix du carbone de la mesure − prix déjà payé au statu quo) | Catégories déclarées par la mesure ; par défaut celles du mécanisme européen (acier, aluminium, ciment, engrais, hydrogène, électricité) |
| `fiscalite_origine` | TVA ou accise modulée selon le mode ou le lieu de production : écart de taux × part importée de la catégorie | Catégories déclarées |
| `droits_douane` | Droit ad valorem sur les importations hors UE (si un programme en propose ; compétence de l'Union, voir limites) | Catégories déclarées |
| `cout_production` (selon Q1) | Baisse du prix de revient des produits français | Aucune par défaut |

Chaque mesure du canal déclare : instrument, catégories (ou « toutes »), taux ou prix, année de début, et sa
recette éventuelle sur le poste habituel (accises, TVA, ou hors budget national si elle va à l'Union).

## 4. Données à collecter

| Table | Source envisagée | Contenu |
|---|---|---|
| Part importée par catégorie de produits | Insee, comptes nationaux, tableau des entrées-sorties (TES), produits A38 ou A64 | Importations / (production intérieure + importations − exportations), par produit, avec la part hors UE (douanes) |
| Teneur carbone des importations | SDES, empreinte carbone de la France ; à recouper avec Eurostat FIGARO ou l'OCDE (TECO2) | t CO2e par M€ importé, par produit et origine |
| Prix du carbone déjà payé à la frontière au statu quo | Règlement européen sur le mécanisme d'ajustement carbone aux frontières, calendrier de fin des quotas gratuits | Pour ne compter que l'extension proposée, pas ce qui s'applique déjà |
| Élasticité de substitution (Armington) | Littérature : élasticités macro (proches de 1 selon Feenstra et al., 2018) et micro (plus fortes) ; à sourcer et recouper avant codage | Fourchette par scénario |

Statut des paramètres : `SOURCE` pour les tables, `HYPOTHESE` pour l'élasticité et la montée en charge, comme le
reste du moteur (`parametres/commun/economie.yaml`, nouveau groupe `prix_relatif`).

C'est la partie la plus longue : compter une demi-journée à une journée pour les deux tables, à part du code.

## 5. Calcul, année par année

Pour chaque catégorie `k` et chaque année `t` :

1. Choc de prix relatif `Δp_k,t` (en %) déclaré par les mesures, sommé sur les mesures du programme.
2. Part importée `m_k` de la demande intérieure de la catégorie.
3. Demande adressée aux producteurs français en plus, à long terme :
   `ΔD_k = demande_k × m_k × (1 − m_k) × σ × Δp_k` (forme d'Armington linéarisée ; `σ` : élasticité du scénario).
4. Montée en charge par ajustement partiel, comme le canal d'offre (fraction de l'écart rattrapée chaque année ;
   valeur à sourcer, par défaut celle d'`offre.vitesse`).
5. Somme sur les catégories : `ΔD_t` en Md€, puis en points du PIB du statu quo.

Effets :
- **PIB et emploi** : `ΔD_t` entre dans l'impulsion de demande du bouclage (même forme `bouclage.reponse`, poids 1
  comme une demande adressée), donc avec le multiplicateur commun, la loi d'emploi de conjoncture et les recettes du
  PIB en plus. Règle du scénario miroir si le choc joue contre le programme.
- **Balance commerciale** : importations en moins = `ΔD_t` ; s'ajoute au calcul actuel de `_balance` (voir Q2).
- **Prix** : la part du choc payée par les consommateurs français (Q4).
- **Émissions** : la demande relocalisée alimente `relocalisation_mt` (teneur carbone × montant), au lieu d'une
  saisie à la main.
- **Recettes de la mesure** : sur leur poste habituel ; une recette européenne reste hors budget national.

Restitution : une ligne « Canal commun : prix relatif des importations » dans la décomposition par canal (PIB,
emplois, solde), marquée HYPOTHESE, avec la fourchette crise / prudent / médian / optimiste.

## 6. Garde-fous

- Aucun programme ne change tant qu'il ne déclare pas d'instrument du canal. Test de non-régression : toutes les
  trajectoires de tous les programmes et du statu quo identiques au centime près, canal actif, avant toute
  déclaration (`tests/test_prix_relatif.py`).
- Option `macro.prix_relatif` (vrai / faux) pour publier avec et sans le canal.
- Tests unitaires : choc nul → effet nul ; signe ; linéarité en `σ` ; part importée nulle → effet nul ; miroir.
- Pas de changement des sorties dans cette PR ni dans celle du code : la régénération se fait à part, après la PR 6.

## 7. Limites (non modélisées au départ)

- Représailles commerciales (droits en retour sur les exportations françaises).
- Compatibilité avec l'OMC et le droit européen : le tarif extérieur et le mécanisme carbone aux frontières sont de
  compétence européenne ; une mesure nationale de ce type n'est pas applicable telle quelle.
- Détournement de trafic (produits importés via un autre pays de l'Union) et contournement par la transformation.
- Le gain dépend presque proportionnellement de `σ` : l'incertitude reste large, d'où la fourchette.

## 8. Questions à trancher avant le code

**Q1. Baisse des impôts de production : dans le canal ou non ?**
- (a) Non : elle passe déjà par le prix intérieur (`bouclage`, terme de compétitivité-prix) et par le canal d'offre ;
  la mettre ici la compterait deux fois. *Recommandé.*
- (b) Oui, en retirant son effet du terme de compétitivité-prix du bouclage (plus lourd, change tous les programmes
  qui baissent ces impôts : Le Pen, Lisnard, Retailleau, Philippe, Attal).

**Q2. Balance commerciale : remplacer ou compléter `_balance` ?**
- (a) Compléter : garder la formule de Mésange (demande et prix) et ajouter les importations évitées par le canal.
  *Recommandé* : la formule actuelle reste juste pour tout ce qui n'est pas une mesure à la frontière.
- (b) Remplacer par un calcul par catégorie de produits pour tous les effets (chantier plus large).

**Q3. Mesures européennes « hors budget national » : les faire entrer dans le canal ?**
Retailleau (RET-CLI-03, ajustement carbone étendu), Philippe (PHI-CLI-02, prix du carbone aux frontières de l'UE),
Le Pen (RN-ECO-02, protectionnisme ciblé et taxe carbone aux frontières) les proposent ; elles sont aujourd'hui
« hors budget national » ou « non chiffré ».
- (a) Oui, dans une seconde PR après le canal, avec une probabilité d'adoption européenne affichée. *Recommandé.*
- (b) Oui, avec un effet plein comme si la mesure était adoptée.
- (c) Non, le canal ne sert qu'aux mesures nationales (TVA ou accises modulées).

**Q4. Inflation importée : la compter dès le départ ?**
- (a) Oui, simplement : la part du choc payée par les consommateurs français (part importée × choc) entre dans les
  prix du bouclage, qui existent déjà. *Recommandé* : sans cela le canal serait biaisé vers l'optimisme.
- (b) Non au départ, comme dans le plan initial, et affiché en limite.

**Q5. Fourchette de l'élasticité d'Armington par scénario.**
- (a) crise 0,5 ; prudent 1 ; médian 1,5 ; optimiste 2, sous réserve des sources. *Recommandé.*
- (b) Une seule valeur sourcée pour tous les scénarios, la fourchette venant du multiplicateur seul.

## 9. Étapes et charge

1. Tables de données (part importée, teneur carbone, prix déjà payé) : ½ à 1 jour.
2. Code du canal, option, décomposition, tests de non-régression : ≈ 1 jour.
3. Déclaration des mesures concernées dans les programmes (selon Q3), PR séparée, puis régénération des sorties.
