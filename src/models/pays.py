"""pays.py — Entités jouables du jeu : Pays (base), Bot, Joueur.

Un "pays" est une entité qui possède du territoire sur la carte et une population.
- Bot : pays contrôlé par l'intelligence artificielle du jeu.
- Joueur : pays contrôlé par la personne devant l'écran.
"""

import random
import numpy as np

from models.moteurs.moteur_expansion import MoteurExpansion

# Fraction de la capacité maximale regagnée chaque seconde (croissance autonome).
# 0.005 = 0.5% de la capacité par seconde.
TAUX_CROISSANCE = 0.005

# Nombre de troupes maximum que peut supporter chaque case de territoire.
# Exemple : 100 cases -> capacité de 20 000 troupes.
CAPACITE_PAR_CASE = 200


class Pays:
    """Représente un pays dans la partie : territoire, population, objectif.

    C'est la classe de base dont Bot et Joueur héritent.

    Attributes:
        index: Identifiant unique du pays. Correspond à son index dans le tableau des propriétaires.
        nom: Nom affiché sur la carte.
        couleur: Couleur RGB du pays (tuple de 3 entiers 0-255).
        population: Troupes actuelles (float). Croît jusqu'à capacite_population.
        capacite_population: Plafond de troupes, recalculé à chaque tick selon le territoire possédé.
        cible: Case visée pour l'expansion, sous forme (ligne, colonne), ou None.
    """

    POP_DEPART = 5000.0
    VITESSE = 1  # nombre de cases conquises par tick lors de l'expansion

    def __init__(self, index, nom, couleur):
        """
        Args:
            index: Identifiant numérique unique du pays dans la partie.
            nom: Nom affiché du pays.
            couleur: Couleur RGB sous forme de tuple (rouge, vert, bleu), chaque valeur entre 0 et 255.
        """
        self.index = index
        self.nom = nom
        self.couleur = couleur
        self.population = float(self.POP_DEPART)
        # La capacité est recalculée à chaque tick en fonction du territoire réel
        self.capacite_population = float(self.POP_DEPART)
        # La cible est la case vers laquelle le pays cherche à s'étendre
        self.cible = None

    def surface(self, tableau_proprietaires):
        """Retourne le nombre de cases actuellement possédées par ce pays.

        Args:
            tableau_proprietaires: Grille numpy des propriétaires de cases.

        Returns:
            Nombre entier de cases possédées.
        """
        return int(np.count_nonzero(tableau_proprietaires == self.index))

    def faire_croitre(self, surface_actuelle):
        """Augmente la population selon le territoire possédé.

        La capacité maximale est proportionnelle au territoire.
        La croissance s'applique à taux fixe (TAUX_CROISSANCE x capacité) jusqu'à atteindre le plafond.

        Args:
            surface_actuelle: Nombre de cases actuellement possédées par ce pays.
        """
        self.capacite_population = surface_actuelle * CAPACITE_PAR_CASE
        # Les troupes en déploiement (si c'est un Joueur) occupent de la capacité
        troupes_deployees = (
            sum(d.troupes for d in self.deploiements)
            if hasattr(self, "deploiements")
            else 0.0
        )
        capacite_disponible = max(0.0, self.capacite_population - troupes_deployees)
        gain = self.capacite_population * TAUX_CROISSANCE
        self.population = min(self.population + gain, capacite_disponible)

    def faire_tick(
        self, tableau_proprietaires, tableau_terrain, tous_les_pays, on_conquete=None
    ):
        """Conquiert des cases vers self.cible lors d'un tick de jeu.

        Construit un tableau temporaire de populations pour le moteur d'expansion
        (nécessaire pour le calcul des pertes de combat), exécute l'expansion,
        puis resynchronise les populations sur les objets Pays.

        Précondition : tous_les_pays[i].index == i pour tout i (les index doivent être compacts).

        Args:
            tableau_proprietaires: Grille numpy des propriétaires (modifiée en place).
            tableau_terrain: Grille numpy des types de terrain.
            tous_les_pays: Liste de tous les objets Pays actifs dans la partie.
            on_conquete: Fonction optionnelle appelée à chaque conquête, signature on_conquete(ligne, colonne).

        Returns:
            True si la case cible a été atteinte ce tick, False sinon.
        """
        if self.cible is None:
            return False

        # Tableau temporaire : populations[i] = troupes du pays d'index i
        tableau_populations = np.array(
            [p.population for p in tous_les_pays], dtype=np.float64
        )

        ligne_cible, colonne_cible = self.cible
        moteur = MoteurExpansion(self.index, tableau_proprietaires, tableau_terrain)
        cible_atteinte = moteur.expansion_dirigee(
            ligne_cible,
            colonne_cible,
            vitesse=self.VITESSE,
            populations=tableau_populations,
            on_conquete=on_conquete,
        )

        # Répercute les pertes de combat sur les objets Pays réels
        for pays in tous_les_pays:
            pays.population = float(tableau_populations[pays.index])

        if cible_atteinte:
            self.cible = None
        return cible_atteinte


