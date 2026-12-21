================================================================================
PROJET UNIVERSITAIRE : PROBLÈME DU SAC À DOS 0/1 (0/1 KNAPSACK PROBLEM)
Étude comparative des algorithmes heuristiques et métaheuristiques
================================================================================

1. STRUCTURE DU PROJET
----------------------
Projet_Sac_a_Dos/
├── datasets/
│   ├── dataset_petit.csv        (n = 30 objets, C = 262)
│   ├── dataset_moyen.csv        (n = 100 objets, C = 1353)
│   ├── dataset_grand.csv        (n = 500 objets, C = 6956)
│   └── datasets_info.csv        (métadonnées des datasets)
├── python/
│   ├── generate_datasets.py     (génération reproductible des 3 datasets)
│   ├── algorithms.py            (8 algorithmes + Programmation Dynamique)
│   ├── run_experiments.py       (24 combinaisons principales + référence exacte)
│   └── tests_validation.py      (tests de validité et reproductibilité)
├── R/
│   ├── installation_packages.R  (installation de reticulate, ggplot2, shiny...)
│   └── analyse.R                (analyse statistique + 5 graphiques ggplot2)
├── results/
│   ├── resultats_comparatifs.csv
│   └── details_executions.csv
├── app.R                        (interface graphique interactive Shiny)
└── README.txt                   (ce fichier)

2. PRÉREQUIS
------------
- Python 3.8 ou plus récent (aucune bibliothèque externe obligatoire : uniquement
  la bibliothèque standard Python : csv, math, random, time, statistics).
- R (version 4.x recommandée) et RStudio.

3. EXÉCUTION DE LA PARTIE PYTHON
--------------------------------
Ouvrir un terminal dans le dossier Projet_Sac_a_Dos/ :

  # Optionnel : regénérer les datasets
  python3 python/generate_datasets.py

  # Vérifier que tout fonctionne correctement (tests unitaires)
  python3 python/tests_validation.py

  # Lancer les expériences comparatives (génère results/*.csv)
  python3 python/run_experiments.py

4. INSTALLATION ET CONFIGURATION DE R / RSTUDIO
-----------------------------------------------
1) Ouvrir RStudio et définir le répertoire de travail sur Projet_Sac_a_Dos/ :
   Menu Session > Set Working Directory > Choose Directory...

2) Installer les packages R :
   source("R/installation_packages.R")

3) Vérifier la connexion Python via reticulate :
   library(reticulate)
   py_config()
   (Si besoin, décommenter use_python("...") dans R/analyse.R et app.R.)

4) Générer les graphiques ggplot2 et le tableau récapitulatif :
   source("R/analyse.R")
   Les graphiques sont sauvegardés dans results/graphiques_R/.

5. LANCEMENT DE L'INTERFACE GRAPHIQUE SHINY
-------------------------------------------
Dans RStudio :
- Ouvrir le fichier app.R
- Cliquer sur le bouton "Run App" en haut à droite de l'éditeur.
  OU exécuter dans la console R :
  shiny::runApp("app.R")

6. NOTE SUR LES DONNÉES
-----------------------
Les trois datasets sont des données SYNTHÉTIQUES faiblement corrélées,
générées de manière reproductible avec les graines 42, 123 et 456.
Capacité du sac : C = round(0.50 * somme des poids).
