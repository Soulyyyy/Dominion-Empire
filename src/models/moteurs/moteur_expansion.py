"""moteur_expansion.py — Calcul de la conquête de territoire pour un pays.

Ce module contient la classe MoteurExpansion, qui détermine à chaque tick de jeu
quelles cases un pays va conquérir.

Deux types d'expansion sont supportés :
- Expansion neutre : s'étendre librement sur les cases sans propriétaire.
- Expansion dirigée : avancer vers une case cible précise (neutre ou ennemie).

Une instance de MoteurExpansion est créée pour chaque calcul de conquête
(une instance par tick par pays), utilisée une fois, puis abandonnée.
Elle ne stocke pas d'état entre les ticks.
"""

import math
import numpy as np
import random


class MoteurExpansion:
    """Calcule et applique la conquête de cases pour un pays donné lors d'un tick.

    Un "tick" est une étape de temps dans le jeu (le jeu avance par petites étapes régulières).
    Une "case" est une cellule de la grille de jeu.

    Args:
        index_pays: Identifiant numérique du pays qui conquiert.
            Correspond à l'index dans la liste des pays.
        tableau_proprietaires: Grille numpy (lignes x colonnes) indiquant le propriétaire
            de chaque case. -1 = neutre (sans propriétaire), 0..N = index d'un pays.
            Ce tableau est modifié en place lors des conquêtes.
        tableau_terrain: Grille numpy (lignes x colonnes) indiquant le type de terrain.
            0 = océan (infranchissable), >0 = terre.
    """

    def __init__(self, index_pays, tableau_proprietaires, tableau_terrain):
        """
        Args:
            index_pays: Index du pays qui va conquérir des cases ce tick.
            tableau_proprietaires: Tableau numpy 2D des propriétaires de cases. Modifié en place.
            tableau_terrain: Tableau numpy 2D des types de terrain.
        """
        self.index_pays = index_pays
        self.tableau_proprietaires = tableau_proprietaires
        self.tableau_terrain = tableau_terrain

    def expansion_neutre(self, vitesse, difficultes=None, on_conquete=None):
        """S'étend dans toutes les directions vers les cases neutres adjacentes.

        Aucune direction préférentielle : l'expansion est omnidirectionnelle.
        Seules les cases sans propriétaire sont ciblées.

        Args:
            vitesse: Budget de cases à conquérir par tick (plus c'est élevé, plus c'est rapide).
            difficultes: Tableau numpy optionnel des coûts de conquête par type de terrain.
                Si None, un coût aléatoire entre 0.3 et 1.2 est utilisé.
            on_conquete: Fonction optionnelle appelée après chaque conquête individuelle.
                Signature : on_conquete(ligne, colonne).
        """
        self._executer_expansion(
            vitesse=vitesse,
            cible_ligne=-1,
            cible_colonne=-1,
            index_ennemi=-1,
            difficultes=difficultes,
            populations=None,
            on_conquete=on_conquete,
        )

    def expansion_dirigee(
        self,
        cible_ligne,
        cible_colonne,
        vitesse,
        difficultes=None,
        populations=None,
        on_conquete=None,
    ):
        """S'étend en direction d'une case cible précise.

        Si la cible appartient à un ennemi, déclenche le mode invasion avec combat
        (les deux camps perdent des troupes).

        Args:
            cible_ligne: Ligne (axe vertical) de la case cible dans la grille.
            cible_colonne: Colonne (axe horizontal) de la case cible dans la grille.
            vitesse: Budget de cases à conquérir par tick.
            difficultes: Tableau numpy optionnel des coûts de conquête par type de terrain.
            populations: Tableau numpy optionnel des troupes de chaque pays, indexé par index_pays.
                Requis pour le combat. Modifié en place lors des batailles.
            on_conquete: Fonction optionnelle appelée après chaque conquête individuelle.
                Signature : on_conquete(ligne, colonne).

        Returns:
            True si la case cible a été conquise pendant ce tick, False sinon.
        """
        proprietaire_actuel = int(
            self.tableau_proprietaires[cible_ligne, cible_colonne]
        )

        # Si la cible nous appartient déjà, rien à faire
        if proprietaire_actuel == self.index_pays:
            return False

        # Si la cible est ennemie et qu'on a les données de population, on active le mode combat
        if proprietaire_actuel >= 0 and populations is not None:
            index_ennemi = proprietaire_actuel
        else:
            index_ennemi = -1

        # On mémorise si la cible nous appartenait avant ce tick (pour calculer le retour)
        cible_etait_deja_a_nous = (
            self.tableau_proprietaires[cible_ligne, cible_colonne] == self.index_pays
        )

        self._executer_expansion(
            vitesse=vitesse,
            cible_ligne=cible_ligne,
            cible_colonne=cible_colonne,
            index_ennemi=index_ennemi,
            difficultes=difficultes,
            populations=populations,
            on_conquete=on_conquete,
        )

        # Retourne True uniquement si la case vient d'être conquise ce tick
        cible_conquise_ce_tick = not cible_etait_deja_a_nous and bool(
            self.tableau_proprietaires[cible_ligne, cible_colonne] == self.index_pays
        )
        return cible_conquise_ce_tick

    def _executer_expansion(
        self,
        vitesse,
        cible_ligne,
        cible_colonne,
        index_ennemi,
        difficultes,
        populations,
        on_conquete,
    ):
        """Logique centrale : calcule le front, les scores de priorité, puis conquiert les cases.

        Étapes :
        1. Trouver les cases candidates (front de conquête).
        2. Calculer un score de priorité pour chaque candidate.
        3. Tenter une absorption instantanée si l'ennemi est très petit.
        4. Conquérir les cases dans l'ordre de priorité, dans la limite du budget.

        Args:
            vitesse: Budget de cases par tick.
            cible_ligne: Ligne de la cible (-1 = expansion neutre).
            cible_colonne: Colonne de la cible (-1 = expansion neutre).
            index_ennemi: Index du pays ennemi ciblé (-1 = pas d'ennemi).
            difficultes: Tableau des coûts de terrain ou None.
            populations: Tableau des troupes ou None.
            on_conquete: Callback de conquête ou None.
        """
        # Masque booléen : True là où ce pays possède une case
        territoire_du_pays = self.tableau_proprietaires == self.index_pays

        # Sans territoire, pas d'expansion possible
        if not np.any(territoire_du_pays):
            return

        candidats = self._calculer_front(territoire_du_pays, index_ennemi)
        if len(candidats) == 0:
            return

        scores = self._calculer_scores(
            candidats, territoire_du_pays, cible_ligne, cible_colonne
        )

        # Pour l'absorption on utilise un front plus large : toutes les cases adjacentes,
        # quel que soit leur propriétaire. Cela permet d'absorber les petits artefacts
        # de pays tiers (ni neutre ni l'ennemi ciblé) qui se retrouvent enclavés.
        candidats_absorption = self._calculer_front(
            territoire_du_pays, index_ennemi, inclure_tous_ennemis=True
        )
        if len(candidats_absorption) > 0:
            absorption_reussie = self._tenter_absorption(
                candidats_absorption, index_ennemi, populations, on_conquete
            )
            if absorption_reussie:
                return

        # Trier du meilleur score (le plus bas) au pire, puis conquérir case par case
        ordre_priorite = np.argsort(scores)
        candidats_tries = candidats[ordre_priorite]

        self._conquete_progressive(
            candidats_tries,
            vitesse,
            index_ennemi,
            populations,
            difficultes,
            on_conquete,
        )

    def _calculer_front(
        self, territoire_du_pays, index_ennemi, inclure_tous_ennemis=False
    ):
        """Trouve toutes les cases que ce pays pourrait conquérir ce tick.

        Une case est "sur le front" si :
        - Elle est adjacente (haut/bas/gauche/droite) à une case qui nous appartient.
        - Elle ne nous appartient pas.
        - Elle est de la terre (terrain > 0, pas de l'océan).
        - Elle est neutre OU ennemie (selon les paramètres).

        Args:
            territoire_du_pays: Masque numpy booléen, True = case appartient au pays.
            index_ennemi: Index de l'ennemi qu'on peut envahir (-1 = neutre seulement).
            inclure_tous_ennemis: Si True, inclut les cases de n'importe quel pays adverse
                (pas seulement l'ennemi ciblé). Utilisé pour l'absorption des artefacts.

        Returns:
            Tableau numpy (N, 2) où chaque ligne est [ligne, colonne] d'une case candidate.
        """
        hauteur, largeur = self.tableau_terrain.shape
        cases_adjacentes = np.zeros((hauteur, largeur), dtype=bool)

        # Pour chaque direction cardinale, on marque les cases voisines de notre territoire.
        # Principe : si la case juste en dessous de moi est à moi, alors je suis sur le front nord.

        # Cases dont le voisin du bas (ligne+1) nous appartient
        cases_adjacentes[:-1, :] |= territoire_du_pays[1:, :]
        # Cases dont le voisin du haut (ligne-1) nous appartient
        cases_adjacentes[1:, :] |= territoire_du_pays[:-1, :]
        # Cases dont le voisin de droite (col+1) nous appartient
        cases_adjacentes[:, :-1] |= territoire_du_pays[:, 1:]
        # Cases dont le voisin de gauche (col-1) nous appartient
        cases_adjacentes[:, 1:] |= territoire_du_pays[:, :-1]

        # On exclut les cases déjà à nous (on cherche les cases à conquérir, pas celles qu'on a)
        cases_adjacentes &= ~territoire_du_pays

        # Filtre les cases selon leur propriétaire
        if inclure_tous_ennemis:
            # Pour l'absorption : toutes les cases non-nous (neutre ou n'importe quel ennemi)
            cases_valides = self.tableau_proprietaires != self.index_pays
        elif index_ennemi >= 0:
            # En mode invasion : on cible le neutre ET les cases de l'ennemi spécifique
            cases_valides = (self.tableau_proprietaires == -1) | (
                self.tableau_proprietaires == index_ennemi
            )
        else:
            # En mode neutre : on cible uniquement les cases sans propriétaire
            cases_valides = self.tableau_proprietaires == -1

        masque_candidats = cases_adjacentes & cases_valides & (self.tableau_terrain > 0)
        return np.argwhere(masque_candidats)

    def _calculer_scores(
        self, candidats, territoire_du_pays, cible_ligne, cible_colonne
    ):
        """Attribue un score à chaque case candidate pour l'ordre de conquête.

        Score faible = priorité haute (sera conquise en premier).
        Le score mélange aléatoire + préférence pour les "creux" + biais directionnel optionnel.

        Args:
            candidats: Tableau numpy (N, 2) des cases candidates.
            territoire_du_pays: Masque booléen du territoire actuel.
            cible_ligne: Ligne de la cible (-1 = pas de direction préférentielle).
            cible_colonne: Colonne de la cible (-1 = pas de direction préférentielle).

        Returns:
            Tableau numpy (N,) de scores flottants.
        """
        lignes_candidates = candidats[:, 0]
        colonnes_candidates = candidats[:, 1]

        # Compte les voisins alliés (sur 8 directions) pour chaque case candidate
        compte_voisins_amis = self._compter_voisins_amis(
            lignes_candidates, colonnes_candidates
        )

        # Le bruit aléatoire est la composante dominante : il rend les frontières organiques
        # et irrégulières. Sans lui, l'expansion formerait un carré parfait.
        bruit_aleatoire = np.random.uniform(0, 7, len(candidats)) + 10.0

        # Facteur de remplissage : légère préférence pour les cases entourées de peu d'alliés.
        # 0 voisin -> facteur 10.0 (priorité haute), 8 voisins -> facteur 6.0 (priorité basse).
        facteur_remplissage = np.maximum(0.0, 10.0 - compte_voisins_amis * 0.5)

        scores = bruit_aleatoire * facteur_remplissage

        # Si on a une cible, on ajoute une pénalité pour les cases dans la mauvaise direction
        if cible_ligne >= 0:
            scores = self._appliquer_biais_directionnel(
                scores, candidats, territoire_du_pays, cible_ligne, cible_colonne
            )

        return scores

    def _compter_voisins_amis(self, lignes_candidates, colonnes_candidates):
        """Pour chaque case candidate, compte combien de ses 8 voisins appartiennent au pays.

        Args:
            lignes_candidates: Tableau numpy des lignes des cases candidates.
            colonnes_candidates: Tableau numpy des colonnes des cases candidates.

        Returns:
            Tableau numpy (N,) d'entiers : nombre de voisins alliés par case.
        """
        hauteur, largeur = self.tableau_terrain.shape
        compte_voisins_amis = np.zeros(len(lignes_candidates), dtype=np.int32)

        # Les 8 directions : 4 cardinales (haut/bas/gauche/droite) + 4 diagonales
        directions_8 = [
            (-1, 0),
            (1, 0),
            (0, -1),
            (0, 1),
            (-1, -1),
            (-1, 1),
            (1, -1),
            (1, 1),
        ]

        for delta_ligne, delta_colonne in directions_8:
            # np.clip : empêche de sortir des limites de la grille (évite les erreurs d'index)
            lignes_voisins = np.clip(lignes_candidates + delta_ligne, 0, hauteur - 1)
            colonnes_voisins = np.clip(
                colonnes_candidates + delta_colonne, 0, largeur - 1
            )
            est_voisin_ami = (
                self.tableau_proprietaires[lignes_voisins, colonnes_voisins]
                == self.index_pays
            )
            compte_voisins_amis += est_voisin_ami.astype(np.int32)

        return compte_voisins_amis

    def _appliquer_biais_directionnel(
        self, scores, candidats, territoire_du_pays, cible_ligne, cible_colonne
    ):
        """Pénalise les cases candidates qui se trouvent dans la mauvaise direction.

        On calcule la direction allant du centre de notre territoire vers la cible,
        puis on pénalise les cases situées "derrière" (dans la direction opposée).
        Cela simule une armée qui se concentre vers son objectif plutôt que de se disperser.

        Args:
            scores: Tableau numpy (N,) des scores actuels à modifier.
            candidats: Tableau numpy (N, 2) des cases candidates.
            territoire_du_pays: Masque booléen du territoire actuel.
            cible_ligne: Ligne de la cible.
            cible_colonne: Colonne de la cible.

        Returns:
            Tableau numpy (N,) des scores modifiés.
        """
        lignes_candidates = candidats[:, 0]
        colonnes_candidates = candidats[:, 1]

        # Centre de masse de notre territoire = point de référence pour le calcul de direction
        lignes_territoire, colonnes_territoire = np.where(territoire_du_pays)
        centre_territoire_ligne = float(np.mean(lignes_territoire))
        centre_territoire_colonne = float(np.mean(colonnes_territoire))

        # Vecteur unitaire allant de notre centre vers la cible
        delta_vers_cible_ligne = cible_ligne - centre_territoire_ligne
        delta_vers_cible_colonne = cible_colonne - centre_territoire_colonne
        norme_direction = max(
            1e-9, np.hypot(delta_vers_cible_ligne, delta_vers_cible_colonne)
        )
        direction_ligne = delta_vers_cible_ligne / norme_direction
        direction_colonne = delta_vers_cible_colonne / norme_direction

        # Vecteur allant de notre centre vers chaque case candidate
        vecteur_vers_candidat_ligne = lignes_candidates - centre_territoire_ligne
        vecteur_vers_candidat_colonne = colonnes_candidates - centre_territoire_colonne
        distance_candidat_au_centre = np.hypot(
            vecteur_vers_candidat_ligne, vecteur_vers_candidat_colonne
        )

        # Évite la division par zéro (cas où la case est exactement sur notre centre)
        distance_candidat_au_centre = np.where(
            distance_candidat_au_centre < 1e-9, 1.0, distance_candidat_au_centre
        )

        # Produit scalaire normalisé entre la direction vers la cible et la direction vers chaque candidate.
        # Résultat entre -1 (case à l'opposé de la cible) et +1 (case dans la direction de la cible).
        produit_scalaire = (
            vecteur_vers_candidat_ligne * direction_ligne
            + vecteur_vers_candidat_colonne * direction_colonne
        ) / distance_candidat_au_centre

        # Pénalité proportionnelle à l'opposition de direction.
        # np.maximum(0, -dot) = 0 si la case est "devant", positif si elle est "derrière".
        penalite_mauvaise_direction = np.maximum(0.0, -produit_scalaire) * 10.0
        scores += penalite_mauvaise_direction

        return scores

    def _tenter_absorption(self, candidats, index_ennemi, populations, on_conquete):
        """Tente d'absorber en une seule fois un territoire voisin de petite taille.

        Si une composante connexe adjacente contient TAILLE_MAX_ABSORPTION cases ou moins,
        on les conquiert toutes immédiatement sans passer par le système de budget.
        Cela évite que de minuscules îlots de territoire traînent longtemps.

        On itère sur toutes les composantes connexes présentes dans les candidats,
        pas seulement la première. Cela évite de rater une petite enclave si candidats[0]
        appartient à une grande zone ouverte.

        Une "composante connexe" est un groupe de cases adjacentes appartenant au même
        propriétaire — le flood-fill est l'algorithme qui les découvre.

        Args:
            candidats: Tableau numpy (N, 2) des cases du front de conquête.
            index_ennemi: Index du pays ennemi ciblé (-1 si pas d'ennemi).
            populations: Tableau numpy des troupes (modifié si l'ennemi est éliminé).
            on_conquete: Callback appelé pour chaque case conquise.

        Returns:
            True si une absorption a eu lieu, False sinon.
        """
        hauteur, largeur = self.tableau_terrain.shape
        TAILLE_MAX_ABSORPTION = 12

        # Cases déjà explorées dans une composante précédente, pour ne pas les retester.
        cellules_deja_explorees = set()

        for case_depart in map(tuple, candidats.tolist()):
            if case_depart in cellules_deja_explorees:
                continue

            ligne_depart, colonne_depart = case_depart
            proprietaire_explore = int(
                self.tableau_proprietaires[ligne_depart, colonne_depart]
            )

            cases_du_territoire = []
            cases_visitees = set()
            pile_exploration = [case_depart]
            territoire_trop_grand = False

            while pile_exploration and not territoire_trop_grand:
                cellule = pile_exploration.pop()
                ligne_courante, colonne_courante = cellule

                if cellule in cases_visitees:
                    continue
                if not (
                    0 <= ligne_courante < hauteur and 0 <= colonne_courante < largeur
                ):
                    continue

                proprietaire_courant = int(
                    self.tableau_proprietaires[ligne_courante, colonne_courante]
                )

                # On ne traverse que les cases du même propriétaire que la case de départ
                if proprietaire_courant != proprietaire_explore:
                    continue

                # L'océan est une barrière : on ne traverse pas l'eau
                if self.tableau_terrain[ligne_courante, colonne_courante] == 0:
                    continue

                cases_visitees.add(cellule)
                cases_du_territoire.append(cellule)

                if len(cases_du_territoire) > TAILLE_MAX_ABSORPTION:
                    territoire_trop_grand = True
                    break

                for delta_ligne, delta_colonne in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    pile_exploration.append(
                        (ligne_courante + delta_ligne, colonne_courante + delta_colonne)
                    )

            cellules_deja_explorees |= cases_visitees

            if territoire_trop_grand or not cases_du_territoire:
                continue

            # Composante assez petite : on l'absorbe entièrement
            for ligne_case, colonne_case in cases_du_territoire:
                self.tableau_proprietaires[ligne_case, colonne_case] = self.index_pays
                if on_conquete is not None:
                    on_conquete(ligne_case, colonne_case)

            if index_ennemi >= 0 and populations is not None:
                if not np.any(self.tableau_proprietaires == index_ennemi):
                    populations[index_ennemi] = 0.0

            return True

        return False

    def _conquete_progressive(
        self,
        candidats_tries,
        vitesse,
        index_ennemi,
        populations,
        difficultes,
        on_conquete,
    ):
        """Conquiert les cases dans l'ordre de priorité en respectant un budget de vitesse.

        Le budget représente le nombre de cases conquises ce tick. Il augmente avec la
        population du pays (une grande armée avance plus vite), selon une courbe
        racine carrée (concave) : gains rapides au début, plateau ensuite.
        Exemples : 1 000 troupes -> x1, 4 000 -> x2, 10 000 -> x3.2 (x vitesse de base).

        Args:
            candidats_tries: Tableau numpy (N, 2) des cases triées du meilleur au pire score.
            vitesse: Vitesse de base (budget minimal par tick).
            index_ennemi: Index de l'ennemi ciblé (-1 si pas de combat).
            populations: Tableau numpy des troupes (modifié en place lors des combats).
            difficultes: Tableau des coûts par type de terrain (peut être None).
            on_conquete: Callback de conquête (peut être None).
        """
        POPULATION_REFERENCE = 1000.0

        # Facteur d'échelle selon la population : racine carrée pour une courbe concave
        if populations is not None:
            population_actuelle = max(
                POPULATION_REFERENCE, float(populations[self.index_pays])
            )
            facteur_echelle = math.sqrt(population_actuelle / POPULATION_REFERENCE)
        else:
            facteur_echelle = 1.0

        budget_total = float(vitesse) * facteur_echelle
        budget_depense = 0.0

        for case in candidats_tries:
            if budget_depense >= budget_total:
                break

            ligne_case = int(case[0])
            colonne_case = int(case[1])
            proprietaire_actuel = int(
                self.tableau_proprietaires[ligne_case, colonne_case]
            )

            # La case peut avoir été conquise plus tôt dans ce même tick
            if proprietaire_actuel == self.index_pays:
                continue

            est_case_ennemie = index_ennemi >= 0 and proprietaire_actuel == index_ennemi

            if est_case_ennemie and populations is not None:
                cout, peut_continuer = self._resoudre_combat(
                    ligne_case, colonne_case, index_ennemi, populations
                )
                if not peut_continuer:
                    break
            else:
                cout = self._resoudre_colonisation(
                    ligne_case, colonne_case, populations, difficultes
                )
                if cout is None:
                    break

            budget_depense += cout
            self.tableau_proprietaires[ligne_case, colonne_case] = self.index_pays
            if on_conquete is not None:
                on_conquete(ligne_case, colonne_case)

    def _resoudre_combat(self, ligne_case, colonne_case, index_ennemi, populations):
        """Applique les pertes de combat lors de la conquête d'une case ennemie.

        Modèle symétrique : les deux camps perdent des troupes.
        Un défenseur plus fort inflige plus de pertes à l'attaquant et en reçoit moins.

        Args:
            ligne_case: Ligne de la case à conquérir.
            colonne_case: Colonne de la case à conquérir.
            index_ennemi: Index du pays défenseur.
            populations: Tableau numpy des troupes (modifié en place).

        Returns:
            Tuple (cout_budget, peut_continuer) :
            - cout_budget : coût à déduire du budget ce tick.
            - peut_continuer : False si l'attaquant n'a plus assez de troupes.
        """
        troupes_attaquant = float(populations[self.index_pays])
        troupes_defenseur = float(populations[index_ennemi])

        if troupes_attaquant < 1.0:
            return 0.0, False

        # Ratio de force : 1.0 = équilibré, 2.0 = défenseur 2x plus fort, etc.
        # Clampage entre 0.2 et 2.5 pour éviter les calculs aberrants
        ratio_force = max(
            0.2, min(2.5, troupes_defenseur / max(1.0, troupes_attaquant))
        )

        # Pertes pour chacun : fort défenseur -> lourdes pertes attaquant / légères pertes défenseur
        pertes_attaquant = ratio_force * 12.0
        pertes_defenseur = (1.0 / ratio_force) * 12.0

        if populations[self.index_pays] - pertes_attaquant < 1.0:
            return 0.0, False

        populations[self.index_pays] = max(
            0.0, populations[self.index_pays] - pertes_attaquant
        )
        populations[index_ennemi] = max(
            0.0, populations[index_ennemi] - pertes_defenseur
        )

        # Le coût de budget est proportionnel au ratio : ennemi fort = case plus chère à prendre
        cout_budget = max(0.3, min(1.5, ratio_force))
        return cout_budget, True

    def _resoudre_colonisation(
        self, ligne_case, colonne_case, populations, difficultes
    ):
        """Calcule le coût de conquête d'une case neutre et consomme les troupes correspondantes.

        Coloniser une case neutre "dépense" des troupes (on y installe une garnison).

        Args:
            ligne_case: Ligne de la case neutre à coloniser.
            colonne_case: Colonne de la case neutre à coloniser.
            populations: Tableau numpy des troupes (modifié en place) ou None.
            difficultes: Tableau des coûts par type de terrain ou None.

        Returns:
            Coût en budget (float), ou None si pas assez de troupes pour coloniser.
        """
        if difficultes is not None:
            type_terrain = self.tableau_terrain[ligne_case, colonne_case]
            cout_budget = float(difficultes[type_terrain])
        else:
            cout_budget = random.uniform(0.3, 1.2)

        # Coloniser consomme 10 troupes (on installe une garnison dans la nouvelle case)
        if populations is not None:
            if populations[self.index_pays] < 10.0:
                return None
            populations[self.index_pays] = max(0.0, populations[self.index_pays] - 10.0)

        return cout_budget
