"""moteur_population.py — Gestion de la croissance de population des pays.

Note : ce module n'est pas utilisé par la boucle de jeu principale.
La logique de croissance est appliquée via Pays.faire_croitre() dans pays.py.
Ce module est conservé comme implémentation alternative autonome
(utile pour des tests ou des simulations en dehors du jeu).
"""

import numpy as np

# Population de départ pour le joueur humain
POP_DEPART_HUMAIN = 10000.0
# Population de départ pour les bots
POP_DEPART_BOT = 5000.0
# Troupes gagnées par case et par seconde
GAIN_PAR_CASE_PAR_SECONDE = 1.5


class MoteurPopulation:
    """Gère l'initialisation et la croissance des populations de tous les pays.

    Ce moteur opère sur un tableau numpy de populations indexé par l'index du pays.

    Args:
        nb_pays: Nombre total de pays dans la partie.
        index_joueur: Index du joueur humain (reçoit une population de départ plus élevée).
            -1 si aucun joueur humain.
    """

    def __init__(self, nb_pays, index_joueur=-1):
        """
        Args:
            nb_pays: Nombre total de pays (bots + joueur).
            index_joueur: Index du joueur humain dans la liste des pays.
                -1 si aucun joueur humain (partie en simulation).
        """
        self.nb_pays = nb_pays
        self.index_joueur = index_joueur
        self.populations = self._initialiser()

    def _initialiser(self):
        """Crée le tableau de populations initiales.

        Tous les pays commencent à POP_DEPART_BOT, sauf le joueur humain
        qui commence à POP_DEPART_HUMAIN.

        Returns:
            Tableau numpy de floats, un par pays.
        """
        tableau_populations = np.full(self.nb_pays, POP_DEPART_BOT, dtype=np.float64)
        if 0 <= self.index_joueur < self.nb_pays:
            tableau_populations[self.index_joueur] = POP_DEPART_HUMAIN
        return tableau_populations

    def calculer_surfaces(self, tableau_proprietaires):
        """Calcule le nombre de cases possédées par chaque pays.

        Args:
            tableau_proprietaires: Grille numpy (lignes x colonnes) des propriétaires de cases.
                -1 = neutre, 0..N = index du pays propriétaire.

        Returns:
            Tableau numpy d'entiers, un par pays : nombre de cases possédées.
        """
        tableau_surfaces = np.zeros(self.nb_pays, dtype=np.int64)
        for index_pays in range(self.nb_pays):
            tableau_surfaces[index_pays] = np.count_nonzero(
                tableau_proprietaires == index_pays
            )
        return tableau_surfaces

    def faire_croitre(self, tableau_surfaces):
        """Augmente chaque population selon la surface possédée.

        La croissance est linéaire : surface x GAIN_PAR_CASE_PAR_SECONDE troupes gagnées.
        Modifie self.populations en place.

        Args:
            tableau_surfaces: Tableau numpy des surfaces (nombre de cases par pays).
        """
        for index_pays in range(self.nb_pays):
            self.populations[index_pays] += (
                tableau_surfaces[index_pays] * GAIN_PAR_CASE_PAR_SECONDE
            )
