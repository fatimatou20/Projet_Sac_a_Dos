# ==============================================================================
# installation_packages.R
# Installation automatique des packages R nécessaires au projet Sac à Dos 0/1
# ==============================================================================

packages <- c(
  "reticulate",  # Connexion entre R et Python
  "ggplot2",     # Visualisations graphiques professionnelles
  "dplyr",       # Manipulation et résumé des données
  "tidyr",       # Mise en forme des tableaux
  "scales",      # Formatage des axes et pourcentages
  "shiny",       # Interface graphique interactive
  "DT"           # Tableaux interactifs dans Shiny
)

a_installer <- packages[!(packages %in% installed.packages()[, "Package"])]

if (length(a_installer) > 0) {
  message("Installation des packages manquants : ", paste(a_installer, collapse = ", "))
  install.packages(a_installer, dependencies = TRUE)
} else {
  message("Tous les packages nécessaires sont déjà installés.")
}

# Vérification rapide du chargement
invisible(lapply(packages, require, character.only = TRUE))
message("[OK] Environnement R prêt pour le projet Sac à Dos 0/1.")
