from testData import testData
from mariagestable import mariage_stable, calculer_stats, presentation



data = testData(nbStudents=1000,nbEstablishments=35)

matching = mariage_stable(data)
stats = calculer_stats(data, matching)
print(stats)

