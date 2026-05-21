import tkinter as tk
from PIL import Image, ImageTk
import math
import winsound

class MenuPrincipal(tk.Frame):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, **kwargs)
        winsound.PlaySound("assets/sounds/Musique menu Principal.wav", winsound.SND_ASYNC | winsound.SND_LOOP)
        
        #boutons du menu
        def cliquer_jouer(self,event):
        
        def cliquer_crédits(self,event):
            pass
        




        self.bouton_jouer=tk.Button(self,text="jouer",width=100,height=50)
        bouton_jouer.bind("Button-1",self.cliquer_jouer)
        self.bouton_jouer.grid(row=0, column=0)
        
        self.bouton_crédits=tk.Button(self,text="crédits",width=100,height=50)
        bouton_jouer.bind("Button-1",self.cliquer_jouer)
        self.bouton_jouer.grid(row=6, column=6)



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

        # Image de fond (GIF)
        self.bg_id = self.canvas.create_image(0, 0, anchor="nw", image=self.frames[0])

        # Logo par-dessus (item séparé)
        logo_vide = Image.new("RGBA", self.logo.size, (0, 0, 0, 0))
        self.logo_tk = ImageTk.PhotoImage(logo_vide)
        self.logo_id = self.canvas.create_image(600, 20, anchor="n", image=self.logo_tk)

        self.hover_y = 20       # position Y de base
        self.hover_step = 0     # pas courant (0 → 2π = un cycle complet)
        self.hover_amplitude = 8

        self.animer_gif()
        self.after(1000, self.fade_in)
        self.after(1000, self.hover)

    def animer_gif(self):
        self.canvas.itemconfig(self.bg_id, image=self.frames[self.index])
        self.index = (self.index + 1) % len(self.frames)
        self.after(200, self.animer_gif)

    def hover(self):
        self.hover_step += 0.15  # vitesse du cycle (plus grand = plus rapide)
        offset = self.hover_amplitude * math.sin(self.hover_step)
        self.canvas.coords(self.logo_id, 600, self.hover_y + offset)
        self.after(100, self.hover)

    def fade_in(self):
        if self.logo_alpha < 255:
            self.logo_alpha += 5
            logo = self.logo.copy()
            logo.putalpha(logo.split()[3].point(lambda p: p * self.logo_alpha // 255))
            self.logo_tk = ImageTk.PhotoImage(logo)
            self.canvas.itemconfig(self.logo_id, image=self.logo_tk)
            self.after(30, self.fade_in)


