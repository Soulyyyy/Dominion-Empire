import tkinter as tk

class Point():
    def __init__(self, x, y, terrain):
        self.x = x
        self.y = y
        self.terrain = terrain
        
class Region():
    def __init__(self, points, terrain_dominant):
        self.points = points
        self.terrain_dominant = terrain_dominant
        
class Map():
    def __init__(self, width, height, points, regions):
        self.width = width
        self.height = height
        self.points = points
        self.regions = regions
        
        
class Pays():
    def __init__(self, nom, couleur, armee, villes, usines, ports, travailleurs, surface, points):
        self.nom = nom
        self.armee = armee
        self.couleur = couleur
        self.villes = villes
        self.usines = usines
        self.ports = ports
        self.travailleurs = travailleurs
        self.surface = surface
        self.points = points
        
class Joueur(Pays):
    def __init__(self, nom, couleur, armee, villes, usines, ports, travailleurs, surface, points, alliances):
        super().__init__(nom, couleur, armee, villes, usines, ports, travailleurs, surface, points)
        self.alliances = alliances
        
class Armee():
    def __init__(self, nb_reserve, deploiements):
        self.nb_reserve = nb_reserve
        self.deploiements = deploiements
        
class Infrastructure():
    def __init__(self, inf_id, x, y, type):
        self.id = inf_id
        self.x = x
        self.y = y
        self.type = type
        
class Ville(Infrastructure):
    def __init__(self, x, y, capacite, niveau):
        super().__init__(x, y, "ville")
        self.capacite = capacite
        self.niveau = niveau
        
class Usine(Infrastructure):
    def __init__(self, x, y, revenus, travailleurs, niveau):
        super().__init__(x, y, "usine")
        self.revenus = revenus
        self.travailleurs = travailleurs
        self.niveau = niveau
        
class Port(Infrastructure):
    def __init__(self, x, y, bateaux, niveau):
        super().__init__(x, y, "port")
        self.bateaux = bateaux
        self.niveau = niveau
        
class Jeu():
    def __init__(self, map, joueurs):
        self.map = map
        self.joueurs = joueurs
        
# Interfaces TKinter:
class App(tk.Tk):
    pass

class MenuPrincipal(tk.Frame):
    pass
        
class EcranJeu(tk.Frame):
    pass

class HUD(tk.Frame):
    pass

class MenuRoue(tk.Frame):
    pass
        
# Si temps permet, ajouter un mode multijoueur en ligne:
class Serveur():
    def __init__(self, hote, port, jeu):
        self.hote = hote
        self.port = port
        self.jeu = jeu
        
class Client():
    def __init__(self, ip_serveur, port):
        self.ip_serveur = ip_serveur
        self.port = port