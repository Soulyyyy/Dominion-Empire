import tkinter as tk
import time
import numpy as np
from ui.map import Map
from ui.hud import Hud
from ui.classement import Classement
from ui.popup_pays import PopupPays
from models.moteur_expansion import expansion_un_pays, expansion_dirigee
from models.chargeur_bots import charger_bots
from models.pays import Joueur
from models.chargeur_terrains import DIFFICULTES as DIFFICULTES_TERRAIN
import models.moteur_population as pop_moteur


# Intervalle de rafraîchissement du rendu (ms) — découplé de la logique d'expansion
DELAI_RENDER_MS = 33   # ~30 fps

# Nombre de pays bots sur la carte (utilisé si non fourni depuis le menu)
NB_PAYS = 8

# Rayon du territoire de départ accordé à chaque pays (en cases)
RAYON_DEPART = 6

# Vitesse d'expansion des bots : cases conquises par seconde (valeur centrale).
# Chaque bot reçoit un facteur aléatoire ±20% pour briser la synchronicité.
VITESSE_BOT_PAR_SEC = 200.0

# Facteur de conquête joueur : cases/seconde = armée × VITESSE_PAR_SOLDAT_PAR_SEC
# (pop=1 000, ratio=50% → armée=500 → 100 cases/s)
VITESSE_PAR_SOLDAT_PAR_SEC = 0.10

# Intervalle entre deux mises à jour de la population (en ms)
INTERVALLE_POP_MS = 1000

# Durée du compte à rebours de la phase de placement (en secondes)
DUREE_PLACEMENT_SEC = 15

# Couleur du joueur humain (blanc nacré, distinct des bots)
COULEUR_JOUEUR = (240, 240, 230)

# Nom par défaut du pays du joueur
NOM_JOUEUR = "Votre Empire"