class Bot(Pays):
    """Pays contrôlé par l'intelligence artificielle du jeu.

    À chaque tick, il choisit automatiquement une case cible et avance vers elle.
    """

    POP_DEPART = 5000.0
    VITESSE = 3

    def __init__(self, index, nom, couleur, strategie="neutre"):
        """
        Args:
            index: Identifiant unique du bot.
            nom: Nom affiché.
            couleur: Couleur RGB (tuple de 3 entiers 0-255).
            strategie: Comportement du bot (pour l'instant, seule "neutre" est implémentée).
        """
        super().__init__(index, nom, couleur)
        self.strategie = strategie

    def choisir_cible(self, tableau_proprietaires, tableau_terrain):
        """Choisit automatiquement une case cible vers laquelle s'étendre.

        Priorité 1 : une case neutre distante dans une direction aléatoire.
            La distance crée un biais directionnel dans le moteur d'expansion,
            ce qui donne les mêmes frontières organiques qu'une invasion ennemie.
        Priorité 2 : une case ennemie adjacente (quand il n'y a plus de neutre accessible).

        Args:
            tableau_proprietaires: Grille numpy des propriétaires de cases.
            tableau_terrain: Grille numpy des types de terrain.
        """
        hauteur, largeur = tableau_terrain.shape
        masque_territoire = tableau_proprietaires == self.index

        if not np.any(masque_territoire):
            return

        lignes_territoire, colonnes_territoire = np.where(masque_territoire)
        centre_ligne = float(np.mean(lignes_territoire))
        centre_colonne = float(np.mean(colonnes_territoire))

        # Tentative 1 : case neutre distante dans une direction aléatoire.
        # La distance (15-45 cases) assure que le moteur crée un biais directionnel.
        for _ in range(8):
            angle_aleatoire = random.uniform(0, 2 * np.pi)
            distance_aleatoire = random.randint(15, 45)
            cible_ligne = int(
                np.clip(
                    centre_ligne + distance_aleatoire * np.sin(angle_aleatoire),
                    0,
                    hauteur - 1,
                )
            )
            cible_colonne = int(
                np.clip(
                    centre_colonne + distance_aleatoire * np.cos(angle_aleatoire),
                    0,
                    largeur - 1,
                )
            )
            if (
                tableau_terrain[cible_ligne, cible_colonne] > 0
                and tableau_proprietaires[cible_ligne, cible_colonne] == -1
            ):
                self.cible = (cible_ligne, cible_colonne)
                return

        # Tentative 2 : case ennemie directement adjacente au territoire
        cases_adjacentes = np.zeros((hauteur, largeur), dtype=bool)
        cases_adjacentes[:-1, :] |= masque_territoire[1:, :]
        cases_adjacentes[1:, :] |= masque_territoire[:-1, :]
        cases_adjacentes[:, :-1] |= masque_territoire[:, 1:]
        cases_adjacentes[:, 1:] |= masque_territoire[:, :-1]
        cases_adjacentes &= ~masque_territoire & (tableau_terrain > 0)

        cases_ennemies = np.argwhere(cases_adjacentes & (tableau_proprietaires >= 0))
        if len(cases_ennemies) > 0:
            case_choisie = cases_ennemies[random.randint(0, len(cases_ennemies) - 1)]
            self.cible = (int(case_choisie[0]), int(case_choisie[1]))


# Fraction de la réserve de troupes engagée à chaque clic de déploiement du joueur.
# 0.25 = le joueur engage 25% de ses troupes actuelles à chaque clic.
FRACTION_DEPLOIEMENT = 0.25


class Deploiement:
    """Un groupe de troupes envoyé vers une case cible par le joueur.

    Le joueur peut avoir plusieurs déploiements actifs simultanément.
    Chaque déploiement a sa propre réserve de troupes et avance vers sa cible.

    Attributes:
        cible: Tuple (ligne, colonne) de la case visée.
        troupes: Nombre de troupes engagées dans ce déploiement (float).
    """

    def __init__(self, cible_ligne, cible_colonne, troupes):
        """
        Args:
            cible_ligne: Ligne de la case cible.
            cible_colonne: Colonne de la case cible.
            troupes: Nombre initial de troupes dans ce déploiement.
        """
        self.cible = (cible_ligne, cible_colonne)
        self.troupes = troupes


