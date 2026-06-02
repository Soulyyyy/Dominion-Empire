"""moteur_expansion.py — Expansion territoriale simple et organique."""

import numpy as np


# -----------------------------------------------------------------------
# API publique
# -----------------------------------------------------------------------

def reinitialiser_files():
    """Compat : plus d'état persistant, ne fait rien."""
    pass


def expansion_un_pays(index_pays, proprietaire, terrain_np, vitesse,
                      difficultes=None, on_conquete=None):
    """Expansion omnidirectionnelle vers les cases neutres voisines."""
    _expand(index_pays, proprietaire, terrain_np, vitesse,
            -1, -1, -1, difficultes, None, on_conquete)


def expansion_dirigee(index_pays, proprietaire, terrain_np,
                      cible_y, cible_x, vitesse,
                      difficultes=None, populations=None, on_conquete=None):
    """Expansion/invasion dirigée vers (cible_y, cible_x).

    Retourne True quand la case cible vient d'être conquise ce tick.
    """
    raw = int(proprietaire[cible_y, cible_x])
    if raw == index_pays:
        return False

    cible_index = raw if (raw >= 0 and populations is not None) else -1

    already = (proprietaire[cible_y, cible_x] == index_pays)
    _expand(index_pays, proprietaire, terrain_np, vitesse,
            cible_y, cible_x, cible_index, difficultes, populations, on_conquete)
    return not already and bool(proprietaire[cible_y, cible_x] == index_pays)


# -----------------------------------------------------------------------
# Moteur interne
# -----------------------------------------------------------------------

def _expand(index_pays, proprietaire, terrain_np, vitesse,
            cible_y, cible_x, cible_index, difficultes, populations, on_conquete):
    H, W = terrain_np.shape
    masque = (proprietaire == index_pays)
    if not np.any(masque):
        return

    # Front : cases adjacentes à notre territoire
    adj = np.zeros((H, W), dtype=bool)
    adj[:-1, :] |= masque[1:,  :]
    adj[1:,  :] |= masque[:-1, :]
    adj[:, :-1] |= masque[:, 1:]
    adj[:,  1:] |= masque[:, :-1]
    adj &= ~masque

    # Filtrer : neutres (+ ennemi-cible si invasion), terrain non-océan
    if cible_index >= 0:
        valid = (proprietaire == -1) | (proprietaire == cible_index)
    else:
        valid = (proprietaire == -1)

    candidats = np.argwhere(adj & valid & (terrain_np > 0))
    if len(candidats) == 0:
        return

    # Score vectorisé :
    #   voisins² → les creux (3-4 voisins) se remplissent toujours avant le front (1 voisin)
    #   biais circulaire → on préfère les cases proches du rayon-cible (cercle ideal)
    #   bruit ∝ (4 - voisins) → le centre est ordonné, les bords sont aléatoires
    ys = candidats[:, 0]
    xs = candidats[:, 1]

    voisins = np.zeros(len(candidats), dtype=np.int32)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nys = np.clip(ys + dy, 0, H - 1)
        nxs = np.clip(xs + dx, 0, W - 1)
        voisins += (proprietaire[nys, nxs] == index_pays).astype(np.int32)

    # Bruit d'autant plus fort que la case est isolée (vraie frontière)
    bruit = np.random.random(len(candidats)) * (4 - voisins) * 0.5

    if cible_y >= 0:
        # Expansion dirigée : biais vers la cible, pas de biais circulaire
        biais = np.hypot(ys - cible_y, xs - cible_x) * 0.03
    else:
        # Expansion neutre : biais circulaire depuis le centroide du territoire
        ys_owned, xs_owned = np.where(masque)
        cy_c = float(np.mean(ys_owned))
        cx_c = float(np.mean(xs_owned))
        r_cible = np.sqrt(len(ys_owned) / np.pi)   # rayon du cercle equivalent
        dist = np.hypot(ys - cy_c, xs - cx_c)
        # Penalise les cases trop loin ou trop proches du rayon ideal
        biais = np.abs(dist - r_cible) * 0.18

    scores = -(voisins.astype(np.float32) ** 2) + bruit + biais
    candidats_tries = candidats[np.argsort(scores)]

    budget = float(vitesse)
    depense = 0.0

    # Pré-calcul unique du nombre de cases de l'ennemi (évite un O(H×W) par case)
    nb_cases_ennemi = (int(np.count_nonzero(proprietaire == cible_index))
                       if cible_index >= 0 else 1)

    for c in candidats_tries:
        if depense >= budget:
            break

        ty, tx = int(c[0]), int(c[1])
        tile_owner = int(proprietaire[ty, tx])

        if tile_owner == index_pays:
            continue

        is_enemy = (cible_index >= 0 and tile_owner == cible_index)

        # Combat (case ennemie)
        if is_enemy and populations is not None:
            atk = float(populations[index_pays])
            defen = float(populations[cible_index])
            if atk < 1.0:
                break

            ratio = max(0.2, min(2.5, defen / max(1.0, atk)))
            perte_attaquant = ratio * 12.0
            perte_defenseur = max(1.0, defen / max(1, nb_cases_ennemi))

            if populations[index_pays] - perte_attaquant < 1.0:
                break

            populations[index_pays] = max(0.0, populations[index_pays] - perte_attaquant)
            populations[cible_index] = max(0.0, populations[cible_index] - perte_defenseur)
            cout = max(0.3, min(1.5, ratio))
        else:
            cout = (float(difficultes[terrain_np[ty, tx]])
                    if difficultes is not None else 1.0)

        depense += cout
        proprietaire[ty, tx] = index_pays
        if on_conquete is not None:
            on_conquete(ty, tx)
