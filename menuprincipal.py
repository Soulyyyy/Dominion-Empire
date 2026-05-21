import tkinter as tk
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo
from components.bouton import Bouton


class MenuPrincipal(tk.Frame):
    def __init__(self, parent, cliquer_jouer, cliquer_credits):
        super().__init__(parent)
        winsound.PlaySound("assets/sound/Musique menu principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)

        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.place(x=0, y=0)

        self.arriere_plan = ArrierePlan(self.canvas)
        self.logo = Logo(self.canvas)

        self.bouton_jouer   = Bouton(self.canvas, 495, 400, 210, 50, "Jouer",   cliquer_jouer)
        self.bouton_credits = Bouton(self.canvas, 495, 470, 210, 50, "Crédits", cliquer_credits)


class Rubrique_credit(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        parent.title("Crédits")
        self.arriere_plan=ArrierePlan(parent)
        self.affichage=tk.Label(parent, text="RIEN",width=1200, height=800)
        



    

