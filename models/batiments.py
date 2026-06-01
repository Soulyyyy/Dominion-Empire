class Infrastructure:
    """Classe de base pour tous les bâtiments qu'on peut construire dans le jeu.
    Chaque bâtiment a un identifiant unique, une position, et un type.
    """

    def __init__(self, identifiant, position_x, position_y, type_batiment):
        # L'id permet de retrouver ce bâtiment facilement (None si pas encore assigné)
        self.identifiant = identifiant
        # Position du bâtiment sur la carte
        self.position_x = position_x
        self.position_y = position_y
        # Le type indique ce que c'est : "ville", "usine", "port", etc.
        self.type_batiment = type_batiment


class Ville(Infrastructure):
    """Une ville peut accueillir des habitants. Plus son niveau est élevé, plus elle est grande."""

    def __init__(self, position_x, position_y, capacite_habitants, niveau_ville):
        # On passe None comme id car il sera assigné plus tard
        super().__init__(None, position_x, position_y, "ville")
        # Nombre maximum d'habitants que la ville peut contenir
        self.capacite_habitants = capacite_habitants
        # Le niveau détermine la taille et les bonus de la ville
        self.niveau_ville = niveau_ville


class Usine(Infrastructure):
    """Une usine génère des revenus grâce à ses travailleurs."""

    def __init__(self, position_x, position_y, revenus_par_tour, nombre_travailleurs, niveau_usine):
        super().__init__(None, position_x, position_y, "usine")
        # Combien d'or (ou de ressources) l'usine rapporte chaque tour
        self.revenus_par_tour = revenus_par_tour
        # Nombre de travailleurs qui font fonctionner l'usine
        self.nombre_travailleurs = nombre_travailleurs
        # Le niveau améliore la production
        self.niveau_usine = niveau_usine


class Port(Infrastructure):
    """Un port permet d'avoir des bateaux. Sans port, pas de flotte."""

    def __init__(self, position_x, position_y, liste_bateaux, niveau_port):
        super().__init__(None, position_x, position_y, "port")
        # La liste des bateaux amarrés dans ce port
        self.liste_bateaux = liste_bateaux
        # Plus le niveau est élevé, plus on peut avoir de gros bateaux
        self.niveau_port = niveau_port


class PosteDeGarde(Infrastructure):
    """Un poste de garde sert à surveiller et défendre un territoire."""

    def __init__(self, position_x, position_y, niveau_poste):
        super().__init__(None, position_x, position_y, "poste_de_garde")
        # Le niveau augmente la portée et la résistance du poste
        self.niveau_poste = niveau_poste
