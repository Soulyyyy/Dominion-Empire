import tkinter as tk
from components.map import Map

class Jeu(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.hauteur = 20
        self.largeur = 30
        self.map = Map(self.hauteur, self.largeur)