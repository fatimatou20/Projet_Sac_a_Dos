# ==============================================================================
# app.R
# Interface graphique interactive Shiny connectée à Python via reticulate
# Pour lancer : ouvrir ce fichier dans RStudio et cliquer sur "Run App"
# ==============================================================================

library(shiny)
library(reticulate)
library(ggplot2)
library(dplyr)
library(DT)
library(scales)

# --- Chargement des modules Python et des métadonnées ---
projet_dir <- getwd()
py_algo_path <- file.path(projet_dir, "python", "algorithms.py")
info_csv <- file.path(projet_dir, "datasets", "datasets_info.csv")
results_csv <- file.path(projet_dir, "results", "resultats_comparatifs.csv")

# Décommentez si vous devez préciser manuellement l'exécutable Python :
# use_python("/chemin/vers/python3", required = TRUE)

source_python(py_algo_path)
datasets_info <- read.csv(info_csv, stringsAsFactors = FALSE, fileEncoding = "UTF-8")

liste_algos <- c(
  "Tous les algorithmes",
  "Glouton",
  "Plus Proche Voisin",
  "Recherche Locale",
  "Recuit Simulé",
  "Recherche Tabou",
  "Algorithme Génétique",
  "Colonies de Fourmis",
  "Essaim de Particules"
)

# --- Interface utilisateur (UI) ---
ui <- fluidPage(
  titlePanel("Étude comparative des algorithmes — Problème du Sac à Dos 0/1"),

  p(
    "Cette application interactive permet d'exécuter en temps réel les 8 algorithmes ",
    "heuristiques et métaheuristiques implémentés en Python (via ", strong("reticulate"), "), ",
    "de comparer leurs performances à la solution exacte (Programmation Dynamique) ",
    "et de visualiser l'influence de la taille du dataset."
  ),

  sidebarLayout(
    sidebarPanel(
      width = 3,
      h4("Paramètres de l'expérience"),
      selectInput(
        "dataset",
        "Choisir le dataset :",
        choices = setNames(datasets_info$dataset, paste0(datasets_info$dataset, " (n=", datasets_info$n_objets, ", C=", datasets_info$capacite, ")")),
        selected = "dataset_petit"
      ),
      selectInput(
        "algorithme",
        "Choisir un algorithme :",
        choices = liste_algos,
        selected = "Tous les algorithmes"
      ),
      numericInput(
        "seed",
        "Graine aléatoire (reproductibilité) :",
        value = 42, min = 1, max = 99999, step = 1
      ),
      checkboxInput(
        "inclure_ref",
        "Inclure la référence exacte (Programmation Dynamique)",
        value = TRUE
      ),
      actionButton(
        "lancer",
        "Lancer l'expérience",
        class = "btn-primary",
        style = "width: 100%; font-weight: bold;"
      ),
      hr(),
      h5("Résumé du dataset sélectionné"),
      uiOutput("info_dataset_ui")
    ),

    mainPanel(
      width = 9,
      tabsetPanel(
        tabPanel(
          "Résultats & Tableau",
          br(),
          h4("Résultats de l'expérience exécutée"),
          DTOutput("table_live"),
          br(),
          uiOutput("interpretation_live")
        ),
        tabPanel(
          "Graphiques (Exécution)",
          br(),
          plotOutput("plot_valeurs", height = "380px"),
          br(),
          plotOutput("plot_temps", height = "350px")
        ),
        tabPanel(
          "Comparaison globale (CSV)",
          br(),
          p("Résultats pré-calculés sur les 3 datasets (24 combinaisons principales + référence exacte)."),
          plotOutput("plot_global_qualite", height = "380px"),
          br(),
          plotOutput("plot_global_scalabilite", height = "360px"),
          br(),
          DTOutput("table_globale")
        ),
        tabPanel(
          "À propos & Interprétation",
          br(),
          h4("Rappel mathématique"),
          p("Maximiser Z = Σ (vi × xi) sous la contrainte Σ (wi × xi) ≤ C, avec xi ∈ {0, 1}."),
          h4("Note pédagogique : Plus Proche Voisin"),
          p(
            "L'algorithme du Plus Proche Voisin est classiquement utilisé pour les problèmes de tournées (TSP). ",
            "Dans ce projet, il s'agit d'une adaptation pédagogique : chaque objet est placé dans le plan ",
            "normalisé (poids, valeur), et l'algorithme ajoute à chaque étape l'objet réalisable le plus proche ",
            "du dernier objet sélectionné."
          ),
          h4("Points clés à retenir"),
          tags$ul(
            tags$li(strong("Compromis qualité / temps :"), " l'algorithme Glouton est quasi instantané et très performant sur des instances faiblement corrélées, tandis que les métaheuristiques (Colonies de Fourmis, Algorithme Génétique) offrent une exploration plus riche mais coûtent plus cher en temps."),
            tags$li(strong("Scalabilité :"), " lorsque n passe de 30 à 500, le temps d'exécution des approches populationnelles ou constructives probabilistes (ACO) augmente fortement."),
            tags$li(strong("Sensibilité aux paramètres :"), " avec un nombre fixe d'itérations, le Recuit Simulé, la Recherche Tabou et PSO voient leur écart à l'optimum grandir sur le dataset n=500.")
          )
        )
      )
    )
  )
)

