from random import randint
import numpy as np
from PIL import Image


def generer_fbm(hauteur, largeur):
    """Génère un terrain procédural avec un algorithme de bruit fractal (FBM = Fractional Brownian Motion).

    Le principe : on superpose plusieurs couches de bruit (octaves) de fréquences croissantes
    et d'amplitudes décroissantes, comme les détails d'un relief réel.
    Retourne (terrain, None) où terrain est une liste 2D de valeurs 0 (océan) ou 1 (terre).
    """
    # Graine aléatoire différente à chaque appel pour avoir une carte unique
    rng = np.random.default_rng(randint(0, 2**31 - 1))
    echelle_bruit = 4.0    # plus c'est grand, plus les continents sont gros
    niveau_mer = -0.1      # valeur de hauteur en dessous de laquelle c'est de l'eau
    octaves = 6            # nombre de couches de détail superposées
    persistance = 0.5      # facteur par lequel l'amplitude diminue à chaque octave

    # La carte de hauteur accumule la contribution de chaque octave
    carte_hauteur = np.zeros((hauteur, largeur), dtype=np.float64)
    amplitude = 1.0
    amplitude_totale = 0.0

    for octave in range(octaves):
        frequence = 2.0 ** octave
        # Taille de la grille de bruit pour cette octave (plus la fréquence est haute, plus la grille est grande)
        largeur_grille = max(3, int(echelle_bruit * frequence) + 3)
        hauteur_grille = max(3, int(echelle_bruit * frequence * hauteur / largeur) + 3)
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

        # Interpolation billinéaire entre les 4 coins de la cellule
        couche = (grille_bruit[indices_y, indices_x] * (1 - lissage_x) + grille_bruit[indices_y, indices_x_suivant] * lissage_x) * (1 - lissage_y) \
               + (grille_bruit[indices_y_suivant, indices_x] * (1 - lissage_x) + grille_bruit[indices_y_suivant, indices_x_suivant] * lissage_x) * lissage_y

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

    # On convertit la carte de hauteur en carte de terrain : 0 = océan, 1 = terre
    terrain = (carte_hauteur > niveau_mer).astype(np.int8).tolist()
    return terrain, None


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
    image = image.crop((decalage_gauche, decalage_haut, decalage_gauche + largeur, decalage_haut + hauteur))

    # On travaille en entiers 16 bits pour éviter les débordements lors des comparaisons
    tableau_pixels = np.array(image, dtype=np.uint8)
    tableau_pixels_entier = tableau_pixels.astype(np.int16)
    r = tableau_pixels_entier[:, :, 0]   # canal rouge
    g = tableau_pixels_entier[:, :, 1]   # canal vert
    b = tableau_pixels_entier[:, :, 2]   # canal bleu

    # Détection de chaque type de terrain par seuillage des couleurs
    # L'ordre compte : chaque masque exclut les types déjà détectés avant lui
    ocean    = (b > r + 20) & (b > g + 10) & (b > 60)
    neige    = ~ocean & (r > 190) & (g > 190) & (b > 185) & ((r + g + b) > 570)
    desert   = ~ocean & ~neige & (r > 150) & (r > g + 20) & (b < 150)
    montagne = ~ocean & ~neige & ~desert & (np.abs(r - g) < 30) & (np.abs(r - b) < 30) & (r > 100) & (r < 215)
    foret    = ~ocean & ~neige & ~desert & ~montagne & (g > r + 8) & (g > b + 12) & ((r + g + b) < 420)

    # On construit la grille de terrain (1 = plaine par défaut)
    terrain = np.ones((hauteur, largeur), dtype=np.int8)
    terrain[foret]    = 2
    terrain[desert]   = 3
    terrain[montagne] = 4
    terrain[neige]    = 5
    terrain[ocean]    = 0

    # Couleurs "plates" associées à chaque type de terrain (pour les fusionner avec la photo)
    couleurs_aplaties = np.array([
        [ 55, 115, 165],   # océan
        [180, 205, 125],   # plaine
        [ 90, 135,  55],   # forêt
        [215, 185, 140],   # désert
        [155, 145, 130],   # montagne
        [225, 235, 248],   # neige
    ], dtype=np.float32)

    # Fusion 55% photo originale + 45% couleur de terrain = l'image garde les détails réels
    # mais avec des couleurs légèrement homogénéisées par type de terrain
    couleurs_aplaties_terrain = couleurs_aplaties[terrain]
    image_rgb_affichage = np.clip(0.55 * tableau_pixels.astype(np.float32) + 0.45 * couleurs_aplaties_terrain, 0, 255).astype(np.uint8)

    return terrain.tolist(), image_rgb_affichage
