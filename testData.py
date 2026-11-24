from random import sample

class testData:
    # Constructeur aléatoire: crée un jeu de test avec préférences aléatoires entre les nbStudents étudiants et les nbEstablishments établissements
    def __init__(self, nbStudents: int, nbEstablishments: int):
        if nbStudents < 1 or nbEstablishments < 1:
            raise ValueError("Le nombre d'étudiants et d'établissements doit être positif.")

        studentsList = ["student_" + str(i) for i in range(nbStudents)]
        estabList = ["establishment_" + str(i) for i in range(nbEstablishments)]
        self.students = {}
        self.establishments = {}
        self.capacite = [1] * nbEstablishments

        for etudiant in studentsList:
            self.students[etudiant] = sample(estabList.copy(), len(estabList))
        for etablissement in estabList:
            self.establishments[etablissement] = sample(
                studentsList.copy(), len(studentsList)
            )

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