"""Génération et affichage interactifs de jeux de données pour testData."""

import html
import json
import random
import webbrowser
from pathlib import Path

from testData import testData


DATASETS_DIR = Path(__file__).resolve().parent / "dataSets"


def generer_graphe_html(chemin_dataset, etudiants, etablissements):
    """Génère un graphe biparti interactif à côté du fichier JSON."""
    chemin_html = chemin_dataset.with_suffix(".html")
    donnees = {
        "students": etudiants,
        "establishments": etablissements,
    }
    donnees_json = (
        json.dumps(donnees, ensure_ascii=False)
        .replace("&", "\\u0026")
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )
    titre = html.escape(chemin_dataset.stem)
    contenu = """<!doctype html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Graphe du dataset — {titre}</title>
  <style>
    :root {{ color-scheme: light; font-family: system-ui, sans-serif; }}
    body {{ margin: 0; padding: 1.5rem; color: #172033; background: #f4f6fa; }}
    main {{ max-width: 1200px; margin: auto; }}
    h1 {{ margin: 0 0 .4rem; font-size: 1.5rem; }}
    .controls {{ display: flex; flex-wrap: wrap; align-items: end; gap: 1rem;
      margin: 1.25rem 0; padding: 1rem; background: white; border-radius: .6rem; }}
    #legend {{ display: flex; flex-wrap: wrap; gap: .75rem; margin: .75rem 0;
      color: #39445a; font-size: .9rem; }}
    .legend-item {{ display: inline-flex; align-items: center; gap: .35rem; }}
    .swatch {{ width: 1rem; height: .2rem; }}
    label {{ display: grid; gap: .35rem; font-weight: 600; }}
    select, input {{ font: inherit; }}
    #rank-value {{ min-width: 2rem; }}
    .hint {{ color: #4b5565; }}
    .graph-container {{ overflow: auto; max-height: 78vh; background: white;
      border: 1px solid #d8deea; border-radius: .6rem; }}
    svg {{ display: block; min-width: 760px; }}
    .edge {{ stroke-width: 1.7; opacity: .48; }}
    .node {{ stroke: white; stroke-width: 2; }}
    .node-label {{ font-size: 13px; fill: #172033; }}
    .column-label {{ font-size: 15px; font-weight: 700; fill: #172033; }}
    .edge-rank {{ font-size: 10px; fill: #39445a; }}
  </style>
</head>
<body>
<main>
  <h1>Graphe du dataset : {titre}</h1>
  <p class="hint">Chaque ligne relie un participant à l'un de ses choix préférés.
    Survolez une ligne pour voir son rang exact.</p>
  <div class="controls">
    <label>Préférences affichées
      <select id="side">
        <option value="students">Étudiants vers établissements</option>
        <option value="establishments">Établissements vers étudiants</option>
      </select>
    </label>
    <label>Nombre de préférences par participant
      <span><input id="limit" type="range" min="1" value="1">
      <output id="rank-value">1</output></span>
    </label>
    <span id="summary" class="hint" aria-live="polite"></span>
  </div>
  <div id="legend" aria-label="Légende des rangs"></div>
  <div class="graph-container">
    <svg id="graph" role="img" aria-label="Graphe biparti des préférences"></svg>
  </div>
</main>
<script>
const dataset = {donnees_json};
const svg = document.getElementById("graph");
const side = document.getElementById("side");
const limit = document.getElementById("limit");
const rankValue = document.getElementById("rank-value");
const summary = document.getElementById("summary");
const NS = "http://www.w3.org/2000/svg";
const colors = ["#2563eb", "#0f766e", "#c2410c", "#7c3aed", "#be123c"];

function addSvg(tag, attributes, parent = svg) {{
  const element = document.createElementNS(NS, tag);
  for (const [key, value] of Object.entries(attributes)) {{
    element.setAttribute(key, value);
  }}
  parent.appendChild(element);
  return element;
}}

function render() {{
  const sourceIsStudents = side.value === "students";
  const preferences = sourceIsStudents ? dataset.students : dataset.establishments;
  const destinations = Object.keys(
    sourceIsStudents ? dataset.establishments : dataset.students
  );
  const sources = Object.keys(preferences);
  const maxPreferences = Math.max(
    1, ...Object.values(preferences).map((items) => items.length)
  );
  limit.max = maxPreferences;
  limit.value = Math.min(Number(limit.value), maxPreferences);
  const shown = Number(limit.value);
  const height = Math.max(440, Math.max(sources.length, destinations.length) * 34 + 100);
  const width = 1100;
  const leftX = 270;
  const rightX = 830;
  const rowY = (index, count) => 65 + (index + 0.5) * (height - 90) / count;
  const sourceRows = new Map(sources.map((name, index) =>
    [name, rowY(index, sources.length)]));
  const destinationRows = new Map(destinations.map((name, index) =>
    [name, rowY(index, destinations.length)]));

  svg.replaceChildren();
  svg.setAttribute("viewBox", `0 0 ${{width}} ${{height}}`);
  svg.setAttribute("height", height);
  addSvg("text", {{ x: 30, y: 34, class: "column-label" }}).textContent =
    sourceIsStudents ? "Étudiants" : "Établissements";
  addSvg("text", {{ x: 850, y: 34, class: "column-label" }}).textContent =
    sourceIsStudents ? "Établissements" : "Étudiants";

  for (const [source, choices] of Object.entries(preferences)) {{
    choices.slice(0, shown).forEach((destination, index) => {{
      if (!destinationRows.has(destination)) return;
      const line = addSvg("line", {{
        x1: leftX, y1: sourceRows.get(source),
        x2: rightX, y2: destinationRows.get(destination),
        class: "edge", stroke: colors[index % colors.length]
      }});
      const tooltip = document.createElementNS(NS, "title");
      tooltip.textContent = `${{source}} → ${{destination}} (rang ${{index + 1}})`;
      line.appendChild(tooltip);
    }});
  }}

  for (const [name, y] of sourceRows) {{
    addSvg("circle", {{ cx: leftX, cy: y, r: 6, class: "node",
      fill: sourceIsStudents ? "#2563eb" : "#0f766e" }});
    const label = addSvg("text", {{ x: 30, y: y + 4, class: "node-label" }});
    label.textContent = name;
  }}
  for (const [name, y] of destinationRows) {{
    addSvg("circle", {{ cx: rightX, cy: y, r: 6, class: "node",
      fill: sourceIsStudents ? "#0f766e" : "#2563eb" }});
    const label = addSvg("text", {{ x: 850, y: y + 4, class: "node-label" }});
    label.textContent = name;
  }}
  const legend = document.getElementById("legend");
  legend.replaceChildren();
  for (let rank = 0; rank < Math.min(shown, colors.length); rank++) {{
    const item = document.createElement("span");
    item.className = "legend-item";
    const swatch = document.createElement("span");
    swatch.className = "swatch";
    swatch.style.backgroundColor = colors[rank];
    item.append(swatch, document.createTextNode(`Rang ${{rank + 1}}`));
    legend.appendChild(item);
  }}
  if (shown > colors.length) {{
    legend.appendChild(
      document.createTextNode("Les couleurs se répètent au-delà du rang 5.")
    );
  }}
  rankValue.value = shown;
  summary.textContent =
    `${{sources.length}} participants, ${{destinations.length}} choix possibles ; `
    + `${{shown}} préférence(s) affichée(s) par participant.`;
}}

side.addEventListener("change", render);
limit.addEventListener("input", render);
render();
</script>
</body>
</html>
""".format(titre=titre, donnees_json=donnees_json)
    chemin_html.write_text(contenu, encoding="utf-8")
    return chemin_html


