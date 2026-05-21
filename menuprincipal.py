import tkinter as tk
import winsound
from components.arriere_plan import ArrierePlan
from components.logo import Logo
from PIL import Image, ImageTk


class MenuPrincipal(tk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        winsound.PlaySound("assets/sounds/Musique menu Principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)

        self.bouton_jouer=tk.Button(self,text="jouer",width=100,height=50)
        self.bouton_jouer.bind("Button-1",self.cliquer_jouer)
        self.bouton_jouer.pack()
        
        self.bouton_credits=tk.Button(self,text="crédits",width=100,height=50)
        self.bouton_credits.bind("Button-1",self.cliquer_credits)
        self.bouton_credits.pack()



        # Charger les frames du GIF
        gif = Image.open("assets/img/background.gif")
        self.frames = []
        for i in range(gif.n_frames):
            gif.seek(i)
            self.frames.append(ImageTk.PhotoImage(gif.copy().resize((1200, 800))))
        self.index = 0

        # Charger le logo
        self.logo = Image.open("assets/img/mainlogo.png").convert("RGBA")
        resize_factor = 1.25
        self.logo = self.logo.resize((int(self.logo.width // resize_factor), int(self.logo.height // resize_factor)))  # Redimensionner le logo
        self.logo_alpha = 0

        # Canvas
        self.canvas = tk.Canvas(self, width=1200, height=800)
        self.canvas.pack()

        self.arriere_plan = ArrierePlan(self.canvas)
        self.logo = Logo(self.canvas)
        
        # self.bouton_jouer = tk.Button(self.arriere_plan.canvas, text="Jouer", font=("Arial", 24), command=self.jouer)
        # self.bouton_jouer.pack()
    
    def cliquer_jouer(self,event):
        pass
    
    def cliquer_credits(self,event):
        pass
class rubrique_credit():
    def __init__(self):
        self.arriere_plan=ArrierePlan(canvas)
        self.affichage=tk.Label(self,text="RIEN",width=1200, height=800)
        



    

