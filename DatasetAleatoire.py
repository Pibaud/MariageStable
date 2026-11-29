from Dataset import Dataset


class DatasetAleatoire(Dataset):
    """Préférences uniformément aléatoires pour les étudiants et les établissements."""

    def _generer_preferences(self) -> None:
        for etudiant in self.students_list:
            self.students[etudiant] = self._rng.sample(
                self.establishments_list, len(self.establishments_list)
            )
        for etablissement in self.establishments_list:
            self.establishments[etablissement] = self._rng.sample(
                self.students_list, len(self.students_list)
            )