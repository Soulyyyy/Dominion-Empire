def resoudre_combat_case(soldats_attaquants, defense_par_case):
    """
    Résout un combat très simple pour une seule case ennemie.

    soldats_attaquants : soldats disponibles pour l'attaque
    defense_par_case   : force défensive fixe d'une case ennemie

    Retourne :
    - True si l'attaquant gagne
    - False sinon
    - le nombre de soldats restants après combat
    """

    if soldats_attaquants > defense_par_case:
        soldats_attaquants -= defense_par_case
        return True, soldats_attaquants
    else:
        # Les soldats attaquants sont détruits ou insuffisants
        return False, 0
    
    import numpy as np
def _cases_adjacentes(masque):
    """Retourne un masque booléen des cases voisines (haut/bas/gauche/droite) du masque donné.

    Les cases du masque lui-même ne sont PAS incluses dans le résultat.
    Les bords de la grille sont gérés proprement (pas de débordement).

    masque : np.ndarray (H, W) bool
    """
    adjacents = np.zeros_like(masque, dtype=bool)

    # Chaque case voit ses quatre voisins directs
    adjacents[:-1, :] |= masque[1:,  :]   # voisin du dessus  (ligne y voit y+1)
    adjacents[1:,  :] |= masque[:-1, :]   # voisin du dessous (ligne y voit y-1)
    adjacents[:,  :-1] |= masque[:, 1:]   # voisin de gauche  (colonne x voit x+1)
    adjacents[:,  1:]  |= masque[:, :-1]  # voisin de droite  (colonne x voit x-1)

    # On retire les cases qui appartiennent déjà au pays
    adjacents &= ~masque
    return adjacents
   
import numpy as np
def expansion_dirigee_avec_combat(index_pays, proprietaire, terrain_np,
                                  cible_y, cible_x, vitesse,
                                  soldats_en_mission,
                                  cout_par_case,
                                  defense_par_case):
    """
    Conquête dirigée vers un point cible, avec combat si on touche un territoire ennemi.

    Règle :
    - case neutre : coût normal `cout_par_case`
    - case ennemie : combat contre une défense fixe `defense_par_case`
    - si l'attaquant gagne, la case devient à lui
    - si l'attaquant perd, l'expansion s'arrête

    proprietaire :
        -1 = neutre
         0, 1, 2... = index des pays

    terrain_np :
         0 = eau
        >0 = terre
    """

    if soldats_en_mission <= 0:
        return 0

    masque_pays = (proprietaire == index_pays)

    if not np.any(masque_pays):
        return soldats_en_mission

    # Cases adjacentes au territoire actuel du pays
    bordure = _cases_adjacentes(masque_pays)

    # On ne peut viser que des cases de terre
    cibles = bordure & (terrain_np > 0)

    coords = np.argwhere(cibles)

    if len(coords) == 0:
        return soldats_en_mission

    # On trie les cases candidates par distance à la cible choisie
    distances = np.hypot(coords[:, 0] - cible_y, coords[:, 1] - cible_x)
    ordre = np.argsort(distances)

    nb_cases_traitees = 0

    for indice in ordre:
        if nb_cases_traitees >= vitesse:
            break

        cy = int(coords[indice, 0])
        cx = int(coords[indice, 1])

        proprietaire_case = proprietaire[cy, cx]

        # Cas 1 : la case appartient déjà au pays
        # Normalement ça ne devrait pas arriver car _cases_adjacentes enlève le masque,
        # mais on garde cette sécurité.
        if proprietaire_case == index_pays:
            continue

        # Cas 2 : case neutre
        if proprietaire_case == -1:
            if soldats_en_mission >= cout_par_case:
                proprietaire[cy, cx] = index_pays
                soldats_en_mission -= cout_par_case
                nb_cases_traitees += 1
            else:
                break

        # Cas 3 : case ennemie
        else:
            victoire, soldats_en_mission = resoudre_combat_case(
                soldats_attaquants=soldats_en_mission,
                defense_par_case=defense_par_case
            )

            nb_cases_traitees += 1

            if victoire:
                proprietaire[cy, cx] = index_pays
            else:
                # Si on perd un combat, on arrête l'expansion
                break

    return max(0, soldats_en_mission)