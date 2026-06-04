"""map_terrain.py — Génération et chargement des cartes de terrain.

Ce module fournit la classe GenerateurTerrain qui propose deux modes de création de carte :
- Terrain procédural : généré aléatoirement avec un algorithme de bruit fractal (FBM).
- Carte réelle : chargée depuis une image de carte du monde.

Dans les deux cas, le résultat est une grille 2D de types de terrain :
0=océan, 1=plaine, 2=forêt, 3=désert, 4=montagne, 5=neige.
"""

from random import randint
import numpy as np
from PIL import Image
from models.chargeurs_csv.chargeur_terrains import COULEURS as COULEURS_TERRAINS


class GenerateurTerrain:
    """Crée les données de terrain pour la carte de jeu.

    Deux méthodes disponibles :
    - generer_fbm : terrain procédural (aléatoire, différent à chaque partie).
    - charger_carte_reelle : terrain basé sur une vraie photo de carte du monde.
    """

    def generer_fbm(self, hauteur, largeur):
        """Génère un terrain procédural avec un algorithme FBM (Fractional Brownian Motion).

        FBM = superposition de plusieurs couches de bruit (octaves) à des fréquences croissantes
        et des amplitudes décroissantes. C'est la même technique utilisée dans des jeux comme
        Minecraft pour générer les reliefs de manière organique.

        Retourne une grille 2D où chaque valeur représente un type de terrain :
        0=océan, 1=plaine, 2=forêt, 3=désert, 4=montagne, 5=neige.

        Args:
            hauteur: Nombre de lignes de la grille.
            largeur: Nombre de colonnes de la grille.

        Returns:
            Liste Python 2D (hauteur x largeur) d'entiers représentant les types de terrain.
        """
        # Graine aléatoire différente à chaque appel pour avoir une carte unique
        seed = randint(0, 2**31 - 1)
        rng = np.random.default_rng(seed)
        echelle_bruit = 4.0  # plus c'est grand, plus les continents sont gros
        niveau_mer = 0  # valeur de hauteur en dessous de laquelle c'est de l'eau
        nombre_octaves = 10  # nombre de couches de détail superposées
        persistance = 0.5  # facteur par lequel l'amplitude diminue à chaque octave

        # La carte de hauteur accumule la contribution de chaque octave
        carte_hauteur = np.zeros((hauteur, largeur), dtype=np.float64)
        amplitude_courante = 1.0
        amplitude_totale = 0.0

        for numero_octave in range(nombre_octaves):
            frequence = 2.0**numero_octave
            # Plus la fréquence est haute, plus la grille de bruit est grande (plus de détails)
            largeur_grille = int(echelle_bruit * frequence) + 3
            hauteur_grille = int(echelle_bruit * frequence * hauteur / largeur) + 3
            # Valeurs aléatoires entre -1 et 1 aux "coins" de la grille
            grille_bruit = rng.uniform(-1.0, 1.0, (hauteur_grille, largeur_grille))

            # Coordonnées continues de chaque pixel dans la grille de bruit
            coordonnees_colonne = np.linspace(
                0, largeur_grille - 2, largeur, endpoint=False
            )
            coordonnees_ligne = np.linspace(
                0, hauteur_grille - 2, hauteur, endpoint=False
            )
            # Duplication pour avoir des grilles 2D de coordonnées (hauteur x largeur) au lieu de 1D
            # Grille colonne contient la coordonnée de colonne de bruit pour chaque pixel, idem pour ligne
            grille_colonnes, grille_lignes = np.meshgrid(
                coordonnees_colonne, coordonnees_ligne
            )

            # Indices des coins supérieur-gauche de la cellule contenant chaque pixel
            indices_colonne = grille_colonnes.astype(np.int32)
            indices_ligne = grille_lignes.astype(np.int32)

            # Fraction restante à l'intérieur de la cellule (entre 0 et 1)
            fraction_colonne = grille_colonnes - indices_colonne
            fraction_ligne = grille_lignes - indices_ligne

            # Lissage de type smoothstep : 3t² - 2t³
            # Donne une interpolation sans à-coups (les valeurs s'enchaînent doucement)
            lissage_colonne = (
                fraction_colonne * fraction_colonne * (3 - 2 * fraction_colonne)
            )
            lissage_ligne = fraction_ligne * fraction_ligne * (3 - 2 * fraction_ligne)

            # Indices des coins inférieur-droite (clampés pour ne pas dépasser la grille)
            indices_colonne_suivante = np.minimum(
                indices_colonne + 1, largeur_grille - 1
            )
            indices_ligne_suivante = np.minimum(indices_ligne + 1, hauteur_grille - 1)

            # Interpolation bilinéaire entre les 4 coins de la cellule
            coin_haut_gauche = grille_bruit[indices_ligne, indices_colonne]
            coin_haut_droite = grille_bruit[indices_ligne, indices_colonne_suivante]
            coin_bas_gauche = grille_bruit[indices_ligne_suivante, indices_colonne]
            coin_bas_droite = grille_bruit[
                indices_ligne_suivante, indices_colonne_suivante
            ]

            valeurs_haut = (
                coin_haut_gauche * (1 - lissage_colonne)
                + coin_haut_droite * lissage_colonne
            )
            valeurs_bas = (
                coin_bas_gauche * (1 - lissage_colonne)
                + coin_bas_droite * lissage_colonne
            )
            couche_octave = (
                valeurs_haut * (1 - lissage_ligne) + valeurs_bas * lissage_ligne
            )

            carte_hauteur += couche_octave * amplitude_courante
            amplitude_totale += amplitude_courante
            amplitude_courante *= persistance

        # Normalisation pour que les valeurs soient indépendantes du nombre d'octaves
        carte_hauteur /= amplitude_totale

        # Réduction de la hauteur près des bords : crée des océans tout autour ("effet île")
        gradient_bord_colonne = np.abs(np.linspace(-1, 1, largeur))
        gradient_bord_ligne = np.abs(np.linspace(-1, 1, hauteur))
        grille_gradient_colonne, grille_gradient_ligne = np.meshgrid(
            gradient_bord_colonne, gradient_bord_ligne
        )
        # np.maximum : prend le gradient le plus fort (bord horizontal ou vertical)
        carte_hauteur -= (
            np.maximum(grille_gradient_colonne, grille_gradient_ligne) ** 2 * 0.25
        )

        # Conversion de la carte de hauteur en types de terrain par seuils d'altitude
        grille_terrain = np.zeros((hauteur, largeur), dtype=np.int8)
        grille_terrain[carte_hauteur > niveau_mer] = 1  # plaine (altitude basse)
        grille_terrain[carte_hauteur > 0.15] = 2  # forêt
        grille_terrain[carte_hauteur > 0.30] = 3  # désert / hauts plateaux
        grille_terrain[carte_hauteur > 0.45] = 4  # montagne
        grille_terrain[carte_hauteur > 0.60] = 5  # neige (sommets)

        return grille_terrain.tolist()

    def charger_carte_reelle(self, chemin_image, hauteur, largeur):
        """Charge une photo de carte du monde et détecte les types de terrain par couleur.

        Méthode : classification par "plus proche voisin" dans l'espace RGB.
        Chaque pixel est assigné au terrain dont la couleur de référence est la plus proche.

        Args:
            chemin_image: Chemin vers le fichier image (JPG, PNG...).
            hauteur: Nombre de lignes de la grille résultante.
            largeur: Nombre de colonnes de la grille résultante.

        Returns:
            Tuple (grille_terrain, image_rgb_affichage) :
            - grille_terrain : liste Python 2D des types de terrain.
            - image_rgb_affichage : tableau numpy RGB fusionnant photo originale et couleurs de terrain.
        """
        image_source = Image.open(chemin_image).convert("RGB")

        # Redimensionnement avec recadrage centré pour remplir exactement la grille sans bandes noires
        largeur_source, hauteur_source = image_source.size
        facteur = max(largeur / largeur_source, hauteur / hauteur_source)
        nouvelle_largeur = max(largeur, int(largeur_source * facteur))
        nouvelle_hauteur = max(hauteur, int(hauteur_source * facteur))
        image_source = image_source.resize((nouvelle_largeur, nouvelle_hauteur), 1)

        decalage_gauche = (nouvelle_largeur - largeur) // 2
        decalage_haut = (nouvelle_hauteur - hauteur) // 2
        image_source = image_source.crop(
            (
                decalage_gauche,
                decalage_haut,
                decalage_gauche + largeur,
                decalage_haut + hauteur,
            )
        )

        tableau_pixels = np.array(image_source, dtype=np.uint8)

        # Couleurs de référence pour chaque type de terrain (0=océan, 1=plaine, ..., 5=neige)
        couleurs_reference = COULEURS_TERRAINS.astype(np.float32)

        # Pour chaque pixel, on calcule la distance euclidienne vers chaque couleur de référence.
        # "euclidienne" = distance en ligne droite dans l'espace 3D (rouge, vert, bleu).
        pixels_aplatis = tableau_pixels.astype(np.float32).reshape(-1, 3)
        distances_a_chaque_terrain = np.array(
            [
                np.sum((pixels_aplatis - couleur) ** 2, axis=1)
                for couleur in couleurs_reference
            ]
        ).T  # forme résultante : (nombre_pixels, nombre_terrains)

        # Chaque pixel prend l'identifiant du terrain le plus proche (argmin = index du minimum)
        grille_terrain = (
            distances_a_chaque_terrain.argmin(axis=1)
            .astype(np.int8)
            .reshape(hauteur, largeur)
        )

        # Fusion visuelle : 55% photo originale + 45% couleur de terrain
        # Garde les détails visuels de la photo tout en indiquant les types de terrain
        couleurs_terrain_aplaties = couleurs_reference[grille_terrain]
        image_rgb_affichage = np.clip(
            0.55 * tableau_pixels.astype(np.float32) + 0.45 * couleurs_terrain_aplaties,
            0,
            255,
        ).astype(np.uint8)

        return grille_terrain.tolist(), image_rgb_affichage
