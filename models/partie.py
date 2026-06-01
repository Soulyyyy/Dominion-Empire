class Partie:
    """La classe Partie contient tout ce dont on a besoin pour faire tourner une partie.
    Elle regroupe la carte du monde et la liste des joueurs.
    """

    def __init__(self, carte_du_monde, liste_joueurs):
        # L'objet carte qui contient tous les territoires et régions
        self.carte_du_monde = carte_du_monde
        # La liste de tous les joueurs qui participent à cette partie
        self.liste_joueurs = liste_joueurs
