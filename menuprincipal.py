import tkinter as tk
import math
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo
from components.bouton import Bouton
from components.animations import FadeIn, Sway
from components.corde import Corde


class MenuPrincipal(tk.Frame):
    def __init__(self, parent, cliquer_jouer, cliquer_credits):
        super().__init__(parent)
        winsound.PlaySound("assets/sound/Musique menu principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)

        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.place(x=0, y=0)

        self.arriere_plan = ArrierePlan(self.canvas)
        self.logo = Logo(self.canvas)
        FadeIn(self.canvas, self.logo._apply_alpha, delay_ms=0)

        self.bouton_jouer   = Bouton(self.canvas, 445, 400, "Jouer",   cliquer_jouer, image="./assets/img/button_jouer.png",   w=300, text_dx=5, text_dy=10, text_color="#181818")
        self.bouton_credits = Bouton(self.canvas, 445, 550, "Crédits", cliquer_credits, image="./assets/img/button_credits.png", w=300, text_dx=5, text_dy=10, text_color="#282828")
        FadeIn(self.canvas, self.bouton_jouer._appliquer_alpha, delay_ms=1000)
        FadeIn(self.canvas, self.bouton_credits._appliquer_alpha, delay_ms=1000)

        _AY    = 5
        _MARGE = 30
        _SLACK = 12
        _EXT   = 0

        bj = self.bouton_jouer
        bc = self.bouton_credits

        def _corde(ax, bx_r, by_r):
            longueur = math.hypot(bx_r - ax, by_r - _AY) + _SLACK
            nb       = max(2, int(longueur / 4))  # ~1 segment per 4 px → continuous
            return Corde(self.canvas, ax, _AY, bx_r, by_r, longueur, nb_points=nb)

        clx, crx = bc.x + _MARGE, bc.x + bc.w - _MARGE

        self.corde_cg = _corde(clx, clx, bc.y + bc.h + _EXT)
        self.corde_cd = _corde(crx, crx, bc.y + bc.h + _EXT)

        # Ropes must sit above background but below logo and buttons
        for corde in (self.corde_cg, self.corde_cd):
            corde.lower_below(self.logo.logo_id)
        FadeIn(self.canvas, self.corde_cg._apply_alpha)
        FadeIn(self.canvas, self.corde_cd._apply_alpha)

        def sway_credits(dx):
            bc._set_sway(dx)
            self.corde_cg.update(dx)
            self.corde_cd.update(dx)
        
        def swaay_jouer(dx):
            bj._set_sway(dx)

        Sway(self.canvas, sway_credits, phase=1.0)
        Sway(self.canvas, swaay_jouer, phase=1.0)


    

