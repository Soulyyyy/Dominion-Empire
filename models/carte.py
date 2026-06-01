class Point:
    """Un Point représente une case précise sur la carte.
    Il a une position et un type de terrain (eau, forêt, montagne...).
    """

    def __init__(self, position_x, position_y, type_terrain):
        # Position horizontale sur la grille de la carte
        self.position_x = position_x
        # Position verticale sur la grille de la carte
        self.position_y = position_y
        # Ce qu'il y a sur cette case : "eau", "foret", "montagne", etc.
        self.type_terrain = type_terrain


class Region:
    """Une Région est un groupe de Points qui partagent le même type de terrain.
    Ça permet de regrouper des zones entières (ex: un océan, une forêt) en un seul objet.
    """

    def __init__(self, liste_points, type_terrain_region):
        # La liste de tous les Points qui forment cette région
        self.liste_points = liste_points
        # Le type de terrain commun à toute la région
        self.type_terrain_region = type_terrain_region
