MC_DO = "mc do"


def mariage_stable(donnees):
    """Calcule un mariage stable 1-1 avec l'algorithme classique de Gale-Shapley.

    Les étudiants proposent aux établissements dans l'ordre de leurs préférences.
    Chaque établissement garde son meilleur candidat parmi ses propositions.
    """
    etu_pref = donnees.getStudents()
    fac_pref = donnees.getEstablishments()

    prochain_choix = {etu: 0 for etu in etu_pref}
    assigne = {fac: None for fac in fac_pref}
    etudiants_libres = list(etu_pref)

    while etudiants_libres:
        etu = etudiants_libres.pop(0)
        pref = etu_pref[etu]

        if prochain_choix[etu] == len(pref):
            continue

        fac = pref[prochain_choix[etu]]
        prochain_choix[etu] += 1

        if fac not in fac_pref or etu not in fac_pref[fac]:
            continue

        classement = fac_pref[fac]
        etu_actuel = assigne[fac]

        if etu_actuel is None:
            assigne[fac] = etu
        elif classement.index(etu) < classement.index(etu_actuel):
            assigne[fac] = etu
            etudiants_libres.append(etu_actuel)
        else:
            etudiants_libres.append(etu)

    affectations = {
        fac: ([etu] if etu is not None else [])
        for fac, etu in assigne.items()
    }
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
