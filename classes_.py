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
        
class Bateau():
    """Représente un bateau, une unité navale permettant de conquérir des régions côtières et d'établir des routes commerciales."""
    def __init__(self, type_bateau, x, y):
        self.type_bateau = type_bateau
        self.x = x
        self.y = y
        
class BateauMarchand(Bateau):
    """Représente un bateau marchand, une unité navale spécialisée dans le commerce, permettant d'établir des routes commerciales entre les ports et de générer des revenus pour le pays."""
    def __init__(self, x, y, origine, destination):
        super().__init__("marchand", x, y)
        self.origine = origine
        self.destination = destination
        
class BateauDeGuerre(Bateau):
    """Représente un bateau de guerre, une unité navale spécialisée dans le combat, permettant de défendre les côtes du pays et d'intercepter les bateaux marchands ennemis."""
    def __init__(self, x, y, pays):
        super().__init__("guerre", x, y)
        self.pays = pays
        
class BateauDeConquete(Bateau):
    """Représente un bateau de conquête, une unité navale spécialisée dans la conquête de régions côtières, permettant de projeter la puissance militaire du pays sur les mers et d'étendre son influence."""
    def __init__(self, x, y, pays, destination):
        super().__init__("conquete", x, y)
        self.pays = pays
        self.destination = destination
        
class Pays():
    """Représente un pays, une surface colonnisée sur la carte appartenant à une joueur."""
    def __init__(self, nom, couleur, armee, villes, usines, ports, travailleurs, surface, points, partenaires, nourriture, gold):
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
        self.nourriture = nourriture
        self.gold = gold
        
class Joueur(Pays):
    """Représente un joueur, héritant de Pays, avec des alliances possibles avec d'autres joueurs."""
    def __init__(self, nom, couleur, armee, villes, usines, ports, travailleurs, surface, points, alliances, partenaires, nourriture, gold):
        super().__init__(nom, couleur, armee, villes, usines, ports, travailleurs, surface, points, partenaires, nourriture, gold)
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
    """Représente une ville, une infrastructure conférant des avantages de travailleurs au pays."""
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
        
class PosteDeGarde(Infrastructure):
    """Représente un poste de garde, une infrastructure conférant des avantages de défense et d'armée au pays."""
    def __init__(self, x, y, niveau):
        super().__init__(x, y, "poste_de_garde")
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
        
# ============================================================
# NOTE SUR LE CAHIER DES CHARGES N°2 — ÉCARTS JUSTIFIÉS
# ============================================================
# 1. SIMULATION PASSIVE à SIMULATION INTERACTIVE
#    CDC : l'utilisateur saisit des paramètres, puis observe une simulation passive
#    de l'évolution de la population.
#    Ici : le joueur influence activement les paramètres via ses
#    décisions (construire une usine, conquérir une région, déclarer
#    une guerre). Cela rend la simulation plus engageante et
#    pédagogiquement plus riche : le joueur ressent les conséquences
#    de ses choix sur la dynamique de population.
#
# 2. COURBES GRAPHIQUES à VISUALISATION IN-GAME
#    CDC : affichage de courbes population/temps.
#    Ici : la population est visible directement sur la carte et
#    dans le HUD.
#
# 3. COMPARAISON DE SCÉNARIOS à PARTIES MULTIJOUEURS
#    CDC : comparer différents jeux de paramètres.
#    Ici : chaque joueur incarne un "scénario" différent avec sa
#    propre stratégie de gestion des ressources.
#
# 4. PARAMÈTRES INITIAUX VIA FORMULAIRE à DESIGN SIMPLIFIÉ ET DYNAMIQUE
#    CDC : l'utilisateur entre taux de natalité, mortalité, etc.
#    Ici : ces taux sont définis par le game design et modulés par
#    les infrastructures et le terrain. Cela évite une interface
#    trop technique.
#
# 5. SIMULATION SANS FIN à OBJECTIF DE VICTOIRE
#    CDC : la simulation continue indéfiniment.
#    Ici : pour ajouter une fin de jeu, la partie se termine lorsqu'un empire aura
#    conquis 80% de la surface totale de la carte (excluant les zones d'eau).
#    Donne un objectif clair et une condition de victoire.