import numpy as np


def expansion_pas(proprietaire, terrain_np, nb_pays, vitesse):
    """Fait avancer d'un pas l'expansion territoriale de tous les pays.

    Chaque pays conquiert au plus 'vitesse' cases neutres adjacentes à son territoire.
    Le tableau proprietaire est modifié en place.

    proprietaire : np.ndarray (H, W) int32  — -1 = neutre, 0..nb_pays-1 = index pays
    terrain_np   : np.ndarray (H, W) int8   — 0 = eau, >0 = terre
    nb_pays      : nombre de pays dans la partie
    vitesse      : nombre maximum de cases à conquérir par pays par tick
    """
    for index_pays in range(nb_pays):
        _expansion_un_pays(index_pays, proprietaire, terrain_np, vitesse)


def _expansion_un_pays(index_pays, proprietaire, terrain_np, vitesse):
    """Conquiert au plus 'vitesse' cases neutres adjacentes au territoire d'un pays."""
    masque_pays = (proprietaire == index_pays)

    # Si ce pays n'a aucune case, rien à faire
    if not np.any(masque_pays):
        return

    # On cherche toutes les cases directement voisines du territoire du pays
    bordure_externe = _cases_adjacentes(masque_pays)

    # On garde uniquement les cases qui sont neutres ET sur de la terre
    cibles = bordure_externe & (proprietaire == -1) & (terrain_np > 0)
    ys, xs = np.where(cibles)

    if len(ys) == 0:
        return

    # On conquiert aléatoirement jusqu'à 'vitesse' cases parmi les cibles disponibles
    nb_a_conquerir = min(vitesse, len(ys))
    indices_choisis = np.random.choice(len(ys), size=nb_a_conquerir, replace=False)
    for i in indices_choisis:
        proprietaire[ys[i], xs[i]] = index_pays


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


def expansion_dirigee(index_pays, proprietaire, terrain_np,
                      cible_y, cible_x, vitesse, soldats_en_mission, cout_par_case):
    """Conquête dirigée vers un point cible, consommant des soldats à chaque case prise.

    Les cases adjacentes au territoire du joueur sont triées par distance croissante
    à la cible : on conquère d'abord les plus proches.
    L'expansion s'arrête quand les soldats sont épuisés ou qu'il n'y a plus de cases libres.

    index_pays        : index du joueur dans proprietaire
    cible_y, cible_x  : coordonnées terrain du point visé par le joueur
    vitesse           : cases maximum à conquérir par tick
    soldats_en_mission: soldats disponibles pour cette progression
    cout_par_case     : soldats consommés par case conquèrie

    Retourne le nombre de soldats restants (>= 0).
    """
    if soldats_en_mission <= 0:
        return 0

    masque_pays = (proprietaire == index_pays)
    if not np.any(masque_pays):
        return soldats_en_mission

    # Cases adjacentes libres (terre neutre uniquement)
    bordure = _cases_adjacentes(masque_pays)
    cibles = bordure & (proprietaire == -1) & (terrain_np > 0)
    coords = np.argwhere(cibles)  # shape (N, 2)

    if len(coords) == 0:
        return soldats_en_mission  # plus de place pour s'étendre

    # Tri par distance euclidienne à la cible
    distances = np.hypot(coords[:, 0] - cible_y, coords[:, 1] - cible_x)
    ordre = np.argsort(distances)

    # On conquère au plus `vitesse` cases, dans la limite des soldats disponibles
    nb_max = min(vitesse, len(ordre), soldats_en_mission // max(cout_par_case, 1))
    for i in range(nb_max):
        cy = int(coords[ordre[i], 0])
        cx = int(coords[ordre[i], 1])
        proprietaire[cy, cx] = index_pays
        soldats_en_mission -= cout_par_case

    return max(0, soldats_en_mission)
