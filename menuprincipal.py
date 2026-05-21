import tkinter as tk
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo
from components.bouton import Bouton
from components.animations import FadeIn, Sway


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
        Sway(self.canvas, self.bouton_jouer._set_sway, phase=0.0)
        Sway(self.canvas, self.bouton_credits._set_sway, phase=1.0)



    