def _saisir_entier(message, minimum):
    while True:
        try:
            valeur = int(input(message))
            if valeur >= minimum:
                return valeur
            print(f"Veuillez saisir un entier supérieur ou égal à {minimum}.")
        except ValueError:
            print("Veuillez saisir un nombre entier.")


def _saisir_probabilite(message):
    while True:
        try:
            valeur = float(input(message).replace(",", "."))
            if 0 <= valeur <= 100:
                return valeur
            print("La probabilité doit être comprise entre 0 et 100.")
        except ValueError:
            print("Veuillez saisir un nombre (par exemple 25 ou 25,5).")


def _saisir_seed():
    while True:
        valeur = input(
            "Seed entière (laisser vide pour en générer une) : "
        ).strip()
        if not valeur:
            seed = random.SystemRandom().getrandbits(64)
            print(f"Seed générée : {seed}")
            return seed
        try:
            seed = int(valeur)
            print(f"Seed utilisée : {seed}")
            return seed
        except ValueError:
            print("Veuillez saisir un entier ou laisser le champ vide.")


def _saisir_nom_fichier():
    while True:
        nom = input("Nom du dataset (sans extension .json) : ").strip()
        if not nom or Path(nom).name != nom or nom in {".", ".."}:
            print("Veuillez saisir un nom de fichier simple, sans répertoire.")
            continue
        if nom.lower().endswith(".json"):
            nom = nom[:-5]
        if nom:
            return nom + ".json"
        print("Le nom du dataset ne peut pas être vide.")


