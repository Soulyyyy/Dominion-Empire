import tkinter as tk
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo
from PIL import Image, ImageTk


class MenuPrincipal(tk.Frame):
    def __init__(self, parent, type_menu):
        print("J'ai ajouté un truc cool à la branche")
        super().__init__(parent)
        winsound.PlaySound("assets/sounds/Musique menu Principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)

        self.bouton_jouer=tk.Button(self, text="Jouer", width=20, height=2)
        self.bouton_jouer.bind("<Button-1>",self.cliquer_jouer)
        
        self.bouton_credits=tk.Button(self, text="Crédits", width=20, height=2)
        self.bouton_credits.bind("<Button-1>",self.cliquer_credits)

        # Canvas
        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.place(x=0, y=0)

        self.arriere_plan = ArrierePlan(self.canvas)
        self.logo = Logo(self.canvas)
        
        self.canvas.create_window(600, 420, window=self.bouton_jouer)
        self.canvas.create_window(600, 490, window=self.bouton_credits)
    
    def cliquer_jouer(self, event):
        pass
    
    def cliquer_credits(self, event):
        pass

class rubrique_credit():
    def __init__(self):
        self.title(Crédits)
        self.arriere_plan=ArrierePlan(canvas)
        self.affichage=tk.Label(self,text="RIEN",width=1200, height=800)




    

