from random import randint
import numpy as np
from PIL import Image
from models.chargeurs_csv.chargeur_terrains import COULEURS as COULEURS_TERRAINS


def generer_fbm(hauteur, largeur):
    """Génère un terrain procédural avec un algorithme de bruit fractal (FBM = Fractional Brownian Motion).

    Le principe : on superpose plusieurs couches de bruit (octaves) de fréquences croissantes
    et d'amplitudes décroissantes, comme les détails d'un relief réel.
    Retourne terrain où terrain est une liste 2D de valeurs 0 (océan) ou 1 (terre).
    """
    # Graine aléatoire différente à chaque appel pour avoir une carte unique
    seed = randint(0, 2**31 - 1)
    rng = np.random.default_rng(seed)
    echelle_bruit = 4.0  # plus c'est grand, plus les continents sont gros
    niveau_mer = 0  # valeur de hauteur en dessous de laquelle c'est de l'eau
    octaves = 10  # nombre de couches de détail superposées
    persistance = 0.5  # facteur par lequel l'amplitude diminue à chaque octave

    # La carte de hauteur accumule la contribution de chaque octave
    carte_hauteur = np.zeros((hauteur, largeur), dtype=np.float64)
    amplitude = 1.0
    amplitude_totale = 0.0

    for octave in range(octaves):
        frequence = 2.0**octave
        # Taille de la grille de bruit pour cette octave (plus la fréquence est haute, plus la grille est grande)
        largeur_grille = int(echelle_bruit * frequence) + 3
        hauteur_grille = int(echelle_bruit * frequence * hauteur / largeur) + 3
        # Valeurs aléatoires entre -1 et 1 aux coins de la grille
        grille_bruit = rng.uniform(-1.0, 1.0, (hauteur_grille, largeur_grille))

        # On crée des coordonnées continues dans la grille pour chaque pixel de l'image
        coordonnees_x = np.linspace(0, largeur_grille - 2, largeur, endpoint=False)
        coordonnees_y = np.linspace(0, hauteur_grille - 2, hauteur, endpoint=False)
        xx, yy = np.meshgrid(coordonnees_x, coordonnees_y)

        # Indices des coins gauche/haut de la cellule contenant chaque pixel
        indices_x = xx.astype(np.int32)
        indices_y = yy.astype(np.int32)
        # Fraction restante à l'intérieur de la cellule (entre 0 et 1)
        fraction_x = xx - indices_x
        fraction_y = yy - indices_y
        # Lissage de type smoothstep : 3t² - 2t³, donne une interpolation sans à-coups
        lissage_x = fraction_x * fraction_x * (3 - 2 * fraction_x)
        lissage_y = fraction_y * fraction_y * (3 - 2 * fraction_y)

        # Indices des coins droite/bas (clipés pour ne pas déborder)
        indices_x_suivant = np.minimum(indices_x + 1, largeur_grille - 1)
        indices_y_suivant = np.minimum(indices_y + 1, hauteur_grille - 1)

        # Interpolation bilinéaire entre les 4 coins de la cellule
        coin_haut_gauche = grille_bruit[indices_y, indices_x]
        coin_haut_droite = grille_bruit[indices_y, indices_x_suivant]
        coin_bas_gauche = grille_bruit[indices_y_suivant, indices_x]
        coin_bas_droite = grille_bruit[indices_y_suivant, indices_x_suivant]

        haut = coin_haut_gauche * (1 - lissage_x) + coin_haut_droite * lissage_x
        bas = coin_bas_gauche * (1 - lissage_x) + coin_bas_droite * lissage_x

        couche = haut * (1 - lissage_y) + bas * lissage_y

        carte_hauteur += couche * amplitude
        amplitude_totale += amplitude
        amplitude *= persistance

    # On normalise pour que les valeurs soient indépendantes du nombre d'octaves
    carte_hauteur /= amplitude_totale

    # On réduit la hauteur près des bords pour créer des océans tout autour (effet "continent centré")
    bord_x = np.abs(np.linspace(-1, 1, largeur))
    bord_y = np.abs(np.linspace(-1, 1, hauteur))
    grille_bord_x, grille_bord_y = np.meshgrid(bord_x, bord_y)
    carte_hauteur -= np.maximum(grille_bord_x, grille_bord_y) ** 2 * 0.25

    # On convertit la carte de hauteur en carte de terrain selon l'altitude :
    # 0=océan, 1=plaine, 2=forêt, 3=désert, 4=montagne, 5=neige
    terrain = np.zeros((hauteur, largeur), dtype=np.int8)
    terrain[carte_hauteur > niveau_mer] = 1  # plaine (basse altitude)
    terrain[carte_hauteur > 0.15] = 2  # forêt
    terrain[carte_hauteur > 0.30] = 3  # désert / hauts plateaux
    terrain[carte_hauteur > 0.45] = 4  # montagne
    terrain[carte_hauteur > 0.60] = 5  # neige (sommets)
    return terrain.tolist()


