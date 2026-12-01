from math import log2
from pathlib import Path
from statistics import correlation
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter, ScalarFormatter


METRIQUES_COMPARAISON: list[
    tuple[str, str, str, bool, str | None, list[tuple[str, str, str, str]]]
] = [
    (
        "top_k_coverage",
        "Top-k coverage (étudiants et établissements)",
        "Couverture (%)",
        False,
        "top_k_etudiants",
        [
            ("top_k_coverage_etudiants", "Étudiants", "-", "o"),
            ("top_k_coverage_etablissements", "Établissements", "--", "s"),
        ],
    ),
    (
        "rang_moyen_normalise",
        "Rang moyen normalisé (étudiants et établissements)",
        "Rang moyen normalisé (%)",
        False,
        None,
        [
            ("rang_moyen_normalise_etudiants", "Étudiants", "-", "o"),
            ("rang_moyen_normalise_etablissements", "Établissements", "--", "s"),
        ],
    ),
    (
        "egalitarian_cost",
        "Coût égalitaire brut",
        "Coût total (échelle log)",
        True,
        None,
        [
            ("egalitarian_cost", "", "-", "o"),
        ],
    ),
]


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


def _calculer_top_k_coverage(rangs, taille_population: int) -> tuple[int, float]:
    top_k = (
        1
        if taille_population <= 1
        else max(1, round(taille_population / log2(taille_population)))
    )
    couverture = sum(rang <= top_k for rang in rangs) / taille_population * 100
    return top_k, couverture


def _normaliser_rang_moyen(rang_moyen: float, taille_liste: int) -> float:
    """Normalise un rang moyen (1..taille_liste) en pourcentage sur [0, 100]."""
    if taille_liste <= 1:
        return 0.0
    return ((rang_moyen - 1.0) / (taille_liste - 1.0)) * 100.0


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


