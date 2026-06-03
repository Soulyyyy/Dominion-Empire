import tkinter as tk
import math
from ui.menu.arriere_plan import ArrierePlan
from ui.menu.logo import Logo
from ui.menu.bouton import Bouton
from ui.menu.animations import FadeIn, Sway
from ui.menu.corde import Corde

# Décalage horizontal depuis le bord du bouton pour placer les attaches des cordes
MARGE_ACCROCHE_CORDE = 30
# Longueur supplémentaire donnée à la corde pour qu'elle pende (si 0, elle serait tendue)
LONGUEUR_SUPPLEMENTAIRE_CORDE = 12
# Extension vers le bas du point d'ancrage bas (0 = juste en bas du bouton)
EXTENSION_BAS_CORDE = 0


class MenuPrincipal(tk.Frame):
    """L'écran du menu principal : logo, bouton Jouer, bouton Crédits, cordes décoratives."""

    def __init__(self, parent, cliquer_jouer, cliquer_credits):
        """
        Args:
            parent          : fenêtre parente (App)
            cliquer_jouer   : callback appelé quand le joueur clique sur Jouer
            cliquer_credits : callback appelé quand le joueur clique sur Crédits
        """
        super().__init__(parent)

        width, height = parent.W, parent.H
        # Le canvas est la zone de dessin Tkinter sur laquelle tout est placé
        self.canvas = tk.Canvas(self, width=width, height=height)
        self.canvas.place(x=0, y=0)

        # L'arrière-plan animé (GIF) et le logo apparaissent en premier
        self.arriere_plan = ArrierePlan(self.canvas, width, height)
        self.logo = Logo(self.canvas, position_x=width // 2)
        # La musique est gérée centralement depuis main.py via ui.musique
        # Le logo apparaît immédiatement (delai_ms=0), sans attendre
        FadeIn(self.canvas, self.logo.appliquer_alpha, delai_ms=0)

        self.initialiser_boutons(width, height, cliquer_jouer, cliquer_credits)
        self.gestionnaire_corde()
        

    def initialiser_boutons(self, width, height, cliquer_jouer, cliquer_credits):
        """Crée les boutons Jouer et Crédits avec leurs animations de fondu."""
        unit_y = height / 800
        centre_x = width // 2 - 150  # 150 = moitié de la largeur du bouton (300)
        
        self.bouton_jouer = Bouton(
            self.canvas,
            centre_x,
            round(400 * unit_y),
            "Jouer",
            cliquer_jouer,
            image="./assets/img/button_jouer.png",
            w=300,
            text_dx=5,
            text_dy=10,
            text_color="#181818",
        )
        self.bouton_credits = Bouton(
            self.canvas,
            centre_x,
            round(550 * unit_y),
            "Crédits",
            cliquer_credits,
            image="./assets/img/button_credits.png",
            w=300,
            text_dx=5,
            text_dy=10,
            text_color="#282828",
        )
        # Les boutons apparaissent avec un délai d'une seconde après le lancement
        FadeIn(self.canvas, self.bouton_jouer.appliquer_alpha, delai_ms=1000)
        FadeIn(self.canvas, self.bouton_credits.appliquer_alpha, delai_ms=1000)
        

    def gestionnaire_corde(self):
        """Crée les cordes décoratives et lance l'animation de balancement."""
        def creer_corde(ancrage_x, extremite_x, extremite_y):
            """Crée une corde qui pend de (ancrage_x, 0) jusqu'à (extremite_x, extremite_y).

            Args:
                ancrage_x   : position X de l'attache en haut
                extremite_x : position X de l'extrémité en bas
                extremite_y : position Y de l'extrémité en bas (doit être plus bas que 0)
            """
            # Calcule la longueur totale de la corde en fonction des points de départ et d'arrivée, plus une extension pour qu'elle pendue
            longueur_corde = (
                math.hypot(extremite_x - ancrage_x, extremite_y)
                + LONGUEUR_SUPPLEMENTAIRE_CORDE
            )

            nombre_points = int(
                longueur_corde / 4
            )  # plus la corde est longue, plus elle a de points pour être fluide
            return Corde(
                self.canvas,
                ancrage_x,
                extremite_x,
                extremite_y,
                longueur_corde,
                nb_points=nombre_points,
            )

        # Positions X des deux attaches de la corde (gauche et droite du bouton Crédits)
        accroche_gauche_x = self.bouton_credits.x + MARGE_ACCROCHE_CORDE
        accroche_droite_x = (
            self.bouton_credits.x + self.bouton_credits.w - MARGE_ACCROCHE_CORDE
        )

        # Les cordes tombent depuis le haut de l'écran jusqu'en bas du bouton Crédits
        self.corde_gauche = creer_corde(
            accroche_gauche_x,
            accroche_gauche_x,
            self.bouton_credits.y + self.bouton_credits.h + EXTENSION_BAS_CORDE,
        )
        self.corde_droite = creer_corde(
            accroche_droite_x,
            accroche_droite_x,
            self.bouton_credits.y + self.bouton_credits.h + EXTENSION_BAS_CORDE,
        )

        # Les cordes doivent passer derrière le logo pour l'effet visuel
        for corde in (self.corde_gauche, self.corde_droite):
            corde.lower_below(self.logo.logo_id)
        FadeIn(self.canvas, self.corde_gauche.appliquer_alpha)
        FadeIn(self.canvas, self.corde_droite.appliquer_alpha)

        # Lance les animations de balancement en continu (phase=1.0 pour démarrer décalé)
        Sway(
            self.canvas,
            lambda decalage_x: Sway.animer_sway(
                decalage_x,
                [self.bouton_jouer, self.bouton_credits],
                self.corde_gauche,
                self.corde_droite,
            ),
            phase=1.0,
        )
