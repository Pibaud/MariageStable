from Dataset import Dataset


class DatasetPopularite(Dataset):
    """Concentre une part élevée de la probabilité de choix sur un sous-groupe d'établissements.

    Par défaut (80/20) : 20 % des établissements captent 80 % de la masse de
    probabilité lors du tirage des préférences des étudiants.
    """

    def __init__(
        self,
        nbStudents: int,
        nbEstablishments: int,
        part_etablissements_populaires: float = 0.20,
        probabilite_populaires: float = 0.80,
        seed: int | None = None,
    ):
        if not (0.0 < part_etablissements_populaires < 1.0):
            raise ValueError(
                "part_etablissements_populaires doit être strictement compris entre 0 et 1."
            )
        if not (0.0 <= probabilite_populaires <= 1.0):
            raise ValueError(
                "probabilite_populaires doit être compris entre 0 et 1."
            )

        self.part_etablissements_populaires = part_etablissements_populaires
        self.probabilite_populaires = probabilite_populaires
        self.popular_establishments: list[str] = []

        super().__init__(nbStudents, nbEstablishments, seed=seed)

    def _generer_preferences(self) -> None:
        if self.nbEstablishments == 1:
            self.popular_establishments = self.establishments_list.copy()
            poids_etablissements = {self.establishments_list[0]: 1.0}
        else:
            nb_populaires = max(
                1,
                min(
                    self.nbEstablishments - 1,
                    round(
                        self.nbEstablishments
                        * self.part_etablissements_populaires
                    ),
                ),
            )
            self.popular_establishments = self.establishments_list[
                :nb_populaires
            ]
            autres = self.establishments_list[nb_populaires:]

            poids_pop = self.probabilite_populaires / nb_populaires
            poids_autre = (1.0 - self.probabilite_populaires) / len(autres)

            poids_etablissements = {
                etab: poids_pop for etab in self.popular_establishments
            }
            poids_etablissements.update(
                {etab: poids_autre for etab in autres}
            )

        for etudiant in self.students_list:
            self.students[etudiant] = self._tirage_pondere_sans_remise(
                self.establishments_list, poids_etablissements
            )

        for etablissement in self.establishments_list:
            self.establishments[etablissement] = self._rng.sample(
                self.students_list, len(self.students_list)
            )

    def getPopularEstablishments(self) -> list[str]:
        return self.popular_establishments