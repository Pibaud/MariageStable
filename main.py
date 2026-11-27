from statistics import mean

from testData import testData
from mariagestable import (
    app_mariage_stable,
    calculer_stats,
    afficher_evolution_rang_moyen,
    afficher_matrice_correlation_taille_rang,
    afficher_stats,
)


K_FOLD = 500


def calculer_stats_moyennes(taille_instance, k_fold):
    if k_fold < 1:
        raise ValueError("k_fold doit être supérieur ou égal à 1.")

    stats_par_fold = []
    for _ in range(k_fold):
        donnees = testData(
            nbStudents=taille_instance,
            nbEstablishments=taille_instance,
        )
        affectations = app_mariage_stable(donnees)
        stats_par_fold.append(calculer_stats(donnees, affectations))

    stats_moyennes = {"taille_instance": taille_instance}
    for nom_stat, valeur in stats_par_fold[0].items():
        if nom_stat == "taille_instance":
            continue
        if isinstance(valeur, dict):
            stats_moyennes[nom_stat] = {
                nom_quartile: mean(
                    stats[nom_stat][nom_quartile] for stats in stats_par_fold
                )
                for nom_quartile in valeur
            }
        else:
            stats_moyennes[nom_stat] = mean(
                stats[nom_stat] for stats in stats_par_fold
            )

    return stats_moyennes


def main():
    nb = [10, 100, 1000, 5000]
    rangs_moyens_etudiants = []
    rangs_moyens_etablissements = []

    for n in nb:
        stats = calculer_stats_moyennes(n, K_FOLD)
        rangs_moyens_etudiants.append(stats["situation_moyenne_etudiant"])
        rangs_moyens_etablissements.append(stats["situation_moyenne_etablissement"])
        afficher_stats(stats)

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


if __name__ == "__main__":
    main()
