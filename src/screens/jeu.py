import tkinter as tk
import numpy as np

from ui.map import Map
from ui.hud import Hud
from models.moteurs.moteur_expansion import expansion_dirigee, reinitialiser_files
from models.moteurs.moteur_population import (
    initialiser_population, calculer_surfaces, faire_croitre
)
from models.chargeurs_csv.chargeur_bots import charger_bots
import models.ia_bots as ia_bots

# Taille de la grille de jeu (lignes × colonnes)
HAUTEUR_CARTE = 400
LARGEUR_CARTE = 800

# Rayon du disque de départ (en cases)
RAYON_DEPART = 6

# Chaque bot conquiert X cases par tick (plus grand = expansion plus rapide)
VITESSE_BOT = 3

# Tous les bots sont traités ensemble toutes les X millisecondes
INTERVALLE_BOTS_MS = 50

# Le joueur conquiert 1 case toutes les X millisecondes
INTERVALLE_JOUEUR_MS = 30

# La population croît une fois par seconde
INTERVALLE_POPULATION_MS = 1000

# Le canvas se redessine ~30 fois par seconde
INTERVALLE_RENDU_MS = 33


class Jeu(tk.Frame):
    """Écran de jeu : carte + bots + joueur."""

    def __init__(self, master, map_type="imaginaire", map_image_path=None, nb_bots=25):
        super().__init__(master)
        self.nb_bots = nb_bots

        # --- Carte ---
        self.map = Map(self, HAUTEUR_CARTE, LARGEUR_CARTE,
                       use_real_map=(map_type == "reelle"),
                       map_image_path=map_image_path)
        self.map.afficher_map(canvas_largeur=master.W,
                              canvas_hauteur=master.H - 62)

        # --- Bots : placement aléatoire ---
        self.bots = charger_bots(nb_bots)
        couleurs_bots = [b["couleur"] for b in self.bots]
        self.map.initialiser_pays(couleurs_bots, rayon_depart=RAYON_DEPART)
        self.map.rafraichir_territoires()

        # --- HUD (bandeau du bas) ---
        self.hud = Hud(self, self.map.largeur_canvas)

        # --- Phase de placement : le joueur choisit sa case de départ ---
        self._cible_joueur = None   # case visée par le joueur (y, x)
        self._index_joueur = None   # attribué après placement
        self._phase_placement = True

        self._afficher_invite_placement()
        self.map.activer_mode_placement(self._on_clic_placement)

    # ------------------------------------------------------------------
    # Phase 1 : placement
    # ------------------------------------------------------------------

    def _afficher_invite_placement(self):
        """Bandeau d'instruction pendant le placement."""
        c = self.map.canvas
        w, h = self.map.largeur_canvas, self.map.hauteur_canvas
        self._inv_rect = c.create_rectangle(0, h - 50, w, h,
                                            fill="#0d1117", outline="#a08855", width=2)
        self._inv_texte = c.create_text(w // 2, h - 25,
                                        text="Cliquez sur la carte pour choisir votre départ",
                                        fill="#f0e2b7", font=("Courier", 13, "bold"),
                                        anchor="center")

    def _on_clic_placement(self, cy, cx):
        """Appelé à chaque clic valide en phase de placement."""
        # Retire le bandeau et démarre le jeu au premier clic
        self.map.canvas.delete(self._inv_rect)
        self.map.canvas.delete(self._inv_texte)
        self.map.finaliser_placement()

        # Place le joueur
        couleur_joueur = (127, 200, 127)   # vert clair
        self._index_joueur = self.map.placer_joueur(couleur_joueur, cy, cx,
                                                    rayon=RAYON_DEPART)
        self.map.rafraichir_territoires()
        self.map.zoomer_vers(cy, cx)

        self._phase_placement = False
        self._demarrer_jeu()

    # ------------------------------------------------------------------
    # Phase 2 : jeu
    # ------------------------------------------------------------------

    def _demarrer_jeu(self):
        """Initialise les données de jeu et lance les boucles."""
        nb_total = self.nb_bots + 1
        self.populations = initialiser_population(nb_total,
                                                  index_joueur=self._index_joueur)
        self._surface_totale = int(np.count_nonzero(self.map.terrain_np > 0))

        # Cible courante de chaque bot (None = pas encore de cible)
        self._cibles_bots = [None] * self.nb_bots

        reinitialiser_files()

        # Le joueur clique pour définir sa cible
        self.map.activer_mode_conquete(self._on_clic_conquete)

        # Lancement des boucles
        self.after(INTERVALLE_RENDU_MS,  self._boucle_rendu)
        self.after(INTERVALLE_POPULATION_MS, self._boucle_population)
        self.after(INTERVALLE_BOTS_MS,   self._boucle_tous_les_bots)  # une seule boucle pour tous

    # ------------------------------------------------------------------
    # Boucle rendu (30 fps)
    # ------------------------------------------------------------------

    def _boucle_rendu(self):
        self.map._redessiner()
        self.after(INTERVALLE_RENDU_MS, self._boucle_rendu)

    # ------------------------------------------------------------------
    # Boucle bots
    # ------------------------------------------------------------------

    def _boucle_bot(self, i):
        """Conquiert 1 case pour le bot i et se reprogramme."""
        # Choisit une nouvelle cible si nécessaire
        if self._cibles_bots[i] is None:
            self._cibles_bots[i] = ia_bots.choisir_cible(
                i, self.populations, self.map.proprietaire, self.map.terrain_np
            )

        if self._cibles_bots[i] is not None:
            cy, cx = self._cibles_bots[i]
            atteinte = expansion_dirigee(
                i, self.map.proprietaire, self.map.terrain_np,
                cy, cx, vitesse=1,
                populations=self.populations,
                on_conquete=self.map.peindre_case
            )
            if atteinte:
                self._cibles_bots[i] = None  # on rechoisira au prochain tick

        self.after(INTERVALLE_BOT_MS, lambda: self._boucle_bot(i))

    # ------------------------------------------------------------------
    # Conquête joueur
    # ------------------------------------------------------------------

    def _on_clic_conquete(self, cy, cx):
        """Le joueur définit une nouvelle cible en cliquant."""
        self._cible_joueur = (cy, cx)
        self._boucle_joueur()

    def _boucle_joueur(self):
        """Conquiert 1 case pour le joueur et se reprogramme si la cible est active."""
        if self._cible_joueur is None:
            return

        cy, cx = self._cible_joueur
        atteinte = expansion_dirigee(
            self._index_joueur, self.map.proprietaire, self.map.terrain_np,
            cy, cx, vitesse=1,
            populations=self.populations,
            on_conquete=self.map.peindre_case
        )
        if atteinte:
            self._cible_joueur = None
            return

        self.after(INTERVALLE_JOUEUR_MS, self._boucle_joueur)

    # ------------------------------------------------------------------
    # Boucle population (1×/s)
    # ------------------------------------------------------------------

    def _boucle_population(self):
        """Fait croître toutes les populations et met à jour le HUD."""
        nb_total = self.nb_bots + 1
        surfaces = calculer_surfaces(self.map.proprietaire, nb_total)
        faire_croitre(self.populations, surfaces)

        # Mise à jour du HUD avec les données du joueur
        surface_joueur = int(surfaces[self._index_joueur])
        pop_joueur = float(self.populations[self._index_joueur])
        self.hud.mettre_a_jour(
            pop_joueur, 0, surface_joueur, self._surface_totale
        )

        self.after(INTERVALLE_POPULATION_MS, self._boucle_population)

