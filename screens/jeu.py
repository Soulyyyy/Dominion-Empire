import tkinter as tk
import numpy as np
from ui.map import Map
from ui.hud import Hud, HAUTEUR_HUD, BORD_HUD, COULEUR_INFO, TEXTE_VALEUR
from models.moteur_expansion import expansion_pas, expansion_dirigee
from models.chargeur_bots import charger_bots
from models.pays import Joueur
import models.moteur_population as pop_moteur


# Délai entre deux ticks du jeu (en millisecondes)
DELAI_TICK_MS = 100

# Nombre de pays bots sur la carte (utilisé si non fourni depuis le menu)
NB_PAYS = 8

# Rayon du territoire de départ accordé à chaque pays (en cases)
RAYON_DEPART = 6

# Nombre de cases conquises par pays par tick
VITESSE_EXPANSION = 20

# Coût en soldats par case conquête par le joueur
# (pop à 1 000 par case ⇒ 1 000 soldats à 50% = 500 soldats → 500/5 = 100 cases par déploiement)
COUT_SOLDAT_PAR_CASE = 5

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

        # On crée la carte (400 lignes × 800 colonnes) en réservant la place du HUD
        self.map = Map(self, 400, 800, use_real_map=(map_type == "reelle"), map_image_path=map_image_path)
        self.map.afficher_map(canvas_largeur=master.W, canvas_hauteur=master.H - HAUTEUR_HUD)
        self._creer_classement_overlay()

        # Création du joueur humain avec des valeurs de départ vides
        self.joueur = Joueur.creer(NOM_JOUEUR, COULEUR_JOUEUR)

        # On charge et place les bots (indices 0..nb_bots-1)
        self.bots = charger_bots(nb_bots)
        couleurs_bots = [bot["couleur"] for bot in self.bots]
        self.map.initialiser_pays(couleurs_bots, rayon_depart=RAYON_DEPART)
        self.map.rafraichir_territoires()
        self.map.activer_mode_interaction(self._actions_possibles, self._action_choisie)

        # Surface totale de terre (constante tout au long de la partie)
        self._surface_totale_terre = int(np.count_nonzero(self.map.terrain_np > 0))

        # HUD visible dès la phase de placement (valeurs à zéro, remplies après placement)
        self.hud = Hud(self, self.map.largeur_canvas, COULEUR_JOUEUR, NOM_JOUEUR)

        # ---- Phase 1 : on attend que le joueur choisisse sa position ----
        self._secondes_restantes = DUREE_PLACEMENT_SEC
        # Dernière position cliquée par le joueur (None si aucun clic encore)
        self._position_tentative = None
        self._afficher_overlay_placement()
        # Le rappel est maintenant _on_preview_position : chaque clic = aperçu, pas finalisation
        self.map.activer_mode_placement(COULEUR_JOUEUR, self._on_preview_position)
        # Démarrage du compte à rebours
        self._after_timer = self.after(1000, self._tick_compte_a_rebours)

    def _creer_classement_overlay(self):
        """Crée l'overlay de classement en haut à gauche de la fenêtre."""
        x0, y0 = 10, 10
        x1, y1 = 230, 120
        self._classement_overlay_bg = self.map.canvas.create_rectangle(
            x0, y0, x1, y1,
            fill="#101820", outline=BORD_HUD, width=1
        )
        self._classement_overlay_title = self.map.canvas.create_text(
            x0 + 6, y0 + 6,
            text="CLASSEMENT",
            fill=COULEUR_INFO,
            font=("Courier", 9, "bold"),
            anchor="nw"
        )
        self._classement_overlay_items = []
        for rang in range(4):
            y = y0 + 26 + rang * 20
            item = self.map.canvas.create_text(
                x0 + 6, y,
                text=f"{rang + 1}. ---",
                fill=TEXTE_VALEUR,
                font=("Courier", 9),
                anchor="nw"
            )
            self._classement_overlay_items.append(item)

    def _mettre_a_jour_classement_overlay(self, classement):
        for rang in range(4):
            if rang < len(classement):
                nom, pct, est_joueur = classement[rang]
                texte = f"{rang + 1}. {nom[:14]:14} {pct:5.1f}%"
                couleur = COULEUR_INFO if est_joueur else TEXTE_VALEUR
            else:
                texte = f"{rang + 1}. ---"
                couleur = TEXTE_VALEUR
            self.map.canvas.itemconfig(self._classement_overlay_items[rang],
                                       text=texte, fill=couleur)

    def _mettre_a_jour_interface(self, cible_conquete=None):
        surfaces = pop_moteur.calculer_surfaces(self.map.proprietaire, self.nb_bots + 1)
        surface_joueur = int(surfaces[self.index_joueur])
        classement = self._construire_classement(surfaces)
        self.hud.mettre_a_jour(
            self.populations[self.index_joueur],
            self.soldats_en_mission,
            surface_joueur,
            self._surface_totale_terre,
            cible_conquete,
            classement=classement
        )
        self._mettre_a_jour_classement_overlay(classement)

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

        # Soldats du joueur actuellement en mission (décrémenté à chaque case conquête)
        self.soldats_en_mission = 0
        # Point visé par le dernier clic de conquête (coordonnées terrain)
        self._cible_conquete = None

        # Active le mode conquête : clic simple sur la carte = envoyer des soldats
        self.map.activer_mode_conquete(self._on_clic_conquete)

        # Démarrage de la boucle d'expansion (rapide) et de population (1×/s)
        self.after(DELAI_TICK_MS, self._tick)
        self.after(INTERVALLE_POP_MS, self._tick_population)

    def _construire_classement(self, surfaces):
        """Construit le classement des pays selon leur part de territoire."""
        noms = [bot["nom"] for bot in self.bots] + [NOM_JOUEUR]
        pourcentages = (surfaces / self._surface_totale_terre * 100.0) if self._surface_totale_terre > 0 else np.zeros_like(surfaces, dtype=np.float64)
        classement = [
            (noms[i], float(pourcentages[i]), i == self.index_joueur)
            for i in range(len(noms))
        ]
        classement.sort(key=lambda item: item[1], reverse=True)
        return classement[:4]

    def _actions_possibles(self, cy, cx):
        """Retourne les actions possibles pour la case ciblée."""
        if self.map.terrain_np[cy, cx] == 0:
            return []

        proprietaire = self.map.proprietaire[cy, cx]
        if proprietaire == self.index_joueur:
            return [
                {"id": "inspecter", "texte": "Inspecter", "icone": "🔎", "coords": (cy, cx)},
                {"id": "renforcer", "texte": "Renforcer", "icone": "🛡️", "coords": (cy, cx)},
                {"id": "déplacer", "texte": "Déplacer", "icone": "⚔️", "coords": (cy, cx)},
            ]
        if proprietaire == -1:
            return [
                {"id": "conquérir", "texte": "Conquérir", "icone": "🏹", "coords": (cy, cx)},
                {"id": "scanner", "texte": "Scanner", "icone": "📡", "coords": (cy, cx)},
            ]
        return [
            {"id": "attaquer", "texte": "Attaquer", "icone": "⚔️", "coords": (cy, cx)},
            {"id": "espionner", "texte": "Espionner", "icone": "🕵️", "coords": (cy, cx)},
            {"id": "harceler", "texte": "Harceler", "icone": "🔥", "coords": (cy, cx)},
        ]

    def _action_choisie(self, action, index):
        ident = action.get("id")
        cy, cx = action.get("coords", (None, None))
        if ident == "conquérir" and cy is not None and cx is not None:
            self._on_clic_conquete(cy, cx)
            return
        if ident == "attaquer" and cy is not None and cx is not None:
            self._envoyer_attentat(cy, cx)
            return
        self._afficher_feedback(f"Action : {action.get('texte', '...')}")

    def _envoyer_attentat(self, cy, cx):
        self._cible_conquete = (cy, cx)
        self._afficher_feedback("Attaque lancée")

    def _afficher_feedback(self, texte):
        x = min(self.map.largeur_canvas - 80, max(80, int(self.map.pan_x + self.map.zoom * (self.map.largeur_canvas / 2))))
        y = 60
        message = self.map.canvas.create_text(
            x, y,
            text=texte,
            fill="#f0e2b7",
            font=("Courier", 12, "bold"),
            anchor="n"
        )
        self.after(800, lambda: self.map.canvas.delete(message))

    def _on_clic_conquete(self, cy, cx):
        """Appelé lorsque le joueur clique sur la carte pendant la phase de jeu.

        Envoie des soldats vers le point cliqué. Le nombre envoyé = population * ratio_envoye.
        Les soldats s'ajoutent aux éventuels soldats déjà en mission.
        """
        pop_actuelle = self.populations[self.index_joueur]
        soldats_envoyes = int(pop_actuelle * self.hud.ratio_envoye)
        self.soldats_en_mission += soldats_envoyes
        self._cible_conquete = (cy, cx)
        self._mettre_a_jour_interface(self._cible_conquete)

    def _tick(self):
        """Un tour de jeu : bots s'expansent auto, joueur s'expanse vers sa cible s'il a des soldats."""
        # Les bots s'étendent automatiquement (indices 0..nb_bots-1)
        expansion_pas(self.map.proprietaire, self.map.terrain_np, self.nb_bots, VITESSE_EXPANSION)

        # Le joueur s'étend seulement s'il a des soldats en mission et une cible
        if self.soldats_en_mission > 0 and self._cible_conquete is not None:
            cible_y, cible_x = self._cible_conquete
            self.soldats_en_mission = expansion_dirigee(
                self.index_joueur, self.map.proprietaire, self.map.terrain_np,
                cible_y, cible_x, VITESSE_EXPANSION,
                self.soldats_en_mission, COUT_SOLDAT_PAR_CASE
            )

        self.map.rafraichir_territoires()
        self.after(DELAI_TICK_MS, self._tick)

    def _tick_population(self):
        """Calcule la croissance de population et met à jour le HUD (toutes les secondes)."""
        surfaces = pop_moteur.calculer_surfaces(self.map.proprietaire, self.nb_bots + 1)
        pop_moteur.faire_croitre(self.populations, surfaces)
        self._mettre_a_jour_interface(self._cible_conquete)
        self.after(INTERVALLE_POP_MS, self._tick_population)
