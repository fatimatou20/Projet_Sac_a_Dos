# ==============================================================================
# analyse.R
# Connexion R <-> Python (reticulate), analyse statistique et graphiques ggplot2
# Exécuter depuis le dossier racine Projet_Sac_a_Dos/ dans RStudio
# ==============================================================================

library(reticulate)
library(ggplot2)
library(dplyr)
library(scales)

# ------------------------------------------------------------------------------
# 1. Configuration de Python via reticulate
# ------------------------------------------------------------------------------
# Décommentez et adaptez la ligne suivante si RStudio ne trouve pas votre Python :
# use_python("/chemin/vers/python3", required = TRUE)

cat("Version Python détectée par reticulate :\n")
print(py_config())

# Chemin vers le dossier du projet
projet_dir <- getwd()
py_algo_path <- file.path(projet_dir, "python", "algorithms.py")
results_csv <- file.path(projet_dir, "results", "resultats_comparatifs.csv")
graphs_dir <- file.path(projet_dir, "results", "graphiques_R")
dir.create(graphs_dir, showWarnings = FALSE, recursive = TRUE)

# Charger le module Python dans R pour démonstration d'appel direct
source_python(py_algo_path)

# Exemple d'exécution directe d'un algorithme Python depuis R :
exemple_res <- executer_depuis_csv(
  nom_algo = "Glouton",
  chemin_csv = file.path(projet_dir, "datasets", "dataset_petit.csv"),
  capacity = 262L,
  seed = 42L
)
cat("\nExemple d'appel Python depuis R (Glouton sur dataset_petit) :\n")
print(exemple_res)

# ------------------------------------------------------------------------------
# 2. Chargement et préparation des résultats CSV
# ------------------------------------------------------------------------------
if (!file.exists(results_csv)) {
  stop("Fichier introuvable : ", results_csv,
       "\nLancez d'abord python/run_experiments.py !")
}

df_all <- read.csv(results_csv, stringsAsFactors = FALSE, fileEncoding = "UTF-8")

# Ordonner les datasets du plus petit au plus grand
df_all$dataset <- factor(
  df_all$dataset,
  levels = c("dataset_petit", "dataset_moyen", "dataset_grand"),
  labels = c("Petit (n=30)", "Moyen (n=100)", "Grand (n=500)")
)

# Séparer les 8 algorithmes étudiés et la référence exacte (DP)
df_algos <- df_all %>% filter(type != "Exacte (Référence)")
df_ref   <- df_all %>% filter(type == "Exacte (Référence)")

# Calculer la qualité relative (%) par rapport à l'optimum exact DP
df_algos <- df_algos %>%
  mutate(qualite_pct = 100 - gap_pct)

# Palette de couleurs cohérente pour tous les graphiques
theme_projet <- theme_minimal(base_size = 12) +
  theme(
    plot.title = element_text(face = "bold", size = 14),
    plot.subtitle = element_text(color = "grey35", size = 10),
    legend.position = "bottom",
    axis.text.x = element_text(angle = 25, hjust = 1)
  )

# ------------------------------------------------------------------------------
# 3. Statistiques récapitulatives
# ------------------------------------------------------------------------------
tableau_recap <- df_algos %>%
  group_by(algorithm, type) %>%
  summarise(
    gap_moyen_pct = round(mean(gap_pct), 2),
    qualite_moyenne_pct = round(mean(qualite_pct), 2),
    temps_moyen_sec = round(mean(mean_runtime_sec), 5),
    utilisation_moy_pct = round(mean(utilization_pct, na.rm = TRUE), 2),
    .groups = "drop"
  ) %>%
  arrange(gap_moyen_pct, temps_moyen_sec)

cat("\n=== Tableau récapitulatif global (moyenne sur les 3 datasets) ===\n")
print(tableau_recap)
write.csv(tableau_recap, file.path(graphs_dir, "tableau_recapitulatif.csv"), row.names = FALSE)

# ------------------------------------------------------------------------------
# 4. Graphique 1 : Meilleures valeurs obtenues par algorithme (facettes)
# ------------------------------------------------------------------------------
p1 <- ggplot(df_algos, aes(x = reorder(algorithm, qualite_pct), y = best_value, fill = type)) +
  geom_col(width = 0.72) +
  geom_hline(data = df_ref, aes(yintercept = best_value), linetype = "dashed", color = "#C0392B", linewidth = 0.7) +
  facet_wrap(~ dataset, scales = "free_y") +
  coord_flip() +
  scale_fill_manual(values = c("Heuristique" = "#2980B9", "Métaheuristique / Locale" = "#16A085")) +
  labs(
    title = "Comparaison des meilleures valeurs obtenues",
    subtitle = "La ligne rouge pointillée indique la valeur optimale exacte (Programmation Dynamique)",
    x = "Algorithme",
    y = "Meilleure valeur totale (Z)",
    fill = "Famille"
  ) +
  theme_projet +
  theme(axis.text.x = element_text(angle = 0, hjust = 0.5))

