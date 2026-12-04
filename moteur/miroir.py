"""Table unique du scénario miroir : celui dont un effet prend la valeur quand il joue dans le sens défavorable (une hausse
d'impôt, une baisse de prix bloquée à la hausse, une relance…).

Décision d'Adrien du 04/12/2026 (relecture indépendante, point 1) : le scénario MÉDIAN est symétrique, il lit sa propre
colonne dans les deux sens. Avant, « médian ↔ prudent » donnait au scénario central les valeurs indulgentes du prudent
pour tout effet défavorable (capital des ménages 0,1 au lieu de 0,3, coût du travail 1,0 au lieu de 1,5…), vestige de
l'époque où le prudent était la référence : le déficit 2037 était sous-estimé de 0,1 à 0,8 point de PIB. Les trois autres
scénarios gardent leur miroir : crise ↔ optimiste, prudent → médian.

Dix copies de la table vivaient dans les modules du moteur : toutes importent celle-ci.
"""

MIROIR = {"crise": "optimiste", "prudent": "median", "median": "median", "optimiste": "crise"}
