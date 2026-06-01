import numpy as np


def expansion_un_pays(index_pays, proprietaire, terrain_np, vitesse, difficultes=None):
    """Conquiert des cases neutres adjacentes pour un seul pays.

    index_pays   : index du pays à faire avancer
    proprietaire : np.ndarray (H, W) int32
    terrain_np   : np.ndarray (H, W) int8
    vitesse      : points d'expansion (cases, tenant compte du coût terrain)
    difficultes  : np.ndarray (N,) float32 ou None
    """
    """Conquiert des cases neutres adjacentes, en comblant les trous en priorité."""
    masque_pays = (proprietaire == index_pays)

    if not np.any(masque_pays):
        return

    bordure_externe = _cases_adjacentes(masque_pays)
    cibles = bordure_externe & (proprietaire == -1) & (terrain_np > 0)
    coords = np.argwhere(cibles)

    if len(coords) == 0:
        return

    # Compte le nombre de voisins appartenant à ce pays pour chaque candidate
    nb_voisins = _compter_voisins_joueur(coords, proprietaire, index_pays, terrain_np.shape)

    # Bruit exponentiel croissant avec la distance au centroïde → front irrégulier et organique.
    # Près du centroïde : faible variance → front cohérent ; loin : haute variance → bord dentelé.
    ys_j, xs_j = np.where(masque_pays)
    cy_c = float(np.mean(ys_j))
    cx_c = float(np.mean(xs_j))
    dist_centroide = np.hypot(coords[:, 0] - cy_c, coords[:, 1] - cx_c)
    bruit = np.random.exponential(scale=np.maximum(dist_centroide * 0.3, 0.5))
    bonus_trou = np.where(nb_voisins >= 4, 10.0, 0.0)
    scores = dist_centroide + bruit - bonus_trou
    ordre = np.argsort(scores)

    points_restants = float(vitesse)
    for i in ordre:
        y, x = int(coords[i, 0]), int(coords[i, 1])
        cout = float(difficultes[terrain_np[y, x]]) if difficultes is not None else 1.0
        if points_restants < cout:
            break
        proprietaire[y, x] = index_pays
        points_restants -= cout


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


def _compter_voisins_joueur(coords, proprietaire, index_pays, forme):
    """Pour chaque case dans coords, compte combien de ses 4 voisins appartiennent à index_pays."""
    H, W = forme
    nb = np.zeros(len(coords), dtype=np.int8)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        ny = coords[:, 0] + dy
        nx = coords[:, 1] + dx
        valides = (ny >= 0) & (ny < H) & (nx >= 0) & (nx < W)
        nb[valides] += (proprietaire[ny[valides], nx[valides]] == index_pays).astype(np.int8)
    return nb


def expansion_dirigee(index_pays, proprietaire, terrain_np,
                      cible_y, cible_x, vitesse,
                      difficultes=None):
    """Conquête de type vague organique, inspirée fidèlement d'OpenFront.

    Modèle OpenFront :
      - Toute la bordure est candidate (pas de filtre directionnel).
      - Score = bruit_aléatoire × facteur_terrain (pas de distance !).
        Le bruit domine → TOUT le front avance, pas juste les cases proches de la cible.
      - Une légère pondération par distance guide doucement la vague vers la cible,
        sans jamais la concentrer en coin.
      - Les trous (entourés ≥ 3 voisins) sont comblés en priorité absolue.
      - Budget = max(vitesse, frontier × 0.15) → garantit que le front entier progresse
        même avec un accumulateur faible ; plafonné à frontier × 0.5 pour ne pas sauter.
    """
    masque_pays = (proprietaire == index_pays)
    if not np.any(masque_pays):
        return False

    cible_deja_possedee = bool(proprietaire[cible_y, cible_x] == index_pays)

    bordure = _cases_adjacentes(masque_pays)
    candidats = bordure & (proprietaire == -1) & (terrain_np > 0)
    coords = np.argwhere(candidats)

    if len(coords) == 0:
        return False

    nb_voisins = _compter_voisins_joueur(coords, proprietaire, index_pays, terrain_np.shape)
    est_trou = nb_voisins >= 3  # ≥3 voisins = quasi-enclave → priorité haute

    # ---- Score OpenFront ----
    # Bruit grand (scale=12) : le front tout entier avance de façon imprévisible.
    # Facteur terrain : cases faciles conquises d'abord, reliefs plus tard (comme OpenFront).
    # Distance : terme très faible (0.06) → guide sans jamais imposer un coin.
    # Trous : malus très négatif → conquête immédiate.
    bruit = np.random.exponential(scale=12.0, size=len(coords))
    if difficultes is not None:
        cout_arr = np.array([float(difficultes[terrain_np[int(c[0]), int(c[1])]]) for c in coords])
    else:
        cout_arr = np.ones(len(coords))
    distances = np.hypot(coords[:, 0] - cible_y, coords[:, 1] - cible_x)
    bonus_trou = np.where(est_trou, -999.0, 0.0)
    scores = bruit * cout_arr + distances * 0.06 + bonus_trou

    ordre = np.argsort(scores)

    # Budget : minimum garanti à 15 % du front + plafonné à 50 % (comme OpenFront × 0.5)
    frontier_size = float(len(coords))
    vitesse_effective = max(float(vitesse), frontier_size * 0.15)
    vitesse_effective = min(vitesse_effective, frontier_size * 0.50)

    nb_conquis = 0.0
    for i in ordre:
        if nb_conquis >= vitesse_effective:
            break
        cy = int(coords[i, 0])
        cx = int(coords[i, 1])
        cout_terrain = float(cout_arr[i])
        if nb_conquis + cout_terrain > vitesse_effective:
            break
        proprietaire[cy, cx] = index_pays
        nb_conquis += cout_terrain

    if cible_deja_possedee:
        return False
    return bool(proprietaire[cible_y, cible_x] == index_pays)