ggsave(file.path(graphs_dir, "01_meilleures_valeurs.png"), p1, width = 11, height = 5.5, dpi = 150)

# ------------------------------------------------------------------------------
# 5. Graphique 2 : Temps moyen d'exécution (échelle logarithmique)
# ------------------------------------------------------------------------------
p2 <- ggplot(df_algos, aes(x = reorder(algorithm, mean_runtime_sec), y = pmax(mean_runtime_sec, 1e-5), fill = dataset)) +
  geom_col(position = position_dodge(width = 0.78), width = 0.7) +
  scale_y_log10(labels = label_number(accuracy = 0.0001)) +
  coord_flip() +
  scale_fill_brewer(palette = "Set2") +
  labs(
    title = "Comparaison des temps moyens d'exécution",
    subtitle = "Échelle logarithmique (en secondes) pour comparer algorithmes très rapides et plus lents",
    x = "Algorithme",
    y = "Temps moyen d'exécution (s, échelle log)",
    fill = "Dataset"
  ) +
  theme_projet +
  theme(axis.text.x = element_text(angle = 0, hjust = 0.5))

ggsave(file.path(graphs_dir, "02_temps_execution.png"), p2, width = 10, height = 5.8, dpi = 150)

# ------------------------------------------------------------------------------
# 6. Graphique 3 : Qualité relative (%) par rapport à l'optimum sur les 3 datasets
# ------------------------------------------------------------------------------
p3 <- ggplot(df_algos, aes(x = dataset, y = qualite_pct, fill = algorithm)) +
  geom_col(position = position_dodge(width = 0.85), width = 0.78) +
  coord_cartesian(ylim = c(75, 101)) +
  scale_fill_brewer(palette = "Paired") +
  labs(
    title = "Qualité des solutions par rapport à l'optimum exact (%)",
    subtitle = "100% signifie que l'algorithme a atteint la valeur optimale de la Programmation Dynamique",
    x = "Taille du dataset",
    y = "Qualité relative (%)",
    fill = "Algorithme"
  ) +
  theme_projet +
  theme(axis.text.x = element_text(angle = 0, hjust = 0.5))

ggsave(file.path(graphs_dir, "03_comparaison_trois_datasets.png"), p3, width = 10.5, height = 5.8, dpi = 150)

# ------------------------------------------------------------------------------
# 7. Graphique 4 : Évolution du temps d'exécution selon la taille du dataset
# ------------------------------------------------------------------------------
p4 <- ggplot(df_algos, aes(x = n_objets, y = pmax(mean_runtime_sec, 1e-5), color = algorithm, group = algorithm)) +
  geom_line(linewidth = 1.0) +
  geom_point(size = 2.6) +
  scale_y_log10(labels = label_number(accuracy = 0.0001)) +
  scale_x_continuous(breaks = c(30, 100, 500)) +
  scale_color_brewer(palette = "Dark2") +
  labs(
    title = "Évolution du temps d'exécution selon la taille du dataset",
    subtitle = "Mesure de la scalabilité entre n=30, n=100 et n=500 objets (échelle verticale log)",
    x = "Nombre d'objets (n)",
    y = "Temps moyen (s, échelle log)",
    color = "Algorithme"
  ) +
  theme_projet +
  theme(axis.text.x = element_text(angle = 0, hjust = 0.5))

ggsave(file.path(graphs_dir, "04_evolution_temps_taille.png"), p4, width = 10, height = 5.5, dpi = 150)

# ------------------------------------------------------------------------------
# 8. Graphique 5 : Compromis Qualité vs Temps d'exécution (Grand dataset n=500)
# ------------------------------------------------------------------------------
df_grand <- df_algos %>% filter(n_objets == 500)

p5 <- ggplot(df_grand, aes(x = mean_runtime_sec, y = qualite_pct, color = type, label = algorithm)) +
  geom_point(size = 4.5, alpha = 0.9) +
  geom_text(vjust = -0.9, size = 3.3, check_overlap = TRUE, show.legend = FALSE) +
  scale_x_log10(labels = label_number(accuracy = 0.001)) +
  scale_color_manual(values = c("Heuristique" = "#2980B9", "Métaheuristique / Locale" = "#16A085")) +
  coord_cartesian(ylim = c(85, 102)) +
  labs(
    title = "Compromis Qualité vs Temps d'exécution (Dataset grand, n=500)",
    subtitle = "Les meilleurs algorithmes se situent en haut à gauche (qualité proche de 100%, temps faible)",
    x = "Temps moyen d'exécution (s, échelle log)",
    y = "Qualité relative par rapport à l'optimum (%)",
    color = "Famille"
  ) +
  theme_projet +
  theme(axis.text.x = element_text(angle = 0, hjust = 0.5))

ggsave(file.path(graphs_dir, "05_compromis_qualite_temps.png"), p5, width = 10, height = 5.8, dpi = 150)

cat("\n[OK] Tous les graphiques ggplot2 ont été enregistrés dans :", graphs_dir, "\n")
