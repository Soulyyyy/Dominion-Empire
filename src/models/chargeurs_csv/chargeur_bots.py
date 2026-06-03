"""chargeur_bots.py — Chargement des modèles de bots depuis le fichier CSV.

Le fichier data/bots.csv contient une liste de bots pré-définis avec leur nom,
couleur et stratégie. La classe ChargeurBots permet de charger autant de bots
que souhaité, en réutilisant les modèles en boucle si besoin.
"""

import csv
import os


CHEMIN_CSV_BOTS = os.path.join(
    os.path.dirname(__file__),
    "../..",
    "data",
    "bots.csv"
)


class ChargeurBots:
    """Charge les données de bots depuis le fichier CSV.

    Si on demande plus de bots qu'il y en a dans le fichier,
    les modèles sont réutilisés en boucle (modulo).
    """

    def charger(self, nombre_de_bots):
        """Retourne une liste de données de bots.

        Args:
            nombre_de_bots: Nombre de bots souhaités.

        Returns:
            Liste de dictionnaires, un par bot. Chaque dictionnaire contient :
            - "nom" : nom du bot (str)
            - "couleur" : tuple RGB (int, int, int)
            - "strategie" : comportement du bot (str)
        """
        modeles_disponibles = self._lire_modeles_depuis_csv()
        bots_charges = []

        for indice_bot in range(nombre_de_bots):
            # Le modulo permet de "boucler" sur les modèles si on en demande plus qu'il n'en existe
            indice_modele = indice_bot % len(modeles_disponibles)
            bots_charges.append(modeles_disponibles[indice_modele])

        return bots_charges

    def _lire_modeles_depuis_csv(self):
        """Lit et retourne tous les modèles de bots du fichier CSV.

        Un CSV (Comma-Separated Values) est un fichier texte organisé comme un tableau.
        Chaque ligne représente un bot, chaque colonne une propriété.

        Returns:
            Liste de dictionnaires, un par ligne du CSV.
        """
        modeles = []

        with open(CHEMIN_CSV_BOTS, newline="", encoding="utf-8") as fichier_csv:
            # DictReader lit chaque ligne comme un dictionnaire {nom_colonne: valeur}
            lecteur_csv = csv.DictReader(fichier_csv)

            for ligne in lecteur_csv:
                # Une couleur RGB = 3 composantes entre 0 et 255 (rouge, vert, bleu)
                couleur = (
                    int(ligne["couleur_r"]),
                    int(ligne["couleur_g"]),
                    int(ligne["couleur_b"]),
                )
                modele = {
                    "nom": ligne["nom"],
                    "couleur": couleur,
                    "strategie": ligne["strategie"],
                }
                modeles.append(modele)

        return modeles