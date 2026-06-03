"""chargeur_terrains.py — Chargement du catalogue de terrains depuis le fichier CSV.

Ce module prépare les informations des terrains sous deux formes :
- Une liste de dictionnaires lisible en Python (TERRAINS).
- Des tableaux NumPy rapides pour les calculs du jeu (COULEURS, DIFFICULTES, EST_TERRE).

Les tableaux NumPy sont indexés par l'identifiant du terrain.
Exemple : COULEURS[2] donne la couleur RGB du terrain d'identifiant 2.

Ces constantes sont calculées une seule fois au démarrage du programme,
puis réutilisées partout dans le jeu.
"""

import csv
import os

import numpy as np


CHEMIN_CSV_TERRAINS = os.path.join(
    os.path.dirname(__file__),
    "../..",
    "data",
    "terrains.csv"
)


class ChargeurTerrains:
    """Charge et prépare les données de terrain depuis le fichier CSV.

    Produit à la fois une liste de dictionnaires (pour la lecture) et des
    tableaux NumPy (pour les calculs vectorisés rapides du jeu).
    """

    def charger(self):
        """Charge tous les terrains et prépare les tableaux NumPy.

        Returns:
            Tuple (terrains, couleurs, difficultes, est_terre) :
            - terrains : liste de dictionnaires, un par type de terrain.
            - couleurs : tableau numpy (N, 3) uint8, couleur RGB de chaque terrain.
            - difficultes : tableau numpy (N,) float32, coût de conquête de chaque terrain.
            - est_terre : tableau numpy (N,) bool, True si le terrain est traversable.
        """
        terrains = self._lire_depuis_csv()

        # On trie par identifiant pour que l'indice du tableau corresponde à l'identifiant.
        # Exemple : le terrain d'id 3 sera placé à l'indice 3.
        terrains.sort(key=lambda terrain: terrain["id"])

        nombre_de_terrains = len(terrains)
        tableau_couleurs = np.zeros((nombre_de_terrains, 3), dtype=np.uint8)
        tableau_difficultes = np.zeros(nombre_de_terrains, dtype=np.float32)
        tableau_est_terre = np.zeros(nombre_de_terrains, dtype=bool)

        for terrain in terrains:
            identifiant = terrain["id"]
            tableau_couleurs[identifiant] = terrain["couleur"]
            tableau_difficultes[identifiant] = terrain["difficulte"]
            tableau_est_terre[identifiant] = terrain["est_terre"]

        return terrains, tableau_couleurs, tableau_difficultes, tableau_est_terre

    def _lire_depuis_csv(self):
        """Lit le fichier CSV et retourne la liste brute des terrains.

        Returns:
            Liste de dictionnaires, un par ligne du CSV.
        """
        terrains = []

        with open(CHEMIN_CSV_TERRAINS, newline="", encoding="utf-8") as fichier_csv:
            lecteur_csv = csv.DictReader(fichier_csv)
            for ligne in lecteur_csv:
                terrain = self._convertir_ligne(ligne)
                terrains.append(terrain)

        return terrains

    def _convertir_ligne(self, ligne_csv):
        """Convertit une ligne CSV (tout en texte) en dictionnaire typé.

        Les valeurs numériques du CSV arrivent sous forme de chaînes de caractères.
        Cette méthode les convertit vers les types Python attendus.

        Args:
            ligne_csv: Dictionnaire {nom_colonne: valeur_texte} d'une ligne du CSV.

        Returns:
            Dictionnaire avec les valeurs converties vers leurs types corrects.
        """
        couleur = (
            int(ligne_csv["couleur_r"]),
            int(ligne_csv["couleur_g"]),
            int(ligne_csv["couleur_b"]),
        )
        return {
            "id": int(ligne_csv["id"]),
            "nom": ligne_csv["nom"],
            "couleur": couleur,
            "est_terre": bool(int(ligne_csv["est_terre"])),
            "difficulte": float(ligne_csv["difficulte"]),
        }


# Chargement unique au démarrage du programme.
# Ces constantes sont importées directement par d'autres modules (map.py, map_terrain.py).
TERRAINS, COULEURS, DIFFICULTES, EST_TERRE = ChargeurTerrains().charger()