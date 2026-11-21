MC_DO = "mc do"


def mariage_stable(donnees):
    """Algo mariage stable pour affecter les étudiants aux établissements."""
    etu_pref = donnees.getStudents()
    fac_pref = donnees.getEstablishments()
    capacite = dict(zip(fac_pref, donnees.getCapacite()))

    next_prop = {etu: 0 for etu in etu_pref}
    assigne = {fac: [] for fac in fac_pref}
    etu_libre = list(etu_pref)

    while etu_libre:
        etu = etu_libre.pop(0)
        pref = etu_pref[etu]

        if next_prop[etu] == len(pref):
            continue

        fac = pref[next_prop[etu]]
        next_prop[etu] += 1
        classement = fac_pref[fac]

        if etu not in classement:
            etu_libre.append(etu)
            continue

        if len(assigne[fac]) < capacite[fac]:
            assigne[fac].append(etu)
        else:
            etu_pire = (
                max(assigne[fac], key=classement.index)
                if assigne[fac]
                else None
            )
            if etu_pire is not None and classement.index(etu) < classement.index(etu_pire):
                assigne[fac].remove(etu_pire)
                assigne[fac].append(etu)
                etu_libre.append(etu_pire)
            else:
                etu_libre.append(etu)

    affectations = assigne
    etu_places = {
        etu
        for etudiants in affectations.values()
        for etu in etudiants
    }
    affectations[MC_DO] = [
        etu for etu in etu_pref if etu not in etu_places
    ]
    return affectations


def calculer_stats(donnees, affectations):
    """Calcule les rangs moyens des étudiants et des établissements."""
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
        if fac == MC_DO:
            rangs_etu[etu] = len(pref) + 1
        else:
            rangs_etu[etu] = pref.index(fac) + 1

    rangs_fac = {}
    tous_rangs_fac = []
    for fac, pref in fac_pref.items():
        rangs = [
            pref.index(etu) + 1
            for etu in affectations[fac]
        ]
        rangs_fac[fac] = (
            sum(rangs) / len(rangs) if rangs else None
        )
        tous_rangs_fac.extend(rangs)

    rangs_fac[MC_DO] = None
    moyennes_fac = [
        rangs_fac[fac]
        for fac in fac_pref
        if rangs_fac[fac] is not None
    ]

    return {
        "situation_moyenne_etudiant": (
            sum(rangs_etu.values()) / len(rangs_etu) if rangs_etu else None
        ),
        "situation_moyenne_etablissement": (
            sum(tous_rangs_fac) / len(tous_rangs_fac)
            if tous_rangs_fac
            else None
        ),
        "situation_moyenne_etablissement_balance": (
            sum(moyennes_fac) / len(moyennes_fac) if moyennes_fac else None
        ),
        "etudiants_non_placés": len(affectations[MC_DO]),
    }


def presentation(affectations):
    """Présente les étudiants affectés à chaque établissement."""
    return "\n".join(
        f"{fac} : {', '.join(etudiants) if etudiants else 'aucun étudiant'}"
        for fac, etudiants in affectations.items()
    )