class Joueur(Pays):
    """Pays contrôlé par la personne devant l'écran.

    Le joueur peut envoyer plusieurs déploiements simultanément en cliquant sur la carte.
    Chaque clic engage FRACTION_DEPLOIEMENT de la réserve actuelle.

    Attributes:
        deploiements: Liste des déploiements actifs (objets Deploiement).
    """

    POP_DEPART = 10000.0
    VITESSE = 1

    def __init__(self, index, nom, couleur):
        """
        Args:
            index: Identifiant unique du joueur dans la partie.
            nom: Nom affiché.
            couleur: Couleur RGB (tuple de 3 entiers 0-255).
        """
        super().__init__(index, nom, couleur)
        self.deploiements = []

    @property
    def population_totale(self):
        """Troupes totales : réserve + toutes les troupes en déploiement.

        Returns:
            Nombre total de troupes (float).
        """
        return self.population + sum(d.troupes for d in self.deploiements)

    def ajouter_deploiement(self, ligne_cible, colonne_cible):
        """Crée un nouveau déploiement en engageant FRACTION_DEPLOIEMENT de la réserve.

        Args:
            ligne_cible: Ligne de la case cible.
            colonne_cible: Colonne de la case cible.
        """
        troupes_engagees = self.population * FRACTION_DEPLOIEMENT
        if troupes_engagees < 1.0:
            return
        self.population -= troupes_engagees
        self.deploiements.append(
            Deploiement(ligne_cible, colonne_cible, troupes_engagees)
        )

    def faire_tick(
        self, tableau_proprietaires, tableau_terrain, tous_les_pays, on_conquete=None
    ):
        """Avance tous les déploiements actifs d'un tick.

        Chaque déploiement combat avec ses propres troupes.
        Les pertes ennemies sont accumulées et partagées entre les déploiements du même tick.

        Args:
            tableau_proprietaires: Grille numpy des propriétaires (modifiée en place).
            tableau_terrain: Grille numpy des types de terrain.
            tous_les_pays: Liste de tous les objets Pays actifs dans la partie.
            on_conquete: Fonction optionnelle appelée à chaque conquête, signature on_conquete(ligne, colonne).

        Returns:
            True quand il n'y a plus aucun déploiement actif, False sinon.
        """
        if not self.deploiements:
            return True

        # Snapshot des troupes ennemies, partagé entre tous les déploiements du tick.
        # Les pertes subies par l'ennemi sur un déploiement sont visibles aux déploiements suivants.
        troupes_ennemies_snapshot = {
            p.index: p.population for p in tous_les_pays if p.index != self.index
        }

        deploiements_encore_actifs = []
        for deploiement in self.deploiements:
            if deploiement.troupes < 1.0:
                continue

            # Construction du tableau de populations pour ce déploiement
            tableau_populations = np.zeros(len(tous_les_pays), dtype=np.float64)
            for pays in tous_les_pays:
                tableau_populations[pays.index] = troupes_ennemies_snapshot.get(
                    pays.index, pays.population
                )
            tableau_populations[self.index] = deploiement.troupes

            ligne_cible, colonne_cible = deploiement.cible
            moteur = MoteurExpansion(self.index, tableau_proprietaires, tableau_terrain)
            cible_atteinte = moteur.expansion_dirigee(
                ligne_cible,
                colonne_cible,
                vitesse=self.VITESSE,
                populations=tableau_populations,
                on_conquete=on_conquete,
            )

            troupes_avant_tick = deploiement.troupes
            deploiement.troupes = float(tableau_populations[self.index])

            # Propage les pertes ennemies pour les déploiements suivants de ce tick
            for pays in tous_les_pays:
                if pays.index != self.index:
                    troupes_ennemies_snapshot[pays.index] = float(
                        tableau_populations[pays.index]
                    )

            # Un déploiement est "bloqué" si aucune case n'a changé et aucune troupe n'a été perdue
            deploiement_bloque = deploiement.troupes == troupes_avant_tick
            deploiement_termine = (
                cible_atteinte or deploiement.troupes < 10.0 or deploiement_bloque
            )

            if deploiement_termine:
                # On récupère les troupes restantes dans la réserve
                self.population += deploiement.troupes
            else:
                deploiements_encore_actifs.append(deploiement)

        # Répercute les pertes ennemies sur les objets Pays réels
        for pays in tous_les_pays:
            if pays.index != self.index and pays.index in troupes_ennemies_snapshot:
                pays.population = troupes_ennemies_snapshot[pays.index]

        self.deploiements = deploiements_encore_actifs
        return len(self.deploiements) == 0
