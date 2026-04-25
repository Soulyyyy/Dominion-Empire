import tkinter as tk

class Point():
    """Représente un point sur la carte avec des coordonnées et un type de terrain."""
    def __init__(self, x, y, terrain):
        self.x = x
        self.y = y
        self.terrain = terrain
        
class Region():
    """Représente une région composée de plusieurs points et d'un type de terrain dominant.
    Chaque type de terrain a une difficulté de conquête différente."""
    def __init__(self, points, type_terrain):
        self.points = points
        self.type_terrain = type_terrain
        
class Map():
    """Représente une carte composée de points et de régions."""
    def __init__(self, width, height, points):
        self.width = width
        self.height = height
        self.points = points
        
        
class Pays():
    """Représente un pays, une surface colonnisée sur la carte appartenant à une joueur."""
    def __init__(self, nom, couleur, armee, villes, usines, ports, travailleurs, surface, points, partenaires):
        self.nom = nom
        self.armee = armee
        self.couleur = couleur
        self.villes = villes
        self.usines = usines
        self.ports = ports
        self.travailleurs = travailleurs
        self.surface = surface
        self.points = points
        self.partenaires = partenaires
        
class Joueur(Pays):
    """Représente un joueur, héritant de Pays, avec des alliances possibles avec d'autres joueurs."""
    def __init__(self, nom, couleur, armee, villes, usines, ports, travailleurs, surface, points, alliances, partenaires):
        super().__init__(nom, couleur, armee, villes, usines, ports, travailleurs, surface, points, partenaires)
        self.alliances = alliances
        
class Armee():
    """Représente une armée, composée de soldats et de réserves, avec des déploiements possibles sur la carte pour conquérir des régions."""
    def __init__(self, nb_reserve, deploiements):
        self.nb_reserve = nb_reserve
        self.deploiements = deploiements
        
class Infrastructure():
    """Représente une infrastructure, des batiments conférant des avantages au pays."""
    def __init__(self, inf_id, x, y, type):
        self.id = inf_id
        self.x = x
        self.y = y
        self.type = type
        
class Ville(Infrastructure):
    """Représente une ville, une infrastructure conférant des avantages de population au pays."""
    def __init__(self, x, y, capacite, niveau):
        super().__init__(x, y, "ville")
        self.capacite = capacite
        self.niveau = niveau
        
class Usine(Infrastructure):
    """Représente une usine, une infrastructure conférant des avantages de revenus au pays."""
    def __init__(self, x, y, revenus, travailleurs, niveau):
        super().__init__(x, y, "usine")
        self.revenus = revenus
        self.travailleurs = travailleurs
        self.niveau = niveau
        
class Port(Infrastructure):
    """Représente un port, une infrastructure conférant des avantages de revenus et ouvre des possibilités de commerce au pays."""
    def __init__(self, x, y, bateaux, niveau):
        super().__init__(x, y, "port")
        self.bateaux = bateaux
        self.niveau = niveau
        
class Jeu():
    """Représente la partie en cours, avec une carte et des joueurs."""
    def __init__(self, map, joueurs):
        self.map = map
        self.joueurs = joueurs
        
# Interfaces TKinter:
class App(tk.Tk):
    """Représente l'application principale, gérant les différentes interfaces du jeu."""
    pass

class MenuPrincipal(tk.Frame):
    """Représente le menu principal de l'application (menu de sélection)."""
    pass
        
class EcranJeu(tk.Frame):
    """Représente l'affichage principal du jeu, avec la carte."""
    pass

class HUD(tk.Frame):
    """Représente l'affichage des informations du joueur et des actions disponibles."""
    pass

class MenuRoue(tk.Frame):
    """Représente un menu circulaire pour les actions du joueur à l'endroit du clic droit."""
    pass
        
# Si temps permet, ajouter un mode multijoueur en ligne:
class Serveur():
    """Représente le serveur de jeu, gérant les connexions des clients et la synchronisation du jeu.
    L'hote héberge la partie localement sur son ordinateur, tandis que les clients se connectent à lui pour participer à la partie."""
    def __init__(self, hote, port, jeu):
        self.hote = hote
        self.port = port
        self.jeu = jeu
        
class Client():
    """Représente un client de jeu, se connectant à un serveur pour participer à une partie."""
    def __init__(self, ip_serveur, port):
        self.ip_serveur = ip_serveur
        self.port = port