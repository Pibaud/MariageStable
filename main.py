from testData import testData
from mariagestable import (
    mariage_stable,
    calculer_stats,
    afficher_evolution_rang_moyen,
    afficher_matrice_correlation_taille_rang,
    afficher_stats,
)

nb = [10, 100, 1000]
rangs_moyens_etudiants = []
rangs_moyens_etablissements = []

for n in nb:
    donnees = testData(nbStudents=n, nbEstablishments=n)
    affectations = mariage_stable(donnees)
    stats = calculer_stats(donnees, affectations)
    rangs_moyens_etudiants.append(stats["situation_moyenne_etudiant"])
    rangs_moyens_etablissements.append(stats["situation_moyenne_etablissement"])
    print(afficher_stats(stats))

"""
afficher_evolution_rang_moyen(
    list(nb),
    rangs_moyens_etudiants,
    rangs_moyens_etablissements,
)

matrice_correlation, _, _ = afficher_matrice_correlation_taille_rang(
    list(nb),
    rangs_moyens_etablissements,
)
"""
