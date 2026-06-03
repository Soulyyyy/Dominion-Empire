import math
import numpy as np
import random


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

    ys = candidats[:, 0]
    xs = candidats[:, 1]

    voisins = np.zeros(len(candidats), dtype=np.int32)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1), (-1, -1), (-1, 1), (1, -1), (1, 1)):
        nys = np.clip(ys + dy, 0, H - 1)
        nxs = np.clip(xs + dx, 0, W - 1)
        voisins += (proprietaire[nys, nxs] == index_pays).astype(np.int32)

    # Jitter dominant (comme OpenFront) : rend la frontière irrégulière
    jitter = np.random.uniform(0, 7, len(candidats)) + 10.0
    # Infill faible : légère préférence pour les creux (factor 0→1.0, 2→0, 4→-1)
    infill_factor = np.maximum(0.0, 10.0 - voisins * 0.5)
    # Score de base : faible = dépilé en premier
    scores = jitter * infill_factor

    if cible_y >= 0:
        # Biais directionnel : pénalise le demi-cercle arrière
        ys_owned, xs_owned = np.where(masque)
        cy_c = float(np.mean(ys_owned))
        cx_c = float(np.mean(xs_owned))
        ddy = cible_y - cy_c
        ddx = cible_x - cx_c
        nrm = max(1e-9, np.hypot(ddy, ddx))
        ddy /= nrm
        ddx /= nrm
        vdy = ys - cy_c
        vdx = xs - cx_c
        dist_c = np.hypot(vdy, vdx)
        dist_c = np.where(dist_c < 1e-9, 1.0, dist_c)
        dot = (vdy * ddy + vdx * ddx) / dist_c
        # Cellules derrière : +10 → quasiment jamais choisies
        scores += np.maximum(0.0, -dot) * 10.0
    else:
        # Pas de cible : expansion omnidirectionnelle, pas de biais
        pass

    # --- Absorption instantanée ---
    # Composante connexe attaquée minuscule (≤ 12 cases = cercle rayon 2px)
    # On flood-fill depuis la première case candidate en restant dans la zone valid,
    # sans jamais traverser notre propre territoire ni l'océan.
    if len(candidats) > 0:
        seed_y, seed_x = int(candidats[0, 0]), int(candidats[0, 1])
        seed_owner = int(proprietaire[seed_y, seed_x])
        composante = []
        visited = set()
        queue = [(seed_y, seed_x)]
        trop_grand = False
        while queue and not trop_grand:
            cy2, cx2 = queue.pop()
            if (cy2, cx2) in visited:
                continue
            if cy2 < 0 or cy2 >= H or cx2 < 0 or cx2 >= W:
                continue
            owner = int(proprietaire[cy2, cx2])
            # Ne traverser que les cases du même propriétaire que le seed
            if owner != seed_owner:
                continue
            if terrain_np[cy2, cx2] == 0:
                continue
            visited.add((cy2, cx2))
            composante.append((cy2, cx2))
            if len(composante) > 12:
                trop_grand = True
                break
            for dy2, dx2 in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                queue.append((cy2 + dy2, cx2 + dx2))
        if not trop_grand:
            for zy, zx in composante:
                proprietaire[zy, zx] = index_pays
                if on_conquete is not None:
                    on_conquete(zy, zx)
            if cible_index >= 0 and populations is not None:
                if not np.any(proprietaire == cible_index):
                    populations[cible_index] = 0.0
            return

    # Tri croissant : score faible = priorité haute (style file de priorité min)
    candidats_tries = candidats[np.argsort(scores)]

    # Budget de tiles par tick : proportionnel à sqrt(troupes / seuil_min)
    # Courbe en 1/x inversée (concave) : gains rapides au début, plateau ensuite.
    # 10 troupes → ×1, 100 → ×3.2, 1000 → ×10, 10000 → ×31.6 (× vitesse de base)
    SEUIL_MIN = 1000.0
    if populations is not None:
        troupes_actuelles = max(SEUIL_MIN, float(populations[index_pays]))
        scale = math.sqrt(troupes_actuelles / SEUIL_MIN)
    else:
        scale = 1.0
    budget = float(vitesse) * scale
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

            # Pertes symétriques : chacun perd proportionnellement à la force adverse
            # ratio = defen/atk : si ennemi plus fort → attaquant perd plus, défenseur moins
            ratio = max(0.2, min(2.5, defen / max(1.0, atk)))
            perte_attaquant = ratio * 12.0          # fort défenseur → lourdes pertes attaquant
            perte_defenseur = (1.0 / ratio) * 12.0  # fort attaquant → lourdes pertes défenseur

            if populations[index_pays] - perte_attaquant < 1.0:
                break

            populations[index_pays] = max(0.0, populations[index_pays] - perte_attaquant)
            populations[cible_index] = max(0.0, populations[cible_index] - perte_defenseur)
            cout = max(0.3, min(1.5, ratio))
        else:
            cout = (float(difficultes[terrain_np[ty, tx]])
                    if difficultes is not None else random.uniform(0.3, 1.2))
            # Coloniser du territoire neutre consomme des troupes
            if populations is not None:
                if populations[index_pays] < 10.0:
                    break
                populations[index_pays] = max(0.0, populations[index_pays] - 10.0)

        depense += cout
        proprietaire[ty, tx] = index_pays
        if on_conquete is not None:
            on_conquete(ty, tx)