def charger_carte_reelle(chemin_image, hauteur, largeur):
    """Charge une image de carte du monde et détecte les types de terrain par analyse des couleurs.

    Retourne (terrain, image_rgb_affichage) où :
    - terrain est une liste 2D avec des indices (0=océan, 1=plaine, 2=forêt, 3=désert, 4=montagne, 5=neige)
    - image_rgb_affichage est un tableau numpy RGB fusionnant la photo originale et les couleurs de terrain
    """
    image = Image.open(chemin_image).convert("RGB")

    # On redimensionne l'image pour qu'elle couvre exactement hauteur x largeur sans bandes noires
    largeur_source, hauteur_source = image.size
    facteur_redimensionnement = max(largeur / largeur_source, hauteur / hauteur_source)
    nouvelle_largeur = max(largeur, int(largeur_source * facteur_redimensionnement))
    nouvelle_hauteur = max(hauteur, int(hauteur_source * facteur_redimensionnement))
    image = image.resize((nouvelle_largeur, nouvelle_hauteur), 1)
    # On recadre au centre pour garder la partie la plus intéressante
    decalage_gauche = (nouvelle_largeur - largeur) // 2
    decalage_haut = (nouvelle_hauteur - hauteur) // 2
    image = image.crop(
        (
            decalage_gauche,
            decalage_haut,
            decalage_gauche + largeur,
            decalage_haut + hauteur,
        )
    )

    tableau_pixels = np.array(image, dtype=np.uint8)

    # Couleurs de référence pour chaque type de terrain (issues de terrains.csv)
    # id : 0=océan, 1=plaine, 2=forêt, 3=désert, 4=montagne, 5=neige
    couleurs_ref = COULEURS_TERRAINS.astype(np.float32)

    # Classification par plus proche centroïde dans l'espace RGB :
    # chaque pixel est assigné au terrain dont la couleur de référence est la plus proche.
    # Pas de seuils, pas de cas limite — chaque pixel appartient à exactement un terrain.
    pixels_f = tableau_pixels.astype(np.float32).reshape(-1, 3)
    # Pour chaque pixel, calcule la distance euclidienne au carré vers chaque couleur de référence
    distances = np.array(
        [np.sum((pixels_f - couleur) ** 2, axis=1) for couleur in couleurs_ref]
    ).T  # forme (H*W, nb_terrains)
    # Chaque pixel prend l'indice du terrain le plus proche
    terrain = distances.argmin(axis=1).astype(np.int8).reshape(hauteur, largeur)

    # Fusion 55% photo originale + 45% couleur de terrain pour garder les détails visuels
    couleurs_aplaties_terrain = couleurs_ref[terrain]
    image_rgb_affichage = np.clip(
        0.55 * tableau_pixels.astype(np.float32) + 0.45 * couleurs_aplaties_terrain,
        0,
        255,
    ).astype(np.uint8)

    return terrain.tolist(), image_rgb_affichage
