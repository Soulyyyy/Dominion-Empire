import numpy as np


# Population maximale supportée par case de terrain possédée
# (1 000 habitants par case = la pop se compte bien en milliers)
POP_MAX_PAR_CASE = 1_000

# Taux de croissance logistique par tick de population
# (le peak de croissance est atteint à 50% de la capacité — modèle logistique standard)
TAUX_CROISSANCE = 0.06

# Population de départ accordée à chaque pays lors de l'initialisation
POP_DEPART = 10_000.0

# Or généré par case possédée par seconde
OR_PAR_CASE_PAR_SECONDE = 0.5

# Or de départ
OR_DEPART = 0.0


def initialiser_population(nb_pays):
    """Crée un tableau de populations initiales pour nb_pays pays."""
    return np.full(nb_pays, POP_DEPART, dtype=np.float64)


def initialiser_or(nb_pays):
    """Crée un tableau d'or initial pour nb_pays pays."""
    return np.full(nb_pays, OR_DEPART, dtype=np.float64)


def calculer_surfaces(proprietaire, nb_pays):
    """Compte le nombre de cases possédées par chaque pays."""
    surfaces = np.zeros(nb_pays, dtype=np.int64)
    for i in range(nb_pays):
        surfaces[i] = np.count_nonzero(proprietaire == i)
    return surfaces


def faire_croitre(populations, surfaces):
    """Applique un tick de croissance logistique à toutes les populations."""
    # Capacité maximale par pays (min 1 pour éviter la division par zéro)
    capacites = np.maximum(surfaces * POP_MAX_PAR_CASE, 1).astype(np.float64)

    # Croissance logistique
    dp = TAUX_CROISSANCE * populations * (1.0 - populations / capacites)
    populations += dp

    # Clamp : entre 0 et la capacité
    np.clip(populations, 0.0, capacites, out=populations)
    return dp


def faire_croitre_or(ors, surfaces):
    """Incrémente l'or de chaque pays en fonction de sa surface."""
    ors += surfaces * OR_PAR_CASE_PAR_SECONDE


def taux_croissance(surface):
    """Retourne le taux de croissance de population approxé (pop/s) pour une surface donnée."""
    return float(surface) * OR_PAR_CASE_PAR_SECONDE
