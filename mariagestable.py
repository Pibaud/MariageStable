import matplotlib.pyplot as plt
from math import log2
from statistics import correlation

def app_mariage_stable(donnees):
    etu_pref = donnees.getStudents()
    fac_pref = donnees.getEstablishments()

    return mariage_stable(etu_pref, fac_pref)


def mariage_stable(etu_pref, fac_pref):
    """Calcule un mariage stable 1-1 avec l'algorithme classique de Gale-Shapley.

    Les étudiants proposent aux établissements dans l'ordre de leurs préférences.
    Chaque établissement garde son meilleur candidat parmi ses propositions.
    """
    prochain_choix = {etu: 0 for etu in etu_pref}
    assigne = {fac: None for fac in fac_pref}
    etudiants_libres = list(etu_pref)

    # Pré-calcul des rangs en O(n^2) pour obtenir des comparaisons en O(1)
    rangs_fac = {
        fac: {etu: rang for rang, etu in enumerate(prefs)}
        for fac, prefs in fac_pref.items()
    }

    while etudiants_libres:
        etu = etudiants_libres.pop(-1)

        pref = etu_pref[etu]
        if prochain_choix[etu] >= len(pref):
            continue

        fac = pref[prochain_choix[etu]]
        prochain_choix[etu] += 1

        classement = rangs_fac.get(fac, {})
        if etu not in classement:
            etudiants_libres.append(etu)
            continue

        etu_actuel = assigne[fac]

        if etu_actuel is None:
            assigne[fac] = etu
        elif classement[etu] < classement[etu_actuel]:
            assigne[fac] = etu
            etudiants_libres.append(etu_actuel)
        else:
            etudiants_libres.append(etu)

    affectations = {
        fac: ([etu] if etu is not None else [])
        for fac, etu in assigne.items()
    }
    return affectations

def _calculer_quartiles(valeurs):
    """Calcule Q1, la médiane et Q3 par interpolation linéaire."""
    valeurs_triees = sorted(valeurs)
    if not valeurs_triees:
        return {"Q1": None, "mediane": None, "Q3": None}

    def calculer_quantile(position_relative):
        position = (len(valeurs_triees) - 1) * position_relative
        indice_bas = int(position)
        indice_haut = min(indice_bas + 1, len(valeurs_triees) - 1)
        fraction = position - indice_bas
        return (
            valeurs_triees[indice_bas]
            + (valeurs_triees[indice_haut] - valeurs_triees[indice_bas]) * fraction
        )

    return {
        "Q1": calculer_quantile(0.25),
        "mediane": calculer_quantile(0.5),
        "Q3": calculer_quantile(0.75),
    }


def _calculer_top_k_coverage(rangs, taille_population):
    top_k = round(taille_population / log2(taille_population))
    couverture = (
        sum(rang <= top_k for rang in rangs) / taille_population * 100
    )
    return top_k, couverture


def _calculer_rangs(donnees, affectations):
    etu_pref = donnees.getStudents()
    fac_pref = donnees.getEstablishments()

    etu_fac = {
        etu: fac
        for fac, etudiants in affectations.items()
        for etu in etudiants
    }

    rangs_etu = {}
    for etu, pref in etu_pref.items():
        fac = etu_fac[etu]
        rangs_etu[etu] = pref.index(fac) + 1

    rangs_fac = {}
    rangs_individuels_fac = []
    for fac, pref in fac_pref.items():
        rangs_etudiants = []
        for etu in affectations[fac]:
            rang = pref.index(etu) + 1
            rangs_etudiants.append(rang)

        rangs_fac[fac] = sum(rangs_etudiants) / len(rangs_etudiants)
        rangs_individuels_fac.extend(rangs_etudiants)

    return rangs_etu, rangs_fac, rangs_individuels_fac


def calculer_stats(donnees, affectations):
    """Calcule les rangs moyens des étudiants et des établissements."""
    rangs_etu, rangs_fac, rangs_individuels_fac = _calculer_rangs(
        donnees, affectations
    )

    regret_etu = {
        etu: (rangs_etu[etu]-1)/(len(rangs_etu)-1) for etu in rangs_etu
        }

    regret_fac = {
        fac: (rangs_fac[fac]-1)/(len(rangs_fac)-1) for fac in rangs_fac
        }

    top_k_etu, couverture_top_k_etu = _calculer_top_k_coverage(
        rangs_etu.values(), len(donnees.getStudents())
    )
    top_k_fac, couverture_top_k_fac = _calculer_top_k_coverage(
        rangs_individuels_fac, len(donnees.getEstablishments())
    )
    
    return {
        "taille_instance": len(donnees.getStudents()),
        "top_k_etudiants": top_k_etu,
        "top_k_coverage_etudiants": couverture_top_k_etu,
        "top_k_etablissements": top_k_fac,
        "top_k_coverage_etablissements": couverture_top_k_fac,
        "egalitarian_cost": (
            sum(rangs_etu.values()) + sum(rangs_individuels_fac)
        ),
        "situation_moyenne_etudiant": (
            sum(rangs_etu.values()) / len(rangs_etu) 
        ),
        "regret_moyen_étudiants": (
            sum(regret_etu.values()) / len(regret_etu) 
        ),
        "situation_moyenne_etablissement": (
            sum(rangs_fac.values()) / len(rangs_fac)
        ),
        "regret_moyen_établissements": (
            sum(regret_fac.values()) / len(regret_fac) 
        ),
        "quartiles_etudiants": _calculer_quartiles(rangs_etu.values()),
        "quartiles_etablissements": _calculer_quartiles(rangs_individuels_fac),
    }


