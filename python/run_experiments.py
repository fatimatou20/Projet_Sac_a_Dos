"""
Script d'exécution des expériences comparatives sur les 3 datasets
et les 8 algorithmes (24 combinaisons principales), plus la Programmation Dynamique
comme référence exacte.

Répétitions :
- Algorithmes déterministes (Glouton, Plus Proche Voisin) : 1 exécution (5 pour le temps moyen)
- Algorithmes stochastiques (6 autres) : 5 exécutions avec graines fixes (42, 43, 44, 45, 46)
"""

import csv
import os
import statistics
import sys

# Ajouter le dossier courant au path pour importer algorithms.py
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from algorithms import ALGORITHMES, charger_dataset, executer_algorithme, programmation_dynamique


def charger_metadata(info_csv):
    """Lit datasets/datasets_info.csv et retourne la liste des datasets."""
    datasets = []
    with open(info_csv, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["n_objets"] = int(row["n_objets"])
            row["capacite"] = int(row["capacite"])
            row["poids_total"] = int(row["poids_total"])
            row["valeur_totale"] = int(row["valeur_totale"])
            datasets.append(row)
    return datasets


def executer_toutes_experiences(n_runs=5, base_seed=42):
    base_dir = os.path.dirname(CURRENT_DIR)
    datasets_dir = os.path.join(base_dir, "datasets")
    results_dir = os.path.join(base_dir, "results")
    os.makedirs(results_dir, exist_ok=True)

    info_csv = os.path.join(datasets_dir, "datasets_info.csv")
    datasets = charger_metadata(info_csv)

    details = []
    resume = []

    for ds in datasets:
        ds_name = ds["dataset"]
        ds_file = os.path.join(datasets_dir, ds["filename"])
        capacity = ds["capacite"]
        n_objets = ds["n_objets"]

        _, weights, values = charger_dataset(ds_file)
        print(f"\n=== Dataset : {ds_name} (n={n_objets}, capacité={capacity}) ===")

        # 1. Référence exacte : Programmation Dynamique (hors classement)
        ref = programmation_dynamique(weights, values, capacity)
        opt_value = ref["value"]
        print(
            f"  [REF] Programmation Dynamique : valeur_optimale={opt_value}, "
            f"temps={ref['runtime_sec']:.4f}s"
        )
        resume.append(
            {
                "dataset": ds_name,
                "n_objets": n_objets,
                "algorithm": ref["algorithm"],
                "type": "Exacte (Référence)",
                "n_runs": 1,
                "best_value": opt_value,
                "mean_value": float(opt_value),
                "std_value": 0.0,
                "mean_runtime_sec": round(ref["runtime_sec"], 6),
                "weight": ref["weight"],
                "capacity": capacity,
                "utilization_pct": round((ref["weight"] / capacity) * 100.0, 2) if ref["weight"] >= 0 else None,
                "n_selected": ref["n_selected"],
                "gap_pct": 0.0,
                "all_valid": bool(ref["valid"]),
            }
        )

        # 2. Exécution des 8 algorithmes
        for algo_name, meta in ALGORITHMES.items():
            est_stoch = meta["stochastique"]
            runs_to_do = n_runs if est_stoch else 1
            seeds = [base_seed + k for k in range(runs_to_do)]

            run_results = []
            for run_idx, seed in enumerate(seeds, start=1):
                res = executer_algorithme(algo_name, weights, values, capacity, seed=seed)
                if not res["valid"]:
                    raise AssertionError(
                        f"ERREUR : {algo_name} sur {ds_name} dépasse la capacité "
                        f"({res['weight']} > {capacity}) !"
                    )
                run_results.append(res)
                details.append(
                    {
                        "dataset": ds_name,
                        "n_objets": n_objets,
                        "algorithm": algo_name,
                        "run": run_idx,
                        "seed": seed,
                        "value": res["value"],
                        "weight": res["weight"],
                        "capacity": capacity,
                        "utilization_pct": round((res["weight"] / capacity) * 100.0, 2),
                        "n_selected": res["n_selected"],
                        "valid": res["valid"],
                        "runtime_sec": round(res["runtime_sec"], 6),
                    }
                )

            vals = [r["value"] for r in run_results]
            times = [r["runtime_sec"] for r in run_results]
            best_run = max(run_results, key=lambda r: r["value"])
            best_val = best_run["value"]
            mean_val = statistics.mean(vals)
            std_val = statistics.stdev(vals) if len(vals) > 1 else 0.0
            mean_time = statistics.mean(times)
            gap_pct = ((opt_value - best_val) / opt_value) * 100.0 if opt_value > 0 else 0.0

            print(
                f"  [OK] {algo_name:<22} | best={best_val:>5} | mean={mean_val:>7.1f} "
                f"| gap={gap_pct:>5.2f}% | t={mean_time:.4f}s | w={best_run['weight']}/{capacity}"
            )

            resume.append(
                {
                    "dataset": ds_name,
                    "n_objets": n_objets,
                    "algorithm": algo_name,
                    "type": "Métaheuristique / Locale" if est_stoch else "Heuristique",
                    "n_runs": runs_to_do,
                    "best_value": best_val,
                    "mean_value": round(mean_val, 2),
                    "std_value": round(std_val, 2),
                    "mean_runtime_sec": round(mean_time, 6),
                    "weight": best_run["weight"],
                    "capacity": capacity,
                    "utilization_pct": round((best_run["weight"] / capacity) * 100.0, 2),
                    "n_selected": best_run["n_selected"],
                    "gap_pct": round(gap_pct, 2),
                    "all_valid": all(r["valid"] for r in run_results),
                }
            )

    # Sauvegarde des résultats synthétiques
    resume_path = os.path.join(results_dir, "resultats_comparatifs.csv")
    with open(resume_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(resume[0].keys()))
        writer.writeheader()
        writer.writerows(resume)

    # Sauvegarde des résultats détaillés
    details_path = os.path.join(results_dir, "details_executions.csv")
    with open(details_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(details[0].keys()))
        writer.writeheader()
        writer.writerows(details)

    print(f"\n[TERMINÉ] Résumé enregistré dans : {resume_path}")
    print(f"[TERMINÉ] Détails enregistrés dans : {details_path}")


if __name__ == "__main__":
    executer_toutes_experiences(n_runs=5, base_seed=42)
