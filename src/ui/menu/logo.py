import math
from PIL import Image, ImageTk


class Logo:
    """Le logo principal du jeu, affiché en haut du menu avec un effet de flottement."""

    def __init__(self, canvas, position_x=800, position_y=20):
        """
        Args:
            canvas     : le canvas tkinter sur lequel afficher le logo
            position_x : position X du centre du logo
            position_y : position Y du bord haut du logo (avant animation de flottement)
        """
        self.canvas = canvas
        self.position_x = position_x
        # Position Y de repos (sans offset de flottement), gardée en mémoire pour l'animation
        self.y_repos = position_y
        # Angle courant dans le cycle sinusoïdal du flottement (avance à chaque tick)
        self.angle_flottement = 0
        # Amplitude du flottement en pixels (combien le logo monte et descend)
        self.amplitude_flottement = 8

        # On charge et réduit le logo (facteur 1.25 = on divise par 1.25, donc ~80% de la taille originale)
        self.logo = Image.open("./assets/img/mainlogo.png").convert("RGBA")
        facteur_reduction = 1.25
        self.logo = self.logo.resize(
            (
                int(self.logo.width // facteur_reduction),
                int(self.logo.height // facteur_reduction),
            )
        )

        # On crée une image vide pour occuper la place avant le premier appel à appliquer_alpha
        image_vide = Image.new("RGBA", self.logo.size, (0, 0, 0, 0))
        self.logo_tk = ImageTk.PhotoImage(image_vide)
        # anchor="n" = le point d'ancrage est en haut au centre de l'image
        self.logo_id = self.canvas.create_image(
            position_x, position_y, anchor="n", image=self.logo_tk
        )

        # Le flottement démarre 1 seconde après pour laisser le temps au fade-in de finir
        self.canvas.after(1000, self.hover)
        self.appliquer_alpha(255)

    def hover(self):
        """Calcule le décalage vertical et déplace le logo, puis se rappelle dans 100ms."""
        self.angle_flottement += 0.15
        # sin() donne une valeur entre -1 et 1, multipliée par l'amplitude pour obtenir les pixels
        decalage_vertical = self.amplitude_flottement * math.sin(self.angle_flottement)
        self.canvas.coords(
            self.logo_id, self.position_x, self.y_repos + decalage_vertical
        )
        self.canvas.after(100, self.hover)

    def appliquer_alpha(self, opacite):
        """Redessine le logo avec l'opacité donnée (0 = invisible, 255 = opaque)."""
        logo_copie = self.logo.copy()
        # On multiplie chaque pixel du canal alpha par (opacite / 255)
        logo_copie.putalpha(logo_copie.split()[3].point(lambda p: p * opacite // 255))
        self.logo_tk = ImageTk.PhotoImage(logo_copie)
        self.canvas.itemconfig(self.logo_id, image=self.logo_tk)
