import tkinter as tk
from components.map import Map

class Jeu(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.hauteur = 1200
        self.largeur = 800
        self.map = Map(self, self.hauteur, self.largeur, )
        self.map.afficher_map()