# MariageStable
Implémentation de l'algorithme de mariage stable dans le cadre de l'UE Aide à la Décision. Une méthode est proposée pour mesurer la satisfaction des deux parties (élèves et établissements)

## Visualiser les rangs

Installez les dépendances avec `pip install -r requirements.txt`, puis utilisez
`afficher_boxplot_rangs` pour comparer les rangs des étudiants et ceux attribués
par les établissements :

```python
from testData import testData
from mariagestable import mariage_stable, afficher_boxplot_rangs

donnees = testData(nbStudents=100, nbEstablishments=100)
affectations = mariage_stable(donnees)
afficher_boxplot_rangs(donnees, affectations)
```

Le script `main.py` trace l'évolution des rangs moyens des étudiants et des
facultés pour des instances de 10 à 1000 participants, par pas de 10.
Il affiche également la matrice de corrélation de Pearson entre la taille de
l'instance et le rang moyen des établissements.
