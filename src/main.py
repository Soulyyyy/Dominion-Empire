import sys
import os

# Résoudre les chemins d'accès aux ressources (assets, data) même après compilation avec PyInstaller.
if getattr(sys, "frozen", False):
    os.chdir(sys._MEIPASS)

import tkinter as tk
from screens.menu import MenuPrincipal
from screens.choix_map import MenuChoixMap
from screens.credits import Credits
from screens.jeu import Jeu
from ui.musique import GestionnaireMusique


class App(tk.Tk):
    """Fenêtre principale du jeu. Elle gère la navigation entre les différents écrans."""

    def __init__(self):
        super().__init__()
        self.title("Dominion Empire")
        self.attributes('-fullscreen', True)
        self.W = self.winfo_screenwidth()
        self.H = self.winfo_screenheight()
        # Nom de l'écran actuellement affiché (sert à savoir quel Frame créer)
        self.nom_ecran_actuel = "menu"
        # Type de carte choisi par le joueur ("imaginaire" ou "reelle")
        self.type_carte = "imaginaire"
        # Chemin vers l'image de la carte réelle (utilisé seulement si type_carte == "reelle")
        self.chemin_image_carte = "assets/img/world_map.jpg"
        # Nombre de bots choisi dans l'écran de sélection
        self.nb_bots = 40
        # L'écran actuellement affiché (un objet tk.Frame)
        self.ecran_actuel = None
        self.gestionnaire_musique = GestionnaireMusique()
        self._afficher_ecran()

    def changer_ecran(self, nom_ecran):
        """Détruit l'écran actuel et en crée un nouveau."""
        self.ecran_actuel.destroy()
        self.nom_ecran_actuel = nom_ecran
        self._afficher_ecran()

    def _afficher_ecran(self):
        """Crée le bon Frame selon nom_ecran_actuel et l'affiche en plein écran."""
        self.gestionnaire_musique.jouer(self.nom_ecran_actuel)
        if self.nom_ecran_actuel == "menu":
            self.ecran_actuel = MenuPrincipal(self, self.aller_choix_map, self.aller_credits)
        elif self.nom_ecran_actuel == "choix_map":
            self.ecran_actuel = MenuChoixMap(self, self.aller_jeu_imaginaire, self.aller_jeu_reelle, self.aller_menu)
        elif self.nom_ecran_actuel == "credits":
            self.ecran_actuel = Credits(self)
        elif self.nom_ecran_actuel == "jeu":
            self.ecran_actuel = Jeu(self, self.type_carte, self.chemin_image_carte, self.nb_bots)
        self.ecran_actuel.pack(fill="both", expand=True)

    def aller_choix_map(self, evenement):
        self.changer_ecran("choix_map")

    def aller_menu(self, evenement):
        self.changer_ecran("menu")

    def aller_credits(self, evenement):
        self.changer_ecran("credits")

    def aller_jeu_imaginaire(self, evenement, nb_bots):
        self.type_carte = "imaginaire"
        self.nb_bots = nb_bots
        self.changer_ecran("jeu")

    def aller_jeu_reelle(self, evenement, nb_bots):
        self.type_carte = "reelle"
        self.nb_bots = nb_bots
        self.changer_ecran("jeu")


app = App()
app.mainloop()