def _saisir_groupes(nb_etablissements):
    nb_groupes = _saisir_entier(
        f"Nombre de groupes d'établissements (1 à {nb_etablissements}) : ", 1
    )
    while nb_groupes > nb_etablissements:
        print("Il ne peut pas y avoir plus de groupes que d'établissements.")
        nb_groupes = _saisir_entier(
            f"Nombre de groupes d'établissements (1 à {nb_etablissements}) : ", 1
        )

    groupes = []
    etablissements_restants = nb_etablissements
    probabilites = []
    for index in range(nb_groupes):
        groupes_restants = nb_groupes - index - 1
        if groupes_restants == 0:
            taille = etablissements_restants
            print(
                f"Les {taille} établissements restants seront dans "
                f"le groupe {index + 1}."
            )
        else:
            minimum = 1
            maximum = etablissements_restants - groupes_restants
            taille = _saisir_entier(
                f"Nombre d'établissements dans le groupe {index + 1} "
                f"({minimum} à {maximum}) : ",
                minimum,
            )
            while taille > maximum:
                print(
                    "Il faut garder au moins un établissement "
                    "pour chaque groupe restant."
                )
                taille = _saisir_entier(
                    f"Nombre d'établissements dans le groupe {index + 1} "
                    f"({minimum} à {maximum}) : ",
                    minimum,
                )
        probabilite = _saisir_probabilite(
            f"Probabilité du groupe {index + 1} en % "
            "(les valeurs seront normalisées) : "
        )
        groupes.append((taille, probabilite))
        probabilites.append(probabilite)
        etablissements_restants -= taille

    if not any(probabilites):
        raise ValueError("La somme des probabilités des groupes doit être positive.")
    return groupes


def generer_dataset(nb_participants, groupes, seed=None):
    """Crée des préférences complètes au format accepté par testData.loadJson."""
    if seed is None:
        seed = random.SystemRandom().getrandbits(64)
    generateur = random.Random(seed)
    etablissements = [f"establishment_{index}" for index in range(nb_participants)]
    etudiants = [f"student_{index}" for index in range(nb_participants)]

    poids_etablissements = {}
    indice = 0
    for taille, probabilite in groupes:
        poids_par_etablissement = probabilite / taille
        for _ in range(taille):
            poids_etablissements[etablissements[indice]] = poids_par_etablissement
            indice += 1

    preferences_etudiants = {}
    for etudiant in etudiants:
        restants = etablissements.copy()
        preferences = []
        while restants:
            poids = [
                poids_etablissements[etablissement] for etablissement in restants
            ]
            if sum(poids) > 0:
                choix = generateur.choices(restants, weights=poids, k=1)[0]
                preferences.append(choix)
                restants.remove(choix)
            else:
                generateur.shuffle(restants)
                preferences.extend(restants)
                break
        preferences_etudiants[etudiant] = preferences

    preferences_etablissements = {
        etablissement: generateur.sample(etudiants, len(etudiants))
        for etablissement in etablissements
    }
    return {
        "students": preferences_etudiants,
        "establishments": preferences_etablissements,
        "seed": seed,
    }


