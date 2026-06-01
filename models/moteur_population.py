import numpy as np


# Population maximale supportée par case de terrain possédée
# (1 000 habitants par case = la pop se compte bien en milliers)
POP_MAX_PAR_CASE = 1_000

# Taux de croissance logistique par tick de population
# (le peak de croissance est atteint à 50% de la capacité — modèle logistique standard)
TAUX_CROISSANCE = 0.06

# Population de départ accordée à chaque pays lors de l'initialisation
POP_DEPART = 1_000.0


def initialiser_population(nb_pays):
    """Crée un tableau de populations initiales pour nb_pays pays.

    Retourne un np.ndarray float64 de taille (nb_pays,),
    chaque entrée vaut POP_DEPART.
    """
    return np.full(nb_pays, POP_DEPART, dtype=np.float64)


def calculer_surfaces(proprietaire, nb_pays):
    """Compte le nombre de cases possédées par chaque pays.

    proprietaire : np.ndarray int32 (H, W) — -1=neutre, 0..nb_pays-1=propriétaire
    nb_pays      : int — nombre total de pays (bots + joueur)

    Retourne un np.ndarray int64 de taille (nb_pays,).
    """
    surfaces = np.zeros(nb_pays, dtype=np.int64)
    for i in range(nb_pays):
        surfaces[i] = np.count_nonzero(proprietaire == i)
    return surfaces


def faire_croitre(populations, surfaces):
    """Applique un tick de croissance logistique à toutes les populations.

    Modèle logistique : dp = r * p * (1 - p / K)
      où K = surface * POP_MAX_PAR_CASE

    La population est plafonnée à K et ne peut pas devenir négative.

    populations : np.ndarray float64 (nb_pays,) — modifié en place
    surfaces    : np.ndarray int64 (nb_pays,)   — surface actuelle par pays
    """
    # Capacité maximale par pays (min 1 pour éviter la division par zéro)
    capacites = np.maximum(surfaces * POP_MAX_PAR_CASE, 1).astype(np.float64)

    # Croissance logistique
    dp = TAUX_CROISSANCE * populations * (1.0 - populations / capacites)
    populations += dp

    # Clamp : entre 0 et la capacité
    np.clip(populations, 0.0, capacites, out=populations)
