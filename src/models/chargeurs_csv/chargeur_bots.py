import csv
import os


# Chemin vers le fichier CSV des bots, relatif à la racine du projet
CHEMIN_CSV_BOTS = os.path.join(os.path.dirname(__file__), "../..", "data", "bots.csv")


def charger_bots(nb_bots):
    """Charge les templates de bots depuis le fichier CSV et en retourne 'nb_bots'.

    Si le CSV contient moins de bots que demandé, on boucle (cycle) sur la liste.
    Retourne une liste de dicts avec les clés : nom, couleur, strategie.

    Exemple de dict retourné :
        {
            "nom":       "Empire du Nord",
            "couleur":   (220, 50, 47),
            "strategie": "agressif"
        }
    """
    templates = _lire_csv()
    bots = []
    for i in range(nb_bots):
        # Modulo pour boucler si on demande plus de bots que le CSV n'en contient
        template = templates[i % len(templates)]
        bots.append(template)
    return bots


def _lire_csv():
    """Lit le fichier CSV et retourne la liste brute de tous les templates disponibles."""
    templates = []
    with open(CHEMIN_CSV_BOTS, newline="", encoding="utf-8") as fichier:
        lecteur = csv.DictReader(fichier)
        for ligne in lecteur:
            template = {
                "nom":       ligne["nom"],
                "couleur":   (_int(ligne["couleur_r"]),
                              _int(ligne["couleur_g"]),
                              _int(ligne["couleur_b"])),
                "strategie": ligne["strategie"],
            }
            templates.append(template)
    return templates


def _int(valeur):
    """Convertit une valeur CSV en entier (helper pour la lisibilité)."""
    return int(valeur.strip())
