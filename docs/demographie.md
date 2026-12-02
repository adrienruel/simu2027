# Population année par année

`moteur/demographie.py`, données `parametres/donnees/population_insee_2026_*.csv` (convertisseur
`outils/population_insee.py`).

## Ce que fait le module

- **Population par âge** de 2026 à 2070 : projections de l'Insee de juin 2026 (Insee Première n° 2108).
  Fécondité basse (1,20) en crise, centrale (1,45) en prudent et médian, haute (1,70) en optimiste ; solde
  migratoire +150 000 par an. 2071-2073 prolongés par la tendance de 2065-2070.
- **Emploi** = population par âge × taux d'emploi par âge (Insee, Dares, COR). Les recettes et le PIB de référence
  suivent cet emploi.
- **Dépenses** qui dépendent de la population : selon la population totale ou la tranche d'âge concernée.
- **Écart entre scénarios** : la trajectoire suit la démographie du prudent ; les autres scénarios ajoutent un
  canal « démographie » (écart au prudent).

## Limites

- Santé : la trajectoire est déjà calée sur des projections qui comptent le vieillissement ; pas de second compte.

## Canal commun du comparateur (`moteur/naissances.py`, phase Q du 20/11/2026)

Pour les programmes comparés, l'effet sur les naissances = semi-élasticité × soutien monétaire moyen par enfant
mineur / 100 € + effet des crèches × points de couverture des moins de 3 ans / 10 points.
- Soutien monétaire : prestations du poste famille et mesures `enfants: true` (impôt par enfant, prêt à taux zéro,
  crédit d'impôt garde). Les congés indemnisés (`enfants: conge`) comptent pour `demographie.conge_part_soutien` (0).
- Places : dépense de fonctionnement des mesures `enfants: garde` / leur `cout_place` public. La qualité ou la
  gratuité ne créent pas de place.
- Sens : la semi-élasticité (crise 2 %, prudent et médian 1 %, optimiste 0,5 %) vaut pour une baisse du soutien ;
  une hausse lit le scénario miroir. L'effet des places (crise 0, prudent 1,4 %, médian et optimiste 2,8 %) vaut pour
  une hausse ; une baisse lirait le miroir.
