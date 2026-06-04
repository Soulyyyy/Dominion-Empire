"""ia_bots.py — Comportement des bots : choix de la case cible à chaque tick.

Note : ce module n'est pas utilisé par la boucle de jeu principale.
La logique de choix de cible est implémentée directement dans Bot.choisir_cible() (pays.py).
Ce module est conservé comme implémentation alternative de référence.
"""

import random
import numpy as np


class ChoisisseurCible:
    """Détermine la prochaine case cible d'un bot en analysant son environnement.

    Un bot s'étend d'abord vers le territoire neutre adjacent,
    puis attaque un ennemi quand il n'y a plus de neutre accessible.
    """

    def choisir_pour_bot(self, index_bot, tableau_proprietaires, tableau_terrain):
        """Retourne une case cible (ligne, colonne) pour le bot donné, ou None.

        Logique de priorité :
        1. Si des cases neutres sont adjacentes au territoire, on en choisit une au hasard.
        2. Sinon, on attaque une case ennemie adjacente au hasard.

        Args:
            index_bot: Index du bot dans le tableau des propriétaires.
            tableau_proprietaires: Grille numpy des propriétaires de cases.
            tableau_terrain: Grille numpy des types de terrain.

        Returns:
            Tuple (ligne, colonne) de la case cible, ou None si aucune case accessible.
        """
        hauteur, largeur = tableau_terrain.shape
        masque_territoire_bot = tableau_proprietaires == index_bot

        if not np.any(masque_territoire_bot):
            return None

        # Calcul des cases adjacentes au territoire du bot
        cases_adjacentes = np.zeros((hauteur, largeur), dtype=bool)
        cases_adjacentes[:-1, :] |= masque_territoire_bot[1:, :]
        cases_adjacentes[1:, :] |= masque_territoire_bot[:-1, :]
        cases_adjacentes[:, :-1] |= masque_territoire_bot[:, 1:]
        cases_adjacentes[:, 1:] |= masque_territoire_bot[:, :-1]

        # On ne s'intéresse qu'aux cases qui ne nous appartiennent pas et qui sont sur de la terre
        cases_adjacentes &= ~masque_territoire_bot & (tableau_terrain > 0)

        # Priorité 1 : case neutre adjacente
        cases_neutres_adjacentes = np.argwhere(
            cases_adjacentes & (tableau_proprietaires == -1)
        )
        if len(cases_neutres_adjacentes) > 0:
            case_choisie = cases_neutres_adjacentes[
                random.randint(0, len(cases_neutres_adjacentes) - 1)
            ]
            return int(case_choisie[0]), int(case_choisie[1])

        # Priorité 2 : case ennemie adjacente (n'importe quel ennemi)
        cases_ennemies_adjacentes = np.argwhere(
            cases_adjacentes
            & (tableau_proprietaires >= 0)
            & (tableau_proprietaires != index_bot)
        )
        if len(cases_ennemies_adjacentes) > 0:
            case_choisie = cases_ennemies_adjacentes[
                random.randint(0, len(cases_ennemies_adjacentes) - 1)
            ]
            return int(case_choisie[0]), int(case_choisie[1])

        return None
