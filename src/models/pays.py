"""pays.py — Classes représentant les entités jouables : Pays (base), Bot, Joueur."""

import random
import numpy as np

# Troupes gagnées par case et par seconde
GAIN_PAR_CASE = 1.5


class Pays:
    """Représente un pays dans la partie.

    Attributs partagés par les bots et le joueur :
      - index     : position dans le tableau proprietaire de la carte
      - nom       : nom affiché sur la carte
      - couleur   : tuple (R, G, B)
      - population: nombre de troupes actuelles (float)
      - cible     : tuple (cy, cx) visé pour l'expansion, ou None
    """

    POP_DEPART = 5000.0
    VITESSE = 1  # cases conquises par tick d'expansion

    def __init__(self, index: int, nom: str, couleur: tuple):
        self.index = index
        self.nom = nom
        self.couleur = couleur      # (R, G, B)
        self.population = float(self.POP_DEPART)
        self.cible = None           # (cy, cx) | None

    # ------------------------------------------------------------------
    # Population
    # ------------------------------------------------------------------

    def surface(self, proprietaire) -> int:
        """Nombre de cases actuellement possédées."""
        return int(np.count_nonzero(proprietaire == self.index))

    def faire_croitre(self, surface: int):
        """Augmente la population proportionnellement au territoire possédé."""
        self.population += surface * GAIN_PAR_CASE

    # ------------------------------------------------------------------
    # Expansion
    # ------------------------------------------------------------------

    def faire_tick(self, proprietaire, terrain_np, tous_les_pays, on_conquete=None):
        """Conquiert des cases vers self.cible.

        Construit un tableau de populations temporaire pour le moteur d'expansion
        (gestion du combat), puis resynchronise les populations sur les objets.

        Retourne True si la cible vient d'être atteinte ce tick.

        Invariant requis : tous_les_pays[i].index == i pour tout i.
        """
        from models.moteurs.moteur_expansion import expansion_dirigee

        if self.cible is None:
            return False

        # Tableau temporaire : populations[i] == tous_les_pays[i].population
        pops = np.array([p.population for p in tous_les_pays], dtype=np.float64)

        cy, cx = self.cible  # type: ignore[misc]
        atteinte = expansion_dirigee(
            self.index, proprietaire, terrain_np,
            cy, cx,
            vitesse=self.VITESSE,
            populations=pops,
            on_conquete=on_conquete,
        )

        # Resynchronisation : répercute les pertes de combat sur les objets
        for i, p in enumerate(tous_les_pays):
            p.population = float(pops[i])

        if atteinte:
            self.cible = None
        return atteinte


class Bot(Pays):
    """Pays contrôlé par l'IA."""

    POP_DEPART = 5000.0
    VITESSE = 3

    def __init__(self, index: int, nom: str, couleur: tuple, strategie: str = "neutre"):
        super().__init__(index, nom, couleur)
        self.strategie = strategie

    def choisir_cible(self, proprietaire, terrain_np):
        """IA simple : s'étend vers le neutre d'abord, attaque ensuite."""
        H, W = terrain_np.shape
        masque = proprietaire == self.index
        if not np.any(masque):
            return

        # Cases adjacentes au territoire (hors territoire, sur terre)
        adj = np.zeros((H, W), dtype=bool)
        adj[:-1, :] |= masque[1:,  :]
        adj[1:,  :] |= masque[:-1, :]
        adj[:, :-1] |= masque[:, 1:]
        adj[:,  1:] |= masque[:, :-1]
        adj &= ~masque
        adj &= terrain_np > 0

        neutres = np.argwhere(adj & (proprietaire == -1))
        if len(neutres) > 0:
            c = neutres[random.randint(0, len(neutres) - 1)]
            self.cible = (int(c[0]), int(c[1]))
            return

        ennemis = np.argwhere(adj & (proprietaire >= 0))
        if len(ennemis) > 0:
            c = ennemis[random.randint(0, len(ennemis) - 1)]
            self.cible = (int(c[0]), int(c[1]))


class Joueur(Pays):
    """Pays contrôlé par le joueur humain."""

    POP_DEPART = 10000.0
    VITESSE = 1

    def definir_cible(self, cy: int, cx: int):
        """Appelé depuis l'interface quand le joueur clique sur la carte."""
        self.cible = (cy, cx)
