"""
Implémentation des 8 algorithmes heuristiques et métaheuristiques
pour le problème du sac à dos 0/1 (0/1 Knapsack Problem),
plus la programmation dynamique utilisée uniquement comme référence exacte.

Chaque fonction retourne un dictionnaire standardisé :
{
    "algorithm": nom de l'algorithme,
    "selection": liste binaire [0/1] de longueur n,
    "value": valeur totale obtenue,
    "weight": poids total de la solution,
    "n_selected": nombre d'objets sélectionnés,
    "valid": booléen (True si weight <= capacity),
    "runtime_sec": temps d'exécution en secondes
}
"""

import csv
import math
import random
import time


# ==============================================================================
# 0. Fonctions utilitaires communes
# ==============================================================================

def charger_dataset(chemin_csv):
    """Charge un fichier CSV contenant les colonnes id, weight, value."""
    ids, weights, values = [], [], []
    with open(chemin_csv, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            ids.append(int(row["id"]))
            weights.append(int(row["weight"]))
            values.append(int(row["value"]))
    return ids, weights, values


def evaluer_solution(selection, weights, values):
    """Calcule le poids total et la valeur totale d'une sélection binaire."""
    total_w = 0
    total_v = 0
    for x, w, v in zip(selection, weights, values):
        if x == 1:
            total_w += w
            total_v += v
    return total_w, total_v


def reparer_solution(selection, weights, values, capacity, ratios=None):
    """
    Répare une solution invalide (poids > capacité) en retirant d'abord
    les objets sélectionnés ayant le plus faible ratio valeur/poids.
    """
    sol = list(selection)
    if ratios is None:
        ratios = [v / w for v, w in zip(values, weights)]

    total_w = sum(w for x, w in zip(sol, weights) if x == 1)
    if total_w > capacity:
        # Indices des objets sélectionnés triés du pire ratio au meilleur
        selected_idx = [i for i, x in enumerate(sol) if x == 1]
        selected_idx.sort(key=lambda i: ratios[i])
        for i in selected_idx:
            if total_w <= capacity:
                break
            sol[i] = 0
            total_w -= weights[i]
    return sol


def completer_glouton(selection, weights, values, capacity, ratios=None):
    """
    Tente d'ajouter des objets non sélectionnés (par meilleur ratio décroissant)
    tant que la capacité restante le permet.
    """
    sol = list(selection)
    if ratios is None:
        ratios = [v / w for v, w in zip(values, weights)]

    total_w = sum(w for x, w in zip(sol, weights) if x == 1)
    restants = [i for i, x in enumerate(sol) if x == 0]
    restants.sort(key=lambda i: ratios[i], reverse=True)
    for i in restants:
        if total_w + weights[i] <= capacity:
            sol[i] = 1
            total_w += weights[i]
    return sol


def construire_resultat(nom, selection, weights, values, capacity, t0):
    """Vérifie la contrainte de capacité et formate le résultat."""
    total_w, total_v = evaluer_solution(selection, weights, values)
    return {
        "algorithm": nom,
        "selection": selection,
        "value": total_v,
        "weight": total_w,
        "n_selected": sum(selection),
        "valid": total_w <= capacity,
        "runtime_sec": time.perf_counter() - t0,
    }


def solution_aleatoire_valide(n, weights, capacity, rng):
    """Construit une solution initiale aléatoire respectant toujours la capacité."""
    ordre = list(range(n))
    rng.shuffle(ordre)
    sol = [0] * n
    total_w = 0
    for i in ordre:
        if total_w + weights[i] <= capacity:
            sol[i] = 1
            total_w += weights[i]
    return sol


# ==============================================================================
# Référence exacte (hors classement des 8 algorithmes) : Programmation Dynamique
# ==============================================================================

def programmation_dynamique(weights, values, capacity, **kwargs):
    """
    Méthode exacte par programmation dynamique (0/1 Knapsack).
    Complexité : O(n * C). Utilisée uniquement pour obtenir l'optimum de référence Z*.
    Note : sur les grands datasets, on utilise un tableau 1D pour la valeur optimale
    et la reconstruction classique sur petit/moyen.
    """
    t0 = time.perf_counter()
    n = len(weights)

    if n * capacity <= 250_000:
        # Tableau 2D complet pour reconstruire facilement la sélection exacte
        dp = [[0] * (capacity + 1) for _ in range(n + 1)]
        for i in range(1, n + 1):
            wi = weights[i - 1]
            vi = values[i - 1]
            prev = dp[i - 1]
            curr = dp[i]
            for c in range(capacity + 1):
                if wi <= c:
                    cand = prev[c - wi] + vi
                    curr[c] = cand if cand > prev[c] else prev[c]
                else:
                    curr[c] = prev[c]

        # Reconstruction de la solution
        sol = [0] * n
        c = capacity
        for i in range(n, 0, -1):
            if dp[i][c] != dp[i - 1][c]:
                sol[i - 1] = 1
                c -= weights[i - 1]
        return construire_resultat("Programmation Dynamique (Ref)", sol, weights, values, capacity, t0)
    else:
        # Version 1D optimisée mémoire pour les grandes instances (retourne la valeur exacte)
        dp = [0] * (capacity + 1)
        for i in range(n):
            wi = weights[i]
            vi = values[i]
            for c in range(capacity, wi - 1, -1):
                cand = dp[c - wi] + vi
                if cand > dp[c]:
                    dp[c] = cand
        return {
            "algorithm": "Programmation Dynamique (Ref)",
            "selection": [],
            "value": dp[capacity],
            "weight": -1,  # Non reconstruit en 1D pour préserver la mémoire
            "n_selected": -1,
            "valid": True,
            "runtime_sec": time.perf_counter() - t0,
        }


# ==============================================================================
# 1. Algorithme Glouton (Greedy Algorithm)
# ==============================================================================

def glouton(weights, values, capacity, **kwargs):
    """
    Trie les objets par ratio valeur/poids décroissant et ajoute
    chaque objet tant qu'il ne dépasse pas la capacité du sac.
    Déterministe. Complexité : O(n log n).
    """
    t0 = time.perf_counter()
    n = len(weights)
    indices = sorted(range(n), key=lambda i: values[i] / weights[i], reverse=True)

    sol = [0] * n
    total_w = 0
    for i in indices:
        if total_w + weights[i] <= capacity:
            sol[i] = 1
            total_w += weights[i]

    return construire_resultat("Glouton", sol, weights, values, capacity, t0)


# ==============================================================================
# 2. Algorithme du Plus Proche Voisin (Nearest Neighbor) — Adaptation pédagogique
# ==============================================================================

def plus_proche_voisin(weights, values, capacity, **kwargs):
    """
    ADAPTATION PÉDAGOGIQUE au problème du sac à dos 0/1.
    Le plus proche voisin est à l'origine conçu pour les problèmes de tournées (TSP).
    Ici, chaque objet est représenté dans l'espace normalisé (poids_norm, valeur_norm).

    Règle de sélection :
    1. On choisit d'abord l'objet réalisable ayant le meilleur ratio valeur/poids.
    2. À chaque étape, parmi les objets restants qui tiennent dans la capacité restante,
       on sélectionne celui qui est le plus proche (distance euclidienne minimale)
       du dernier objet sélectionné (en favorisant le meilleur ratio en cas d'égalité).
    3. On s'arrête lorsqu'aucun autre objet ne peut entrer dans le sac.
    """
    t0 = time.perf_counter()
    n = len(weights)

    max_w = max(weights) if weights else 1
    max_v = max(values) if values else 1
    coords = [(w / max_w, v / max_v) for w, v in zip(weights, values)]
    ratios = [v / w for v, w in zip(values, weights)]

    # Étape 1 : point de départ = objet réalisable au meilleur ratio valeur/poids
    faisables = [i for i in range(n) if weights[i] <= capacity]
    sol = [0] * n
    if not faisables:
        return construire_resultat("Plus Proche Voisin", sol, weights, values, capacity, t0)

    courant = max(faisables, key=lambda i: ratios[i])
    sol[courant] = 1
    total_w = weights[courant]
    non_visites = set(range(n)) - {courant}

    # Étape 2 : ajout itératif du voisin réalisable le plus proche
    while non_visites:
        cx, cy = coords[courant]
        candidats = [i for i in non_visites if total_w + weights[i] <= capacity]
        if not candidats:
            break
        prochain = min(
            candidats,
            key=lambda i: (
                math.hypot(coords[i][0] - cx, coords[i][1] - cy),
                -ratios[i],
            ),
        )
        sol[prochain] = 1
        total_w += weights[prochain]
        non_visites.remove(prochain)
        courant = prochain

    return construire_resultat("Plus Proche Voisin", sol, weights, values, capacity, t0)


# ==============================================================================
# 3. Recherche Locale (Local Search — Hill Climbing 1-flip + échange)
# ==============================================================================

def recherche_locale(weights, values, capacity, seed=42, max_iterations=1000, **kwargs):
    """
    Part d'une solution initiale aléatoire réalisable, puis explore le voisinage :
    - Inversion d'un seul bit (ajout ou retrait d'un objet).
    Conserve toute amélioration stricte jusqu'à atteindre un optimum local.
    """
    t0 = time.perf_counter()
    rng = random.Random(seed)
    n = len(weights)

    sol = solution_aleatoire_valide(n, weights, capacity, rng)
    curr_w, curr_v = evaluer_solution(sol, weights, values)

    for _ in range(max_iterations):
        meilleur_gain = 0
        meilleur_idx = -1
        # Exploration du voisinage 1-flip (ajout si faisable)
        for i in range(n):
            if sol[i] == 0 and curr_w + weights[i] <= capacity:
                if values[i] > meilleur_gain:
                    meilleur_gain = values[i]
                    meilleur_idx = i

        if meilleur_idx != -1:
            sol[meilleur_idx] = 1
            curr_w += weights[meilleur_idx]
            curr_v += values[meilleur_idx]
            continue

        # Exploration d'échanges 1-contre-1 (retirer un objet pris, ajouter un autre)
        pris = [i for i in range(n) if sol[i] == 1]
        non_pris = [j for j in range(n) if sol[j] == 0]
        meilleure_paire = None
        for i in pris:
            w_sans_i = curr_w - weights[i]
            for j in non_pris:
                if w_sans_i + weights[j] <= capacity:
                    gain = values[j] - values[i]
                    if gain > meilleur_gain:
                        meilleur_gain = gain
                        meilleure_paire = (i, j)

        if meilleure_paire is not None:
            i, j = meilleure_paire
            sol[i] = 0
            sol[j] = 1
            curr_w = curr_w - weights[i] + weights[j]
            curr_v = curr_v - values[i] + values[j]
        else:
            # Optimum local atteint
            break

    return construire_resultat("Recherche Locale", sol, weights, values, capacity, t0)


# ==============================================================================
# 4. Recuit Simulé (Simulated Annealing)
# ==============================================================================

def recuit_simule(
    weights,
    values,
    capacity,
    seed=42,
    t_initiale=100.0,
    t_finale=0.5,
    alpha=0.98,
    iterations_par_palier=50,
    **kwargs,
):
    """
    Métaheuristique inspirée de la métallurgie.
    Accepte toujours une solution meilleure, et accepte parfois une solution
    moins bonne avec une probabilité exp(delta / T) pour sortir des optima locaux.
    """
    t0 = time.perf_counter()
    rng = random.Random(seed)
    n = len(weights)

    sol = solution_aleatoire_valide(n, weights, capacity, rng)
    curr_w, curr_v = evaluer_solution(sol, weights, values)

    best_sol = list(sol)
    best_v = curr_v

    T = t_initiale
    while T > t_finale:
        for _ in range(iterations_par_palier):
            # Générer un voisin par inversion d'un bit (ou échange si surcharge)
            idx = rng.randrange(n)
            if sol[idx] == 1:
                new_w = curr_w - weights[idx]
                new_v = curr_v - values[idx]
                delta = new_v - curr_v
                if delta >= 0 or rng.random() < math.exp(delta / T):
                    sol[idx] = 0
                    curr_w, curr_v = new_w, new_v
            else:
                if curr_w + weights[idx] <= capacity:
                    sol[idx] = 1
                    curr_w += weights[idx]
                    curr_v += values[idx]
                else:
                    # Tentative d'échange avec un objet sélectionné au hasard
                    pris = [i for i, x in enumerate(sol) if x == 1]
                    if pris:
                        out_idx = rng.choice(pris)
                        new_w = curr_w - weights[out_idx] + weights[idx]
                        if new_w <= capacity:
                            new_v = curr_v - values[out_idx] + values[idx]
                            delta = new_v - curr_v
                            if delta >= 0 or rng.random() < math.exp(delta / T):
                                sol[out_idx] = 0
                                sol[idx] = 1
                                curr_w, curr_v = new_w, new_v

            if curr_v > best_v:
                best_v = curr_v
                best_sol = list(sol)

        T *= alpha

    return construire_resultat("Recuit Simulé", best_sol, weights, values, capacity, t0)


# ==============================================================================
# 5. Recherche Tabou (Tabu Search)
# ==============================================================================

def recherche_tabou(
    weights,
    values,
    capacity,
    seed=42,
    max_iterations=300,
    taille_tabou=12,
    taille_echantillon_voisins=40,
    **kwargs,
):
    """
    Métaheuristique utilisant une mémoire (liste tabou) interdisant temporairement
    d'inverser les objets récemment modifiés afin d'éviter les cycles.
    Critère d'aspiration : un mouvement tabou est accepté s'il améliore le meilleur global.
    """
    t0 = time.perf_counter()
    rng = random.Random(seed)
    n = len(weights)

    sol = solution_aleatoire_valide(n, weights, capacity, rng)
    curr_w, curr_v = evaluer_solution(sol, weights, values)

    best_sol = list(sol)
    best_v = curr_v

    # Dictionnaire : indice_objet -> itération jusqu'à laquelle il est tabou
    tabou_jusqua = {}

    for it in range(1, max_iterations + 1):
        indices_candidats = (
            range(n)
            if n <= taille_echantillon_voisins
            else rng.sample(range(n), taille_echantillon_voisins)
        )

        meilleur_voisin_idx = -1
        meilleur_voisin_v = -1
        meilleur_voisin_w = 0

        for idx in indices_candidats:
            if sol[idx] == 0:
                new_w = curr_w + weights[idx]
                if new_w > capacity:
                    continue
                new_v = curr_v + values[idx]
            else:
                new_w = curr_w - weights[idx]
                new_v = curr_v - values[idx]

            est_tabou = tabou_jusqua.get(idx, 0) > it
            # Critère d'aspiration : accepter même si tabou si record global battu
            if est_tabou and new_v <= best_v:
                continue

            if new_v > meilleur_voisin_v:
                meilleur_voisin_v = new_v
                meilleur_voisin_w = new_w
                meilleur_voisin_idx = idx

        if meilleur_voisin_idx == -1:
            continue

        # Appliquer le meilleur mouvement autorisé
        sol[meilleur_voisin_idx] = 1 - sol[meilleur_voisin_idx]
        curr_w = meilleur_voisin_w
        curr_v = meilleur_voisin_v
        tabou_jusqua[meilleur_voisin_idx] = it + taille_tabou

        if curr_v > best_v:
            best_v = curr_v
            best_sol = list(sol)

    return construire_resultat("Recherche Tabou", best_sol, weights, values, capacity, t0)


# ==============================================================================
# 6. Algorithme Génétique (Genetic Algorithm)
# ==============================================================================

def algorithme_genetique(
    weights,
    values,
    capacity,
    seed=42,
    taille_pop=50,
    generations=80,
    taux_croisement=0.8,
    taux_mutation=0.03,
    taille_tournoi=3,
    **kwargs,
):
    """
    Métaheuristique évolutionnaire basée sur une population de solutions binaires :
    - Sélection par tournoi
    - Croisement à un point
    - Mutation par inversion de bit
    - Réparation gloutonne si un individu dépasse la capacité
    - Élitisme (conservation du meilleur individu à chaque génération)
    """
    t0 = time.perf_counter()
    rng = random.Random(seed)
    n = len(weights)
    ratios = [v / w for v, w in zip(values, weights)]

    def fitness(ind):
        _, v = evaluer_solution(ind, weights, values)
        return v

    # Population initiale réalisable
    population = [solution_aleatoire_valide(n, weights, capacity, rng) for _ in range(taille_pop)]
    scores = [fitness(ind) for ind in population]

    best_idx = max(range(taille_pop), key=lambda i: scores[i])
    best_sol = list(population[best_idx])
    best_score = scores[best_idx]

    for _ in range(generations):
        nouvelle_pop = [list(best_sol)]  # Élitisme : garder le meilleur

        while len(nouvelle_pop) < taille_pop:
            # Sélection par tournoi pour les deux parents
            p1_idx = max(rng.sample(range(taille_pop), taille_tournoi), key=lambda i: scores[i])
            p2_idx = max(rng.sample(range(taille_pop), taille_tournoi), key=lambda i: scores[i])
            p1, p2 = population[p1_idx], population[p2_idx]

            # Croisement à un point
            if rng.random() < taux_croisement and n > 1:
                point = rng.randint(1, n - 1)
                enfant = p1[:point] + p2[point:]
            else:
                enfant = list(p1)

            # Mutation
            for i in range(n):
                if rng.random() < taux_mutation:
                    enfant[i] = 1 - enfant[i]

            # Réparation de la contrainte de capacité
            enfant = reparer_solution(enfant, weights, values, capacity, ratios)
            nouvelle_pop.append(enfant)

        population = nouvelle_pop
        scores = [fitness(ind) for ind in population]

        gen_best_idx = max(range(taille_pop), key=lambda i: scores[i])
        if scores[gen_best_idx] > best_score:
            best_score = scores[gen_best_idx]
            best_sol = list(population[gen_best_idx])

    return construire_resultat("Algorithme Génétique", best_sol, weights, values, capacity, t0)


# ==============================================================================
# 7. Optimisation par Colonies de Fourmis (Ant Colony Optimization - ACO)
# ==============================================================================

def colonies_de_fourmis(
    weights,
    values,
    capacity,
    seed=42,
    n_fourmis=20,
    n_iterations=40,
    alpha=1.0,
    beta=2.0,
    evaporation=0.15,
    **kwargs,
):
    """
    Métaheuristique inspirée du comportement collectif des fourmis.
    Chaque fourmi construit une solution valide en choisissant les objets
    selon une probabilité proportionnelle à (phéromone^alpha) * (ratio^beta).
    """
    t0 = time.perf_counter()
    rng = random.Random(seed)
    n = len(weights)

    ratios = [v / w for v, w in zip(values, weights)]
    pheromones = [1.0] * n
    heuristiques = [r ** beta for r in ratios]

    best_sol = [0] * n
    best_v = 0

    for _ in range(n_iterations):
        solutions_iter = []
        scores_iter = []

        # Précalcul des attractivités tau^alpha * eta^beta
        attractivites = [(pheromones[i] ** alpha) * heuristiques[i] for i in range(n)]

        for _ in range(n_fourmis):
            sol = [0] * n
            total_w = 0
            # Échantillonnage séquentiel pondéré sur les objets disponibles
            disponibles = list(range(n))
            while disponibles:
                faisables = [i for i in disponibles if total_w + weights[i] <= capacity]
                if not faisables:
                    break
                poids_proba = [attractivites[i] for i in faisables]
                somme = sum(poids_proba)
                if somme <= 0:
                    choisi = rng.choice(faisables)
                else:
                    r = rng.random() * somme
                    cumul = 0.0
                    choisi = faisables[-1]
                    for i, p in zip(faisables, poids_proba):
                        cumul += p
                        if cumul >= r:
                            choisi = i
                            break
                sol[choisi] = 1
                total_w += weights[choisi]
                disponibles.remove(choisi)

            _, val = evaluer_solution(sol, weights, values)
            solutions_iter.append(sol)
            scores_iter.append(val)

            if val > best_v:
                best_v = val
                best_sol = list(sol)

        # Évaporation des phéromones
        for i in range(n):
            pheromones[i] = max(0.01, pheromones[i] * (1.0 - evaporation))

        # Dépôt de phéromones par la meilleure fourmi de l'itération
        iter_best_idx = max(range(n_fourmis), key=lambda k: scores_iter[k])
        depot = (scores_iter[iter_best_idx] / best_v) if best_v > 0 else 0.0
        for i, x in enumerate(solutions_iter[iter_best_idx]):
            if x == 1:
                pheromones[i] += depot

    return construire_resultat("Colonies de Fourmis", best_sol, weights, values, capacity, t0)


# ==============================================================================
# 8. Optimisation par Essaim de Particules Binaire (Particle Swarm Optimization)
# ==============================================================================

def _sigmoid(x):
    """Fonction sigmoïde bornée pour éviter les débordements numériques."""
    if x > 20:
        return 1.0
    if x < -20:
        return 0.0
    return 1.0 / (1.0 + math.exp(-x))


def essaim_de_particules(
    weights,
    values,
    capacity,
    seed=42,
    n_particules=30,
    n_iterations=60,
    w_inertie=0.7,
    c1=1.5,
    c2=1.5,
    v_max=4.0,
    **kwargs,
):
    """
    Adaptation binaire (BPSO) de l'optimisation par essaim de particules.
    Chaque particule possède une vélocité continue transformée en probabilité
    d'inclusion [0, 1] via une fonction sigmoïde, suivie d'une réparation gloutonne.
    """
    t0 = time.perf_counter()
    rng = random.Random(seed)
    n = len(weights)
    ratios = [v / w for v, w in zip(values, weights)]

    positions = [solution_aleatoire_valide(n, weights, capacity, rng) for _ in range(n_particules)]
    velocites = [[rng.uniform(-1.0, 1.0) for _ in range(n)] for _ in range(n_particules)]

    pbest_pos = [list(p) for p in positions]
    pbest_val = [evaluer_solution(p, weights, values)[1] for p in positions]

    g_idx = max(range(n_particules), key=lambda k: pbest_val[k])
    gbest_pos = list(pbest_pos[g_idx])
    gbest_val = pbest_val[g_idx]

    for _ in range(n_iterations):
        for p in range(n_particules):
            pos = positions[p]
            vel = velocites[p]
            pb = pbest_pos[p]

            for i in range(n):
                r1 = rng.random()
                r2 = rng.random()
                vel[i] = (
                    w_inertie * vel[i]
                    + c1 * r1 * (pb[i] - pos[i])
                    + c2 * r2 * (gbest_pos[i] - pos[i])
                )
                # Bornage de la vélocité
                if vel[i] > v_max:
                    vel[i] = v_max
                elif vel[i] < -v_max:
                    vel[i] = -v_max

                prob = _sigmoid(vel[i])
                pos[i] = 1 if rng.random() < prob else 0

            # Réparation pour garantir le respect de la capacité
            pos = reparer_solution(pos, weights, values, capacity, ratios)
            positions[p] = pos

            _, val = evaluer_solution(pos, weights, values)
            if val > pbest_val[p]:
                pbest_val[p] = val
                pbest_pos[p] = list(pos)
                if val > gbest_val:
                    gbest_val = val
                    gbest_pos = list(pos)

    return construire_resultat("Essaim de Particules", gbest_pos, weights, values, capacity, t0)


# ==============================================================================
# Dictionnaire de registre et interface unique pour run_experiments.py et R/Shiny
# ==============================================================================

ALGORITHMES = {
    "Glouton": {"fn": glouton, "stochastique": False},
    "Plus Proche Voisin": {"fn": plus_proche_voisin, "stochastique": False},
    "Recherche Locale": {"fn": recherche_locale, "stochastique": True},
    "Recuit Simulé": {"fn": recuit_simule, "stochastique": True},
    "Recherche Tabou": {"fn": recherche_tabou, "stochastique": True},
    "Algorithme Génétique": {"fn": algorithme_genetique, "stochastique": True},
    "Colonies de Fourmis": {"fn": colonies_de_fourmis, "stochastique": True},
    "Essaim de Particules": {"fn": essaim_de_particules, "stochastique": True},
}


def executer_algorithme(nom, weights, values, capacity, seed=42):
    """Exécute un algorithme par son nom (ou la Programmation Dynamique de référence)."""
    if nom == "Programmation Dynamique (Ref)":
        return programmation_dynamique(weights, values, capacity)
    if nom not in ALGORITHMES:
        raise ValueError(f"Algorithme inconnu : {nom}. Choix valides : {list(ALGORITHMES.keys())}")
    return ALGORITHMES[nom]["fn"](weights, values, capacity, seed=seed)


def executer_depuis_csv(nom_algo, chemin_csv, capacity, seed=42):
    """Fonction pratique pour être appelée directement depuis R avec reticulate."""
    _, weights, values = charger_dataset(chemin_csv)
    res = executer_algorithme(nom_algo, weights, values, int(capacity), seed=int(seed))
    return {
        "algorithm": res["algorithm"],
        "value": int(res["value"]),
        "weight": int(res["weight"]),
        "capacity": int(capacity),
        "utilization_pct": round((res["weight"] / capacity) * 100.0, 2) if capacity > 0 and res["weight"] >= 0 else None,
        "n_selected": int(res["n_selected"]),
        "valid": bool(res["valid"]),
        "runtime_sec": float(res["runtime_sec"]),
    }
