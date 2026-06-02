"""ia_bots.py — Comportement des bots : choisir une case cible chaque tick."""

import random
import numpy as np


def choisir_cible(i, proprietaire, terrain_np):
    """Retourne une case cible (y, x) pour le bot i, ou None.

    Logique :
      1. S'il reste du territoire neutre adjacent, on s'y étend.
      2. Sinon, on attaque un voisin ennemi au hasard.
    """
    H, W = terrain_np.shape
    masque = (proprietaire == i)
    if not np.any(masque):
        return None

    # Trouver toutes les cases adjacentes à notre territoire
    adj = np.zeros((H, W), dtype=bool)
    adj[:-1, :] |= masque[1:,  :]
    adj[1:,  :] |= masque[:-1, :]
    adj[:, :-1] |= masque[:, 1:]
    adj[:,  1:] |= masque[:, :-1]
    adj &= ~masque
    adj &= terrain_np > 0

    # Priorité : case neutre adjacente
    neutres = np.argwhere(adj & (proprietaire == -1))
    if len(neutres) > 0:
        c = neutres[random.randint(0, len(neutres) - 1)]
        return int(c[0]), int(c[1])

    # Sinon : case ennemie adjacente (n'importe laquelle)
    ennemis = np.argwhere(adj & (proprietaire >= 0) & (proprietaire != i))
    if len(ennemis) > 0:
        c = ennemis[random.randint(0, len(ennemis) - 1)]
        return int(c[0]), int(c[1])

    return None

