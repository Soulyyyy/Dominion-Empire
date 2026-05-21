import tkinter as tk
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo


class MenuPrincipal(tk.Frame):
    def __init__(self, master=None):
        super().__init__(master)

        winsound.PlaySound("./assets/sound/Musique menu principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)

        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.pack()

        self.arriere_plan = ArrierePlan(self.canvas)
        self.logo = Logo(self.canvas)
        
        # self.bouton_jouer = tk.Button(self.arriere_plan.canvas, text="Jouer", font=("Arial", 24), command=self.jouer)
        # self.bouton_jouer.pack()
        
    def jouer(self):
        pass

