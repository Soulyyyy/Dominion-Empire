#création de la map
from random import random
import tkinter as tk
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
#affichage
def afficher_map(map, canvas, taille_case):
    hauteur = len(map)
    largeur = len(map[0])
    for i in range(hauteur):
        for j in range(largeur):
            if map[i][j]==1:
                couleur="green"
            elif map[i][j]==0:
                couleur="blue"
            else:
                couleur="white"
            x1 = j * taille_case
            y1 = i * taille_case
            x2 = x1 + taille_case
            y2 = y1 + taille_case

            canvas.create_rectangle(
            x1, y1,
            x2, y2,
            fill=couleur,
            outline=""
            )
#programme principal
hauteur = 40
largeur = 60
taille_case = 15
carte=création_map(20,30)
for _ in range(5):
    carte=lissage_map(carte)
canvas = tk.Canvas(
    fenetre,
    width=largeur * taille_case,
    height=hauteur * taille_case
)
canvas.pack()

afficher_carte(canvas, carte, taille_case)

fenetre.mainloop()