def generer_et_enregistrer():
    nb_etablissements = _saisir_entier(
        "Nombre d'établissements (et d'étudiants) : ", 1
    )
    groupes = _saisir_groupes(nb_etablissements)
    seed = _saisir_seed()
    dataset = generer_dataset(nb_etablissements, groupes, seed)

    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    chemin = DATASETS_DIR / _saisir_nom_fichier()
    if chemin.exists():
        confirmation = input(f"{chemin.name} existe déjà. Le remplacer ? (o/N) : ")
        if confirmation.strip().lower() not in {"o", "oui"}:
            print("Enregistrement annulé.")
            return

    with chemin.open("w", encoding="utf-8") as fichier:
        json.dump(dataset, fichier, ensure_ascii=False, indent=2)
        fichier.write("\n")
    print(f"Dataset enregistré : {chemin}")


def visualiser_dataset():
    fichiers = sorted(DATASETS_DIR.glob("*.json")) if DATASETS_DIR.exists() else []
    if not fichiers:
        print(f"Aucun fichier .json trouvé dans {DATASETS_DIR}.")
        return

    print("\nDatasets disponibles :")
    for index, chemin in enumerate(fichiers, start=1):
        print(f"  {index}. {chemin.name}")
    choix = _saisir_entier("Numéro du dataset à visualiser : ", 1)
    while choix > len(fichiers):
        print(f"Veuillez choisir un numéro entre 1 et {len(fichiers)}.")
        choix = _saisir_entier("Numéro du dataset à visualiser : ", 1)

    chemin = fichiers[choix - 1]
    donnees = testData(nbStudents=1, nbEstablishments=1)
    donnees.loadJson(chemin)
    etudiants = donnees.getStudents()
    etablissements = donnees.getEstablishments()
    with chemin.open("r", encoding="utf-8") as fichier:
        metadonnees = json.load(fichier)

    print(
        f"\n{chemin.name} — {len(etudiants)} étudiants, "
        f"{len(etablissements)} établissements"
    )
    if "seed" in metadonnees:
        print(f"Seed : {metadonnees['seed']}")
    print("\nPRÉFÉRENCES DES ÉTUDIANTS")
    for etudiant, preferences in etudiants.items():
        print(f"  {etudiant}: {' > '.join(preferences)}")
    print("\nPRÉFÉRENCES DES ÉTABLISSEMENTS")
    for etablissement, preferences in etablissements.items():
        print(f"  {etablissement}: {' > '.join(preferences)}")

    export = input("\nGénérer aussi un graphe HTML interactif ? (o/N) : ")
    if export.strip().lower() not in {"o", "oui"}:
        return

    chemin_html = chemin.with_suffix(".html")
    if chemin_html.exists():
        confirmation = input(
            f"{chemin_html.name} existe déjà. Le remplacer ? (o/N) : "
        )
        if confirmation.strip().lower() not in {"o", "oui"}:
            print("Export HTML annulé.")
            return
    chemin_html = generer_graphe_html(chemin, etudiants, etablissements)
    print(f"Graphe HTML enregistré : {chemin_html}")
    if webbrowser.open(chemin_html.resolve().as_uri()):
        print("Le graphe a été ouvert dans votre navigateur.")
    else:
        print("Ouverture automatique impossible. Ouvrez le fichier HTML manuellement.")


def main():
    while True:
        print("\n=== Outil de création de datasets ===")
        print("1. Générer un dataset")
        print("2. Visualiser un dataset")
        print("3. Quitter")
        choix = input("Votre choix : ").strip()

        if choix == "1":
            try:
                generer_et_enregistrer()
            except ValueError as erreur:
                print(f"Impossible de générer le dataset : {erreur}")
        elif choix == "2":
            try:
                visualiser_dataset()
            except (OSError, json.JSONDecodeError, KeyError, TypeError) as erreur:
                print(f"Impossible de lire le dataset : {erreur}")
        elif choix == "3":
            print("Au revoir.")
            return
        else:
            print("Choix invalide. Saisissez 1, 2 ou 3.")


if __name__ == "__main__":
    main()
