from random import sample

class testData:
    students = {}
    establishments = {}

    # Constructeur aléatoire: crée un jeu de test avec préférences aléatoires entre les nbStudents étudiants et les nbEstablishments établissements
    def __init__(self, nbStudents : int, nbEstablishments : int):
        studentsList = ["student_"+str(i) for i in range(nbStudents+1)] 
        estabList = ["establishment_"+str(i) for i in range(nbEstablishments+1)] 

        for i in studentsList:
            self.students[i] = sample(estabList.copy(),len(estabList))
        for i in estabList:
            self.establishments[i] = sample(studentsList.copy(),len(studentsList))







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
        return stri

        
            