import tkinter as tk
import numpy as np

from ui.map import Map
from ui.hud import Hud
from ui.classement import Classement
from ui.popup_defaite import PopupDefaite
from models.pays import Bot, Joueur
from models.chargeurs_csv.chargeur_bots import ChargeurBots

# Taille de la grille de jeu (lignes x colonnes)
HAUTEUR_CARTE = 400
LARGEUR_CARTE = 800

# Rayon du disque de départ (en cases)
RAYON_DEPART = 6

# Tous les bots sont traités ensemble toutes les X millisecondes
INTERVALLE_BOTS_MS = 50

# Le joueur conquiert 1 case toutes les X millisecondes
INTERVALLE_JOUEUR_MS = 30

# La population croît une fois par seconde
INTERVALLE_POPULATION_MS = 1000

# Le canvas se redessine ~30 fois par seconde
INTERVALLE_RENDU_MS = 30


class Jeu(tk.Frame):
    """Écran de jeu : carte + bots + joueur."""

    def __init__(self, master, map_type="imaginaire", map_image_path=None, nb_bots=25):
        super().__init__(master)

        # Carte
        self.map = Map(
            self,
            HAUTEUR_CARTE,
            LARGEUR_CARTE,
            use_real_map=(map_type == "reelle"),
            map_image_path=map_image_path,
        )
        self.map.afficher_map(canvas_largeur=master.W, canvas_hauteur=master.H - 62)

        #  Création des bots à partir des templates CSV
        templates = ChargeurBots().charger(nb_bots)
        self.bots = [
            Bot(index=i, nom=t["nom"], couleur=t["couleur"], strategie=t["strategie"])
            for i, t in enumerate(templates)
        ]
        self.map.initialiser_pays(self.bots, rayon_depart=RAYON_DEPART)
        self.map.rafraichir_territoires()

        #  HUD (bandeau du bas)
        self.hud = Hud(self, self.map.largeur_canvas)

        #  Classement (haut gauche, superposé sur la carte)
        self.classement = Classement(self)

        #  Joueur (index attribué lors du clic de placement)
        self.joueur = Joueur(index=-1, nom="Vous", couleur=(127, 200, 127))
        self._surface_totale = int(np.count_nonzero(self.map.terrain_np))

        self._afficher_invite_placement()
        self.map.activer_mode_placement(self._on_clic_placement)

    def _afficher_invite_placement(self):
        """Bandeau d'instruction pendant le placement."""
        c = self.map.canvas
        w, h = self.map.largeur_canvas, self.map.hauteur_canvas
        self._inv_rect = c.create_rectangle(
            0, h - 50, w, h, fill="#0d1117", outline="#a08855", width=2
        )
        self._inv_texte = c.create_text(
            w // 2,
            h - 25,
            text="Cliquez sur la carte pour choisir votre départ",
            fill="#f0e2b7",
            font=("Courier", 13, "bold"),
            anchor="center",
        )

    @property
    def pays(self):
        """Tous les pays actifs : bots puis joueur."""
        return self.bots + [self.joueur]

    def _on_clic_placement(self, cy, cx):
        """Appelé à chaque clic valide en phase de placement."""
        self.map.canvas.delete(self._inv_rect)
        self.map.canvas.delete(self._inv_texte)
        self.map.finaliser_placement()

        self.map.placer_joueur(self.joueur, cy, cx, rayon=RAYON_DEPART)
        self.map.rafraichir_territoires()
        self.map.zoomer_vers(cy, cx)

        self._demarrer_jeu()

    def _demarrer_jeu(self):
        """Lance toutes les boucles de jeu."""
        self.map.activer_mode_conquete(self._on_clic_conquete)
        self._joueur_actif = False
        self._game_over = False
        self.after(INTERVALLE_RENDU_MS, self._boucle_rendu)
        self.after(INTERVALLE_POPULATION_MS, self._boucle_population)
        self.after(INTERVALLE_BOTS_MS, self._boucle_tous_les_bots)

    def _boucle_rendu(self):
        self.map._redessiner()
        self.after(INTERVALLE_RENDU_MS, self._boucle_rendu)

    def _boucle_tous_les_bots(self):
        """Fait avancer tous les bots d'un tick et se reprogramme."""
        for bot in self.bots:
            if bot.cible is None:
                bot.choisir_cible(self.map.proprietaire, self.map.terrain_np)
            if bot.cible is not None:
                bot.faire_tick(
                    self.map.proprietaire,
                    self.map.terrain_np,
                    self.pays,
                    self.map.peindre_case,
                )
        self.after(INTERVALLE_BOTS_MS, self._boucle_tous_les_bots)

    def _on_clic_conquete(self, cy, cx):
        """Chaque clic engage 25% de la réserve dans un nouveau déploiement vers (cy, cx)."""
        self.joueur.ajouter_deploiement(cy, cx)
        if not self._joueur_actif:
            self._joueur_actif = True
            self._boucle_joueur()

    def _boucle_joueur(self):
        """Avance tous les déploiements actifs du joueur et se reprogramme."""
        tous_finis = self.joueur.faire_tick(
            self.map.proprietaire, self.map.terrain_np, self.pays, self.map.peindre_case
        )
        if tous_finis:
            self._joueur_actif = False
        else:
            self.after(INTERVALLE_JOUEUR_MS, self._boucle_joueur)

    def _boucle_population(self):
        """Fait croître toutes les populations et met à jour le HUD."""
        if self._game_over:
            return

        for p in self.pays:
            p.faire_croitre(p.surface(self.map.proprietaire))

        surface_joueur = self.joueur.surface(self.map.proprietaire)

        # Détection de défaite : plus aucun territoire et plus de troupes
        if surface_joueur == 0 and self.joueur.population_totale < 1.0:
            self._game_over = True
            self._afficher_defaite()
            return

        self.hud.mettre_a_jour(
            self.joueur.population_totale, surface_joueur, self._surface_totale
        )

        noms = [p.nom for p in self.pays]
        surfaces = np.array([p.surface(self.map.proprietaire) for p in self.pays])
        populations = np.array([p.population for p in self.pays])
        self.classement.mettre_a_jour(
            noms, surfaces, populations, self._surface_totale, index_joueur=len(self.bots)
        )

        self.map.rafraichir_labels(self.pays)

        self.after(INTERVALLE_POPULATION_MS, self._boucle_population)

    def _afficher_defaite(self):
        PopupDefaite(
            self.map.canvas,
            self.map.largeur_canvas,
            self.map.hauteur_canvas,
            on_retour_menu=self._retour_menu,
        )

    def _retour_menu(self):
        self.master.changer_ecran("menu")
