import math


class Corde:
    """Corde décorative dessinée sur un canvas Tkinter avec un effet de gradient et de rayures.

    La corde suit une courbe de Bézier quadratique entre deux points, avec un effet de
    pendaison (flèche) calculé à partir de sa longueur et de la distance entre ses extrémités.
    """

    # Chaque couche est une ligne plus ou moins large avec une couleur différente,
    # superposées pour simuler un gradient (du plus sombre au plus clair)
    COUCHES_GRADIENT = [
        ("#000000", +4),  # couche la plus épaisse et la plus sombre (ombre)
        ("#2E1A0E", +2),  # brun très foncé
        ("#7A3B1E", 0),  # brun moyen (couleur de base)
        ("#B5651D", -2),  # brun clair
        ("#D4956A", -4),  # reflet le plus clair (highlight)
    ]

    COULEUR_RAYURE = "#1A0A04"  # couleur des rayures diagonales tressées
    PAS_RAYURE = 3  # on place une rayure tous les 3 points de la courbe
    EPAISSEUR_RAYURE = 2  # épaisseur de chaque rayure en pixels
    INCLINAISON_RAYURE = (
        0.55  # facteur d'inclinaison des rayures par rapport à la tangente
    )

    def __init__(
        self, canvas, ancrage_x, bx_repos, by_repos, longueur, nb_points=50, epaisseur=5
    ):
        """
        Args:
            canvas    : le canvas tkinter sur lequel dessiner la corde
            ancrage_x : position X du point d'attache en haut (fixe, ne bouge pas)
            bx_repos  : position X de repos de l'extrémité basse
            by_repos  : position Y de repos de l'extrémité basse
            longueur  : longueur totale de la corde (détermine la courbure)
            nb_points : nombre de points qui composent la courbe de Bézier
            epaisseur : épaisseur de base de la corde en pixels
        """
        self.canvas = canvas
        # Point d'attache haut de la corde (fixe, ne bouge pas)
        self.ancrage_x = ancrage_x
        # Position de repos de l'extrémité basse (avant balancement)
        self.bx_repos = bx_repos
        self.by_repos = by_repos
        self.longueur = longueur
        self.epaisseur = epaisseur
        # Nombre de points qui composent la courbe (plus = plus lisse, mais plus lent)
        self.nb_points = nb_points

        # On crée les 4 premières couches du gradient (lignes de fond)
        self.couches_fond = []
        for couleur, delta_epaisseur in self.COUCHES_GRADIENT[:4]:
            epaisseur_couche = max(1, epaisseur + delta_epaisseur)
            identifiant_ligne = canvas.create_line(
                0,
                0,
                1,
                1,
                fill=couleur,
                width=epaisseur_couche,
                smooth=True,
                capstyle="round",
                joinstyle="round",
            )
            self.couches_fond.append(identifiant_ligne)

        # On crée les lignes de rayures diagonales (effet tressé)
        nombre_rayures = nb_points // self.PAS_RAYURE
        self.rayures = []
        for _ in range(nombre_rayures):
            identifiant_rayure = canvas.create_line(
                0,
                0,
                1,
                1,
                fill=self.COULEUR_RAYURE,
                width=self.EPAISSEUR_RAYURE,
                capstyle="round",
            )
            self.rayures.append(identifiant_rayure)

        # La 5ème couche est le reflet clair, dessiné par-dessus tout le reste
        couleur_highlight, delta_epaisseur_highlight = self.COUCHES_GRADIENT[4]
        epaisseur_highlight = max(1, epaisseur + delta_epaisseur_highlight)
        self.highlight = canvas.create_line(
            0,
            0,
            1,
            1,
            fill=couleur_highlight,
            width=epaisseur_highlight,
            smooth=True,
            capstyle="round",
            joinstyle="round",
        )

        # Premier rendu (sans balancement) et invisible au départ
        self.update(0.0)
        self.appliquer_alpha(0)

    def appliquer_alpha(self, opacite):
        """Simule la transparence via des motifs stipple de Tkinter (0 = caché, 255 = plein).

        Tkinter ne supporte pas la vraie transparence sur les lignes,
        on utilise des motifs de pointillés pour simuler différents niveaux.
        """
        if opacite <= 0:
            etat_visibilite, motif = "hidden", ""
        elif opacite < 64:
            etat_visibilite, motif = "normal", "gray12"
        elif opacite < 128:
            etat_visibilite, motif = "normal", "gray25"
        elif opacite < 192:
            etat_visibilite, motif = "normal", "gray50"
        elif opacite < 255:
            etat_visibilite, motif = "normal", "gray75"
        else:
            etat_visibilite, motif = "normal", ""
        for identifiant in self.couches_fond + self.rayures + [self.highlight]:
            self.canvas.itemconfig(identifiant, state=etat_visibilite, stipple=motif)

    def lower_below(self, canvas_item_id):
        """Place toutes les lignes de la corde derrière l'élément canvas donné.

        Args:
            canvas_item_id : identifiant de l'élément canvas devant lequel la corde doit passer
        """
        for identifiant in self.couches_fond:
            self.canvas.tag_lower(identifiant, canvas_item_id)
        for identifiant in self.rayures:
            self.canvas.tag_lower(identifiant, canvas_item_id)
        self.canvas.tag_lower(self.highlight, canvas_item_id)

    @staticmethod
    def bezier(t, p0, p1, p2):
        """Calcule un point sur une courbe de Bézier quadratique.

        t est un paramètre entre 0 (début) et 1 (fin).
        p0 est le point de départ, p1 le point de contrôle, p2 le point d'arrivée.
        """
        x = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t**2 * p2[0]
        y = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t**2 * p2[1]
        return x, y

    def update(self, decalage_x):
        """Recalcule et redessine la corde avec l'extrémité basse décalée de decalage_x pixels."""
        # Position de l'extrémité basse après balancement
        extremite_x = self.bx_repos + decalage_x
        extremite_y = self.by_repos

        # La "flèche" (droop) est la courbure vers le bas due au poids de la corde.
        # Plus la corde est longue par rapport à la distance directe, plus elle pend.
        distance_directe = math.hypot(extremite_x - self.ancrage_x, extremite_y)
        mou = max(0.0, self.longueur - distance_directe)
        fleche = math.sqrt(mou * self.longueur / 8)

        # Les trois points de la courbe de Bézier :
        # p0 = accroche en haut, p1 = point de contrôle au milieu (abaissé par la flèche), p2 = extrémité basse
        p0 = (self.ancrage_x, 0)
        p1 = ((self.ancrage_x + extremite_x) / 2, extremite_y / 2 + fleche)
        p2 = (extremite_x, extremite_y)

        nombre_points = self.nb_points
        pas_parametrique = 1.0 / (nombre_points - 1)
        # On calcule la position de chaque point le long de la courbe
        points = [
            self.bezier(indice * pas_parametrique, p0, p1, p2)
            for indice in range(nombre_points)
        ]

        # Tkinter attend une liste plate [x0, y0, x1, y1, ...] pour les coordonnées d'une ligne
        coordonnees_aplaties = [coordonnee for point in points for coordonnee in point]
        for identifiant in self.couches_fond:
            self.canvas.coords(identifiant, *coordonnees_aplaties)
        self.canvas.coords(self.highlight, *coordonnees_aplaties)

        demi_epaisseur = self.epaisseur / 2 + 1
        inclinaison = self.INCLINAISON_RAYURE
        pas_rayure = self.PAS_RAYURE

        for indice_rayure, identifiant_rayure in enumerate(self.rayures):
            indice_point = indice_rayure * pas_rayure
            if indice_point >= nombre_points:
                # Si on dépasse le nombre de points disponibles, on cache la rayure
                self.canvas.coords(identifiant_rayure, 0, 0, 0, 0)
                continue

            px, py = points[indice_point]

            # On calcule la tangente à la courbe en ce point (direction locale de la corde)
            indice_precedent = max(0, indice_point - 2)
            indice_suivant = min(nombre_points - 1, indice_point + 2)
            delta_tangente_x = points[indice_suivant][0] - points[indice_precedent][0]
            delta_tangente_y = points[indice_suivant][1] - points[indice_precedent][1]
            norme_tangente = math.hypot(delta_tangente_x, delta_tangente_y) or 1.0
            # Vecteur tangente normalisé (longueur = 1)
            tangente_x = delta_tangente_x / norme_tangente
            tangente_y = delta_tangente_y / norme_tangente
            # Vecteur normal (perpendiculaire à la tangente, pour aller de gauche à droite de la corde)
            normale_x = -tangente_y
            normale_y = tangente_x

            # Les deux extrémités de la rayure, légèrement inclinées dans la direction de la tangente
            x1 = round(
                px
                - normale_x * demi_epaisseur
                - tangente_x * demi_epaisseur * inclinaison
            )
            y1 = round(
                py
                - normale_y * demi_epaisseur
                - tangente_y * demi_epaisseur * inclinaison
            )
            x2 = round(
                px
                + normale_x * demi_epaisseur
                + tangente_x * demi_epaisseur * inclinaison
            )
            y2 = round(
                py
                + normale_y * demi_epaisseur
                + tangente_y * demi_epaisseur * inclinaison
            )

            self.canvas.coords(identifiant_rayure, x1, y1, x2, y2)