class Jeu(tk.Frame):
    """L'écran de jeu principal. Contient la carte et pilote la boucle de jeu.

    Deux phases :
      1. Placement — le joueur choisit sa position de départ en cliquant sur la carte
      2. Jeu       — la boucle de jeu démarre une fois la position validée
    """

    def __init__(self, master, map_type="imaginaire", map_image_path=None, nb_bots=NB_PAYS):
        super().__init__(master)

        # Nombre total de pays bots (le joueur s'y ajoute ensuite)
        self.nb_bots = nb_bots

        # On crée la carte (400 lignes × 800 colonnes)
        self.map = Map(self, 400, 800, use_real_map=(map_type == "reelle"), map_image_path=map_image_path)
        self.map.afficher_map(canvas_largeur=master.W, canvas_hauteur=master.H - 62)

        # Création du joueur humain avec des valeurs de départ vides
        self.joueur = Joueur.creer(NOM_JOUEUR, COULEUR_JOUEUR)

        # On charge et place les bots (indices 0..nb_bots-1)
        self.bots = charger_bots(nb_bots)
        couleurs_bots = [bot["couleur"] for bot in self.bots]
        self.map.initialiser_pays(couleurs_bots, rayon_depart=RAYON_DEPART)
        self.map.rafraichir_territoires()

        # Surface totale de terre (constante tout au long de la partie)
        self._surface_totale_terre = int(np.count_nonzero(self.map.terrain_np > 0))

        # HUD visible dès la phase de placement (valeurs à zéro, remplies après placement)
        self.hud = Hud(self, self.map.largeur_canvas, COULEUR_JOUEUR, NOM_JOUEUR,
                       rappel_batiments=self._toggle_panneau_batiments)

        # Classement (affiché sur la carte)
        self._classement = None  # créé après démarrage du jeu

        # Popup info pays
        self._popup_pays = PopupPays(self.map.canvas, self._fermer_popup_pays)

        # Panneau bâtiments (None tant que non créé)
        self._panneau_batiments = None

        # ---- Phase 1 : on attend que le joueur choisisse sa position ----
        self._secondes_restantes = DUREE_PLACEMENT_SEC
        # Dernière position cliquée par le joueur (None si aucun clic encore)
        self._position_tentative = None
        self._afficher_overlay_placement()
        # Le rappel est maintenant _on_preview_position : chaque clic = aperçu, pas finalisation
        self.map.activer_mode_placement(COULEUR_JOUEUR, self._on_preview_position)
        # Démarrage du compte à rebours
        self._after_timer = self.after(1000, self._tick_compte_a_rebours)

    # ------------------------------------------------------------------
    # Phase 1 — Placement du joueur
    # ------------------------------------------------------------------

    def _afficher_overlay_placement(self):
        """Affiche un bandeau en bas du canvas pour guider le joueur."""
        canvas = self.map.canvas
        largeur = self.map.largeur_canvas
        hauteur = self.map.hauteur_canvas

        # Rectangle sombre en bas de la carte
        self._overlay_rect = canvas.create_rectangle(
            0, hauteur - 54, largeur, hauteur,
            fill="#0d1117", outline="#a08855", width=2
        )
        # Texte d'instruction, décalé à gauche pour laisser la place au timer
        self._overlay_texte = canvas.create_text(
            largeur // 2 - 60, hauteur - 27,
            text="Cliquez sur la carte pour choisir votre position de départ",
            fill="#f0e2b7",
            font=("Courier", 13, "bold"),
            anchor="center"
        )
        # Compte à rebours affiché à droite du bandeau
        self._overlay_timer = canvas.create_text(
            largeur - 60, hauteur - 27,
            text=f"{self._secondes_restantes}s",
            fill="#ff6b6b",
            font=("Courier", 16, "bold"),
            anchor="center"
        )

    def _retirer_overlay_placement(self):
        """Retire le bandeau d'instruction une fois la position choisie."""
        # Annule le compte à rebours s'il est encore actif
        if hasattr(self, "_after_timer") and self._after_timer:
            self.after_cancel(self._after_timer)
            self._after_timer = None
        self.map.canvas.delete(self._overlay_rect)
        self.map.canvas.delete(self._overlay_texte)
        self.map.canvas.delete(self._overlay_timer)

    def _on_preview_position(self, cy, cx):
        """Appelé à chaque clic valide pendant la phase de placement.

        Mémorise la position tentative — elle sera utilisée quand le timer atteint 0.
        Le marqueur visuel est géré directement dans map.py.
        """
        self._position_tentative = (cy, cx)

    def _tick_compte_a_rebours(self):
        """Décrémente le compteur affiché chaque seconde. À 0, valide la position du joueur."""
        self._secondes_restantes -= 1
        # Mise à jour de l'affichage du timer
        couleur = "#ff6b6b" if self._secondes_restantes > 5 else "#ff2222"
        self.map.canvas.itemconfig(self._overlay_timer,
                                   text=f"{self._secondes_restantes}s",
                                   fill=couleur)
        if self._secondes_restantes <= 0:
            # Temps écoulé — on valide avec la dernière position cliquée (ou aléatoire)
            self._valider_position_finale()
        else:
            self._after_timer = self.after(1000, self._tick_compte_a_rebours)

    def _valider_position_finale(self):
        """Valide le placement quand le timer atteint zéro.

        Utilise la dernière position cliquée par le joueur si elle existe,
        sinon choisit une case de terre libre au hasard.
        """
        if self._position_tentative is not None:
            # Le joueur a cliqué au moins une fois : on prend sa dernière position
            cy, cx = self._position_tentative
        else:
            # Aucun clic — placement aléatoire sur une case libre
            cases_libres = np.argwhere(
                (self.map.terrain_np > 0) & (self.map.proprietaire == -1)
            )
            if len(cases_libres) == 0:
                # Cas extrême : toutes les cases sont prises
                cases_libres = np.argwhere(self.map.terrain_np > 0)
            idx = np.random.randint(len(cases_libres))
            cy, cx = int(cases_libres[idx, 0]), int(cases_libres[idx, 1])

        # On désactive le mode placement (retire marqueur + restaure curseur)
        self.map.finaliser_placement()
        self._on_position_choisie(cy, cx)

    def _on_position_choisie(self, cy, cx):
        """Appelé par la carte quand le joueur a cliqué sur une case de terre valide.

        Place le territoire du joueur, retire l'overlay et démarre la boucle de jeu.
        """
        # Place les cases de départ du joueur sur la carte
        self.index_joueur = self.map.placer_joueur(COULEUR_JOUEUR, cy, cx, rayon=RAYON_DEPART)
        self.map.rafraichir_territoires()

        # Fin de la phase de placement
        self._retirer_overlay_placement()

        # Zoom instantané vers la position de départ du joueur
        self.map.zoomer_vers(cy, cx, steps=1, delai_ms=0)

        # ---- Phase 2 : démarrage de la boucle de jeu ----
        self._demarrer_boucle_jeu()

    # ------------------------------------------------------------------
    # Phase 2 — Boucle de jeu
    # ------------------------------------------------------------------

    def _demarrer_boucle_jeu(self):
        """Initialise la population, active le mode conquête et programme les ticks."""
        nb_pays_total = self.nb_bots + 1

        # Initialisation des populations (une valeur float par pays)
        self.populations = pop_moteur.initialiser_population(nb_pays_total)

        # Initialisation de l'or
        self.ors = pop_moteur.initialiser_or(nb_pays_total)

        # Classement sur la carte
        self._classement = Classement(self.map.canvas)

        # Activation du clic info pays
        self.map.canvas.bind("<Button-3>", self._on_clic_info_pays)

        # Soldats du joueur actuellement en mission (affichage HUD)
        self.soldats_en_mission = 0
        # Point visé par le dernier clic de conquête (coordonnées terrain)
        self._cible_conquete = None
        # Suivi dérivée seconde de la population
        self._croissance_precedente = 0.0

        # Cibles actuelles des bots (coordonnées terrain ou None si pas encore ciblé)
        self._cibles_bots = [None] * self.nb_bots
        # Délai de re-ciblage selon la stratégie (secondes)
        _delai_par_strat = {"agressif": 8.0, "expansionniste": 15.0,
                            "défensif": 6.0, "équilibré": 10.0}
        self._delai_recible = np.array(
            [_delai_par_strat.get(b["strategie"], 10.0) for b in self.bots])
        # Temps depuis le dernier re-ciblage (décalé aléatoirement pour éviter la synchro)
        self._timers_recible = np.random.uniform(0.0, 3.0, self.nb_bots)
        # Ratio d'armée par bot selon la stratégie (détermine la vitesse d'expansion)
        # comme le joueur : vitesse = population × ratio × VITESSE_PAR_SOLDAT_PAR_SEC
        _ratio_strat = {"agressif": 0.70, "expansionniste": 0.50,
                        "défensif": 0.30, "équilibré": 0.50}
        self._ratio_bots = (
            np.array([_ratio_strat.get(b["strategie"], 0.50) for b in self.bots])
            * np.random.uniform(0.9, 1.1, self.nb_bots)  # ±10% de variation individuelle
        )
        self._acc_bots = np.zeros(self.nb_bots, dtype=np.float64)
        self._acc_joueur = 0.0
        self._dernier_render = time.perf_counter()

        # Active le mode conquête : clic simple sur la carte = définir la cible
        self.map.activer_mode_conquete(self._on_clic_conquete)

        # Démarrage de la boucle de rendu/expansion et de population (1×/s)
        self.after(DELAI_RENDER_MS, self._tick)
        self.after(INTERVALLE_POP_MS, self._tick_population)

    def _on_clic_conquete(self, cy, cx):
        """Définit la cible de conquête. La vitesse est calculée en continu
        en fonction de l'armée courante (dT/dt ∝ armée)."""
        self._cible_conquete = (cy, cx)
        self._acc_joueur = 0.0  # reset accumulator sur nouveau clic

    def _tick(self):
        """Boucle de rendu + expansion (delta-time).

        Les bots se comportent comme des joueurs : ils ont une cible mise à jour selon
        leur stratégie et utilisent expansion_dirigee pour un front organique.
        """
        now = time.perf_counter()
        dt = min(now - self._dernier_render, 0.15)
        self._dernier_render = now

        # --- Bots : vitesse proportionnelle à leur population courante ---
        for i in range(self.nb_bots):
            armee_bot = float(self.populations[i]) * self._ratio_bots[i]
            self._acc_bots[i] += armee_bot * VITESSE_PAR_SOLDAT_PAR_SEC * dt
        self._timers_recible += dt
        for i in range(self.nb_bots):
            # Re-cibler si délai écoulé ou pas encore de cible
            if self._cibles_bots[i] is None or self._timers_recible[i] >= self._delai_recible[i]:
                self._cibles_bots[i] = self._choisir_cible_bot(i)
                self._timers_recible[i] = 0.0

            n = int(self._acc_bots[i])
            if n <= 0:
                continue
            self._acc_bots[i] -= n

            if self._cibles_bots[i] is not None:
                atteinte = expansion_dirigee(
                    i, self.map.proprietaire, self.map.terrain_np,
                    self._cibles_bots[i][0], self._cibles_bots[i][1], n,
                    difficultes=DIFFICULTES_TERRAIN
                )
                if atteinte:
                    self._cibles_bots[i] = self._choisir_cible_bot(i)
                    self._timers_recible[i] = 0.0
            else:
                # Fallback : expansion non dirigée si aucune cible valide
                expansion_un_pays(i, self.map.proprietaire, self.map.terrain_np,
                                  n, difficultes=DIFFICULTES_TERRAIN)

        # --- Joueur : accumule des cases en continu ---
        if self._cible_conquete is not None:
            pop = float(self.populations[self.index_joueur])
            armee = pop * self.hud.ratio_envoye
            self.soldats_en_mission = int(armee)
            self._acc_joueur += armee * VITESSE_PAR_SOLDAT_PAR_SEC * dt
            n = int(self._acc_joueur)
            if n > 0:
                cible_atteinte = expansion_dirigee(
                    self.index_joueur, self.map.proprietaire, self.map.terrain_np,
                    self._cible_conquete[0], self._cible_conquete[1], n,
                    difficultes=DIFFICULTES_TERRAIN
                )
                self._acc_joueur -= n
                if cible_atteinte:
                    self._cible_conquete = None
                    self.soldats_en_mission = 0
                    self._acc_joueur = 0.0
        else:
            self.soldats_en_mission = 0

        self.map.rafraichir_territoires()
        self.after(DELAI_RENDER_MS, self._tick)

    def _choisir_cible_bot(self, i):
        """Choisit une cible de conquête pour le bot i selon sa stratégie.

        agressif      → s'attaque au pays ennemi le plus proche
        expansionniste→ vise une zone neutre lointaine (60e percentile)
        défensif      → consolide le territoire voisin neutre le plus proche
        équilibré     → 40% attaque, 60% expansion neutre
        """
        strat = self.bots[i]["strategie"]
        masque_soi = (self.map.proprietaire == i)
        if not np.any(masque_soi):
            return None

        ys, xs = np.where(masque_soi)
        cy = float(np.mean(ys))
        cx = float(np.mean(xs))

        coords_neutres = np.argwhere(
            (self.map.proprietaire == -1) & (self.map.terrain_np > 0)
        )

        if strat == "agressif":
            masque_ennemi = (self.map.proprietaire >= 0) & (self.map.proprietaire != i)
            if np.any(masque_ennemi):
                return self._point_echantillon(np.argwhere(masque_ennemi), cy, cx, proche=True)
            return self._point_echantillon(coords_neutres, cy, cx, proche=False)

        elif strat == "expansionniste":
            if len(coords_neutres) == 0:
                return None
            dists = np.hypot(coords_neutres[:, 0] - cy, coords_neutres[:, 1] - cx)
            seuil = np.percentile(dists, 60)
            loin = coords_neutres[dists >= seuil]
            idx = np.random.randint(len(loin))
            return int(loin[idx, 0]), int(loin[idx, 1])

        elif strat == "défensif":
            return self._point_echantillon(coords_neutres, cy, cx, proche=True)

        else:  # équilibré
            if np.random.random() < 0.4:
                masque_ennemi = (self.map.proprietaire >= 0) & (self.map.proprietaire != i)
                if np.any(masque_ennemi):
                    return self._point_echantillon(np.argwhere(masque_ennemi), cy, cx, proche=True)
            return self._point_echantillon(coords_neutres, cy, cx, proche=False)

    def _point_echantillon(self, coords, cy, cx, proche, n_sample=300):
        """Parmi un ensemble de cases, retourne la plus proche ou la plus lointaine."""
        if len(coords) == 0:
            return None
        if len(coords) > n_sample:
            idx = np.random.choice(len(coords), n_sample, replace=False)
            coords = coords[idx]
        dists = np.hypot(coords[:, 0] - cy, coords[:, 1] - cx)
        j = int(np.argmin(dists)) if proche else int(np.argmax(dists))
        return int(coords[j, 0]), int(coords[j, 1])

    def _tick_population(self):
        """Calcule la croissance de population et met à jour le HUD (toutes les secondes)."""
        surfaces = pop_moteur.calculer_surfaces(self.map.proprietaire, self.nb_bots + 1)
        dp = pop_moteur.faire_croitre(self.populations, surfaces)
        pop_moteur.faire_croitre_or(self.ors, surfaces)

        # Dérivée seconde de la population du joueur
        croissance_actuelle = float(dp[self.index_joueur])
        d2p = croissance_actuelle - self._croissance_precedente
        accel = 1 if d2p > 0.5 else (-1 if d2p < -0.5 else 0)
        self._croissance_precedente = croissance_actuelle

        # Mise à jour du HUD avec les données du joueur
        surface_joueur = int(surfaces[self.index_joueur])
        self.hud.mettre_a_jour(
            self.populations[self.index_joueur],
            self.soldats_en_mission,
            surface_joueur,
            self._surface_totale_terre,
            or_joueur=self.ors[self.index_joueur],
            croissance=croissance_actuelle,
            accel=accel
        )

        # Mise à jour du classement
        if self._classement is not None:
            noms = [bot["nom"] for bot in self.bots] + [NOM_JOUEUR]
            couleurs = [bot["couleur"] for bot in self.bots] + [list(COULEUR_JOUEUR)]
            self._classement.mettre_a_jour(
                noms, couleurs, surfaces, self.ors, self.populations,
                self._surface_totale_terre, self.index_joueur
            )

        # Mise à jour des labels pays sur la carte (noms + population)
        noms_labels = [bot["nom"] for bot in self.bots] + [NOM_JOUEUR]
        self.map.rafraichir_labels(noms_labels, self.populations)

        self.after(INTERVALLE_POP_MS, self._tick_population)

    # ------------------------------------------------------------------
    # Clic droit — popup info pays
    # ------------------------------------------------------------------

    def _on_clic_info_pays(self, event):
        """Clic droit sur la carte : affiche les infos du pays sous le curseur."""
        # Convertir coordonnées canvas → terrain
        col, row = self.map.canvas_vers_terrain(event.x, event.y)
        if col is None:
            return
        idx = int(self.map.proprietaire[row, col])
        if idx < 0:
            return  # mer ou non possédé

        # Récupérer les données du pays
        nb_total = self.nb_bots + 1
        surfaces = pop_moteur.calculer_surfaces(self.map.proprietaire, nb_total)
        noms = [bot["nom"] for bot in self.bots] + [NOM_JOUEUR]
        couleurs_list = [bot["couleur"] for bot in self.bots] + [list(COULEUR_JOUEUR)]
        taux = pop_moteur.taux_croissance(surfaces[idx])

        self._popup_pays.afficher(
            noms[idx], couleurs_list[idx],
            self.populations[idx], 0,
            int(surfaces[idx]), self._surface_totale_terre,
            self.ors[idx], taux,
            self.map.largeur_canvas, self.map.hauteur_canvas
        )

    def _fermer_popup_pays(self):
        self._popup_pays.cacher()

    # ------------------------------------------------------------------
    # Panneau bâtiments
    # ------------------------------------------------------------------

    def _toggle_panneau_batiments(self):
        """Ouvre ou ferme le panneau bâtiments."""
        if self._panneau_batiments is not None and self._panneau_batiments.winfo_ismapped():
            self._panneau_batiments.place_forget()
        else:
            self._ouvrir_panneau_batiments()

    def _ouvrir_panneau_batiments(self):
        """Crée (si besoin) et affiche le panneau bâtiments."""
        from ui.panneau_batiments import PanneauBatiments
        if self._panneau_batiments is None:
            self._panneau_batiments = PanneauBatiments(
                self.map.canvas,
                rappel_achat=self._on_achat_batiment,
                rappel_fermeture=lambda: self._panneau_batiments.place_forget()
            )
        # Positionner à droite de la carte
        x = self.map.largeur_canvas - 330
        self._panneau_batiments.place(x=x, y=10)
        self._panneau_batiments.lift()
        self._panneau_batiments.mettre_a_jour_or(self.ors[self.index_joueur])

    def _on_achat_batiment(self, cle, cout):
        """Tente d'acheter un bâtiment. Retourne True si succès."""
        if self.ors[self.index_joueur] >= cout:
            self.ors[self.index_joueur] -= cout
            self.hud.mettre_a_jour(
                self.populations[self.index_joueur],
                self.soldats_en_mission,
                int(pop_moteur.calculer_surfaces(
                    self.map.proprietaire, self.nb_bots + 1)[self.index_joueur]),
                self._surface_totale_terre,
                or_joueur=self.ors[self.index_joueur]
            )
            return True
        return False
