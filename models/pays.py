class Armee:
    """L'armée d'un pays. Elle a des soldats en réserve et des unités déployées sur la carte."""

    def __init__(self, nombre_soldats_en_reserve, liste_deploiements):
        # Soldats qui ne sont pas encore sur la carte (en attente d'être envoyés)
        self.nombre_soldats_en_reserve = nombre_soldats_en_reserve
        # Liste des groupes de soldats déjà déployés sur différents territoires
        self.liste_deploiements = liste_deploiements


class Pays:
    """Un Pays est une entité contrôlée par l'IA. Il a des ressources, des bâtiments, une armée.
    Le Joueur hérite de Pays, donc tout ce qui est ici s'applique aussi au joueur.
    """

    def __init__(self, nom_pays, couleur_pays, armee_pays,
                 liste_villes, liste_usines, liste_ports,
                 nombre_travailleurs, surface_territoire,
                 nombre_points, liste_partenaires,
                 stock_nourriture, stock_or):
        # Nom affiché du pays (ex: "Empire du Nord")
        self.nom_pays = nom_pays
        # Couleur utilisée pour afficher le pays sur la carte (ex: "#FF0000")
        self.couleur_pays = couleur_pays
        # L'objet Armee qui gère les soldats du pays
        self.armee_pays = armee_pays
        # Liste des objets Ville construits dans ce pays
        self.liste_villes = liste_villes
        # Liste des objets Usine construits dans ce pays
        self.liste_usines = liste_usines
        # Liste des objets Port construits dans ce pays
        self.liste_ports = liste_ports
        # Nombre total de travailleurs disponibles dans le pays
        self.nombre_travailleurs = nombre_travailleurs
        # Surface totale du territoire contrôlé (en nombre de cases)
        self.surface_territoire = surface_territoire
        # Score actuel du pays dans la partie
        self.nombre_points = nombre_points
        # Liste des pays avec qui on a des accords commerciaux
        self.liste_partenaires = liste_partenaires
        # Stock de nourriture (si ça tombe à zéro, les soldats meurent de faim)
        self.stock_nourriture = stock_nourriture
        # Stock d'or pour payer les bâtiments et l'armée
        self.stock_or = stock_or


class Joueur(Pays):
    """Le Joueur est un Pays contrôlé par la personne devant l'écran.
    Il a tout ce qu'un Pays a, plus la possibilité de faire des alliances avec d'autres joueurs.
    """

    def __init__(self, nom_pays, couleur_pays, armee_pays,
                 liste_villes, liste_usines, liste_ports,
                 nombre_travailleurs, surface_territoire,
                 nombre_points, liste_alliances, liste_partenaires,
                 stock_nourriture, stock_or):
        # On initialise tout ce qui vient de Pays
        super().__init__(nom_pays, couleur_pays, armee_pays,
                         liste_villes, liste_usines, liste_ports,
                         nombre_travailleurs, surface_territoire,
                         nombre_points, liste_partenaires,
                         stock_nourriture, stock_or)
        # Les alliances sont des accords militaires avec d'autres joueurs (pas juste commerciaux)
        self.liste_alliances = liste_alliances

    @classmethod
    def creer(cls, nom_pays, couleur_pays):
        """Crée un joueur avec des valeurs de départ par défaut (pas de bâtiments, pas de troupes).

        C'est la façon normale de créer le joueur en début de partie :
        on n'a pas encore de bâtiments ni de troupes, tout part de zéro.
        """
        armee_vide = Armee(nombre_soldats_en_reserve=0, liste_deploiements=[])
        return cls(
            nom_pays=nom_pays,
            couleur_pays=couleur_pays,
            armee_pays=armee_vide,
            liste_villes=[],
            liste_usines=[],
            liste_ports=[],
            nombre_travailleurs=0,
            surface_territoire=0,
            nombre_points=0,
            liste_alliances=[],
            liste_partenaires=[],
            stock_nourriture=0,
            stock_or=0,
        )
