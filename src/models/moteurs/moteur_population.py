"""moteur_population.py — Croissance de la population des pays."""

import numpy as np

# Population de départ
POP_DEPART_HUMAIN = 25_000.0
POP_DEPART_BOT    = 10_000.0

# Troupes gagnées par case et par seconde
GAIN_PAR_CASE = 1.5


def initialiser_population(nb_pays, index_joueur=-1):
    """Retourne un tableau de populations initiales (un float par pays)."""
    pops = np.full(nb_pays, POP_DEPART_BOT, dtype=np.float64)
    if 0 <= index_joueur < nb_pays:
        pops[index_joueur] = POP_DEPART_HUMAIN
    return pops


def calculer_surfaces(proprietaire, nb_pays):
    """Retourne un tableau : nombre de cases possédées par chaque pays."""
    surfaces = np.zeros(nb_pays, dtype=np.int64)
    for i in range(nb_pays):
        surfaces[i] = np.count_nonzero(proprietaire == i)
    return surfaces


def faire_croitre(populations, surfaces):
    """Augmente chaque population de GAIN_PAR_CASE × son territoire.

    Modifie le tableau `populations` en place et le retourne.
    """
    for i in range(len(populations)):
        populations[i] += surfaces[i] * GAIN_PAR_CASE
    return populations
