from statistics import mean

from Dataset import Dataset
from DatasetAleatoire import DatasetAleatoire
from DatasetPopularite import DatasetPopularite
from mariagestable import (
    afficher_comparaison_datasets,
    app_mariage_stable,
    calculer_stats,
)

SEED = 42
NB_EXPERIENCES = 100


def calculer_stats_moyennes(
    taille_instance: int,
    nb_experiences: int,
    classe_dataset: type[Dataset] = DatasetAleatoire,
    seed: int | None = None,
    **kwargs_dataset,
) -> dict[str, int | float]:
    if nb_experiences < 1:
        raise ValueError("nb_experiences doit être supérieur ou égal à 1.")

    stats_par_experience: list[dict[str, int | float]] = []
    for i in range(nb_experiences):
        seed_experience = seed + i if seed is not None else None
        donnees = classe_dataset(
            nbStudents=taille_instance,
            nbEstablishments=taille_instance,
            seed=seed_experience,
            **kwargs_dataset,
        )
        affectations = app_mariage_stable(donnees)
        stats_par_experience.append(calculer_stats(donnees, affectations))

    stats_moyennes: dict[str, int | float] = {
        "taille_instance": taille_instance
    }
    for nom_stat in stats_par_experience[0]:
        if nom_stat == "taille_instance":
            continue
        stats_moyennes[nom_stat] = mean(
            stats[nom_stat] for stats in stats_par_experience
        )

    return stats_moyennes


def executer_scenario(
    tailles: list[int],
    nb_experiences: int,
    classe_dataset: type[Dataset],
    **kwargs_dataset,
) -> list[dict[str, int | float]]:
    return [
        calculer_stats_moyennes(
            n,
            nb_experiences,
            classe_dataset=classe_dataset,
            **kwargs_dataset,
        )
        for n in tailles
    ]


def main():
    nb = [10, 25, 50, 100, 250, 500, 1000]

    scenarios = [
        ("Dataset Aléatoire", DatasetAleatoire, {}),
        (
            "Dataset Popularité (80% / 20%)",
            DatasetPopularite,
            {
                "part_etablissements_populaires": 0.20,
                "probabilite_populaires": 0.80,
            },
        ),
    ]

    resultats: dict[str, list[dict[str, int | float]]] = {}
    for nom_scenario, classe_dataset, kwargs_dataset in scenarios:
        resultats[nom_scenario] = executer_scenario(
            nb,
            NB_EXPERIENCES,
            classe_dataset,
            **kwargs_dataset,
        )

    afficher_comparaison_datasets(
        resultats,
        dossier_sortie=f"graphiques_{NB_EXPERIENCES}_experiences",
    )


if __name__ == "__main__":
    main()