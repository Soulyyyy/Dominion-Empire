#création de la map
from random import random

class Map:
    def __init__(self, hauteur, largeur):
        self.hauteur = hauteur
        self.largeur = largeur
        self.map = self.creation_map(hauteur, largeur)
        self.map = self.lissage_map(self.map)
            
    def creation_map(self, hauteur, largeur):
        map = []
        for i in range(hauteur):
            ligne = []
            for j in range(largeur):
                if random()<0.6:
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
