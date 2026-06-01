class Bateau:
    """Classe de base pour tous les bateaux du jeu.
    Chaque bateau a un type (marchand, guerre...) et une position sur la carte.
    """

    def __init__(self, type_bateau, position_x, position_y):
        # Le type sert à savoir ce que fait le bateau (marchand, guerre, conquête)
        self.type_bateau = type_bateau
        # Position du bateau sur la carte (en cases ou en pixels selon la carte)
        self.position_x = position_x
        self.position_y = position_y


class BateauMarchand(Bateau):
    """Un bateau marchand transporte des ressources d'un pays à un autre.
    Il hérite de Bateau, donc il a aussi une position et un type.
    """

    def __init__(self, position_x, position_y, pays_origine, pays_destination):
        # On appelle le __init__ de Bateau avec le type "marchand"
        super().__init__("marchand", position_x, position_y)
        # Le pays depuis lequel le bateau est parti
        self.pays_origine = pays_origine
        # Le pays vers lequel le bateau se dirige
        self.pays_destination = pays_destination


class BateauDeGuerre(Bateau):
    """Un bateau de guerre protège ou attaque. Il appartient à un pays."""

    def __init__(self, position_x, position_y, pays_proprietaire):
        super().__init__("guerre", position_x, position_y)
        # Le pays auquel appartient ce bateau de guerre
        self.pays_proprietaire = pays_proprietaire


class BateauDeConquete(Bateau):
    """Un bateau de conquête est envoyé pour envahir un territoire.
    Il a un pays d'origine et une destination à conquérir.
    """

    def __init__(self, position_x, position_y, pays_envahisseur, territoire_cible):
        super().__init__("conquete", position_x, position_y)
        # Le pays qui envoie ce bateau
        self.pays_envahisseur = pays_envahisseur
        # Le territoire que ce bateau cherche à conquérir
        self.territoire_cible = territoire_cible
