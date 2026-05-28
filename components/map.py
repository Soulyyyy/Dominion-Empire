from random import random
import tkinter as tk

class Map:
    def __init__(self, master, hauteur, largeur):
        self.master = master
        self.hauteur = hauteur
        self.largeur = largeur
        self.map = self.creation_map(hauteur, largeur)
        for _ in range(10):
            self.map = self.lissage_map(self.map)
        self.COLOR_MAP = {
            0: "blue",   # eau
            1: "green",  # terre
        }
            
    def creation_map(self, hauteur, largeur):
        map = []
        for i in range(hauteur):
            ligne = []
            for j in range(largeur):
                if random()<0.65:
                    ligne.append(1)
                else:
                    ligne.append(0)
            map.append(ligne)
        return map

    def lissage_map(self, map):
        hauteur = len(map)
        largeur = len(map[0])
        nouvelle_map=[]
        for i in range(hauteur):
            nouvelle_ligne = []
            for j in range(largeur):
                    voisins = 0
                    for di in [-1, 0, 1]:
                        for dj in [-1, 0, 1]:
                            if di == 0 and dj == 0:
                                continue
                            if 0 <= i+di < hauteur and 0 <= j+dj < largeur:
                                voisins += map[i+di][j+dj]
                    if voisins >= 5:
                        nouvelle_ligne.append(1)
                    else:
                        nouvelle_ligne.append(0)
            nouvelle_map.append(nouvelle_ligne)
        return (nouvelle_map)

    def afficher_map(self):
        """Affiche une map sur la classe Jeu grâce à tkinter Canvas."""
        self.canvas = tk.Canvas(self.master, width=self.largeur*10, height=self.hauteur*10)
        self.canvas.pack()
        taille = 3
        for i in range(self.hauteur):
            for j in range(self.largeur):
                x1, y1 = j*3, i*3
                x2, y2 = x1+3, y1+3
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=self.COLOR_MAP[self.map[i][j]], outline="")
