"""
Chargeur du catalogue de terrains depuis data/terrains.csv.

Chaque ligne du CSV décrit un type de terrain :
  id           — valeur entière stockée dans terrain_np
  nom          — nom lisible
  couleur_r/g/b — couleur RGB d'affichage
  est_terre    — 1 si traversable, 0 sinon (eau)
  difficulte   — coût relatif de conquête (1.0 = normal, >1 = plus dur)

Tableaux numpy exposés (indexés par id de terrain) :
  COULEURS     — np.ndarray (N, 3) uint8  — couleurs RGB
  DIFFICULTES  — np.ndarray (N,)   float32 — facteurs de difficulté
  EST_TERRE    — np.ndarray (N,)   bool
"""

import csv
import os
import numpy as np

_CHEMIN_CSV = os.path.join(os.path.dirname(__file__), "../..", "data", "terrains.csv")


def _charger():
    terrains = []
    with open(_CHEMIN_CSV, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            terrains.append({
                "id":         int(row["id"]),
                "nom":        row["nom"],
                "couleur":    (int(row["couleur_r"]), int(row["couleur_g"]), int(row["couleur_b"])),
                "est_terre":  bool(int(row["est_terre"])),
                "difficulte": float(row["difficulte"]),
            })
    # Trier par id pour que l'indexation numpy soit directe
    terrains.sort(key=lambda t: t["id"])
    n = len(terrains)

    couleurs    = np.zeros((n, 3), dtype=np.uint8)
    difficultes = np.zeros(n, dtype=np.float32)
    est_terre   = np.zeros(n, dtype=bool)

    for t in terrains:
        i = t["id"]
        couleurs[i]    = t["couleur"]
        difficultes[i] = t["difficulte"]
        est_terre[i]   = t["est_terre"]

    return terrains, couleurs, difficultes, est_terre


TERRAINS, COULEURS, DIFFICULTES, EST_TERRE = _charger()
