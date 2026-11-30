from Dataset import Dataset


class DatasetParcoursup(Dataset):
    """Modèle Parcoursup avec double hiérarchie (élèves et établissements) et bruit.

    Implémente l'équation (23) de Fenoaltea et al. (2021) des deux côtés du marché :
    - V_{e,s} = omega_etudiants * F_s + (1 - omega_etudiants) * eta_{e,s}
    - U_{s,e} = omega_etablissements * G_e + (1 - omega_etablissements) * xi_{s,e}
    """

    def __init__(
        self,
        nbStudents: int,
        nbEstablishments: int,
        omega_etudiants: float = 0.7,
        omega_etablissements: float = 0.9,
        seed: int | None = None,
    ):
        if not (0.0 <= omega_etudiants <= 1.0):
            raise ValueError(
                "omega_etudiants doit être compris entre 0 et 1."
            )
        if not (0.0 <= omega_etablissements <= 1.0):
            raise ValueError(
                "omega_etablissements doit être compris entre 0 et 1."
            )

        self.omega_etudiants = omega_etudiants
        self.omega_etablissements = omega_etablissements
        self.attractivite_etablissements: dict[str, float] = {}
        self.niveau_etudiants: dict[str, float] = {}

        super().__init__(nbStudents, nbEstablishments, seed=seed)

    def _generer_preferences(self) -> None:
        rand = self._rng.random

        # Hiérarchies intrinsèques (F_s pour les établissements, G_e pour les étudiants)
        self.attractivite_etablissements = {
            etab: rand() for etab in self.establishments_list
        }
        self.niveau_etudiants = {
            etu: rand() for etu in self.students_list
        }

        # Préférences des étudiants sur les établissements
        w_etu = self.omega_etudiants
        bruit_etu = 1.0 - w_etu
        base_etabs = [
            (etab, w_etu * self.attractivite_etablissements[etab])
            for etab in self.establishments_list
        ]

        for etudiant in self.students_list:
            scores = [
                (base_f + bruit_etu * rand(), etab)
                for etab, base_f in base_etabs
            ]
            scores.sort(reverse=True)
            self.students[etudiant] = [etab for _, etab in scores]

        # Préférences des établissements sur les étudiants
        w_etab = self.omega_etablissements
        bruit_etab = 1.0 - w_etab
        base_etus = [
            (etu, w_etab * self.niveau_etudiants[etu])
            for etu in self.students_list
        ]

        for etablissement in self.establishments_list:
            scores = [
                (base_g + bruit_etab * rand(), etu)
                for etu, base_g in base_etus
            ]
            scores.sort(reverse=True)
            self.establishments[etablissement] = [etu for _, etu in scores]

    def getAttractiviteEtablissements(self) -> dict[str, float]:
        return self.attractivite_etablissements

    def getNiveauEtudiants(self) -> dict[str, float]:
        return self.niveau_etudiants