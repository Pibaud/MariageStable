from random import choice, sample

class testData:
    # Constructeur aléatoire: crée un jeu de test avec préférences aléatoires entre les nbStudents étudiants et les nbEstablishments établissements
    def __init__(self, nbStudents: int, nbEstablishments: int, capacite=None):
        if nbStudents < 1 or nbEstablishments < 1:
            raise ValueError("Le nombre d'étudiants et d'établissements doit être positif.")

        studentsList = ["student_" + str(i) for i in range(nbStudents)]
        estabList = ["establishment_" + str(i) for i in range(nbEstablishments)]
        self.students = {}
        self.establishments = {}

        if capacite is None:
            self.capacite = self._genererCapacite(nbStudents, nbEstablishments)
        else:
            if len(capacite) != nbEstablishments:
                raise ValueError("Il faut une capacité par établissement.")
            if any(not isinstance(places, int) or places < 0 for places in capacite):
                raise ValueError("Chaque capacité doit être un entier positif ou nul.")
            self.capacite = list(capacite)

        for etudiant in studentsList:
            self.students[etudiant] = sample(estabList.copy(), len(estabList))
        for etablissement in estabList:
            self.establishments[etablissement] = sample(
                studentsList.copy(), len(studentsList)
            )

    def _genererCapacite(self, nbStudents: int, nbEstablishments: int) -> list[int]:
        capacites = [0] * nbEstablishments
        if nbStudents == 0 or nbEstablishments == 0:
            return capacites

        if nbStudents < nbEstablishments:
            for index in sample(range(nbEstablishments), nbStudents):
                capacites[index] = 1
            return capacites

        for index in range(nbEstablishments):
            capacites[index] = 1

        capacite_max = (3 * nbStudents + 2 * nbEstablishments - 1) // (
            2 * nbEstablishments
        )
        for _ in range(nbStudents - nbEstablishments):
            disponibles = [
                index
                for index, places in enumerate(capacites)
                if places < capacite_max
            ]
            capacites[choice(disponibles)] += 1

        return capacites

    def toString(self):
        stri = "-------------------------|STUDENTS|-------------------------------------\n"
        for stud in self.students.keys():
            stri += stud+"  :  "
            prefs = self.students[stud]
            for prefI in range(len(prefs)):
                stri += prefs[prefI]
                if (prefI<len(prefs)-1):
                    stri += ">"
            stri += "\n"
        stri += "----------------------|ESTABLISHMENTS|-----------------------------------\n"
        for estab in self.establishments.keys():
            stri += estab+"  :  "
            prefs = self.establishments[estab]
            for studI in range(len(prefs)):
                stri += prefs[studI]
                if (studI<len(prefs)-1):
                    stri += ">"
            stri += "\n"
        stri += "----------------------|CAPACITY|-----------------------------------------\n"
        for index, estab in enumerate(self.establishments):
            stri += estab + " : " + str(self.capacite[index]) + "\n"
        return stri

    def getStudents(self):
        return self.students

    def getEstablishments(self):
        return self.establishments

    def getCapacite(self):
        return self.capacite