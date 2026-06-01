import tkinter as tk
import math
from ui.arriere_plan import ArrierePlan
from ui.logo import Logo
from ui.bouton import Bouton
from ui.animations import FadeIn, Sway
from ui.corde import Corde

# Position Y fixe depuis laquelle les cordes partent (tout en haut de l'écran)
ACCROCHE_Y = 5
# Décalage horizontal depuis le bord du bouton pour placer les attaches des cordes
MARGE_ACCROCHE_CORDE = 30
# Longueur supplémentaire donnée à la corde pour qu'elle pende (si 0, elle serait tendue)
LONGUEUR_SUPPLEMENTAIRE_CORDE = 12
# Extension vers le bas du point d'ancrage bas (0 = juste en bas du bouton)
EXTENSION_BAS_CORDE = 0


class MenuPrincipal(tk.Frame):
    """L'écran du menu principal : logo, bouton Jouer, bouton Crédits, cordes décoratives."""

    def __init__(self, parent, cliquer_jouer, cliquer_credits):
        super().__init__(parent)

        W, H = parent.W, parent.H
        sx, sy = W / 1600, H / 800

        # Le canvas est la zone de dessin Tkinter sur laquelle tout est placé
        self.canvas = tk.Canvas(self, width=W, height=H)
        self.canvas.place(x=0, y=0)

        # L'arrière-plan animé (GIF) et le logo apparaissent en premier
        self.arriere_plan = ArrierePlan(self.canvas, W, H)
        self.logo = Logo(self.canvas, position_x=W // 2)
        # La musique est gérée centralement depuis main.py via ui.musique
        # Le logo apparaît immédiatement (delai_ms=0), sans attendre
        FadeIn(self.canvas, self.logo.appliquer_alpha, delai_ms=0)

        # Les deux boutons principaux, placés au centre de l'écran
        self.bouton_jouer = Bouton(
            self.canvas, round(650 * sx), round(400 * sy), "Jouer", cliquer_jouer,
            image="./assets/img/button_jouer.png", w=300,
            text_dx=5, text_dy=10, text_color="#181818"
        )
        self.bouton_credits = Bouton(
            self.canvas, round(650 * sx), round(550 * sy), "Crédits", cliquer_credits,
            image="./assets/img/button_credits.png", w=300,
            text_dx=5, text_dy=10, text_color="#282828"
        )
        # Les boutons apparaissent avec un délai d'une seconde après le lancement
        FadeIn(self.canvas, self.bouton_jouer.appliquer_alpha, delai_ms=1000)
        FadeIn(self.canvas, self.bouton_credits.appliquer_alpha, delai_ms=1000)

        # Raccourcis locaux pour ne pas réécrire self.bouton_... à chaque fois
        bouton_jouer = self.bouton_jouer
        bouton_credits = self.bouton_credits

        def creer_corde(ancrage_x, extremite_x, extremite_y):
            """Crée une corde qui pend de (ancrage_x, ACCROCHE_Y) jusqu'à (extremite_x, extremite_y)."""
            # Longueur réelle = distance directe + longueur supplémentaire pour qu'elle pende
            longueur_corde = math.hypot(extremite_x - ancrage_x, extremite_y - ACCROCHE_Y) + LONGUEUR_SUPPLEMENTAIRE_CORDE
            # Plus la corde est longue, plus on met de points pour qu'elle soit lisse
            nombre_points = max(2, int(longueur_corde / 4))
            return Corde(self.canvas, ancrage_x, ACCROCHE_Y, extremite_x, extremite_y, longueur_corde, nb_points=nombre_points)

        def animer_sway_credits(decalage_x):
            """Appelé à chaque frame du balancement : déplace le bouton Crédits et ses cordes."""
            bouton_credits.set_sway(decalage_x)
            self.corde_gauche.update(decalage_x)
            self.corde_droite.update(decalage_x)

        def animer_sway_jouer(decalage_x):
            """Appelé à chaque frame du balancement : déplace le bouton Jouer."""
            bouton_jouer.set_sway(decalage_x)

        # Positions X des deux attaches de la corde (gauche et droite du bouton Crédits)
        accroche_gauche_x = bouton_credits.x + MARGE_ACCROCHE_CORDE
        accroche_droite_x = bouton_credits.x + bouton_credits.w - MARGE_ACCROCHE_CORDE

        # Les cordes tombent depuis le haut de l'écran jusqu'en bas du bouton Crédits
        self.corde_gauche = creer_corde(accroche_gauche_x, accroche_gauche_x, bouton_credits.y + bouton_credits.h + EXTENSION_BAS_CORDE)
        self.corde_droite = creer_corde(accroche_droite_x, accroche_droite_x, bouton_credits.y + bouton_credits.h + EXTENSION_BAS_CORDE)

        # Les cordes doivent passer derrière le logo pour l'effet visuel
        for corde in (self.corde_gauche, self.corde_droite):
            corde.lower_below(self.logo.logo_id)
        FadeIn(self.canvas, self.corde_gauche.appliquer_alpha)
        FadeIn(self.canvas, self.corde_droite.appliquer_alpha)

        # Lance les animations de balancement en continu (phase=1.0 pour démarrer décalé)
        Sway(self.canvas, animer_sway_credits, phase=1.0)
        Sway(self.canvas, animer_sway_jouer, phase=1.0)
