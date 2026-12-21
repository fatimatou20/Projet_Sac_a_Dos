"""
Génération reproductible de trois datasets synthétiques pour le problème du sac à dos 0/1.

Méthode de génération : instances "faiblement corrélées" (weakly correlated),
classiques en optimisation combinatoire car elles sont plus difficiles à résoudre
qu'un tirage purement uniforme et permettent de mieux différencier les algorithmes.
"""

import os
import csv
import random


def generer_dataset(nom_fichier, n_objets, poids_min, poids_max, bruit_valeur, ratio_capacite, seed):
    """
    Génère un dataset CSV (id, weight, value) et retourne ses statistiques.

    Paramètres :
    - nom_fichier : chemin du fichier CSV de sortie
    - n_objets : nombre d'objets à générer
    - poids_min, poids_max : intervalle entier des poids
    - bruit_valeur : amplitude du bruit autour de la corrélation valeur = 1.5 * poids + bruit
    - ratio_capacite : fraction du poids total utilisée comme capacité du sac (ex. 0.50)
    - seed : graine aléatoire pour la reproductibilité
    """
    rng = random.Random(seed)
    lignes = []
    poids_total = 0
    valeur_totale = 0

    for i in range(1, n_objets + 1):
        weight = rng.randint(poids_min, poids_max)
        # Valeur faiblement corrélée au poids (toujours strictement positive)
        value = max(5, int(round(weight * 1.5 + rng.randint(-bruit_valeur, bruit_valeur))))
        lignes.append({"id": i, "weight": weight, "value": value})
        poids_total += weight
        valeur_totale += value

    capacite = int(round(poids_total * ratio_capacite))

    with open(nom_fichier, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["id", "weight", "value"])
        writer.writeheader()
        writer.writerows(lignes)

    return {
        "dataset": os.path.splitext(os.path.basename(nom_fichier))[0],
        "filename": os.path.basename(nom_fichier),
        "n_objets": n_objets,
        "capacite": capacite,
        "poids_total": poids_total,
        "valeur_totale": valeur_totale,
        "ratio_capacite": ratio_capacite,
        "seed": seed,
        "type_donnees": "Synthetique (faiblement correle)",
    }


def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    datasets_dir = os.path.join(base_dir, "datasets")
    os.makedirs(datasets_dir, exist_ok=True)

    configs = [
        ("dataset_petit.csv", 30, 5, 30, 10, 0.50, 42),
        ("dataset_moyen.csv", 100, 5, 50, 15, 0.50, 123),
        ("dataset_grand.csv", 500, 5, 50, 15, 0.50, 456),
    ]

    infos = []
    for nom, n, pmin, pmax, bruit, ratio, seed in configs:
        chemin = os.path.join(datasets_dir, nom)
        info = generer_dataset(chemin, n, pmin, pmax, bruit, ratio, seed)
        infos.append(info)
        print(
            f"[OK] {info['filename']} : n={info['n_objets']}, "
            f"poids_total={info['poids_total']}, valeur_totale={info['valeur_totale']}, "
            f"capacite={info['capacite']}"
        )

    info_path = os.path.join(datasets_dir, "datasets_info.csv")
    with open(info_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(infos[0].keys()))
        writer.writeheader()
        writer.writerows(infos)
    print(f"[OK] Métadonnées sauvegardées dans {info_path}")


if __name__ == "__main__":
    main()
