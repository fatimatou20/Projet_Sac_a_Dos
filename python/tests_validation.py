"""
Tests de validation simples pour vérifier le bon fonctionnement du projet.
"""

import os
import sys

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from algorithms import ALGORITHMES, charger_dataset, executer_algorithme, programmation_dynamique


def run_tests():
    # Test 1 : Petite instance connue à la main
    w = [10, 20, 30]
    v = [60, 100, 120]
    c = 50
    ref = programmation_dynamique(w, v, c)
    assert ref["value"] == 220, f"Attendu 220, obtenu {ref['value']}"
    assert ref["weight"] <= c

    for nom in ALGORITHMES:
        res = executer_algorithme(nom, w, v, c, seed=42)
        assert res["valid"], f"{nom} produit une solution invalide sur le cas test !"
        assert res["weight"] <= c
        assert res["value"] <= 220, f"{nom} dépasse l'optimum théorique !"
        assert len(res["selection"]) == 3
    print("[TEST 1 OK] Tous les algorithmes respectent la capacité et l'optimum sur l'exemple manuel.")

    # Test 2 : Vérification de la reproductibilité avec graine aléatoire
    for nom, meta in ALGORITHMES.items():
        r1 = executer_algorithme(nom, w, v, c, seed=99)
        r2 = executer_algorithme(nom, w, v, c, seed=99)
        assert r1["value"] == r2["value"] and r1["selection"] == r2["selection"], (
            f"Reproductibilité échouée pour {nom}"
        )
    print("[TEST 2 OK] Reproductibilité garantie pour la même graine aléatoire.")

    # Test 3 : Vérification de l'existence et du format des 3 datasets
    base_dir = os.path.dirname(CURRENT_DIR)
    for fname, expected_n in [("dataset_petit.csv", 30), ("dataset_moyen.csv", 100), ("dataset_grand.csv", 500)]:
        path = os.path.join(base_dir, "datasets", fname)
        assert os.path.exists(path), f"Fichier manquant : {path}"
        ids, ws, vs = charger_dataset(path)
        assert len(ids) == expected_n, f"{fname}: attendu {expected_n}, obtenu {len(ids)}"
        assert all(x > 0 for x in ws) and all(y > 0 for y in vs)
    print("[TEST 3 OK] Les trois datasets CSV existent et sont valides.")


if __name__ == "__main__":
    run_tests()
