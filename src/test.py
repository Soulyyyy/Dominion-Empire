# test.py - Tests des fonctions principales du jeu (sans interface graphique).
# Lancement : cd src && python test.py

import sys
import os
import numpy as np

# Permet d'importer les modules du projet même depuis ce fichier
sys.path.insert(0, os.path.dirname(__file__))

from models.pays import Pays, Bot, Joueur
from models.map_terrain import GenerateurTerrain
from models.chargeurs_csv.chargeur_bots import ChargeurBots
from models.chargeurs_csv.chargeur_terrains import ChargeurTerrains
from ui.classement import Classement

erreurs = 0


def assertion(condition, message):
    global erreurs
    if condition:
        print(f"  OK  {message}")
    else:
        print(f"  FAIL  {message}")
        erreurs += 1


# ChargeurBots

print("\n[ChargeurBots]")

bots_data = ChargeurBots().charger(5)
assertion(len(bots_data) == 5, "charger(5) retourne 5 bots")
assertion(all("nom" in b and "couleur" in b and "strategie" in b for b in bots_data),
          "chaque bot a les clés nom/couleur/strategie")
assertion(all(len(b["couleur"]) == 3 for b in bots_data),
          "chaque couleur est un tuple de 3 composantes")

# Boucle : demander plus de bots que la liste CSV
bots_beaucoup = ChargeurBots().charger(200)
assertion(len(bots_beaucoup) == 200, "charger(200) retourne bien 200 bots (avec boucle)")

# ChargeurTerrains

print("\n[ChargeurTerrains]")

terrains, couleurs, difficultes, est_terre = ChargeurTerrains().charger()
assertion(len(terrains) > 0, "charger() retourne au moins un terrain")
assertion(all("nom" in t and "difficulte" in t and "est_terre" in t for t in terrains),
          "chaque terrain a les clés nom/difficulte/est_terre")
assertion(couleurs.shape[1] == 3, "tableau couleurs a bien 3 composantes RGB")
assertion(len(difficultes) == len(terrains), "tableau difficultes a le même nombre d'entrées que terrains")

# GenerateurTerrain

print("\n[GenerateurTerrain]")

gen = GenerateurTerrain()
terrain = gen.generer_fbm(50, 100)
assertion(len(terrain) == 50 and len(terrain[0]) == 100,
          "generer_fbm(50, 100) retourne une grille 50x100")
assertion(all(0 <= terrain[i][j] <= 5 for i in range(50) for j in range(100)),
          "toutes les valeurs de terrain sont entre 0 et 5")

# Pays / Bot

print("\n[Pays / Bot]")

bot = Bot(index=0, nom="Test", couleur=(100, 150, 200), strategie="neutre")
assertion(bot.population == Bot.POP_DEPART, "population initiale == POP_DEPART")
assertion(bot.cible is None, "cible initiale == None")

# surface() sur une grille vide
proprietaires = np.full((10, 10), -1, dtype=np.int32)
assertion(bot.surface(proprietaires) == 0, "surface == 0 sur grille vide")

# attribuer quelques cases au bot
proprietaires[2, 3] = 0
proprietaires[2, 4] = 0
proprietaires[5, 5] = 0
assertion(bot.surface(proprietaires) == 3, "surface == 3 après 3 cases attribuées")

# faire_croitre : la population doit augmenter si le bot a du territoire
pop_avant = bot.population
bot.faire_croitre(surface_actuelle=100)
assertion(bot.population >= pop_avant, "faire_croitre augmente la population")

# Joueur

print("\n[Joueur]")

joueur = Joueur(index=1, nom="Joueur", couleur=(50, 200, 50))
assertion(joueur.population_totale == Joueur.POP_DEPART,
          "population_totale initiale == POP_DEPART")

joueur.ajouter_deploiement(5, 5)
assertion(len(joueur.deploiements) == 1, "ajouter_deploiement crée un déploiement")
# Les troupes engagées doivent diminuer la réserve
assertion(joueur.population < Joueur.POP_DEPART,
          "ajouter_deploiement réduit la réserve du joueur")

# Classement._fmt_nombre

print("\n[Classement._fmt_nombre]")

assertion(Classement._fmt_nombre(500)       == "500",    "_fmt_nombre(500) == '500'")
assertion(Classement._fmt_nombre(1500)      == "1K",     "_fmt_nombre(1500) == '1K'")
assertion(Classement._fmt_nombre(2_500_000) == "2.5M",   "_fmt_nombre(2500000) == '2.5M'")
assertion(Classement._fmt_nombre(1_000_000) == "1.0M",   "_fmt_nombre(1000000) == '1.0M'")

# Résultat

print()
if erreurs == 0:
    print("Tous les tests sont passés.")
else:
    print(f"{erreurs} test(s) ont échoué.")
    sys.exit(1)
