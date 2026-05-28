#création de la map
from random import random
def création_map(hauteur, largeur):
    map = []
    for i in range(hauteur):
        ligne = []
        for j in range(largeur):
            if random.random()<0.6:
                ligne.append(1)  # 1 représente un obstacle
            else:
                ligne.append(0)  # 0 représente une case vide
        map.append(ligne)
    return map
def lissage_map(map):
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
