import tkinter as tk
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo
from PIL import Image, ImageTk


class MenuPrincipal(tk.Frame):
    def __init__(self, parent, type_menu):
        super().__init__(parent)
        winsound.PlaySound("assets/sounds/Musique menu Principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)

        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.place(x=0, y=0)

        self.bouton_jouer=tk.Button(self.canvas, text="Jouer", width=20, height=2)
        self.bouton_jouer.bind("<Button-1>",self.cliquer_jouer)
        
        self.bouton_credits=tk.Button(self, text="Crédits", width=20, height=2)
        self.bouton_credits.bind("<Button-1>",self.cliquer_credits)

        self.arriere_plan = ArrierePlan(self.canvas)
        self.logo = Logo(self.canvas)
        
        self.bouton_jouer.place(x=500, y=400)
        self.bouton_credits.place(x=500, y=500)
    
    def cliquer_jouer(self, event):
        pass
    
    def cliquer_credits(self, event):
        pass

class rubrique_credit(tk.Frame):
    def __init__(self, parent):
        self.title("Crédits")
        self.arriere_plan=ArrierePlan(parent)
        self.affichage=tk.Label(parent, text="RIEN",width=1200, height=800)
        



    