# --- Logique serveur ---
server <- function(input, output, session) {

  # Infos sur le dataset choisi
  output$info_dataset_ui <- renderUI({
    row <- datasets_info[datasets_info$dataset == input$dataset, ]
    tags$ul(
      tags$li(strong("Objets : "), row$n_objets),
      tags$li(strong("Capacité C : "), row$capacite),
      tags$li(strong("Poids total : "), row$poids_total),
      tags$li(strong("Valeur totale : "), row$valeur_totale),
      tags$li(strong("Type : "), row$type_donnees)
    )
  })

  # Exécution à la demande via reticulate
  resultats_live <- eventReactive(input$lancer, {
    req(input$dataset, input$algorithme)
    row <- datasets_info[datasets_info$dataset == input$dataset, ]
    csv_path <- file.path(projet_dir, "datasets", row$filename)
    cap <- as.integer(row$capacite)

    algos_a_lancer <- if (input$algorithme == "Tous les algorithmes") {
      liste_algos[-1]
    } else {
      input$algorithme
    }

    if (input$inclure_ref) {
      algos_a_lancer <- c("Programmation Dynamique (Ref)", algos_a_lancer)
    }

    withProgress(message = "Exécution des algorithmes Python...", value = 0, {
      lignes <- lapply(seq_along(algos_a_lancer), function(i) {
        nom <- algos_a_lancer[i]
        incProgress(1 / length(algos_a_lancer), detail = nom)
        res <- executer_depuis_csv(nom, csv_path, cap, as.integer(input$seed))
        data.frame(
          Algorithme = res$algorithm,
          Valeur = res$value,
          Poids = ifelse(res$weight < 0, NA, res$weight),
          Capacite = res$capacity,
          Utilisation_pct = ifelse(is.null(res$utilization_pct), NA, res$utilization_pct),
          Objets_selectionnes = ifelse(res$n_selected < 0, NA, res$n_selected),
          Valide = ifelse(res$valid, "Oui", "Non"),
          Temps_sec = round(res$runtime_sec, 6),
          stringsAsFactors = FALSE
        )
      })
      do.call(rbind, lignes)
    })
  })

  # Tableau interactif en direct
  output$table_live <- renderDT({
    df <- resultats_live()
    datatable(df, options = list(pageLength = 10, dom = "t"), rownames = FALSE)
  })

  # Interprétation rapide
  output$interpretation_live <- renderUI({
    df <- resultats_live()
    df_sans_ref <- df %>% filter(Algorithme != "Programmation Dynamique (Ref)")
    if (nrow(df_sans_ref) == 0) return(NULL)
    meilleur <- df_sans_ref[which.max(df_sans_ref$Valeur), ]
    rapide <- df_sans_ref[which.min(df_sans_ref$Temps_sec), ]
    wellPanel(
      h5("Synthèse automatique de l'exécution"),
      p(
        strong("Meilleure valeur : "), meilleur$Algorithme,
        " (", meilleur$Valeur, ", poids ", meilleur$Poids, "/", meilleur$Capacite, ")."
      ),
      p(
        strong("Plus rapide : "), rapide$Algorithme,
        " (", format(rapide$Temps_sec, scientific = FALSE), " s)."
      )
    )
  })

  # Graphique en direct : Valeurs
  output$plot_valeurs <- renderPlot({
    df <- resultats_live()
    ggplot(df, aes(x = reorder(Algorithme, Valeur), y = Valeur, fill = Algorithme == "Programmation Dynamique (Ref)")) +
      geom_col(width = 0.7) +
      coord_flip() +
      scale_fill_manual(values = c("FALSE" = "#2980B9", "TRUE" = "#C0392B"),
                        labels = c("Algorithme étudié", "Référence exacte (DP)")) +
      labs(
        title = paste("Valeur totale obtenue —", input$dataset),
        x = "Algorithme",
        y = "Valeur totale (Z)",
        fill = ""
      ) +
      theme_minimal(base_size = 12) +
      theme(legend.position = "bottom")
  })

  # Graphique en direct : Temps
  output$plot_temps <- renderPlot({
    df <- resultats_live()
    ggplot(df, aes(x = reorder(Algorithme, Temps_sec), y = pmax(Temps_sec, 1e-5))) +
      geom_col(fill = "#16A085", width = 0.7) +
      scale_y_log10(labels = label_number(accuracy = 0.0001)) +
      coord_flip() +
      labs(
        title = paste("Temps d'exécution (échelle log) —", input$dataset),
        x = "Algorithme",
        y = "Temps (secondes, log)"
      ) +
      theme_minimal(base_size = 12)
  })

  # --- Onglet comparaison globale (fichier CSV pré-calculé) ---
  donnees_globales <- reactive({
    req(file.exists(results_csv))
    df <- read.csv(results_csv, stringsAsFactors = FALSE, fileEncoding = "UTF-8")
    df$dataset <- factor(
      df$dataset,
      levels = c("dataset_petit", "dataset_moyen", "dataset_grand"),
      labels = c("Petit (n=30)", "Moyen (n=100)", "Grand (n=500)")
    )
    df
  })

  output$plot_global_qualite <- renderPlot({
    df <- donnees_globales() %>%
      filter(type != "Exacte (Référence)") %>%
      mutate(qualite_pct = 100 - gap_pct)
    ggplot(df, aes(x = dataset, y = qualite_pct, fill = algorithm)) +
      geom_col(position = position_dodge(width = 0.85), width = 0.78) +
      coord_cartesian(ylim = c(75, 101)) +
      scale_fill_brewer(palette = "Paired") +
      labs(
        title = "Qualité relative (%) sur les 3 datasets",
        x = "Dataset",
        y = "Qualité relative vs Optimum DP (%)",
        fill = "Algorithme"
      ) +
      theme_minimal(base_size = 12) +
      theme(legend.position = "bottom")
  })

  output$plot_global_scalabilite <- renderPlot({
    df <- donnees_globales() %>% filter(type != "Exacte (Référence)")
    ggplot(df, aes(x = n_objets, y = pmax(mean_runtime_sec, 1e-5), color = algorithm, group = algorithm)) +
      geom_line(linewidth = 1) +
      geom_point(size = 2.6) +
      scale_y_log10(labels = label_number(accuracy = 0.0001)) +
      scale_x_continuous(breaks = c(30, 100, 500)) +
      scale_color_brewer(palette = "Dark2") +
      labs(
        title = "Évolution du temps d'exécution selon la taille (n)",
        x = "Nombre d'objets (n)",
        y = "Temps moyen (s, échelle log)",
        color = "Algorithme"
      ) +
      theme_minimal(base_size = 12) +
      theme(legend.position = "bottom")
  })

  output$table_globale <- renderDT({
    datatable(donnees_globales(), options = list(pageLength = 15, scrollX = TRUE), rownames = FALSE)
  })
}

# --- Lancement de l'application Shiny ---
shinyApp(ui = ui, server = server)