def afficher_boxplot_rangs(donnees, affectations):
    """Affiche les distributions de rangs des étudiants et des établissements."""

    rangs_etu, _, rangs_individuels_fac = _calculer_rangs(donnees, affectations)
    figure, axes = plt.subplots()
    axes.boxplot(
        [list(rangs_etu.values()), rangs_individuels_fac],
        tick_labels=["Étudiants", "Établissements"],
    )
    axes.set_title("Distribution des rangs")
    axes.set_ylabel("Rang dans la liste de préférences (1 = premier choix)")
    axes.grid(axis="y", alpha=0.3)
    figure.tight_layout()
    plt.show()
    return figure, axes


def afficher_evolution_rang_moyen(
    tailles, rangs_moyens_etudiants, rangs_moyens_etablissements
):
    """Compare les rangs moyens des étudiants et des établissements par taille."""
    figure, axes = plt.subplots()
    axes.plot(tailles, rangs_moyens_etudiants, label="Étudiants")
    axes.plot(tailles, rangs_moyens_etablissements, label="Facultés / établissements")
    axes.set_title("Évolution du rang moyen selon la taille de l'instance")
    axes.set_xlabel("Taille de l'instance (étudiants et établissements)")
    axes.set_ylabel("Rang moyen (plus petit = meilleur)")
    axes.grid(True, alpha=0.3)
    axes.legend()
    figure.tight_layout()
    plt.show()
    return figure, axes


def afficher_matrice_correlation_taille_rang(tailles, rangs_moyens_etablissements):
    """Affiche la matrice de corrélation de Pearson entre taille et rang moyen."""
    correlation_taille_rang = correlation(tailles, rangs_moyens_etablissements)
    matrice = [
        [1.0, correlation_taille_rang],
        [correlation_taille_rang, 1.0],
    ]
    labels = ["Taille de l'instance", "Rang moyen établissement"]

    figure, axes = plt.subplots()
    image = axes.imshow(matrice, vmin=-1, vmax=1, cmap="coolwarm")
    axes.set_xticks(range(len(labels)))
    axes.set_xticklabels(labels, rotation=20, ha="right")
    axes.set_yticks(range(len(labels)))
    axes.set_yticklabels(labels)
    axes.set_title("Corrélation taille / rang moyen des établissements")

    for ligne in range(len(matrice)):
        for colonne in range(len(matrice[ligne])):
            axes.text(
                colonne,
                ligne,
                f"{matrice[ligne][colonne]:.3f}",
                ha="center",
                va="center",
            )

    figure.colorbar(image, ax=axes, label="Corrélation de Pearson")
    figure.tight_layout()
    plt.show()
    return matrice, figure, axes


def afficher_stats(stats):
    """Affiche les statistiques calculées."""
    print("___________________________________________________________")
    print(f"Statistiques du mariage stable pour n = {stats['taille_instance']}")
    print("Statistiques séparées :")
    print(
        f"Top-k sliding coverage des étudiants "
        f"(k={stats['top_k_etudiants']}) : "
        f"{stats['top_k_coverage_etudiants']} %"
    )
    print(
        f"Top-k sliding coverage des établissements "
        f"(k={stats['top_k_etablissements']}) : "
        f"{stats['top_k_coverage_etablissements']} %"
    )
    """print("Situation moyenne des étudiants :", stats["situation_moyenne_etudiant"])
    print(
        "Regret moyenn (normalisé) des étudiants :",
        stats["regret_moyen_étudiants"],
    )
    print(
        "Situation moyenne des établissements :",
        stats["situation_moyenne_etablissement"],
    )"""
    print(
        "Regret moyen (normalisé) des établissements :",
        stats["regret_moyen_établissements"],
    ) 
    """
    print("Quartiles des étudiants :", stats["quartiles_etudiants"])
    print("Quartiles des établissements :", stats["quartiles_etablissements"])
    """
    print("statistiques egalitaire : ")
    print("equalitarian_cost : ", stats["egalitarian_cost"])
    print("equalitarian_mean : ", stats["situation_moyenne_etudiant"] + stats["situation_moyenne_etablissement"]/2)
    print("equalitarian_median : ", (stats["quartiles_etudiants"]["mediane"] + stats["quartiles_etablissements"]["mediane"])/2)
    print("equalitarian_coverage : ", (stats["top_k_coverage_etudiants"] + stats["top_k_coverage_etablissements"])/2)
    
