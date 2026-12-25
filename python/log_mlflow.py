import pandas as pd
import mlflow

df = pd.read_csv("results/resultats_comparatifs.csv")
mlflow.set_experiment("Projet_Sac_a_Dos_0_1")

for _, row in df.iterrows():
    run_name = f"{row['Algorithme']}_{row['Dataset']}"
    with mlflow.start_run(run_name=run_name):
        mlflow.log_params({
            "algorithme": str(row.get("Algorithme", "")),
            "dataset": str(row.get("Dataset", "")),
        })
        for col in ["Valeur", "Temps_sec", "Gap_pct", "Utilisation_pct"]:
            if col in row and pd.notna(row[col]):
                mlflow.log_metric(col, float(row[col]))
print("Suivi MLflow termine.")
