class Infrastructure:
    """Classe de base pour tous les bâtiments qu'on peut construire dans le jeu.
    Chaque bâtiment a un identifiant unique, une position, un type et un coût.
    """

    def __init__(self, identifiant, position_x, position_y, type_batiment, cout_or):
        # L'id permet de retrouver ce bâtiment facilement
        self.identifiant = identifiant

        # Position du bâtiment sur la carte
        self.position_x = position_x
        self.position_y = position_y

        # Type du bâtiment : "ville", "usine", "port", etc.
        self.type_batiment = type_batiment

        # Coût de construction en or
        self.cout_or = cout_or

        # Permet de savoir si le bâtiment a bien été construit
        self.est_construit = False

    def construire(self, or_disponible):
        """Construit l'infrastructure si le joueur a assez d'or."""

        if or_disponible >= self.cout_or:
            self.est_construit = True
            or_restant = or_disponible - self.cout_or
            return True, or_restant

        raise ValueError(
            f"Pas assez d'or pour construire {self.type_batiment}. "
            f"Coût : {self.cout_or}, or disponible : {or_disponible}"
        )

    def afficher_info(self):
        """Affiche les informations communes à toutes les infrastructures."""

        return (
            f"Type : {self.type_batiment} | "
            f"Position : ({self.position_x}, {self.position_y}) | "
            f"Coût : {self.cout_or} or | "
            f"Construit : {self.est_construit}"
        )

    def __str__(self):
        return self.afficher_info()
       


class Ville(Infrastructure):
    """Une ville peut accueillir des habitants."""

    def __init__(self, position_x, position_y, capacite_habitants, niveau_ville):
        # Coût fixe d'une ville
        cout_or = 100

        super().__init__(
            None,
            position_x,
            position_y,
            "ville",
            cout_or
        )

        # Nombre maximum d'habitants que la ville peut contenir
        self.capacite_habitants = capacite_habitants

        # Le niveau détermine la taille de la ville
        self.niveau_ville = niveau_ville

        # Production de population par tour
        self.production_population = 10

    def afficher_info(self):
        """Affiche les informations spécifiques à la ville."""

        return (
            super().afficher_info() + " | "
            f"Capacité habitants : {self.capacite_habitants} | "
            f"Niveau ville : {self.niveau_ville} | "
            f"Production population : +{self.production_population}/tour"
        )


class Usine(Infrastructure):
    """Une usine génère des revenus grâce à ses travailleurs."""

    def __init__(self, position_x, position_y, revenus_par_tour, nombre_travailleurs, niveau_usine):
        # Coût fixe d'une usine
        cout_or = 150

        super().__init__(
            None,
            position_x,
            position_y,
            "usine",
            cout_or
        )

        # Combien d'or ou de ressources l'usine rapporte chaque tour
        self.revenus_par_tour = revenus_par_tour

        # Nombre de travailleurs qui font fonctionner l'usine
        self.nombre_travailleurs = nombre_travailleurs

        # Le niveau améliore la production
        self.niveau_usine = niveau_usine

        # Type de production de l'usine
        self.type_production = "biens industriels"

        # Rendement de production
        self.rendement = 1.25

    def afficher_info(self):
        """Affiche les informations spécifiques à l'usine."""

        return (
            super().afficher_info() + " | "
            f"Revenus : +{self.revenus_par_tour}/tour | "
            f"Travailleurs : {self.nombre_travailleurs} | "
            f"Niveau usine : {self.niveau_usine} | "
            f"Production : {self.type_production} | "
            f"Rendement : x{self.rendement}"
        )

class Usine(Infrastructure):
    """Une usine génère des revenus grâce à ses travailleurs."""

    def __init__(self, position_x, position_y, revenus_par_tour, nombre_travailleurs, niveau_usine):
        # Coût fixe d'une usine
        cout_or = 150

        super().__init__(
            None,
            position_x,
            position_y,
            "usine",
            cout_or
        )

        # Combien d'or ou de ressources l'usine rapporte chaque tour
        self.revenus_par_tour = revenus_par_tour

        # Nombre de travailleurs qui font fonctionner l'usine
        self.nombre_travailleurs = nombre_travailleurs

        # Le niveau améliore la production
        self.niveau_usine = niveau_usine

        # Type de production de l'usine
        self.type_production = "biens industriels"

        # Rendement de production
        self.rendement = 1.25

    def afficher_info(self):
        """Affiche les informations spécifiques à l'usine."""

        return (
            super().afficher_info() + " | "
            f"Revenus : +{self.revenus_par_tour}/tour | "
            f"Travailleurs : {self.nombre_travailleurs} | "
            f"Niveau usine : {self.niveau_usine} | "
            f"Production : {self.type_production} | "
            f"Rendement : x{self.rendement}"
        )

class PosteDeGarde(Infrastructure):
    """Un poste de garde sert à surveiller et défendre un territoire."""

    def __init__(self, position_x, position_y, niveau_poste):
        super().__init__(None, position_x, position_y, "poste_de_garde")
        # Le niveau augmente la portée et la résistance du poste
        self.niveau_poste = niveau_poste
