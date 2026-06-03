"""pays.py — Classes représentant les entités jouables : Pays (base), Bot, Joueur."""

import random
import numpy as np

# Fraction de la capacité regagnée par seconde (croissance autonome)
TAUX_CROISSANCE = 0.005  # 0.5% de la capacité par seconde

# Troupes maximales que peut supporter une case de territoire
# (capacite_population = surface × CAPACITE_PAR_CASE)
CAPACITE_PAR_CASE = 200


class Pays:
    """Représente un pays dans la partie.

    - population          : troupes actuelles (float). Croît jusqu'à capacite_population.
    - capacite_population : plafond de troupes, proportionnel au territoire possédé.
    - cible               : tuple (cy, cx) visé pour l'expansion, ou None.
    """

    POP_DEPART = 5000.0
    VITESSE = 1  # cases conquises par tick d'expansion

    def __init__(self, index: int, nom: str, couleur: tuple):
        self.index = index
        self.nom = nom
        self.couleur = couleur      # (R, G, B)
        self.population = float(self.POP_DEPART)
        self.capacite_population = float(self.POP_DEPART)  # recalculée chaque tick
        self.cible = None           # (cy, cx) | None
        
    def surface(self, proprietaire) -> int:
        """Nombre de cases actuellement possédées."""
        return int(np.count_nonzero(proprietaire == self.index))

    def faire_croitre(self, surface: int):
        """Le territoire fixe la capacité. La population croît ensuite à taux fixe jusqu'à cette capacité."""
        self.capacite_population = surface * CAPACITE_PAR_CASE
        deployed = sum(d.troupes for d in self.deploiements) if hasattr(self, 'deploiements') else 0.0
        plafond_reserve = max(0.0, self.capacite_population - deployed)
        gain = self.capacite_population * TAUX_CROISSANCE
        self.population = min(self.population + gain, plafond_reserve)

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
        """IA simple : s'étend vers le neutre d'abord, attaque ensuite.

        Pour le territoire neutre, on vise une case DISTANTE (15-45 cases) afin
        d'obtenir le même spread organique que lors de l'invasion ennemie.
        """
        H, W = terrain_np.shape
        masque = proprietaire == self.index
        if not np.any(masque):
            return

        ys_own, xs_own = np.where(masque)
        cy_c = float(np.mean(ys_own))
        cx_c = float(np.mean(xs_own))

        # Priorité 1 : case neutre distante dans une direction aléatoire.
        # La distance crée un biais directionnel dans le moteur d'expansion,
        # donnant les mêmes formes organiques que l'invasion ennemie.
        for _ in range(8):
            angle = random.uniform(0, 2 * np.pi)
            dist = random.randint(15, 45)
            ty = int(np.clip(cy_c + dist * np.sin(angle), 0, H - 1))
            tx = int(np.clip(cx_c + dist * np.cos(angle), 0, W - 1))
            if terrain_np[ty, tx] > 0 and proprietaire[ty, tx] == -1:
                self.cible = (ty, tx)
                return

        # Priorité 2 : case ennemie adjacente (quand plus de neutre accessible)
        adj = np.zeros((H, W), dtype=bool)
        adj[:-1, :] |= masque[1:,  :]
        adj[1:,  :] |= masque[:-1, :]
        adj[:, :-1] |= masque[:, 1:]
        adj[:,  1:] |= masque[:, :-1]
        adj &= ~masque & (terrain_np > 0)

        ennemis = np.argwhere(adj & (proprietaire >= 0))
        if len(ennemis) > 0:
            c = ennemis[random.randint(0, len(ennemis) - 1)]
            self.cible = (int(c[0]), int(c[1]))


# Fraction de la réserve engagée à chaque clic de déploiement
FRACTION_DEPLOIEMENT = 0.25


class Deploiement:
    """Un push militaire vers une cible, avec sa propre réserve de troupes."""

    def __init__(self, cible_y: int, cible_x: int, troupes: float):
        self.cible = (cible_y, cible_x)
        self.troupes = troupes


class Joueur(Pays):
    """Pays contrôlé par le joueur humain.

    Plusieurs déploiements peuvent être actifs simultanément.
    Chaque clic engage FRACTION_DEPLOIEMENT de la réserve courante.
    """

    POP_DEPART = 10000.0
    VITESSE = 1

    def __init__(self, index: int, nom: str, couleur: tuple):
        super().__init__(index, nom, couleur)
        self.deploiements: list = []

    @property
    def population_totale(self) -> float:
        """Réserve + troupes en déploiement."""
        return self.population + sum(d.troupes for d in self.deploiements)

    def ajouter_deploiement(self, cy: int, cx: int):
        """Engage FRACTION_DEPLOIEMENT de la réserve vers (cy, cx)."""
        engagees = self.population * FRACTION_DEPLOIEMENT
        if engagees < 1.0:
            return
        self.population -= engagees
        self.deploiements.append(Deploiement(cy, cx, engagees))

    def faire_tick(self, proprietaire, terrain_np, tous_les_pays, on_conquete=None):
        """Avance tous les déploiements d'un tick.

        Chaque déploiement combat avec ses propres troupes ; les pertes ennemies
        sont accumulées entre les déploiements du même tick.
        Retourne True quand il n'y a plus aucun déploiement actif.
        """
        from models.moteurs.moteur_expansion import expansion_dirigee

        if not self.deploiements:
            return True

        # Snapshot ennemi partagé — mis à jour après chaque déploiement
        pops_ennemis = {
            p.index: p.population
            for p in tous_les_pays if p.index != self.index
        }

        actifs = []
        for depl in self.deploiements:
            if depl.troupes < 1.0:
                continue

            # Construit le tableau populations pour ce déploiement
            pops = np.zeros(len(tous_les_pays), dtype=np.float64)
            for p in tous_les_pays:
                pops[p.index] = pops_ennemis.get(p.index, p.population)
            pops[self.index] = depl.troupes

            cy, cx = depl.cible
            atteinte = expansion_dirigee(
                self.index, proprietaire, terrain_np,
                cy, cx, vitesse=self.VITESSE,
                populations=pops,
                on_conquete=on_conquete,
            )

            troupes_avant = depl.troupes
            depl.troupes = float(pops[self.index])

            # Propage les pertes ennemies pour les déploiements suivants
            for p in tous_les_pays:
                if p.index != self.index:
                    pops_ennemis[p.index] = float(pops[p.index])

            bloque = (depl.troupes == troupes_avant)  # aucune case conquise, aucune perte

            if atteinte or depl.troupes < 10.0 or bloque:
                # Déploiement terminé : on récupère les troupes restantes
                self.population += depl.troupes
            else:
                actifs.append(depl)

        # Répercute les pertes ennemies sur les objets
        for p in tous_les_pays:
            if p.index != self.index and p.index in pops_ennemis:
                p.population = pops_ennemis[p.index]

        self.deploiements = actifs
        return len(self.deploiements) == 0