def calculer_stats(donnees, affectations) -> dict[str, int | float]:
    """Calcule les métriques retenues pour une exécution du mariage stable."""
    rangs_etu, rangs_fac, rangs_individuels_fac = _calculer_rangs(
        donnees, affectations
    )

    nb_etudiants = len(rangs_etu)
    nb_etablissements = len(rangs_fac)

    top_k_etu, couverture_top_k_etu = _calculer_top_k_coverage(
        rangs_etu.values(), nb_etudiants
    )
    top_k_fac, couverture_top_k_fac = _calculer_top_k_coverage(
        rangs_individuels_fac, nb_etablissements
    )

    rang_moyen_etu = sum(rangs_etu.values()) / nb_etudiants
    rang_moyen_fac = sum(rangs_fac.values()) / nb_etablissements

    # Chaque étudiant classe nb_etablissements choix ; chaque établissement classe nb_etudiants choix
    rang_moyen_norm_etu = _normaliser_rang_moyen(
        rang_moyen_etu, nb_etablissements
    )
    rang_moyen_norm_fac = _normaliser_rang_moyen(
        rang_moyen_fac, nb_etudiants
    )

    egalitarian_cost = sum(rangs_etu.values()) + sum(rangs_individuels_fac)
    total_participants = nb_etudiants + len(rangs_individuels_fac)

    return {
        "taille_instance": nb_etudiants,
        "top_k_etudiants": top_k_etu,
        "top_k_coverage_etudiants": couverture_top_k_etu,
        "top_k_etablissements": top_k_fac,
        "top_k_coverage_etablissements": couverture_top_k_fac,
        "rang_moyen_normalise_etudiants": rang_moyen_norm_etu,
        "rang_moyen_normalise_etablissements": rang_moyen_norm_fac,
        "egalitarian_cost": egalitarian_cost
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
    axes.set_ylabel("Rang moyen")
    axes.grid(True, alpha=0.3)
    axes.legend()
    figure.tight_layout()
    plt.show()
    return figure, axes


def _exporter_legende_separee(
    handles,
    labels: list[str],
    chemin_png: Path,
    ncol: int = 2,
) -> None:
    """Exporte une image PNG ne contenant que la légende (sans axes)."""
    fig_leg, ax_leg = plt.subplots(figsize=(7, 0.8))
    ax_leg.axis("off")
    ax_leg.legend(
        handles,
        labels,
        loc="center",
        ncol=ncol,
        frameon=True,
        fontsize=9.5,
    )
    fig_leg.savefig(chemin_png, dpi=150, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig_leg)


def afficher_comparaison_datasets(
    resultats_par_dataset: dict[str, list[dict[str, int | float]]],
    dossier_sortie: str | Path = "graphiques",
    exporter_legende_separee: bool = True,
):
    """Génère et enregistre un graphique par statistique et sa légende séparée."""
    if not resultats_par_dataset:
        return {}

    dossier = Path(dossier_sortie)
    dossier.mkdir(parents=True, exist_ok=True)
    backend_interactif = matplotlib.get_backend().lower() != "agg"
    palette = plt.get_cmap("tab10")

    figures = {}
    for (
        nom_fichier,
        titre,
        label_y,
        echelle_log_y,
        cle_top_k,
        series,
    ) in METRIQUES_COMPARAISON:
        figure, axes = plt.subplots(figsize=(9, 5.5))
        tailles_ref: list[int | float] = []
        valeurs_k_ref: list[int] = []

        for idx_dataset, (nom_dataset, liste_stats) in enumerate(
            resultats_par_dataset.items()
        ):
            if not liste_stats:
                continue
            tailles = [stats["taille_instance"] for stats in liste_stats]
            if not tailles_ref:
                tailles_ref = tailles
                if cle_top_k is not None:
                    valeurs_k_ref = [
                        round(stats[cle_top_k]) for stats in liste_stats
                    ]

            couleur = palette(idx_dataset % 10)
            for cle_stat, suffixe_label, style_ligne, marqueur in series:
                valeurs = [stats[cle_stat] for stats in liste_stats]
                label = (
                    f"{nom_dataset} — {suffixe_label}"
                    if suffixe_label
                    else nom_dataset
                )
                axes.plot(
                    tailles,
                    valeurs,
                    color=couleur,
                    linestyle=style_ligne,
                    marker=marqueur,
                    linewidth=1.8,
                    markersize=6,
                    label=label,
                )

        if len(tailles_ref) > 1:
            axes.set_xscale("log")
            axes.set_xticks(tailles_ref)
            axes.xaxis.set_minor_formatter(NullFormatter())
            if cle_top_k is not None and len(valeurs_k_ref) == len(tailles_ref):
                axes.set_xticklabels(
                    [
                        f"{int(n)}\n(k={k})"
                        for n, k in zip(tailles_ref, valeurs_k_ref)
                    ]
                )
            else:
                axes.xaxis.set_major_formatter(ScalarFormatter())

        if echelle_log_y:
            axes.set_yscale("log")

        axes.set_title(titre)
        axes.set_xlabel(
            "Taille de l'instance n (et seuil k associé)"
            if cle_top_k is not None
            else "Taille de l'instance n"
        )
        axes.set_ylabel(label_y)
        axes.grid(True, which="major", alpha=0.3)
        figure.tight_layout()

        chemin_png = dossier / f"{nom_fichier}.png"
        figure.savefig(chemin_png, dpi=150, bbox_inches="tight")

        if exporter_legende_separee:
            ncol_legende = 2 if len(series) > 1 else 1
            handles, labels = axes.get_legend_handles_labels()
            _exporter_legende_separee(
                handles,
                labels,
                dossier / f"legende_{nom_fichier}.png",
                ncol=ncol_legende,
            )

        if backend_interactif:
            figures[nom_fichier] = (figure, axes)
        else:
            plt.close(figure)

    if backend_interactif:
        plt.show()

    return figures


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