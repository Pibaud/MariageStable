from abc import ABC, abstractmethod
import math
import random


class Dataset(ABC):
    """Classe abstraite représentant un jeu de données d'affectation."""

    def __init__(
        self,
        nbStudents: int,
        nbEstablishments: int,
        seed: int | None = None,
    ):
        if nbStudents < 1 or nbEstablishments < 1:
            raise ValueError(
                "Le nombre d'étudiants et d'établissements doit être positif."
            )

        self.nbStudents = nbStudents
        self.nbEstablishments = nbEstablishments
        self.seed = (
            seed if seed is not None else random.SystemRandom().getrandbits(64)
        )
        self._rng = random.Random(self.seed)

        self.students_list = [f"student_{i}" for i in range(nbStudents)]
        self.establishments_list = [
            f"establishment_{i}" for i in range(nbEstablishments)
        ]
        self.students: dict[str, list[str]] = {}
        self.establishments: dict[str, list[str]] = {}

        self._generer_preferences()

    @abstractmethod
    def _generer_preferences(self) -> None:
        """Remplit self.students et self.establishments selon la stratégie choisie."""

    def _tirage_pondere_sans_remise(
        self,
        candidats: list[str],
        poids_par_candidat: dict[str, float],
    ) -> list[str]:
        """Construit une liste de préférences ordonnée par tirage pondéré sans remise.

        Utilise la méthode d'Efraimidis-Spirakis (clés exponentielles triées)
        en O(n log n) au lieu de O(n^2) par participant.
        """
        positifs: list[tuple[float, str]] = []
        nuls: list[str] = []
        rand = self._rng.random
        log = math.log

        for candidat in candidats:
            poids = poids_par_candidat[candidat]
            if poids > 0:
                positifs.append((-log(1.0 - rand()) / poids, candidat))
            else:
                nuls.append(candidat)

        positifs.sort()
        if nuls:
            self._rng.shuffle(nuls)

        return [candidat for _, candidat in positifs] + nuls

    def getStudents(self) -> dict[str, list[str]]:
        return self.students

    def getEstablishments(self) -> dict[str, list[str]]:
        return self.establishments

    def toString(self) -> str:
        lignes = [
            "-------------------------|STUDENTS|-------------------------------------"
        ]
        for stud, prefs in self.students.items():
            lignes.append(f"{stud}  :  {'>'.join(prefs)}")

        lignes.append(
            "----------------------|ESTABLISHMENTS|-----------------------------------"
        )
        for estab, prefs in self.establishments.items():
            lignes.append(f"{estab}  :  {'>'.join(prefs)}")

        return "\n".join(lignes) + "\n"

    def __str__(self) -> str:
        return self.toString()